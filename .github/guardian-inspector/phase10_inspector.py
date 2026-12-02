"""Pinned Phase 10 read-only Guardian audit harness."""
from __future__ import annotations
import argparse, ast, hashlib, json, os, re, shutil, subprocess, sys, tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REPO = "nafeZ1361/ketabkhane-ai-xauusd"
EXCLUDED = {".git", ".venv", "__pycache__", ".pytest_cache", "data", "artifacts", "wheelhouse"}
FOCUSED = [
 "tests/security/test_boundaries.py",
 "tests/unit/test_firewall_contracts.py", "tests/unit/test_firewall_policy.py",
 "tests/unit/test_firewall_risk.py", "tests/unit/test_firewall_ipc.py",
 "tests/unit/test_firewall_worker.py", "tests/unit/test_firewall_kill_switch.py",
 "tests/unit/test_firewall_execution_disabled.py", "tests/unit/test_logging_redaction.py",
 "tests/unit/test_audit_trail.py", "tests/unit/test_backtest.py",
 "tests/unit/test_monitoring.py", "tests/unit/test_worker_state.py",
 "tests/unit/test_worker_supervisor.py", "tests/unit/test_integration.py",
]
RUNS = [
 (46282000073,"Guardian F8 Independent Inspector","f098952ed0de97127d2ab7d502599049033f03ae","push"),
 (46286994967,"Guardian Phase 6 Independent Inspector","1f9db03cb157445d4567ed6fbd1ca2a40985bda0","push"),
 (46291735254,"Guardian Phase 7 Independent Inspector","66509a1861744230e8b3034c3fcafea6119d8fc7","push"),
 (46891426762,"Guardian Phase 8 Independent Inspector","517e644e431da4e8489a437665f3393576285465","push"),
 (46891431849,"Guardian Phase 8 Independent Inspector","517e644e431da4e8489a437665f3393576285465","pull_request"),
 (46891431852,"CI — Test & Evidence Gate","517e644e431da4e8489a437665f3393576285465","pull_request"),
 (46891431814,"guardian-ci","517e644e431da4e8489a437665f3393576285465","pull_request"),
 (46891426980,"guardian-ci","517e644e431da4e8489a437665f3393576285465","push"),
]
FORBIDDEN_CALLS={"order_send","order_check","order_modify","order_close","order_calc_margin","order_calc_profit"}
FORBIDDEN_IMPORTS={"requests","httpx","websocket","websockets","aiohttp","ftplib"}
SENSITIVE={"balance","equity","margin","margin_free","margin_level","profit","credit"}

def digest(b: bytes)->str: return hashlib.sha256(b).hexdigest()
def manifest(root: Path)->dict[str,str]:
 out={}
 for p in sorted(root.rglob("*")):
  if p.is_file():
   rel=p.relative_to(root)
   if any(x in EXCLUDED for x in rel.parts) or p.suffix in {".pyc",".pyo",".sqlite",".sqlite3",".db"}: continue
   out[rel.as_posix()]=digest(p.read_bytes())
 return out
def run(cmd:list[str],cwd:Path,timeout:int,env:dict[str,str]|None=None)->dict[str,Any]:
 try:
  p=subprocess.run(cmd,cwd=cwd,capture_output=True,text=True,timeout=timeout,check=False,env=env)
  return {"command":cmd,"exit_code":p.returncode,"stdout":p.stdout[-20000:],"stderr":p.stderr[-10000:]}
 except subprocess.TimeoutExpired as e:
  return {"command":cmd,"exit_code":124,"stdout":str(e.stdout or "")[-10000:],"stderr":"timeout:"+str(e)[-1000:]}
def passed(s:str)->int:
 m=re.findall(r"(\d+) passed",s); return int(m[-1]) if m else 0
def verify_external_evidence(path:Path,expected_sha:str):
 findings=[]
 try:
  raw=path.read_bytes()
  actual=digest(raw)
  if actual!=expected_sha: raise ValueError("external evidence SHA-256 mismatch")
  data=json.loads(raw.decode("utf-8"))
 except Exception as e:
  return {"verified":False,"error":type(e).__name__},[{"severity":"BLOCKER","id":"EXTERNAL-EVIDENCE","detail":"Read-only runner evidence manifest failed hash/schema validation: "+type(e).__name__}]
 runs=[]; by_id={int(x.get("run_id",0)):x for x in data.get("runs",[])}
 for rid,name,sha,event in RUNS:
  x=by_id.get(rid,{})
  ok=x.get("name")==name and x.get("status")=="completed" and x.get("conclusion")=="success" and x.get("head_sha")==sha and x.get("event")==event and x.get("verified") is True
  runs.append({"run_id":rid,"name":x.get("name"),"conclusion":x.get("conclusion"),"head_sha":x.get("head_sha"),"event":x.get("event"),"verified":ok,"url":x.get("url")})
  if not ok: findings.append({"severity":"BLOCKER","id":"RUN-"+str(rid),"detail":"Runner-collected GitHub evidence does not match expected run metadata."})
 pr=data.get("pr",{})
 pr_ok=pr.get("number")==18 and pr.get("state")=="open" and pr.get("draft") is True and pr.get("merged_at") is None and pr.get("head_sha")=="517e644e431da4e8489a437665f3393576285465" and pr.get("merge_candidate")=="2e63c27c5fb520182e50da7151250539a62bc362" and pr.get("verified") is True
 if not pr_ok: findings.append({"severity":"BLOCKER","id":"PR-18","detail":"Runner-collected Phase 8 PR metadata does not match the accepted record."})
 pre=data.get("preflight",{})
 pre_ok=pre.get("pip_install_exit_code")==0 and pre.get("pip_check_exit_code")==0
 if not pre_ok: findings.append({"severity":"BLOCKER","id":"RUNNER-PREFLIGHT","detail":"Runner-side hash-locked installation or pip check failed."})
 return {"verified":not findings,"sha256":actual,"runs":runs,"pr":{"number":pr.get("number"),"state":pr.get("state"),"draft":pr.get("draft"),"head_sha":pr.get("head_sha"),"merge_candidate":pr.get("merge_candidate"),"verified":pr_ok},"preflight":{"pip_install_exit_code":pre.get("pip_install_exit_code"),"pip_check_exit_code":pre.get("pip_check_exit_code"),"verified":pre_ok}},findings
def static_audit(root:Path):
 findings=[]; py=list((root/"src").rglob("*.py"))+list((root/"scripts").rglob("*.py"))
 mt5=[]; orders=[]; network=[]
 for p in sorted(py):
  rel=p.relative_to(root).as_posix()
  try: t=ast.parse(p.read_text(encoding="utf-8"),filename=rel)
  except Exception as e:
   findings.append({"severity":"BLOCKER","id":"AST-"+rel,"detail":"Production Python AST parse failed: "+type(e).__name__}); continue
  for n in ast.walk(t):
   imports=[]
   if isinstance(n,ast.Import): imports=[a.name for a in n.names]
   elif isinstance(n,ast.ImportFrom): imports=[n.module or ""]
   for mod in imports:
    top=mod.split(".")[0]
    if top=="MetaTrader5":
     mt5.append(rel)
     if "adapters" not in Path(rel).parts: findings.append({"severity":"BLOCKER","id":"MT5-"+rel,"detail":"MetaTrader5 imported outside adapters."})
    if mod in FORBIDDEN_IMPORTS or top in FORBIDDEN_IMPORTS:
     network.append(rel+":"+str(n.lineno)+":"+mod)
     findings.append({"severity":"BLOCKER","id":"NET-"+rel,"detail":"Unapproved network/client import in production source."})
   if isinstance(n,ast.Call):
    f=n.func; name=f.attr if isinstance(f,ast.Attribute) else f.id if isinstance(f,ast.Name) else ""
    if name in FORBIDDEN_CALLS:
     orders.append(rel+":"+str(n.lineno)+":"+name)
     findings.append({"severity":"BLOCKER","id":"ORDER-"+rel,"detail":"Forbidden order API reference in production source."})
 adapter=root/"src/guardian/adapters/mt5_readonly.py"
 if adapter.is_file():
  t=ast.parse(adapter.read_text(encoding="utf-8"))
  touched=sorted({n.attr for n in ast.walk(t) if isinstance(n,ast.Attribute) and n.attr in SENSITIVE})
  if touched: findings.append({"severity":"BLOCKER","id":"ACCOUNT-FIELDS","detail":"Read-only adapter accesses sensitive fields: "+",".join(touched)})
 config=root/"configs/config.toml"
 if not config.is_file(): findings.append({"severity":"BLOCKER","id":"CONFIG-MISSING","detail":"configs/config.toml missing."})
 else:
  txt=config.read_text(encoding="utf-8").lower()
  for word in ("live_mode","allow_live","live_trading = true","force_live"):
   if word in txt: findings.append({"severity":"BLOCKER","id":"LIVE-CONFIG","detail":"Prohibited LIVE config marker: "+word})
 project=(root/"pyproject.toml").read_text(encoding="utf-8")
 m=re.search(r"dependencies\s*=\s*\[(.*?)\]",project,re.S); direct=m.group(1).lower() if m else ""
 for banned in ("pandas","scipy","matplotlib"):
  if re.search(r'["\']'+banned+r'(?:[<=>\[]|["\'])',direct):
   findings.append({"severity":"BLOCKER","id":"DEP-"+banned,"detail":"Unapproved direct dependency declared."})
 lock=[x.strip() for x in (root/"requirements-hashed.lock").read_text(encoding="utf-8").splitlines() if x.strip() and not x.lstrip().startswith("#")]
 bad=[x.split()[0] for x in lock if "==" not in x or "--hash=sha256:" not in x]
 if bad: findings.append({"severity":"BLOCKER","id":"LOCK-HASHES","detail":"Lock contains entries without exact pins and SHA-256 hashes."})
 return findings,{"production_python_files":len(py),"metatrader5_imports":sorted(set(mt5)),"forbidden_order_references":orders,"unapproved_network_imports":network,"lock_entries":len(lock),"lock_entries_without_hashes":bad,"direct_dependencies":re.findall(r'["\']([^"\']+)',direct)}
def docs_audit(root:Path,target:str):
 f=[]; state=(root/"PROJECT_STATE.md").read_text(encoding="utf-8"); log=(root/"DECISIONS_LOG.md").read_text(encoding="utf-8")
 stale={"PHASE2_PLAN.md":"PLANNED / NOT STARTED","PHASE3_PLAN.md":"ACTIVE — S1–S5 PASS","PHASE4_PLAN.md":"AUTHORISED 2026-11-21","PHASE5_PLAN.md":"PRE-REGISTERED / ENTRY READY","PHASE6_PLAN.md":"PRE-REGISTERED"}
 for name,header in stale.items():
  p=root/name
  if p.is_file() and header in "\n".join(p.read_text(encoding="utf-8").splitlines()[:8]):
   f.append({"severity":"MUST-FIX","id":"DOC-"+name,"detail":name+" retains a pre-acceptance header despite later phase acceptance records."})
 if "| 8 Integration | **IMPLEMENTATION COMPLETE — independent acceptance pending** |" in state:
  f.append({"severity":"MUST-FIX","id":"DOC-PROJECT-STATE-P8","detail":"PROJECT_STATE phase table still says Phase 8 acceptance is pending."})
 p8=(root/"PHASE8_PLAN.md").read_text(encoding="utf-8")
 if "517e644e431da4e8489a437665f3393576285465" not in p8: f.append({"severity":"MUST-FIX","id":"DOC-PHASE8-SHA","detail":"PHASE8_PLAN does not record the exact accepted Phase 8 source snapshot."})
 if "46891426762" not in p8 or "46891431849" not in p8:
  f.append({"severity":"MUST-FIX","id":"DOC-PHASE8-RUNS","detail":"PHASE8_PLAN omits final Inspector runs #86/#87; its D-052 points to an earlier source SHA."})
 if "D-052" not in log or "D-049" not in log or "D-047" not in log or "D-045" not in log:
  f.append({"severity":"BLOCKER","id":"DOC-DECISIONS","detail":"Required Phase 5–8 decisions missing from DECISIONS_LOG."})
 if "A-08" not in state or any(x not in log for x in ("D-022","D-024","D-027")):
  f.append({"severity":"BLOCKER","id":"DOC-EARLY-DECISIONS","detail":"Required Phase 2/3/4/4b acceptance references missing."})
 if "PRE-REGISTERED / WAITING FOR PHASE 8 ACCEPTANCE" in (root/"PHASE9_PLAN.md").read_text(encoding="utf-8"):
  f.append({"severity":"MUST-FIX","id":"DOC-PHASE9-STATUS","detail":"PHASE9_PLAN still says it waits for Phase 8 acceptance."})
 phase10=(root/"PHASE10_PLAN.md").read_text(encoding="utf-8")
 if "Status: **ACCEPTED — D-054 (2026-12-02)**" not in phase10:
  f.append({"severity":"BLOCKER","id":"DOC-PHASE10-STATUS","detail":"PHASE10_PLAN does not record D-054 acceptance."})
 if "D-053" not in log or "Phase 10 activation" not in log or "D-054 — Phase 10 remediation acceptance" not in log:
  f.append({"severity":"BLOCKER","id":"DOC-DECISIONS","detail":"DECISIONS_LOG does not register D-053 scope and D-054 Phase 10 acceptance."})
 if "| 9 Independent audit | **AUDIT_COMPLETE_WITH_FINDINGS (D-053, 2026-12-02)** |" not in state:
  f.append({"severity":"BLOCKER","id":"DOC-STATE-PHASE9","detail":"PROJECT_STATE does not reflect the D-053 Phase 9 result."})
 if "| 10 Remediation | **ACCEPTED — D-054 (2026-12-02)** |" not in state:
  f.append({"severity":"BLOCKER","id":"DOC-STATE-PHASE10","detail":"PROJECT_STATE does not reflect D-054 Phase 10 acceptance."})
 if "nine MUST-FIX documentation/state inconsistencies" not in phase10:
  f.append({"severity":"BLOCKER","id":"DOC-PHASE10-SCOPE","detail":"PHASE10_PLAN does not preserve the exact nine-finding scope."})
 for evidence_id in ("46907632034","46907645115","15616439542","a473e568c207eccc692ae9dcf4405f1b7cc200507c91aee898ca0fd69772d1d1"):
  if evidence_id not in phase10:
   f.append({"severity":"BLOCKER","id":"DOC-PHASE10-EVIDENCE","detail":"PHASE10_PLAN omits a required final Inspector run or artifact digest: "+evidence_id})
 if "| 1 Foundation | **PASS** (provisional, awaiting human sign-off) |" in state:
  f.append({"severity":"ADVISORY","id":"PHASE1-PROVISIONAL","detail":"Phase 1 remains provisional pending human sign-off; this audit does not silently accept it."})
 return f
def readonly_probe(root:Path):
 token=os.urandom(16).hex(); dirs=[root]+[p for p in root.rglob("*") if p.is_dir()]; dd=0
 for d in dirs:
  try:
   fd=os.open(str(d/(".p9-probe-"+token)),os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600); os.close(fd); (d/(".p9-probe-"+token)).unlink(missing_ok=True); return {"passed":False,"error":"directory write succeeded"}
  except OSError as e:
   if isinstance(e,PermissionError) or getattr(e,"errno",None) in {1,13}: dd+=1
   else: return {"passed":False,"error":type(e).__name__}
 files=[p for p in root.rglob("*") if p.is_file()]; fdn=0
 for p in files:
  try: fd=os.open(str(p),os.O_WRONLY); os.close(fd); return {"passed":False,"error":"file write open succeeded"}
  except OSError as e:
   if isinstance(e,PermissionError) or getattr(e,"errno",None) in {1,13}: fdn+=1
   else: return {"passed":False,"error":type(e).__name__}
 return {"passed":dd==len(dirs) and fdn==len(files),"directories_attempted":len(dirs),"directories_denied":dd,"files_attempted":len(files),"files_denied":fdn}
def mutate(root:Path,evidence:Path,python:str,rel:str,old:str,new:str,test:str,name:str):
 with tempfile.TemporaryDirectory(prefix="guardian-p9-mutant-",dir=evidence) as folder:
  mutant=Path(folder)/"project"
  shutil.copytree(root,mutant,ignore=shutil.ignore_patterns(".git",".venv","__pycache__",".pytest_cache","data","artifacts","wheelhouse"))
  target=mutant/rel; text=target.read_text(encoding="utf-8")
  if old not in text: return {"name":name,"detected":False,"exit_code":-1,"detail":"mutation anchor missing"}
  target.write_text(text.replace(old,new,1),encoding="utf-8")
  env=dict(os.environ); env["PYTHONPATH"]=str(mutant/"src"); env["PYTHONDONTWRITEBYTECODE"]="1"; env["PYTHONPYCACHEPREFIX"]=str(evidence/("cache-"+name))
  r=run([python,"-m","pytest","-o","addopts=","-q","-x",test],mutant,240,env)
  return {"name":name,"detected":r["exit_code"]!=0,"exit_code":r["exit_code"],"test":test,"stdout":r["stdout"][-3000:],"stderr":r["stderr"][-1000:]}
def main():
 ap=argparse.ArgumentParser()
 for name in ("project-root","evidence-root","output-json","output-md","target-commit","harness-commit","inspector-sid","runner-sid","evidence-input","evidence-input-sha256"): ap.add_argument("--"+name,required=True)
 a=ap.parse_args(); root=Path(a.project_root).resolve(); evidence=Path(a.evidence_root).resolve(); evidence.mkdir(parents=True,exist_ok=True)
 result={"schema":"guardian-phase10-independent-remediation/v1","verdict":"AUDIT_BLOCKED","target_commit":a.target_commit,"harness_commit":a.harness_commit,"started_at_utc":datetime.now(timezone.utc).isoformat(),"inspector_identity":{"inspector_sid":a.inspector_sid,"runner_sid":a.runner_sid,"distinct":bool(a.inspector_sid and a.runner_sid and a.inspector_sid!=a.runner_sid)},"checks":{},"findings":[]}
 blockers=[]
 if not result["inspector_identity"]["distinct"]: blockers.append({"severity":"BLOCKER","id":"IDENTITY","detail":"Inspector SID missing or equals runner SID."})
 if not re.fullmatch(r"[0-9a-f]{40}",a.target_commit): blockers.append({"severity":"BLOCKER","id":"TARGET-SHA","detail":"Target SHA is not full lowercase 40-hex."})
 before=manifest(root); before_hash=digest(json.dumps(before,sort_keys=True,separators=(",",":")).encode())
 result["checks"]["manifest_before"]={"file_count":len(before),"sha256":before_hash,"files":before}
 ro=readonly_probe(root); result["checks"]["read_only_probe"]=ro
 if not ro["passed"]: blockers.append({"severity":"BLOCKER","id":"READ-ONLY","detail":"Read-only probe failed."})
 env=dict(os.environ); env["PYTEST_ADDOPTS"]="-p no:cacheprovider"; env["PYTHONDONTWRITEBYTECODE"]="1"
 focused=run([sys.executable,"-m","pytest","-o","addopts=","-q","-x"]+FOCUSED,root,900,env)
 result["checks"]["focused"]={"exit_code":focused["exit_code"],"passed":passed(focused["stdout"]+focused["stderr"]),"logs":focused}
 if focused["exit_code"] or result["checks"]["focused"]["passed"]<=0: blockers.append({"severity":"BLOCKER","id":"FOCUSED","detail":"Focused Phase 5–8 boundary suite failed."})
 full=run([sys.executable,"-m","pytest","-o","addopts=","-q","-x"],root,1800,env)
 result["checks"]["full_suite"]={"exit_code":full["exit_code"],"passed":passed(full["stdout"]+full["stderr"]),"logs":full}
 if full["exit_code"] or result["checks"]["full_suite"]["passed"]<647: blockers.append({"severity":"BLOCKER","id":"FULL-SUITE","detail":"Full suite failed or regressed below 647 tests."})
 ce=dict(env); ce["PYTHONPYCACHEPREFIX"]=str(evidence/"compile-pycache")
 comp=run([sys.executable,"-m","compileall","-q","src","scripts","tests"],root,300,ce)
 result["checks"]["compileall"]={"exit_code":comp["exit_code"],"logs":comp}
 if comp["exit_code"]: blockers.append({"severity":"BLOCKER","id":"COMPILEALL","detail":"compileall failed."})
 sf,ss=static_audit(root); result["checks"]["static_safety"]=ss; blockers.extend(x for x in sf if x["severity"]=="BLOCKER"); result["findings"].extend(x for x in sf if x["severity"]!="BLOCKER")
 result["findings"].extend(docs_audit(root,a.target_commit))
 external,hf=verify_external_evidence(Path(a.evidence_input),a.evidence_input_sha256)
 result["checks"]["external_evidence"]=external
 result["checks"]["pip_check"]={"exit_code":external.get("preflight",{}).get("pip_check_exit_code"),"verified_by_runner":external.get("preflight",{}).get("verified",False)}
 blockers.extend(hf)
 mutations=[
  mutate(root,evidence,sys.executable,"src/guardian/firewall/policy.py",'return PolicyDecision(False, "DEMO_EXECUTION_DISABLED_IN_PHASE_5")','return PolicyDecision(True, "MUTANT")',"tests/unit/test_firewall_execution_disabled.py","phase5-policy"),
  mutate(root,evidence,sys.executable,"src/guardian/audit/trail.py",'if value["record_sha256"] != _hash_record(base):','if False and value["record_sha256"] != _hash_record(base):',"tests/unit/test_audit_trail.py","phase5-audit"),
  mutate(root,evidence,sys.executable,"src/guardian/monitoring.py",'if age < 0 or age > timeout_s or not raw["restricted"] or not raw["ipc_authenticated"]:','if age < -1 or not raw["restricted"] or not raw["ipc_authenticated"]:',"tests/unit/test_monitoring.py::test_stale_worker_heartbeat_blocks","phase7-heartbeat"),
  mutate(root,evidence,sys.executable,"src/guardian/monitoring.py","count = TamperEvidentAuditTrail(audit_path).verify()","count = 1","tests/unit/test_monitoring.py::test_tampered_audit_trail_blocks","phase7-audit"),
 ]
 result["checks"]["mutation_probes"]=mutations
 for x in mutations:
  if not x["detected"]: blockers.append({"severity":"BLOCKER","id":"MUTATION-"+x["name"],"detail":"Safety/audit mutation was not detected: "+str(x.get("detail","test passed"))})
 after=manifest(root); after_hash=digest(json.dumps(after,sort_keys=True,separators=(",",":")).encode()); unchanged=before==after and before_hash==after_hash
 result["checks"]["manifest_after"]={"file_count":len(after),"sha256":after_hash,"files":after}; result["checks"]["source_unchanged"]=unchanged
 if not unchanged: blockers.append({"severity":"BLOCKER","id":"SOURCE-CHANGED","detail":"Frozen source changed during inspection."})
 result["findings"].extend(blockers); result["finished_at_utc"]=datetime.now(timezone.utc).isoformat(); result["process_gate_pass"]=not blockers
 result["verdict"]="AUDIT_BLOCKED" if blockers else ("AUDIT_COMPLETE_WITH_FINDINGS" if result["findings"] else "AUDIT_COMPLETE_CLEAN")
 jb=(json.dumps(result,sort_keys=True,indent=2,ensure_ascii=False)+"\n").encode(); jp=Path(a.output_json); jp.parent.mkdir(parents=True,exist_ok=True); jp.write_bytes(jb); jh=digest(jb); jp.with_suffix(jp.suffix+".sha256").write_text(f"{jh}  {jp.name}\n",encoding="ascii")
 lines=["# Guardian Phase 10 — Independent Remediation Inspection","",f"Verdict: {result['verdict']}",f"Target commit: {a.target_commit}",f"Pinned harness: {a.harness_commit}",f"Distinct Inspector SID: {result['inspector_identity']['distinct']}",f"Source files: {len(before)}",f"Manifest SHA-256: {before_hash}",f"Source unchanged: {unchanged}",f"Read-only probe: {ro['passed']}",f"Focused tests: {result['checks']['focused']['passed']} (exit {focused['exit_code']})",f"Full tests: {result['checks']['full_suite']['passed']} (exit {full['exit_code']})",f"compileall exit: {comp['exit_code']}",f"Runner pip check exit: {result['checks']['pip_check']['exit_code']}",f"Mutation probes: {sum(1 for x in mutations if x['detected'])}/{len(mutations)}","","## Findings"]
 lines += [f"- {x['severity']} — {x['id']}: {x['detail']}" for x in result["findings"]] or ["- No findings."]
 lines += ["","Inspector did not remediate or edit the frozen source. This is not a human external review, trading authorization, DEMO/LIVE approval, profitability assessment, or Phase 10 remediation.",f"Machine report SHA-256: {jh}",""]
 mb=("\n".join(lines)).encode(); mp=Path(a.output_md); mp.write_bytes(mb); mp.with_suffix(mp.suffix+".sha256").write_text(f"{digest(mb)}  {mp.name}\n",encoding="ascii")
 print(json.dumps({"verdict":result["verdict"],"target":a.target_commit,"manifest_sha256":before_hash,"source_unchanged":unchanged,"read_only":ro["passed"],"focused":result["checks"]["focused"]["passed"],"full":result["checks"]["full_suite"]["passed"],"compileall":comp["exit_code"],"pip_check":result["checks"]["pip_check"]["exit_code"],"mutations":[{"name":x["name"],"detected":x["detected"],"exit_code":x["exit_code"]} for x in mutations],"findings":result["findings"]},sort_keys=True))
 return 0 if result["process_gate_pass"] else 1
if __name__=="__main__": raise SystemExit(main())
