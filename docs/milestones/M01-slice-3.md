# M01 slice 3 — local browser rehearsal

Run reviewed branch checkouts on the same local computer. For the parent, run python -m http.server 8760 --bind 127.0.0.1 --directory web. For Voice use port 8761; for Media use 8762. Open http://127.0.0.1:8760, :8761, :8762 in the browser. Serve only the web directory. Do not expose these development servers to LAN/Internet, Cloudflare or remote users.

Voice UI records with browser permission (up to 60 seconds), previews reference, selects Tamil/English candidate, exports recording and profile JSON manually, previews a separately generated audio file. No persistent profile DB or in-browser inference. The files are downloaded to the browser's download location: relocate to private storage outside Git. Clear session cannot delete downloads.

Media UI opens local video and SRT, edits and checks timing, previews a VTT track and exports reviewed SRT. Actual playback, microphones, downloads and subtitles need manual browser checks. No timeline or rendering in browser.

Parent CLI example:

    python job_runner.py --job-dir /private/new-job --voice-repo ../6DAiNAS-AI-Voice-Studio --media-repo ../6DAiNAS-AI-Media-Studio --narration /private/narration.wav --visual /private/product.png --captions /private/reviewed.srt --language ta --confirm-rights

Run from terminal using reviewed sibling revisions. Job state is atomically recorded in private status.json; open or reload it in parent UI. Coarse state only (running/failed/review_required). A force-killed process can leave running state stale; no automatic recovery or queue. No browser-to-server execution, login or remote deployment. All generated outputs remain private. No model inference or actual owner approval in this slice.

M00 and previous M01 slice 2 workflows were green; check the new PR heads separately. No milestone closure without real approved narration and video.
