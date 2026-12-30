"""Run a single trusted-local promotion job with durable coarse progress.
No HTTP server, shell execution, background scheduler or arbitrary command input.
"""
import argparse
import json
import os
from pathlib import Path
import tempfile
from datetime import datetime, timezone
from pipeline import run

def write_status(directory, state, **extra):
    payload={"schema_version":1,"state":state,"updated_utc":datetime.now(timezone.utc).isoformat(),**extra}
    fd,tmp=tempfile.mkstemp(prefix=".status-",dir=directory)
    try:
        with os.fdopen(fd,"w",encoding="utf-8") as f: json.dump(payload,f,indent=2)
        os.replace(tmp,directory/"status.json")
    finally: Path(tmp).unlink(missing_ok=True)

def execute_job(directory, voice_repo, media_repo, narration, visual, captions, language, rights):
    if rights is not True: raise ValueError("Rights confirmation required")
    if language not in ("ta","en","mul"): raise ValueError("Unsupported language")
    directory=Path(directory).resolve()
    directory.mkdir(mode=0o700,parents=True,exist_ok=False)
    write_status(directory,"running",phase="prepare_and_render",owner_accepted=False)
    try:
        report=run(voice_repo,media_repo,narration,visual,captions,directory/"outputs",language,rights)
        if report.get("technical_pass") is not True: raise ValueError("Technical QC did not pass")
    except BaseException as e:
        write_status(directory,"failed",error_type=type(e).__name__,owner_accepted=False)
        raise
    write_status(directory,"review_required",technical_pass=True,owner_accepted=False,formats=list(report["renders"]))
    return report

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ("job-dir","voice-repo","media-repo","narration","visual","captions"):
        p.add_argument("--"+arg,required=True)
    p.add_argument("--language",choices=("ta","en","mul"),required=True)
    p.add_argument("--confirm-rights",action="store_true")
    a=p.parse_args()
    if not a.confirm_rights: p.error("Rights confirmation required")
    execute_job(a.job_dir,a.voice_repo,a.media_repo,a.narration,a.visual,a.captions,a.language,a.confirm_rights)
    print("Technical render completed; owner review required.")
if __name__=="__main__": main()
