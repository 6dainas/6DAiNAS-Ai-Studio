"""Trusted-local integration: approved narration -> v1 artifact -> MP4 + technical QC.
Does not synthesize speech, transcribe, or publish. Sibling repo code must be reviewed.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from contracts.validate import validate

def invoke(repo, script, *args):
    path=Path(repo).resolve(strict=True)/script
    return subprocess.check_output([sys.executable,str(path),*map(str,args)],text=True)

def run(voice_repo, media_repo, narration, visual, captions, out, language, rights_confirmed):
    if rights_confirmed is not True:
        raise ValueError("Confirm rights to voice, visual and caption content")
    # Validate all inputs before creating outputs. Use a fresh private directory.
    narration,visual,captions=(Path(p).resolve(strict=True) for p in (narration,visual,captions))
    if not all(p.is_file() for p in (narration,visual,captions)):
        raise ValueError("All three inputs must be files")
    if captions.suffix.lower()!=".srt":
        raise ValueError("Expected reviewed SRT captions")
    subtitle_qc=json.loads(invoke(media_repo,"subtitle_qc.py","--subtitles",captions,"--audio",narration))
    if not subtitle_qc.get("technical_pass"):
        raise ValueError("Subtitle technical QC failed")
    out=Path(out).resolve()
    out.mkdir(mode=0o700,parents=True,exist_ok=False)
    wav=out/"narration.wav"
    invoke(voice_repo,"studio.py","prepare-reference","--input",narration,"--output",wav)
    reference_qc=json.loads(invoke(voice_repo,"reference_qc.py",wav))
    manifest=validate({"schema_version":1,"artifact_id":"promo-001","language":language,
                       "media_type":"audio/wav","file":wav.name,"rights_confirmed":True})
    manifest["sha256"]=digest(wav)
    (out/"manifest.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")
    results={}
    for fmt in ("9:16","16:9","1:1"):
        target=out/("promo-"+fmt.replace(":","x")+".mp4")
        invoke(media_repo,"studio.py","render","--visual",visual,"--audio",wav,"--output",target,"--format",fmt,"--subtitles",captions)
        qc=json.loads(invoke(media_repo,"media_qc.py","--video",target,"--narration",wav,"--format",fmt,"--require-subtitles"))
        results[fmt]=qc
    report={"technical_pass":all(x["pass"] for x in results.values()),"voice_qc":reference_qc,
            "subtitle_qc":subtitle_qc,"renders":results,"source":"caller_supplied_narration","voice_clone_verified":False,
            "caption_content_verified":False,"owner_accepted":False}
    (out/"qc.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    return report

def digest(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda:f.read(65536),b""): h.update(chunk)
    return h.hexdigest()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ("voice-repo","media-repo","narration","visual","captions","out"):
        p.add_argument("--"+arg,required=True)
    p.add_argument("--language",choices=("ta","en","mul"),required=True)
    p.add_argument("--confirm-rights",action="store_true")
    a=p.parse_args()
    if not a.confirm_rights: p.error("Rights confirmation required.")
    r=run(a.voice_repo,a.media_repo,a.narration,a.visual,a.captions,a.out,a.language,a.confirm_rights)
    print(json.dumps(r,indent=2))

if __name__=="__main__": main()
