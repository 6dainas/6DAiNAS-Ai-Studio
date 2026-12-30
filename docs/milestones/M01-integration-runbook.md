# M01 integration slice — 2026-12-30

M00 baseline CI succeeded on all three repositories; see their open PR #6. M00 has not been merged or owner-accepted. M01 is stacked on M00, with no changes to main.

## Run locally
Clone the three M01 branches as sibling directories. Use reviewed revisions and Python 3.11 + FFmpeg/ffprobe. Keep inputs and outputs in private directories outside Git. Use a real, authorized narration recording or approved generated narration, a licensed product visual and manually reviewed SRT. From the umbrella repository:

    python pipeline.py --voice-repo ../6DAiNAS-AI-Voice-Studio --media-repo ../6DAiNAS-AI-Media-Studio --narration /private/narration.wav --visual /private/product.png --captions /private/captions.srt --out /private/new-promo --language ta --confirm-rights

Choose a new output directory. The pipeline creates normalized WAV, draft v1 manifest (optional SHA256 integrity metadata), 3 MP4s and technical QC JSON. On failure preserve partial private outputs for diagnosis; no overwrite. This is trusted-local tooling, not a sandbox or production API. Do not put it on a public web endpoint. Review paths/permissions and use trusted media.

The cross-repo smoke workflow pins the two sibling revision SHAs and uses only synthetic fixtures. Passing proves the local file exchange and technical render pipeline, not the cloned voice, visual branding, subtitle accuracy, model safety, performance or owner acceptance.

## Gates
- M00 all three PRs reviewed/merged by owner: pending.
- Local hardware preflight: pending user machine.
- Audited model revisions and real Tamil/English generation: pending.
- Cross-repo technical smoke: see Actions; no result assumed.
- Actual promotional visual/narration and caption review: pending.
- Native board, Wiki and Discussions: pending authorized tooling.

M01 cannot be accepted until real output and owner review.
