import json, tempfile, unittest
from pathlib import Path
from job_runner import write_status
from review_job import OUTPUTS, record, verify

class Review(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup)
        self.job=Path(tmp.name); (self.job/"outputs").mkdir()
        for name in OUTPUTS.values(): (self.job/"outputs"/name).write_bytes(name.encode())
        write_status(self.job,"review_required",technical_pass=True,owner_accepted=False)
    def status(self): return json.loads((self.job/"status.json").read_text(encoding="utf-8"))

    def test_accept_is_final_and_bound_to_the_files(self):
        record(self.job,"accepted",True,"நல்லா இருக்கு")
        self.assertEqual(self.status()["state"],"accepted")
        self.assertIs(self.status()["owner_accepted"],True)
        self.assertEqual(self.status()["review_note"],"நல்லா இருக்கு")
        self.assertEqual(verify(self.job),[])
        with self.assertRaises(ValueError): record(self.job,"rejected",True)
        (self.job/"outputs"/OUTPUTS["9:16"]).write_bytes(b"re-rendered")
        (self.job/"outputs"/OUTPUTS["1:1"]).unlink()
        self.assertEqual(verify(self.job),["9:16","1:1"])

    def test_reject_is_never_accepted(self):
        record(self.job,"rejected",True)
        self.assertIs(self.status()["owner_accepted"],False)
        with self.assertRaises(ValueError): verify(self.job)

    def test_fails_closed(self):
        before=self.status()
        with self.assertRaises(ValueError): record(self.job,"accepted",False)
        with self.assertRaises(ValueError): record(self.job,"approved",True)
        with self.assertRaises(ValueError): verify(self.job)
        (self.job/"outputs"/OUTPUTS["16:9"]).unlink()
        with self.assertRaises(FileNotFoundError): record(self.job,"accepted",True)
        self.assertEqual(self.status(),before)
        for state in ("running","failed"):
            write_status(self.job,state)
            with self.subTest(state=state), self.assertRaises(ValueError): record(self.job,"accepted",True)
