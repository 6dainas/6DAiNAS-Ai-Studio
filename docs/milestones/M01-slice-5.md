# M01 slice 5 — recording the owner's decision

After `job_runner.py` finishes, watch all three MP4s, then run one of:

    python review_job.py accept --job-dir /private/new-job --confirm-watched --note "optional private note"
    python review_job.py reject --job-dir /private/new-job --confirm-watched --note "what to fix"

The decision goes into the job's private `status.json` with a SHA-256 fingerprint of each video. It is final for that job: to change it, render a new job. The parent page shows the decision and still only reads the file.

Before using an accepted video, check that nothing changed since it was watched:

    python review_job.py verify --job-dir /private/new-job

The record is a local statement, not a signature: anyone who can edit the job folder can edit it. Acceptance publishes nothing and does not verify voice cloning or caption wording. Only the owner should run `accept` on real output.
