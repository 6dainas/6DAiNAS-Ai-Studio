# M01 slice 4 — real-browser rehearsal

`e2e/workspace.test.cjs` drives the three local workspaces in real Chrome, using the runbook's `http.server` command and the pinned sibling revisions. One recording travels the whole path:

1. Voice: permission gate, microphone recording, playback, audio and profile downloads, then `prepare-reference` on the downloaded recording.
2. Media: video playback, rejection of a cue past the end of the video, Tamil cue display, reviewed SRT export.
3. Parent CLI: `job_runner.py` renders from those browser exports; each of the three MP4s plays in Chrome at its expected size.
4. Parent viewer: opens the real `status.json`, which awaits owner review, then shows a test decision made with `review_job.py`.

A script error, a Content-Security-Policy violation or a request to any non-local address fails the run.

## Run locally

Needs Python 3.11+, FFmpeg, Node.js 20+ and Google Chrome (H.264 and AAC playback).

    cd e2e
    npm ci --ignore-scripts
    VOICE_REPO=../../6DAiNAS-AI-Voice-Studio MEDIA_REPO=../../6DAiNAS-AI-Media-Studio CHROME_CHANNEL=chrome npm test

`CHROME_PATH` selects a specific binary instead. All media is created in a temporary directory and deleted afterwards.

## What this does not prove

The microphone is Chrome's built-in fake device and the visual is a colour card. A physical microphone, other browsers, voice cloning, narration quality, caption accuracy and the look of Tamil glyphs still need the owner's own check. M01 stays open until real Tamil and English output is approved.
