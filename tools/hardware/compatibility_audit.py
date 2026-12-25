#!/usr/bin/env python3
"""Documentary compatibility/protection audit. It never selects parts or approves designs."""
import argparse,json,re,sys
from pathlib import Path
ASSESSMENTS={"unknown","compatible","incompatible","blocked"}
HASH=re.compile(r"^[0-9a-f]{64}$")
def number(v): return isinstance(v,(int,float)) and not isinstance(v,bool)
def audit(intake,matrix):
 errors=[]; reports=[]; known=set()
 if not isinstance(intake,dict) or intake.get("schema_version")!=1: errors.append("invalid intake schema_version")
 if not isinstance(matrix,dict) or matrix.get("schema_version")!=1: return {"errors":errors+["invalid compatibility schema_version"],"complete":False,"interfaces":[],"protection_devices":[],"approval_granted":False}
 ids={x.get("id") for x in intake.get("subsystems",[]) if isinstance(x,dict) and isinstance(x.get("id"),str)}
 for subsystem in intake.get("subsystems",[]) if isinstance(intake,dict) else []:
  if isinstance(subsystem,dict):
   for ev in subsystem.get("evidence",[]) if isinstance(subsystem.get("evidence"),list) else []:
    if isinstance(ev,dict) and isinstance(ev.get("sha256"),str) and HASH.fullmatch(ev["sha256"]): known.add(ev["sha256"])
 def check_evidence(row,label):
  refs=row.get("evidence_sha256",[])
  if not isinstance(refs,list): errors.append(f"{label}: evidence_sha256 must be a list"); return False
  ok=True
  for h in refs:
   if not isinstance(h,str) or not HASH.fullmatch(h) or h not in known:
    errors.append(f"{label}: evidence digest is malformed or absent from intake evidence: {h!r}"); ok=False
  return bool(refs) and ok
 def check_rows(key,kind):
  rows=matrix.get(key,[])
  if not isinstance(rows,list): errors.append(f"{key} must be a list"); return []
  out=[]; seen=set()
  for row in rows:
   if not isinstance(row,dict): errors.append(f"{key} entry must be an object"); continue
   rid=row.get("id"); label=f"{kind} {rid}"
   if not isinstance(rid,str) or not rid.strip(): errors.append(f"{key}: missing id"); continue
   if rid in seen: errors.append(f"{label}: duplicate id")
   seen.add(rid); assessment=row.get("assessment")
   if assessment not in ASSESSMENTS: errors.append(f"{label}: invalid assessment {assessment!r}")
   observations=row.get("observations")
   if not isinstance(observations,dict): errors.append(f"{label}: observations must be an object"); observations={}
   missing=sorted(k for k,v in observations.items() if v is None or v=="")
   for k,v in observations.items():
    if isinstance(v,(int,float)) and not isinstance(v,bool) and v<0: errors.append(f"{label}: {k} cannot be negative")
   evidence_ok=check_evidence(row,label)
   if kind=="interface":
    for endpoint in (row.get("from"),row.get("to")):
     if endpoint not in ids: errors.append(f"{label}: endpoint {endpoint!r} is not a registered intake subsystem")
    pairs=(("battery_voltage_max_v","controller_voltage_max_v"),("motor_voltage_range_v","controller_motor_voltage_range_v"),("battery_charge_voltage_max_v","charger_output_voltage_max_v"),("dynamo_voltage_range_v","charger_input_voltage_range_v"))
    for left,right in pairs:
     a,b=observations.get(left),observations.get(right)
     if number(a) and number(b) and b<a and assessment=="compatible": errors.append(f"{label}: compatible assertion conflicts with {left} > {right}")
    current_pairs=(("battery_discharge_limit_a","controller_dc_current_limit_a"),("motor_phase_current_limit_a","controller_phase_current_limit_a"),("battery_charge_current_limit_a","charger_output_current_max_a"),("dynamo_current_limit_a","charger_input_current_limit_a"))
    for left,right in current_pairs:
     a,b=observations.get(left),observations.get(right)
     if number(a) and number(b) and b<a and assessment=="compatible": errors.append(f"{label}: compatible assertion conflicts with {left} > {right}")
   else:
    o=observations
    for device,system in (("device_dc_voltage_rating_v","system_max_voltage_v"),("device_dc_interrupt_rating_a","prospective_fault_current_a"),("device_continuous_current_rating_a","continuous_load_current_a")):
     d,s=o.get(device),o.get(system)
     if number(d) and number(s) and d<s and assessment=="compatible": errors.append(f"{label}: compatible assertion conflicts with {device} < {system}")
   if assessment=="compatible" and (missing or not evidence_ok): errors.append(f"{label}: cannot assert compatible with missing observations or unlinked evidence")
   out.append({"id":rid,"assessment":assessment,"missing_observations":missing,"evidence_linked":evidence_ok,"documentary_complete":not missing and evidence_ok and assessment=="compatible"})
  return out
 interfaces=check_rows("interfaces","interface")
 protections=check_rows("protection_devices","protection device")
 allrows=interfaces+protections
 return {"errors":errors,"complete":not errors and bool(allrows) and all(x["documentary_complete"] for x in allrows),"interfaces":interfaces,"protection_devices":protections,"approval_granted":False}
def main():
 p=argparse.ArgumentParser(description=__doc__); p.add_argument("intake",type=Path); p.add_argument("matrix",type=Path); a=p.parse_args()
 try:
  r=audit(json.loads(a.intake.read_text()),json.loads(a.matrix.read_text())); print(json.dumps(r,indent=2,sort_keys=True)); return 1 if r["errors"] else 0
 except (OSError,json.JSONDecodeError) as e: print(f"ERROR: {e}",file=sys.stderr); return 2
if __name__=="__main__": raise SystemExit(main())
