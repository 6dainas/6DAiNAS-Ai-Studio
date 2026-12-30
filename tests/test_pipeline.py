import json, os, subprocess, tempfile, unittest
from pathlib import Path
from pipeline import run, digest

VOICE=os.environ.get("VOICE_REPO")
MEDIA=os.environ.get("MEDIA_REPO")

class Integration(unittest.TestCase):
    def test_rights_fail_closed(self):
        with self.assertRaises(ValueError): run("", "", "", "", "", "", "ta", False)

    @unittest.skipUnless(VOICE and MEDIA,"Sibling repos required; use integration workflow")
    def test_real_ffmpeg_cross_repo_smoke(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            wav,clip,srt=p/"a.wav",p/"v.mp4",p/"c.srt"
            subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i","sine=duration=0.6",str(wav)],check=True)
            subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i","color=s=320x240:d=0.4","-c:v","libx264",str(clip)],check=True)
            srt.write_text("1\n00:00:00,000 --> 00:00:00,500\nTest only\n",encoding="utf-8")
            out=p/"output"
            result=run(VOICE,MEDIA,wav,clip,srt,out,"en",True)
            self.assertTrue(result["technical_pass"])
            self.assertTrue(result["subtitle_qc"]["technical_pass"])
            self.assertEqual(result["subtitle_qc"]["cue_count"],1)
            self.assertFalse(result["voice_clone_verified"])
            self.assertFalse(result["owner_accepted"])
            self.assertEqual(len(result["renders"]),3)
            manifest=json.loads((out/"manifest.json").read_text())
            self.assertEqual(manifest["sha256"],digest(out/"narration.wav"))
            with self.assertRaises(FileExistsError): run(VOICE,MEDIA,wav,clip,srt,out,"en",True)
            srt.write_text("1\n00:00:00,000 --> 00:00:05,000\nToo long\n",encoding="utf-8")
            rejected=p/"rejected"
            with self.assertRaises(subprocess.CalledProcessError): run(VOICE,MEDIA,wav,clip,srt,rejected,"en",True)
            self.assertFalse(rejected.exists())
