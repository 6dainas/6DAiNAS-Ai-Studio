"""Record or check the owner's decision on a finished local render job.
Run it only after watching every exported video. Nothing is published.
"""
import argparse
import json
from pathlib import Path
from job_runner import write_status
from pipeline import digest

OUTPUTS={"9:16":"promo-9x16.mp4","16:9":"promo-16x9.mp4","1:1":"promo-1x1.mp4"}
DECISIONS=("accepted","rejected")

def load(directory):
    status=json.loads((directory/"status.json").read_text(encoding="utf-8"))
    if not isinstance(status,dict) or status.get("schema_version")!=1: raise ValueError("Unsupported job status")
    return status

def fingerprints(directory):
    return {fmt:digest(directory/"outputs"/name) for fmt,name in OUTPUTS.items()}

def record(directory, decision, watched, note=""):
    if decision not in DECISIONS: raise ValueError("Decision must be accepted or rejected")
    if watched is not True: raise ValueError("Watch every exported video before deciding")
    directory=Path(directory).resolve(strict=True)
    status=load(directory)
    if status.get("state")!="review_required" or status.get("technical_pass") is not True:
        raise ValueError("Only a job awaiting review can be decided; render a new job to change a decision")
    # Fingerprints tie the decision to these exact files.
    write_status(directory,decision,technical_pass=True,owner_accepted=decision=="accepted",
                 formats=list(OUTPUTS),review_note=note,reviewed_sha256=fingerprints(directory))
    return load(directory)

def verify(directory):
    """Return the formats whose video changed or disappeared after acceptance."""
    directory=Path(directory).resolve(strict=True)
    status=load(directory)
    if status.get("state")!="accepted" or status.get("owner_accepted") is not True:
        raise ValueError("Job is not accepted")
    expected=status.get("reviewed_sha256") or {}
    changed=[]
    for fmt,name in OUTPUTS.items():
        path=directory/"outputs"/name
        if not path.is_file() or digest(path)!=expected.get(fmt): changed.append(fmt)
    return changed

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="command",required=True)
    for name in ("accept","reject","verify"):
        s=sub.add_parser(name)
        s.add_argument("--job-dir",required=True)
        if name!="verify":
            s.add_argument("--confirm-watched",action="store_true")
            s.add_argument("--note",default="")
    a=p.parse_args()
    try:
        if a.command=="verify":
            changed=verify(a.job_dir)
            if changed: p.exit(1,"Changed since acceptance: "+", ".join(changed)+"\n")
            print("Accepted videos are unchanged.")
        else:
            status=record(a.job_dir,a.command+"ed",a.confirm_watched,a.note)
            print("Recorded: "+status["state"])
    except (ValueError,OSError) as exc:
        p.exit(1,f"Error: {exc}\n")
if __name__=="__main__": main()
