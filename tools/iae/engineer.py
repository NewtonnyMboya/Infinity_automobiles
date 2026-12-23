#!/usr/bin/env python3
"""Infinity Automobile Engineer (IAE): evidence-driven engineering orchestrator.
Safe by default: audits, plans, documentation checks and software tests only.
Never energizes hardware, changes safety interlocks, or self-approves release gates.
"""
from __future__ import annotations
import argparse, datetime as dt, json, os, pathlib, subprocess, sys, tempfile
ROOT=pathlib.Path(__file__).resolve().parents[2]
TOOL_DIR=ROOT/"tools"/"iae"
STATE_DIR=ROOT/".iae"
STATE_FILE=STATE_DIR/"state.json"
REQ_FILE=TOOL_DIR/"requirements.json"
def utc(): return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()
def load_json(path,default):
    try: return json.loads(path.read_text())
    except FileNotFoundError: return default
def atomic_json(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    fd,tmp=tempfile.mkstemp(prefix=path.name,dir=str(path.parent))
    try:
        with os.fdopen(fd,"w") as f:
            json.dump(data,f,indent=2,sort_keys=True); f.write("\n"); f.flush(); os.fsync(f.fileno())
        os.replace(tmp,path)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)
def git(*args):
    p=subprocess.run(["git",*args],cwd=ROOT,text=True,capture_output=True)
    return p.returncode,p.stdout.strip(),p.stderr.strip()
def current_branch():
    rc,branch,_=git("branch","--show-current")
    if rc != 0: return "unknown"
    return branch or "detached"
def state():
    return load_json(STATE_FILE,{"schema_version":1,"created_at":utc(),"updated_at":utc(),"runs":[],"evidence":{},"approvals":{},"blocked_actions":[]})
def requirements(): return load_json(REQ_FILE,{"requirements":[]})["requirements"]
def audit():
    rows=[]
    for r in requirements():
        exists=(ROOT/r["evidence"]).exists()
        rows.append({"id":r["id"],"domain":r["domain"],"title":r["title"],"evidence_path":r["evidence"],"evidence_exists":exists,"status":"evidence_present_unverified" if exists else "missing_evidence","gate":r["gate"]})
    missing=[x for x in rows if not x["evidence_exists"]]
    return {"requirements_total":len(rows),"evidence_paths_present":len(rows)-len(missing),"missing_evidence":len(missing),"requirements":rows}
def run_checks():
    checks=[]
    def execute(name,argv):
        try:
            p=subprocess.run(argv,cwd=ROOT,text=True,capture_output=True,timeout=180)
            checks.append({"name":name,"command":argv,"passed":p.returncode==0,"returncode":p.returncode,"stdout_tail":p.stdout[-4000:],"stderr_tail":p.stderr[-2000:]})
        except Exception as e: checks.append({"name":name,"command":argv,"passed":False,"error":str(e)})
    execute("python_unit_tests",[sys.executable,"-m","unittest","discover","-s","tests","-v"])
    if (ROOT/".git").exists(): execute("git_diff_check",["git","diff","--check"])
    return {"passed":all(c.get("passed",False) for c in checks),"checks":checks,"hardware_actions":"NOT_AVAILABLE_BY_DESIGN"}
def plan():
    a=audit(); grouped={}
    for item in a["requirements"]:
        if not item["evidence_exists"]: grouped.setdefault(item["domain"],[]).append(item)
    lines=["# Infinity Automobiles — Engineering Work Plan","",f"Generated: {utc()}","",f"Requirements: {a['requirements_total']} | evidence paths present: {a['evidence_paths_present']} | missing: {a['missing_evidence']}","","> Document presence is not proof of compliance. Safety-critical items require objective evidence and the specified independent gate.",""]
    for domain,items in sorted(grouped.items()):
        lines += [f"## {domain}",""]
        lines += [f"- [ ] **{x['id']}** — {x['title']} (evidence: `{x['evidence_path']}`; gate: {x['gate']})" for x in items]
        lines.append("")
    lines += ["## Execution policy","",
    "1. Execute documentation, static analysis and software tests autonomously where safe.",
    "2. Obtain exact manufacturer datasheets and physical inspection evidence for component-specific design.",
    "3. Do not infer fuse, cable, contactor, cell, charger, motor or thermal ratings without exact part data and fault calculations.",
    "4. Hardware tests require reviewed procedures, guards, hardwired E-stop, calibrated instruments and authorized operators.",
    "5. No battery/motor energization, road testing, certification or release without independent approvals.",
    "6. Preserve raw measurements, calibration uncertainty, software hashes, test logs and requirement traceability.",""]
    path=ROOT/"docs"/"engineering-work-plan.md"; path.parent.mkdir(parents=True,exist_ok=True); path.write_text("\n".join(lines))
    return path,a
def checkpoint(a,checks=None):
    st=state()
    rc,commit,_=git("rev-parse","HEAD")
    branch=current_branch()
    entry={"timestamp":utc(),"branch":branch,"commit":commit if rc==0 else None,"audit":{"requirements_total":a["requirements_total"],"evidence_paths_present":a["evidence_paths_present"],"missing_evidence":a["missing_evidence"]},"checks":checks or {"not_run":True},"release_state":"BLOCKED_PENDING_PHYSICAL_EVIDENCE_AND_INDEPENDENT_APPROVAL"}
    st["runs"].append(entry); st["updated_at"]=utc(); atomic_json(STATE_FILE,st)
    md=["# IAE Engineering Checkpoint","",f"Updated: {entry['timestamp']}",f"Branch: {branch}",f"Commit: {entry['commit'] or 'not yet committed'}",f"Requirements: {a['requirements_total']}",f"Evidence paths present: {a['evidence_paths_present']}",f"Missing evidence: {a['missing_evidence']}",f"Release state: {entry['release_state']}","","This orchestrator does not authorize physical energization or self-approve release.",""]
    (ROOT/"docs"/"engineering-checkpoint-iae.md").write_text("\n".join(md))
    return entry
def main():
    ap=argparse.ArgumentParser(description="Infinity Automobile Engineer — safe evidence-driven orchestrator")
    sub=ap.add_subparsers(dest="command",required=True)
    sub.add_parser("status"); sub.add_parser("scan"); sub.add_parser("plan"); sub.add_parser("verify"); sub.add_parser("run")
    args=ap.parse_args()
    if args.command=="status":
        a=audit(); st=state(); print(json.dumps({"project":"Infinity Automobiles","root":str(ROOT),"requirements":a["requirements_total"],"evidence_paths_present":a["evidence_paths_present"],"missing_evidence":a["missing_evidence"],"runs":len(st["runs"]),"release_state":"BLOCKED_PENDING_PHYSICAL_EVIDENCE_AND_INDEPENDENT_APPROVAL"},indent=2)); return 0
    if args.command=="scan": print(json.dumps(audit(),indent=2)); return 0
    if args.command=="plan":
        path,a=plan(); checkpoint(a); print(f"Work plan written: {path.relative_to(ROOT)}"); return 0
    if args.command in ("verify","run"):
        path,a=plan(); checks=run_checks(); entry=checkpoint(a,checks)
        print(json.dumps({"work_plan":str(path.relative_to(ROOT)),"checkpoint":entry,"software_verification_passed":checks["passed"],"hardware_actions":"NOT_AVAILABLE_BY_DESIGN","next":"Resolve evidence gaps; acquire exact datasheets; complete independent reviews."},indent=2))
        return 0 if checks["passed"] else 1
if __name__=="__main__": raise SystemExit(main())