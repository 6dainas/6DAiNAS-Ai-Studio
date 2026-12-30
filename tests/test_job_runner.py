import json, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from job_runner import execute_job

class Jobs(unittest.TestCase):
    def test_review_required_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"job"
            with patch("job_runner.run",return_value={"technical_pass":True,"renders":{"9:16":{}}}):
                execute_job(p,"v","m","a","b","c","ta",True)
                status=json.loads((p/"status.json").read_text())
                self.assertEqual(status["state"],"review_required")
                self.assertFalse(status["owner_accepted"])
                with self.assertRaises(FileExistsError): execute_job(p,"v","m","a","b","c","ta",True)
    def test_failure_and_permission(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"job"
            with self.assertRaises(ValueError): execute_job(p,"v","m","a","b","c","en",False)
            self.assertFalse(p.exists())
            with patch("job_runner.run",side_effect=RuntimeError("private path")):
                with self.assertRaises(RuntimeError): execute_job(p,"v","m","a","b","c","en",True)
            status=(p/"status.json").read_text()
            self.assertEqual(json.loads(status)["state"],"failed")
            self.assertNotIn("private path",status)
