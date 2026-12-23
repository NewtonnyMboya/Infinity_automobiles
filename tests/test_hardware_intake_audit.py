import importlib.util, json, tempfile, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SPEC=importlib.util.spec_from_file_location("hardware_intake",ROOT/"tools/hardware/intake_audit.py")
MODULE=importlib.util.module_from_spec(SPEC); SPEC.loader.exec_module(MODULE)

class HardwareIntakeAuditTests(unittest.TestCase):
    def test_repository_template_keeps_unknowns_explicit(self):
        data=json.loads((ROOT/"hardware/intake-register.json").read_text())
        report=MODULE.audit(data)
        self.assertEqual(report["errors"],[])
        self.assertFalse(report["complete"])
        self.assertFalse(report["summary"]["approval_granted"])
        self.assertGreater(report["summary"]["with_missing_fields"],0)

    def test_approval_status_cannot_be_self_assigned(self):
        data={"schema_version":1,"subsystems":[{"id":"X","status":"approved","hardware":{}}]}
        report=MODULE.audit(data)
        self.assertTrue(any("prohibited" in x for x in report["errors"]))

    def test_duplicate_ids_are_rejected(self):
        item={"id":"X","status":"unknown","hardware":{}}
        report=MODULE.audit({"schema_version":1,"subsystems":[item,item]})
        self.assertTrue(any("duplicate" in x for x in report["errors"]))

    def test_complete_data_is_not_release_approval(self):
        data={"schema_version":1,"subsystems":[{"id":"X","status":"received","hardware":{"model":"M"},"interfaces":{},"ratings":{}}]}
        report=MODULE.audit(data)
        self.assertTrue(report["complete"])
        self.assertFalse(report["summary"]["approval_granted"])

if __name__=="__main__": unittest.main()
