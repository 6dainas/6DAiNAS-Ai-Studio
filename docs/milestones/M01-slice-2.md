# M01 slice 2 — first real promotional rehearsal

## Baseline evidence (slice 1)
- Parent integration: https://github.com/6dainas/6DAiNAS-Ai-Studio/actions/runs/52749200863
- Voice: https://github.com/6dainas/6DAiNAS-AI-Voice-Studio/actions/runs/52749207010
- Media: https://github.com/6dainas/6DAiNAS-AI-Media-Studio/actions/runs/52749214271

These passed on the preceding heads. Slice 2 requires new CI evidence.

## Owner recording guide
Record each reference independently in a quiet room, natural speaking voice, no effects or music. Keep the exact spoken transcript, including any deviations. These are optional example lines, not personal data.

Tamil reference:
வணக்கம். இன்று நாம் ஒரு புதிய தொழில்நுட்ப யோசனையைப் பற்றிப் பேசப் போகிறோம். எளிமையான வடிவமைப்பும் தெளிவான தகவல்களும் பயனுள்ள அனுபவத்தை உருவாக்குகின்றன.

English reference:
Hello! Today we are exploring a new technology idea. Good software should make everyday work simpler, clearer and easier to manage.

Held-out Tamil promo rehearsal:
உங்கள் வணிகத்திற்கான புதிய டிஜிட்டல் அனுபவத்தை உருவாக்குவது எங்கள் நோக்கம். Webshopify One பற்றி மேலும் அறிந்து கொள்ளுங்கள்.

Held-out English promo rehearsal:
Discover Webshopify One, a vision for a simpler digital business experience. Explore what we are building and share your feedback.

These are concept-stage scripts, not claims about shipped features. Use a different held-out text from the reference. Repeat with an owner-approved real product visual.

## Run order
- Voice preflight, reference QC, audited local Tamil and English inference.
- Optional TinyASR adapter with local model/VAD, draft SRT/VTT conversion, private human correction and approval.
- Parent pipeline now rejects invalid SRT timing before creating output and records subtitle technical QC separately.
- Review exported video and compare original vs generated voice. No model inference, personal recording or caption accuracy accepted by the synthetic CI.

## Remaining gates
M00 review/merge; hardware, model license and dependency audit; actual voice sample and visual; final human review. No deployment/publishing; native Projects, Wiki and Discussions not yet populated. Keep all private assets and reports outside public Git.
