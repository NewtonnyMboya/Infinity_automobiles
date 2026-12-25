import importlib.util,json,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SPEC=importlib.util.spec_from_file_location("compat_audit",ROOT/"tools/hardware/compatibility_audit.py")
M=importlib.util.module_from_spec(SPEC); SPEC.loader.exec_module(M)
class CompatibilityAuditTests(unittest.TestCase):
 def fixtures(self):
  intake={"schema_version":1,"subsystems":[{"id":"A","evidence":[]},{"id":"B","evidence":[]}]}
  matrix={"schema_version":1,"interfaces":[{"id":"A-B","from":"A","to":"B","assessment":"unknown","observations":{"voltage_v":None},"evidence_sha256":[]}],"protection_devices":[]}
  return intake,matrix
 def test_repository_template_reports_unknowns_without_approval(self):
  i=json.loads((ROOT/"hardware/intake-register.json").read_text()); m=json.loads((ROOT/"hardware/interface-compatibility.json").read_text())
  r=M.audit(i,m); self.assertEqual(r["errors"],[]); self.assertFalse(r["complete"]); self.assertFalse(r["approval_granted"])
 def test_unknown_observations_are_not_invented(self):
  i,m=self.fixtures(); r=M.audit(i,m); self.assertEqual(r["errors"],[]); self.assertIn("voltage_v",r["interfaces"][0]["missing_observations"])
 def test_unknown_endpoint_rejected(self):
  i,m=self.fixtures(); m["interfaces"][0]["to"]="MISSING"
  self.assertTrue(any("not a registered" in x for x in M.audit(i,m)["errors"]))
 def test_compatible_requires_linked_evidence_and_values(self):
  i,m=self.fixtures(); m["interfaces"][0]["assessment"]="compatible"
  self.assertTrue(any("cannot assert compatible" in x for x in M.audit(i,m)["errors"]))
 def test_protection_interrupt_rating_must_cover_fault_current(self):
  i,m=self.fixtures(); m["protection_devices"]=[{"id":"FUSE","source":"A","assessment":"compatible","observations":{"prospective_fault_current_a":1000,"device_dc_interrupt_rating_a":500,"system_max_voltage_v":48,"device_dc_voltage_rating_v":60,"continuous_load_current_a":10,"device_continuous_current_rating_a":20},"evidence_sha256":[]}]
  self.assertTrue(any("interrupt_rating" in x for x in M.audit(i,m)["errors"]))
 def test_invalid_evidence_digest_reference_rejected(self):
  i,m=self.fixtures(); m["interfaces"][0]["evidence_sha256"]=["a"*64]
  self.assertTrue(any("absent from intake evidence" in x for x in M.audit(i,m)["errors"]))
 def test_negative_observation_rejected(self):
  i,m=self.fixtures(); m["interfaces"][0]["observations"]["voltage_v"]=-1
  self.assertTrue(any("cannot be negative" in x for x in M.audit(i,m)["errors"]))
if __name__=="__main__": unittest.main()
