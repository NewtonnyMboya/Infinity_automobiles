#!/usr/bin/env python3
"""Audit hardware intake records without inferring specifications or granting approval."""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path

ALLOWED = {"unknown", "received", "under_review", "blocked"}
FORBIDDEN = {"approved", "verified", "released"}

def audit(data):
    errors=[]
    if data.get("schema_version") != 1:
        errors.append("unsupported schema_version")
    subsystems=data.get("subsystems")
    if not isinstance(subsystems,list) or not subsystems:
        return {"errors":errors+["subsystems must be a non-empty list"],"complete":False,"subsystems":[]}
    seen=set()
    reports=[]
    for item in subsystems:
        if not isinstance(item,dict):
            errors.append("subsystem entry must be an object"); continue
        sid=item.get("id")
        if not isinstance(sid,str) or not sid:
            errors.append("subsystem has missing id"); continue
        if sid in seen: errors.append(f"duplicate subsystem id: {sid}")
        seen.add(sid)
        status=item.get("status")
        if status in FORBIDDEN:
            errors.append(f"{sid}: status '{status}' is prohibited; approval must be external")
        elif status not in ALLOWED:
            errors.append(f"{sid}: invalid status {status!r}")
        missing=[]
        def walk(value,prefix):
            if isinstance(value,dict):
                for key,child in value.items(): walk(child,f"{prefix}.{key}" if prefix else key)
            elif value is None or value == "":
                missing.append(prefix)
        walk(item.get("hardware",{}),"hardware")
        walk(item.get("interfaces",{}),"interfaces")
        walk(item.get("ratings",{}),"ratings")
        reports.append({"id":sid,"status":status,"missing_fields":sorted(missing),"complete":not missing and status in {"received","under_review"}})
    return {"errors":errors,"complete":not errors and all(x["complete"] for x in reports),"subsystems":reports,
            "summary":{"subsystems":len(reports),"with_missing_fields":sum(bool(x["missing_fields"]) for x in reports),
                       "approval_granted":False}}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("path",type=Path)
    a=p.parse_args()
    try:
        data=json.loads(a.path.read_text(encoding="utf-8"))
        report=audit(data)
        print(json.dumps(report,indent=2,sort_keys=True))
        return 1 if report["errors"] else 0
    except (OSError,json.JSONDecodeError) as e:
        print(f"ERROR: {e}",file=sys.stderr); return 2
if __name__=="__main__": raise SystemExit(main())
