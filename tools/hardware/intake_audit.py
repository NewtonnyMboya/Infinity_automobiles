#!/usr/bin/env python3
"""Fail-closed audit of component identity and evidence metadata; never approves hardware."""
import argparse,datetime,re,json,sys
from pathlib import Path
ALLOWED={"unknown","received","under_review","blocked"}
FORBIDDEN={"approved","verified","released"}
IDENTITY=("exact_part","exact_model","exact_board_model","exact_module","exact_mcu_board","cell_model")
def text(v): return isinstance(v,str) and bool(v.strip())
def audit(data):
 errors=[]; reports=[]
 if not isinstance(data,dict) or data.get("schema_version")!=1: return {"errors":["unsupported or invalid schema_version"],"complete":False,"subsystems":[],"summary":{"subsystems":0,"with_missing_fields":0,"with_validation_issues":0,"approval_granted":False}}
 subs=data.get("subsystems")
 if not isinstance(subs,list) or not subs: return {"errors":["subsystems must be a non-empty list"],"complete":False,"subsystems":[],"summary":{"subsystems":0,"with_missing_fields":0,"with_validation_issues":0,"approval_granted":False}}
 seen=set()
 for x in subs:
  if not isinstance(x,dict): errors.append("subsystem entry must be an object"); continue
  sid=x.get("id")
  if not text(sid): errors.append("subsystem has missing id"); continue
  if sid in seen: errors.append(f"duplicate subsystem id: {sid}")
  seen.add(sid); status=x.get("status"); issues=[]; missing=[]
  if status in FORBIDDEN: errors.append(f"{sid}: status '{status}' is prohibited; approval must be external")
  elif status not in ALLOWED: errors.append(f"{sid}: invalid status {status!r}")
  def walk(v,p):
   if isinstance(v,dict):
    for k,z in v.items(): walk(z,f"{p}.{k}" if p else k)
   elif v is None or v=="": missing.append(p)
  for section in ("hardware","interfaces","ratings"): walk(x.get(section,{}),section)
  hw=x.get("hardware") if isinstance(x.get("hardware"),dict) else {}
  if status in {"received","under_review"} and not any(text(hw.get(k)) for k in IDENTITY): issues.append("exact manufacturer part/model identity is missing")
  ev=x.get("evidence",[])
  if not isinstance(ev,list): issues.append("evidence must be a list")
  else:
   for i,e in enumerate(ev):
    p=f"evidence[{i}]"
    if not isinstance(e,dict): issues.append(f"{p} must be an object"); continue
    for k in ("kind","title","source","revision","retrieved_on","sha256"):
     if not text(e.get(k)): issues.append(f"{p}.{k} is required")
    d=e.get("retrieved_on")
    if d and (not isinstance(d,str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}",d)): issues.append(f"{p}.retrieved_on must use YYYY-MM-DD")
    h=e.get("sha256")
    if h and (not isinstance(h,str) or not re.fullmatch(r"[0-9a-f]{64}",h)): issues.append(f"{p}.sha256 must be a 64-character lowercase SHA-256")
    if e.get("kind")=="manufacturer_datasheet" and not text(e.get("manufacturer")): issues.append(f"{p}.manufacturer is required for manufacturer datasheets")
  reports.append({"id":sid,"status":status,"missing_fields":sorted(missing),"issues":issues,"complete":not missing and not issues and status in {"received","under_review"}})
 errors.extend(f"{x['id']}: {issue}" for x in reports for issue in x["issues"])
 return {"errors":errors,"complete":not errors and all(x["complete"] for x in reports),"subsystems":reports,"summary":{"subsystems":len(reports),"with_missing_fields":sum(bool(x["missing_fields"]) for x in reports),"with_validation_issues":sum(bool(x["issues"]) for x in reports),"approval_granted":False}}
def main():
 p=argparse.ArgumentParser(description=__doc__); p.add_argument("path",type=Path); a=p.parse_args()
 try:
  r=audit(json.loads(a.path.read_text(encoding="utf-8"))); print(json.dumps(r,indent=2,sort_keys=True)); return 1 if r["errors"] else 0
 except (OSError,json.JSONDecodeError) as e: print(f"ERROR: {e}",file=sys.stderr); return 2
if __name__=="__main__": raise SystemExit(main())
