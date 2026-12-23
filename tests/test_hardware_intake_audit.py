import importlib.util,json,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SPEC=importlib.util.spec_from_file_location("hardware_intake",ROOT/"tools/hardware/intake_audit.py")
MODULE=importlib.util.module_from_spec(SPEC); SPEC.loader.exec_module(MODULE)
class HardwareIntakeAuditTests(unittest.TestCase):
 def test_repository_template_keeps_unknowns_explicit(self):
  d=json.loads((ROOT/"hardware/intake-register.json").read_text()); r=MODULE.audit(d)
  self.assertEqual(r["errors"],[]); self.assertFalse(r["complete"]); self.assertFalse(r["summary"]["approval_granted"]); self.assertGreater(r["summary"]["with_missing_fields"],0)
 def test_approval_status_cannot_be_self_assigned(self):
  d={"schema_version":1,"subsystems":[{"id":"X","status":"approved","hardware":{}}]}
  self.assertTrue(any("prohibited" in e for e in MODULE.audit(d)["errors"]))
 def test_duplicate_ids_are_rejected(self):
  x={"id":"X","status":"unknown","hardware":{}}
  self.assertTrue(any("duplicate" in e for e in MODULE.audit({"schema_version":1,"subsystems":[x,x]})["errors"]))
 def test_received_requires_exact_identity(self):
  x={"id":"X","status":"received","hardware":{"manufacturer":"Acme"},"interfaces":{},"ratings":{},"evidence":[]}
  r=MODULE.audit({"schema_version":1,"subsystems":[x]}); self.assertFalse(r["complete"]); self.assertTrue(any("exact manufacturer part/model" in e for e in r["errors"]))
 def test_provenance_record_is_valid_but_not_approval(self):
  e={"kind":"manufacturer_datasheet","title":"Datasheet","manufacturer":"Acme","source":"https://example.invalid/ds.pdf","revision":"Rev B","retrieved_on":"2026-12-24","sha256":"a"*64}
  x={"id":"X","status":"received","hardware":{"manufacturer":"Acme","exact_part":"ABC-1"},"interfaces":{},"ratings":{},"evidence":[e]}
  r=MODULE.audit({"schema_version":1,"subsystems":[x]}); self.assertTrue(r["complete"]); self.assertFalse(r["summary"]["approval_granted"])
 def test_bad_digest_rejected(self):
  e={"kind":"manufacturer_datasheet","title":"DS","manufacturer":"Acme","source":"url","revision":"A","retrieved_on":"2026-12-24","sha256":"bad"}
  x={"id":"X","status":"received","hardware":{"exact_part":"ABC"},"evidence":[e]}
  self.assertTrue(any("SHA-256" in z for z in MODULE.audit({"schema_version":1,"subsystems":[x]})["errors"]))
if __name__=="__main__": unittest.main()
