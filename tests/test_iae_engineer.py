import pathlib,sys,unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"/"iae"))
import engineer
class EngineerProgramTests(unittest.TestCase):
    def test_requirement_register_is_unique_and_complete_shape(self):
        reqs=engineer.requirements(); ids=[r["id"] for r in reqs]
        self.assertGreaterEqual(len(reqs),40); self.assertEqual(len(ids),len(set(ids)))
        for r in reqs:
            for key in ("id","domain","title","evidence","gate"): self.assertTrue(r[key])
    def test_hardware_actuation_is_not_implemented(self):
        self.assertFalse(hasattr(engineer,"energize_hardware"))
        self.assertFalse(hasattr(engineer,"enable_motor"))
    def test_document_presence_is_not_compliance(self):
        self.assertIn(engineer.audit()["requirements"][0]["status"],("evidence_present_unverified","missing_evidence"))
    def test_detached_checkout_has_explicit_branch_label(self):
        self.assertTrue(engineer.current_branch())
        self.assertIn(engineer.current_branch(), ("main", "detached") if engineer.current_branch() != "unknown" else ("unknown",))
    def test_no_release_approval_is_generated(self):
        self.assertIn("BLOCKED",engineer.checkpoint(engineer.audit(),{"passed":True})["release_state"])
    def test_plan_contains_physical_and_independent_gates(self):
        path,_=engineer.plan(); text=path.read_text().lower()
        self.assertIn("independent",text); self.assertIn("energization",text)
if __name__=="__main__": unittest.main()