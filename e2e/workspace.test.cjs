"use strict";
// Real-browser M01 rehearsal across the three local workspaces, following
// docs/milestones/M01-slice-3.md. Synthetic media only: Chrome's fake microphone
// and a generated colour card. It proves that recording, downloads, playback and
// file handover work; it says nothing about voice quality or caption accuracy.
const assert = require("node:assert/strict");
const { spawn, execFileSync } = require("node:child_process");
const fs = require("node:fs");
const net = require("node:net");
const os = require("node:os");
const path = require("node:path");
const { test, before, after, afterEach } = require("node:test");
const { chromium } = require("playwright");

const ROOT = path.resolve(__dirname, "..");
const repo = name => {
  if (!process.env[name]) throw Error(`Set ${name} to a reviewed sibling checkout`);
  return path.resolve(process.env[name]);
};
const VOICE = repo("VOICE_REPO"), MEDIA = repo("MEDIA_REPO");
const PYTHON = process.env.PYTHON || "python3";
const FORMATS = { "9x16": [1080, 1920], "16x9": [1920, 1080], "1x1": [1080, 1080] };
const TAMIL = "வணக்கம் 6DAiNAS <b>";

let dir, browser, context, page, sites;
const servers = [], problems = [];
const file = name => path.join(dir, name);
const python = (...args) => execFileSync(PYTHON, args, { cwd: ROOT, encoding: "utf8" });
const srt = (start, end, text) => `1\n00:00:0${start},000 --> 00:00:0${end},000\n${text}\n`;

function freePort() {
  return new Promise((resolve, reject) => {
    const s = net.createServer().once("error", reject);
    s.listen(0, "127.0.0.1", () => { const { port } = s.address(); s.close(() => resolve(port)); });
  });
}

// Same server command as the runbook, serving only the web directory.
async function serve(web) {
  const port = await freePort(), url = `http://127.0.0.1:${port}/`;
  servers.push(spawn(PYTHON, ["-m", "http.server", String(port), "--bind", "127.0.0.1", "--directory", web], { stdio: "ignore" }));
  for (let i = 0; i < 100; i++) {
    try { if ((await fetch(url)).ok) return url; } catch { /* still starting */ }
    await new Promise(r => setTimeout(r, 100));
  }
  throw Error(`Server for ${web} did not start`);
}

async function download(selector, name) {
  const [d] = await Promise.all([page.waitForEvent("download"), page.click(selector)]);
  await d.saveAs(file(name));
  return d.suggestedFilename();
}

// Play for real: the clock must advance and frames or audio must be decoded.
async function plays(selector) {
  return page.$eval(selector, async el => {
    el.currentTime = 0;
    await el.play();
    const deadline = Date.now() + 10000;
    while (el.currentTime < 0.5 && Date.now() < deadline) await new Promise(r => setTimeout(r, 50));
    const cues = [...(el.textTracks[0]?.activeCues || [])].map(c => c.getCueAsHTML().textContent);
    el.pause();
    return { time: el.currentTime, audio: el.webkitAudioDecodedByteCount, frames: el.webkitDecodedFrameCount || 0,
             size: [el.videoWidth, el.videoHeight], cues };
  });
}

const statusIs = (selector, pattern) =>
  page.waitForFunction(([s, p]) => new RegExp(p).test(document.querySelector(s).textContent), [selector, pattern.source], { timeout: 10000 });

before(async () => {
  dir = fs.mkdtempSync(path.join(os.tmpdir(), "m01-browser-"));
  const [parent, voice, media] = await Promise.all([serve(path.join(ROOT, "web")), serve(path.join(VOICE, "web")), serve(path.join(MEDIA, "web"))]);
  sites = { parent, voice, media };
  browser = await chromium.launch({
    executablePath: process.env.CHROME_PATH || undefined,
    channel: process.env.CHROME_PATH ? undefined : process.env.CHROME_CHANNEL || undefined,
    args: ["--use-fake-device-for-media-stream", "--use-fake-ui-for-media-stream"],
  });
  context = await browser.newContext({ acceptDownloads: true, permissions: ["microphone"] });
  context.on("request", r => { if (!/^(blob:|data:|http:\/\/127\.0\.0\.1:)/.test(r.url())) problems.push("remote request: " + r.url()); });
  page = await context.newPage();
  page.on("pageerror", e => problems.push("page error: " + e.message));
  page.on("console", m => {
    if (m.type() === "error" && !m.location().url.endsWith("/favicon.ico")) problems.push("console: " + m.text());
  });
});

after(async () => {
  await browser?.close();
  for (const s of servers) s.kill();
  if (dir) fs.rmSync(dir, { recursive: true, force: true });
});

// Script errors, CSP violations and any non-local request fail the step.
afterEach(() => assert.deepEqual(problems.splice(0), []));

test("Voice: record from the microphone, listen, download audio and profile", async () => {
  await page.goto(sites.voice);
  assert.equal(await page.isDisabled("#record"), true);
  await page.check("#rights");
  await page.click("#record");
  await statusIs("#recordStatus", /Recording/);
  await page.waitForTimeout(3500);
  await page.click("#stop");
  await statusIs("#recordStatus", /Reference ready/);
  const heard = await plays("#reference");
  assert.ok(heard.time >= 0.5 && heard.audio > 0, JSON.stringify(heard));

  const name = await download("#saveAudio", "recording.webm");
  assert.match(name, /^reference\.(webm|ogg|m4a)$/);
  await page.fill("#name", "Synthetic rehearsal");
  await page.fill("#transcript", "வணக்கம்");
  await page.fill("#script", "Held-out line");
  assert.equal(await download("#saveProfile", "profile.json"), "voice-profile.json");
  const profile = JSON.parse(fs.readFileSync(file("profile.json"), "utf8"));
  assert.equal(profile.reference_transcript, "வணக்கம்");
  assert.equal(profile.reference_filename, name);
  assert.equal(profile.voice_clone_verified, false);

  python(path.join(VOICE, "studio.py"), "prepare-reference", "--input", file("recording.webm"), "--output", file("narration.wav"));
  await page.setInputFiles("#result", file("narration.wav"));
  const result = await plays("#preview");
  assert.ok(result.time >= 0.5 && result.audio > 0, JSON.stringify(result));

  await page.uncheck("#rights");
  assert.equal(await page.isDisabled("#saveAudio"), true);
});

test("Media: reject bad timing, show Tamil cues, export the reviewed SRT", async () => {
  execFileSync("ffmpeg", ["-v", "error", "-f", "lavfi", "-i", "color=c=teal:s=640x360", "-frames:v", "1", file("visual.png")]);
  python(path.join(MEDIA, "studio.py"), "render", "--visual", file("visual.png"), "--audio", file("narration.wav"), "--output", file("draft.mp4"), "--format", "9:16");
  fs.writeFileSync(file("draft.srt"), srt(0, 9, TAMIL));

  await page.goto(sites.media);
  await page.setInputFiles("#videoFile", file("draft.mp4"));
  await statusIs("#status", /Video loaded/);
  await page.setInputFiles("#srtFile", file("draft.srt"));
  await statusIs("#status", /Draft loaded/);
  await page.click("#validate");
  await statusIs("#status", /outside video duration/);
  await page.check("#review");
  assert.equal(await page.isDisabled("#save"), true, "unvalidated captions must not be exportable");

  await page.fill("#captions", srt(0, 2, TAMIL));
  await page.click("#validate");
  await statusIs("#status", /1 cues passed/);
  assert.deepEqual((await plays("#video")).cues, [TAMIL]);
  await page.check("#review");
  assert.equal(await download("#save", "reviewed.srt"), "reviewed.srt");
  assert.equal(fs.readFileSync(file("reviewed.srt"), "utf8"), srt(0, 2, TAMIL));
});

test("Pipeline: browser exports render to three playable MP4s", async () => {
  python("job_runner.py", "--job-dir", file("job"), "--voice-repo", VOICE, "--media-repo", MEDIA,
    "--narration", file("narration.wav"), "--visual", file("visual.png"), "--captions", file("reviewed.srt"),
    "--language", "ta", "--confirm-rights");
  await page.goto(sites.media);
  for (const [format, size] of Object.entries(FORMATS)) {
    await page.setInputFiles("#videoFile", file(`job/outputs/promo-${format}.mp4`));
    await statusIs("#status", /Video loaded/);
    const seen = await plays("#video");
    assert.deepEqual(seen.size, size, format);
    assert.ok(seen.time >= 0.5 && seen.frames > 0 && seen.audio > 0, format + JSON.stringify(seen));
    await page.click("#clear");
    await statusIs("#status", /Session cleared/);
  }
});

test("Parent: the real job report opens and awaits, then shows, the owner decision", async () => {
  await page.goto(sites.parent);
  await page.setInputFiles("#report", file("job/status.json"));
  await statusIs("#state", /review required/);
  const details = JSON.parse(await page.textContent("#details"));
  assert.equal(details.technical_pass, true);
  assert.equal(details.owner_accepted, false);
  assert.deepEqual(details.formats, ["9:16", "16:9", "1:1"]);

  // A test decision on synthetic media, to check the review step itself.
  python("review_job.py", "accept", "--job-dir", file("job"), "--confirm-watched");
  python("review_job.py", "verify", "--job-dir", file("job"));
  // Choose the same file again through the picker, without clearing first.
  const [chooser] = await Promise.all([page.waitForEvent("filechooser"), page.click("#report")]);
  await chooser.setFiles(file("job/status.json"));
  await statusIs("#state", /Owner accepted/);
  await page.click("#clear");
  assert.equal(await page.textContent("#details"), "");
});
