import json, unittest
from pathlib import Path
from contracts.validate import validate

class ContractTest(unittest.TestCase):
    def setUp(self): self.m=json.loads((Path(__file__).parents[1]/'contracts/voice-artifact-v1.example.json').read_text())
    def test_valid(self): self.assertEqual(validate(self.m),self.m)
    def test_reject_unsafe(self):
        for k,v in [('file','../private.wav'),('rights_confirmed',False),('schema_version',2),('file','/tmp/x.wav')]:
            with self.subTest(k=k,v=v), self.assertRaises(ValueError): validate(dict(self.m,**{k:v}))
