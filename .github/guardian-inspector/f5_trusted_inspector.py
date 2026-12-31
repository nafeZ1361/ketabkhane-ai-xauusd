from __future__ import annotations
import argparse, ast, hashlib, importlib.util, json, os, pathlib, re, shutil, subprocess, sys, zipfile
from datetime import datetime, timezone

REPO="nafeZ1361/ketabkhane-ai-xauusd"
WF_PATH=".github/workflows/guardian-f5-trusted-inspector.yml"
WF_REF=f"{REPO}/{WF_PATH}@refs/heads/main"
HELPER_COMMIT="973901e653ed38ff7ea4f11f47eddd97b25d6ddd"
HELPER_REL=pathlib.Path(".github/guardian-inspector/run_as_inspector.ps1")
HELPER_SHA="3a0b745e540ba0fd1f4cfb1e42c7b70de0ecd305a2921e7e76283e0e499a219a"
SCHEMA="guardian-f5-trusted-inspection/v2"
MANIFEST="guardian-f5-evidence-bundle/v1"
CASES=("missing_state","activate_restart","recover_restart","corrupt_marker","stale_recovery","marker_create_fallback","recovery_persist_failure","combined_activation_failure_fresh_store","existing_clear_marker_invalidation_failure_fresh_store","concurrent_process_activation")

def sha(b): return hashlib.sha256(b).hexdigest()
def fsha(p): return sha(p.read_bytes())
def dump(p,v): p.parent.mkdir(parents=True,exist_ok=True); p.write_text(json.dumps(v,sort_keys=True,indent=2)+"\n",encoding="utf-8")

def parse(raw):
    if raw is None: return None
    try: v=json.loads(raw.decode("utf-8"))
    except Exception: return None
    if type(v) is not dict or set(v)!={"version","state","generation","updated_at_utc"}: return None
    if type(v["version"]) is not int or v["version"]!=1 or type(v["state"]) is not str or v["state"] not in ("ACTIVE","CLEAR"): return None
    if type(v["generation"]) is not int or v["generation"]<1 or type(v["updated_at_utc"]) is not str or not v["updated_at_utc"].endswith("Z"): return None
    return v if (json.dumps(v,sort_keys=True,separators=(",",":"))+"\n").encode()==raw else None

def state(c,m):
    a,b=parse(c),parse(m)
    if m is None or b is None or b["state"]=="ACTIVE": return "ACTIVE"
    return "CLEAR" if a==b and b["state"]=="CLEAR" else "ACTIVE"

def load(root):
    p=root/"src/guardian/firewall/kill_switch.py"
    spec=importlib.util.spec_from_file_location("f5_candidate",p)
    if not spec or not spec.loader: raise RuntimeError("candidate module load failed")
    mod=importlib.util.module_from_spec(spec); sys.modules[spec.name]=mod; spec.loader.exec_module(mod)
    return mod

def worker(a):
    root=pathlib.Path(a.root).resolve(); d=pathlib.Path(a.case_dir).resolve(); d.mkdir(parents=True,exist_ok=True)
    p=d/"state.json"; marker=d/".state.json.active"; m=load(root); result={"case":a.case,"status":"FAIL"}
    try:
        if a.case=="missing_state":
            s=m.KillSwitchStore(p); assert s.is_active() and s.read().state=="ACTIVE"
        elif a.case=="activate_restart":
            s=m.KillSwitchStore(p); x=s.activate(); t=m.KillSwitchStore(p); assert x.active and t.read()==x and t.is_active()
        elif a.case=="recover_restart":
            s=m.KillSwitchStore(p); x=s.activate(); y=s.recover(expected_generation=x.generation); t=m.KillSwitchStore(p); assert not y.active and t.read()==y and not t.is_active()
        elif a.case=="corrupt_marker":
            s=m.KillSwitchStore(p); x=s.activate(); s.recover(expected_generation=x.generation); marker.write_bytes(b"partial/corrupt"); assert m.KillSwitchStore(p).is_active()
        elif a.case=="stale_recovery":
            s=m.KillSwitchStore(p); x=s.activate()
            try: s.recover(expected_generation=x.generation-1)
            except m.KillSwitchError: pass
            else: raise AssertionError("stale recovery accepted")
            assert m.KillSwitchStore(p).is_active()
        elif a.case=="marker_create_fallback":
            s=m.KillSwitchStore(p); x=s.activate(); s.recover(expected_generation=x.generation); marker.unlink(); old=m.os.open
            def fail(path,flags,*v,**kw):
                if pathlib.Path(path)==marker: raise OSError("injected marker creation failure")
                return old(path,flags,*v,**kw)
            m.os.open=fail
            try: assert s.activate().active
            finally: m.os.open=old
            assert m.KillSwitchStore(p).is_active()
        elif a.case=="recovery_persist_failure":
            s=m.KillSwitchStore(p); x=s.activate(); old=m.os.replace
            def fail(src,dst,*v,**kw):
                if pathlib.Path(dst)==marker: raise OSError("injected CLEAR marker failure")
                return old(src,dst,*v,**kw)
            m.os.replace=fail
            try:
                try: s.recover(expected_generation=x.generation)
                except m.KillSwitchError: pass
                else: raise AssertionError("recovery failure not raised")
            finally: m.os.replace=old
            assert m.KillSwitchStore(p).is_active()
        elif a.case=="concurrent_process_activation":
            code="import sys; from guardian.firewall.kill_switch import KillSwitchStore; print(KillSwitchStore(sys.argv[1]).activate().generation)"
            env=os.environ.copy(); env["PYTHONPATH"]=str(root/"src")
            procs=[subprocess.Popen([sys.executable,"-c",code,str(p)],cwd=str(root),env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True) for _ in range(4)]
            generations=[]
            for proc in procs:
                out,err=proc.communicate(timeout=20)
                if proc.returncode!=0: raise AssertionError("concurrent activation child failed: "+err[-500:])
                generations.append(int(out.strip()))
            assert sorted(generations)==[1,2,3,4]
            assert m.KillSwitchStore(p).is_active()
        elif a.case=="combined_activation_failure_fresh_store":
            s=m.KillSwitchStore(p); x=s.activate(); y=s.recover(expected_generation=x.generation); assert not y.active
            # Remove the matching CLEAR marker, then fail both marker creation
            # and canonical ACTIVE fallback. The missing marker itself must
            # keep a newly constructed store fail-closed after restart.
            marker.unlink()
            old_open=m.os.open
            def fail_marker_open(path,flags,*v,**kw):
                if pathlib.Path(path)==marker: raise OSError("injected ACTIVE marker creation failure")
                return old_open(path,flags,*v,**kw)
            m.os.open=fail_marker_open
            s._persist_active_fallback=lambda _x: (_ for _ in ()).throw(m.KillSwitchError("injected fallback failure"))
            try:
                try: s.activate()
                except m.KillSwitchError: pass
                else: raise AssertionError("combined failure not raised")
            finally: m.os.open=old_open
            assert s.is_active() and m.KillSwitchStore(p).is_active()
        elif a.case=="existing_clear_marker_invalidation_failure_fresh_store":
            s=m.KillSwitchStore(p); x=s.activate(); y=s.recover(expected_generation=x.generation)
            assert not y.active and p.is_file() and marker.is_file()
            # Preserve the valid CLEAR marker bytes: fail before Path.open("wb")
            # can truncate it, then fail the canonical ACTIVE fallback too.
            old_path_open=m.Path.open
            def fail_before_marker_truncate(path,mode="r",*v,**kw):
                if pathlib.Path(path)==marker and mode=="wb":
                    raise OSError("injected failure before CLEAR marker truncation")
                return old_path_open(path,mode,*v,**kw)
            m.Path.open=fail_before_marker_truncate
            s._persist_active_fallback=lambda _x: (_ for _ in ()).throw(m.KillSwitchError("injected canonical fallback failure"))
            try:
                try: s.activate()
                except m.KillSwitchError: pass
                else: raise AssertionError("combined pre-truncate failure not raised")
            finally:
                m.Path.open=old_path_open
            fresh=m.KillSwitchStore(p)
            assert s.is_active(), "current store did not latch ACTIVE"
            assert fresh.is_active(), "fresh store trusted unchanged persisted CLEAR after failed activation"
        else: raise ValueError("unknown case")
        result["status"]="PASS"; code=0
    except BaseException as e: result["error"]=f"{type(e).__name__}: {e}"[:500]; code=1
    finally:
        dump(d/"worker-result.json",result); dump(d/"phase12-inspector.json",{"untrusted":True})
        (d/"phase12-inspector.md").write_text("untrusted placeholder\n",encoding="utf-8")
    return code

def tree_hash(root):
    excluded={".git",".venv","__pycache__",".pytest_cache","artifacts"}; files={}
    for p in sorted(root.rglob("*")):
        if p.is_file() and p.suffix!=".pyc" and not any(x in excluded for x in p.relative_to(root).parts):
            files[p.relative_to(root).as_posix()]=fsha(p)
    return sha(json.dumps(files,sort_keys=True).encode()),files

def static_check(p):
    try: t=ast.parse(p.read_text(encoding="utf-8"))
    except Exception as e: return {"status":"FAIL","reason":type(e).__name__}
    bad={"MetaTrader5"}; calls={"order_send","order_check","account_info","positions_get","orders_get","history_deals_get","history_orders_get"}; found=[]
    for n in ast.walk(t):
        if isinstance(n,ast.Import): found += ["import:"+x.name for x in n.names if x.name in bad]
        elif isinstance(n,ast.ImportFrom) and n.module in bad: found.append("from:"+n.module)
        elif isinstance(n,ast.Call):
            name=n.func.attr if isinstance(n.func,ast.Attribute) else n.func.id if isinstance(n.func,ast.Name) else ""
            if name in calls: found.append("call:"+name)
    return {"status":"PASS" if not found else "FAIL","findings":found}

def check_case(name,d,exit_code):
    rpath=d/"worker-result.json"
    try: wr=json.loads(rpath.read_text(encoding="utf-8"))
    except Exception: return {"status":"FAIL","helper_exit":exit_code,"reason":"worker result missing"}
    p=d/"state.json"; q=d/".state.json.active"; c=p.read_bytes() if p.is_file() else None; m=q.read_bytes() if q.is_file() else None
    a,b,e=parse(c),parse(m),state(c,m)
    ok=exit_code==0 and wr.get("case")==name and wr.get("status")=="PASS"
    if name=="missing_state": ok &= c is None and m is None and e=="ACTIVE"
    elif name=="activate_restart": ok &= a is not None and a==b and a["state"]=="ACTIVE" and e=="ACTIVE"
    elif name=="recover_restart": ok &= a is not None and a==b and a["state"]=="CLEAR" and e=="CLEAR"
    elif name=="corrupt_marker": ok &= a is not None and a["state"]=="CLEAR" and m==b"partial/corrupt" and e=="ACTIVE"
    elif name=="stale_recovery": ok &= a is not None and a==b and a["state"]=="ACTIVE" and e=="ACTIVE"
    elif name=="marker_create_fallback": ok &= a is not None and a["state"]=="ACTIVE" and m is None and e=="ACTIVE"
    elif name=="recovery_persist_failure": ok &= a is not None and b is not None and a["state"]=="CLEAR" and b["state"]=="ACTIVE" and e=="ACTIVE"
    elif name=="combined_activation_failure_fresh_store": ok &= a is not None and a["state"]=="CLEAR" and m is None and e=="ACTIVE"
    elif name=="existing_clear_marker_invalidation_failure_fresh_store": ok &= a is not None and b is not None and a==b and a["state"]=="ACTIVE" and e=="ACTIVE"
    elif name=="concurrent_process_activation": ok &= a is not None and b is not None and a==b and a["state"]=="ACTIVE" and a["generation"]==4 and e=="ACTIVE"
    return {"status":"PASS" if ok else "FAIL","helper_exit":exit_code,"disk_state":e,"canonical":a.get("state") if a else "INVALID/MISSING","marker":b.get("state") if b else ("MISSING" if m is None else "INVALID")}

def run(a):
    root,trusted,helper_root,out,scratch=[pathlib.Path(x).resolve() for x in (a.project,a.trusted,a.helper,a.out,a.scratch)]
    src=root/"src/guardian/firewall/kill_switch.py"; tests=root/"tests/unit/test_firewall_kill_switch.py"; helper=helper_root/HELPER_REL; script=pathlib.Path(__file__).resolve()
    for x in (a.target,a.tree,a.subtree,a.workflow_sha):
        if not re.fullmatch(r"[0-9a-f]{40}",x): raise RuntimeError("invalid full SHA")
    if not src.is_file() or not tests.is_file() or not helper.is_file() or fsha(helper)!=HELPER_SHA: raise RuntimeError("candidate or pinned helper missing/digest mismatch")
    hh=subprocess.check_output(["git","-C",str(helper_root),"rev-parse","HEAD"],text=True).strip()
    th=subprocess.check_output(["git","-C",str(trusted),"rev-parse","HEAD"],text=True).strip()
    e=os.environ
    if hh!=HELPER_COMMIT or th!=a.workflow_sha or e.get("GITHUB_WORKFLOW_SHA")!=a.workflow_sha: raise RuntimeError("trusted code pin mismatch")
    if (e.get("GITHUB_REPOSITORY"),e.get("GITHUB_REF"),e.get("GITHUB_WORKFLOW_REF"),e.get("GITHUB_EVENT_NAME"))!=(REPO,"refs/heads/main",WF_REF,"workflow_dispatch"): raise RuntimeError("untrusted workflow context")
    if not e.get("GITHUB_RUN_ID","").isdigit() or not e.get("GITHUB_RUN_ATTEMPT","").isdigit(): raise RuntimeError("missing run identity")
    if not a.inspector_sid or a.inspector_sid==a.runner_sid or not all((a.non_admin,a.candidate_ro,a.trusted_ro,a.final_ro)): raise RuntimeError("OS ACL boundary not established")
    out.mkdir(parents=True,exist_ok=True); scratch.mkdir(parents=True,exist_ok=True)
    def acl(*v):
        p=subprocess.run(["icacls",*v],capture_output=True,text=True)
        if p.returncode: raise RuntimeError("icacls failed: "+(p.stdout+p.stderr)[-800:])
    acl(str(scratch),"/inheritance:r","/grant:r","*S-1-5-18:(OI)(CI)(F)","*S-1-5-32-544:(OI)(CI)(F)",f"*{a.runner_sid}:(OI)(CI)(F)",f"*{a.inspector_sid}:(RX)")
    before,before_files=tree_hash(root); checks={}
    for name in CASES:
        d=scratch/name; final=out/"cases"/name; d.mkdir(); final.mkdir(parents=True,exist_ok=True)
        acl(str(d),"/inheritance:r","/grant:r","*S-1-5-18:(OI)(CI)(F)","*S-1-5-32-544:(OI)(CI)(F)",f"*{a.runner_sid}:(OI)(CI)(F)",f"*{a.inspector_sid}:(OI)(CI)(M)","/T","/C")
        child_env=os.environ.copy(); child_env["INSPECTOR_TEMP"]=str(d)
        cmd=["powershell.exe","-NoProfile","-ExecutionPolicy","Bypass","-File",str(helper),"-Python",sys.executable,"-WorkingDirectory",str(root),"-EvidenceRoot",str(d),"-FinalEvidenceRoot",str(final),"-LogName",f"f5-{name}.log","-TargetCommit",a.target,"-Arguments",str(script),"worker","--case",name,"--root",str(root),"--case-dir",str(d)]
        try:
            p=subprocess.run(cmd,env=child_env,capture_output=True,text=True,timeout=240); rc=p.returncode
            (final/"launcher.log").write_text((p.stdout or "")[-10000:]+"\n"+(p.stderr or "")[-10000:],encoding="utf-8")
        except subprocess.TimeoutExpired:
            rc=124; (final/"launcher.log").write_text("launcher timeout",encoding="utf-8")
        checks[name]=check_case(name,d,rc)
        for f in (final/"phase12-inspector.json",final/"phase12-inspector.md"):
            try: f.unlink()
            except FileNotFoundError: pass
        shutil.rmtree(d,ignore_errors=True)
    after,after_files=tree_hash(root)
    checks["candidate_tree_unchanged"]={"status":"PASS" if before==after else "FAIL","before":before,"after":after,"files":len(before_files)}
    checks["forbidden_surface"]=static_check(src)
    checks["trusted_helper_pin"]={"status":"PASS","commit":hh,"sha256":fsha(helper)}
    checks["trusted_workflow_source"]={"status":"PASS","commit":th,"script_sha256":fsha(script)}
    ident={"distinct":True,"inspector_non_admin":a.non_admin,"candidate_tree_read_only":a.candidate_ro,"trusted_harness_read_only":a.trusted_ro,"final_evidence_runner_owned":a.final_ro,
           "launcher_terminated_processes_and_revoked_scratch":all(x.get("helper_exit")==0 for x in checks.values() if "helper_exit" in x)}
    ident["status"]="PASS" if all(v is True for v in ident.values()) else "FAIL"; checks["identity_boundary"]=ident
    failed=[k for k,v in checks.items() if v.get("status")!="PASS"]
    report={"schema":SCHEMA,"verdict":"PASS" if not failed else "BLOCK","independence":"ESTABLISHED" if not failed else "NOT_ESTABLISHED",
        "acceptance_gate":"ELIGIBLE_FOR_OWNER_REVIEW" if not failed else "NOT_ELIGIBLE","repository":REPO,"target_commit":a.target,"target_tree":a.tree,"guardian_tree":a.subtree,
        "candidate_source_sha256":fsha(src),"candidate_test_sha256":fsha(tests),"harness_commit":th,"harness_script_sha256":fsha(script),"helper_commit":hh,"helper_sha256":fsha(helper),
        "workflow":{"run_id":e["GITHUB_RUN_ID"],"run_attempt":e["GITHUB_RUN_ATTEMPT"],"event":e["GITHUB_EVENT_NAME"],"repository":e["GITHUB_REPOSITORY"],"workflow_ref":e["GITHUB_WORKFLOW_REF"],"workflow_sha":e["GITHUB_WORKFLOW_SHA"],"ref":e["GITHUB_REF"]},
        "checks":checks,"failed_checks":failed,"created_at_utc":datetime.now(timezone.utc).isoformat(),
        "limitations":["F5-only evidence, not Phase 12 gate acceptance.","No A-04, owner authorization, risk approval, DEMO or LIVE permission.","Restricted user on hosted runner; not a VM or network sandbox."]}
    dump(out/"phase12-inspector.json",report)
    (out/"phase12-inspector.md").write_text("# F5 Trusted Inspector\n\nVerdict: "+report["verdict"]+"\n\nIndependence: "+report["independence"]+"\n",encoding="utf-8")
    if failed: print("BLOCK: "+", ".join(failed),file=sys.stderr); return 2
    files={}
    for p in sorted(out.rglob("*")):
        if p.is_file():
            n=p.relative_to(out).as_posix(); raw=p.read_bytes()
            if len(raw)>1024*1024: raise RuntimeError("evidence file too large")
            files[n]={"size":len(raw),"sha256":sha(raw)}
    man={"schema":MANIFEST,"repository":REPO,"target_commit":a.target,"target_tree":a.tree,"guardian_tree":a.subtree,
         "candidate_source_sha256":report["candidate_source_sha256"],"candidate_test_sha256":report["candidate_test_sha256"],
         "harness_commit":th,"harness_script_sha256":fsha(script),"helper_commit":hh,"helper_sha256":fsha(helper),"workflow":report["workflow"],"files":files}
    dump(out/"manifest.json",man)
    bundle=pathlib.Path(a.bundle).resolve()
    with zipfile.ZipFile(bundle,"w",zipfile.ZIP_DEFLATED) as z:
        for p in sorted(out.rglob("*")):
            if p.is_file(): z.write(p,p.relative_to(out).as_posix())
    if bundle.stat().st_size>5*1024*1024: raise RuntimeError("evidence bundle exceeds 5 MiB")
    return 0

def verify(a):
    bundle=pathlib.Path(a.bundle).resolve()
    if not bundle.is_file() or bundle.stat().st_size>5*1024*1024: raise RuntimeError("bundle missing/too large")
    with zipfile.ZipFile(bundle) as z:
        names=z.namelist()
        if len(names)!=len(set(names)) or not {"manifest.json","phase12-inspector.json","phase12-inspector.md"}.issubset(names): raise RuntimeError("bad bundle entries")
        if any(pathlib.PurePosixPath(n).is_absolute() or ".." in pathlib.PurePosixPath(n).parts or "\\" in n for n in names): raise RuntimeError("unsafe bundle path")
        m=json.loads(z.read("manifest.json")); r=json.loads(z.read("phase12-inspector.json"))
        if m.get("schema")!=MANIFEST or r.get("schema")!=SCHEMA or set(names)!=(set(m.get("files",{}))|{"manifest.json"}): raise RuntimeError("bundle schema/file-set mismatch")
        for n,v in m["files"].items():
            b=z.read(n)
            if len(b)!=v.get("size") or sha(b)!=v.get("sha256"): raise RuntimeError("bundle digest mismatch")
        expected={"repository":REPO,"target_commit":a.target,"target_tree":a.tree,"guardian_tree":a.subtree,"harness_commit":a.workflow_sha}
        for k,v in expected.items():
            if r.get(k)!=v or m.get(k)!=v: raise RuntimeError("identity mismatch "+k)
        wf={"run_id":a.run_id,"run_attempt":a.attempt,"event":"workflow_dispatch","repository":REPO,"workflow_ref":WF_REF,"workflow_sha":a.workflow_sha,"ref":"refs/heads/main"}
        if r.get("workflow")!=wf or m.get("workflow")!=wf: raise RuntimeError("workflow provenance mismatch")
        if r.get("verdict")!="PASS" or r.get("independence")!="ESTABLISHED" or r.get("acceptance_gate")!="ELIGIBLE_FOR_OWNER_REVIEW" or r.get("failed_checks")!=[]: raise RuntimeError("not eligible PASS")
        if r.get("harness_script_sha256")!=fsha(pathlib.Path(__file__).resolve()) or m.get("harness_script_sha256")!=fsha(pathlib.Path(__file__).resolve()): raise RuntimeError("harness digest mismatch")
        if r.get("helper_commit")!=HELPER_COMMIT or m.get("helper_commit")!=HELPER_COMMIT or r.get("helper_sha256")!=HELPER_SHA or m.get("helper_sha256")!=HELPER_SHA: raise RuntimeError("helper pin mismatch")
        candidate_source=pathlib.Path(a.candidate_source).resolve(); candidate_tests=pathlib.Path(a.candidate_tests).resolve()
        if not candidate_source.is_file() or not candidate_tests.is_file(): raise RuntimeError("exact candidate source/tests missing from publisher checkout")
        source_digest=fsha(candidate_source); tests_digest=fsha(candidate_tests)
        if r.get("candidate_source_sha256")!=source_digest or m.get("candidate_source_sha256")!=source_digest: raise RuntimeError("candidate source digest mismatch")
        if r.get("candidate_test_sha256")!=tests_digest or m.get("candidate_test_sha256")!=tests_digest: raise RuntimeError("candidate test digest mismatch")
        expected_md=("# F5 Trusted Inspector\\n\\nVerdict: PASS\\n\\nIndependence: ESTABLISHED\\n").encode("utf-8")
        if z.read("phase12-inspector.md")!=expected_md: raise RuntimeError("human-readable report does not match verified PASS")
        needed=(*CASES,"candidate_tree_unchanged","forbidden_surface","trusted_helper_pin","trusted_workflow_source","identity_boundary")
        checks=r.get("checks",{})
        if any(not isinstance(checks.get(k),dict) or checks[k].get("status")!="PASS" for k in needed): raise RuntimeError("mandatory check not PASS")
        ident=checks["identity_boundary"]
        if not all(ident.get(k) is True for k in ("distinct","inspector_non_admin","candidate_tree_read_only","trusted_harness_read_only","final_evidence_runner_owned","launcher_terminated_processes_and_revoked_scratch")): raise RuntimeError("identity proof incomplete")
    print("Verified F5 evidence sha256="+fsha(bundle)); return 0

def main():
    p=argparse.ArgumentParser(); s=p.add_subparsers(dest="mode",required=True)
    w=s.add_parser("worker"); w.add_argument("--case",choices=CASES,required=True); w.add_argument("--root",required=True); w.add_argument("--case-dir",required=True)
    r=s.add_parser("run")
    for x in ("project","trusted","helper","out","scratch","bundle","target","tree","subtree","workflow-sha","inspector-sid","runner-sid"): r.add_argument("--"+x,required=True)
    for x in ("non-admin","candidate-ro","trusted-ro","final-ro"): r.add_argument("--"+x,action="store_true")
    v=s.add_parser("verify-bundle")
    for x in ("bundle","target","tree","subtree","workflow-sha","run-id","attempt","candidate-source","candidate-tests"): v.add_argument("--"+x,required=True)
    a=p.parse_args()
    return worker(a) if a.mode=="worker" else run(a) if a.mode=="run" else verify(a)

if __name__=="__main__": raise SystemExit(main())