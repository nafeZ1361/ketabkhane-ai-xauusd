from __future__ import annotations
import argparse, ast, hashlib, json, os, re, subprocess
from pathlib import Path
TARGET='517e644e431da4e8489a437665f3393576285465'
FORBIDDEN={'order_send','order_check','order_modify','order_close','positions_get','orders_get','account_info'}
NETWORK={'requests','httpx','socket','websocket'}
def manifest(root):
    out={}
    for p in sorted(root.rglob('*')):
        if p.is_file() and not any(x in {'.git','.venv','__pycache__','.pytest_cache','data'} for x in p.parts):
            out[p.relative_to(root).as_posix()]=hashlib.sha256(p.read_bytes()).hexdigest()
    return out
def run(cmd, root, timeout):
    try:
        r=subprocess.run(cmd,cwd=root,capture_output=True,text=True,timeout=timeout)
        return {'exit_code':r.returncode,'stdout':r.stdout[-30000:],'stderr':r.stderr[-15000:]}
    except subprocess.TimeoutExpired:
        return {'exit_code':124,'stdout':'','stderr':'command_timeout'}
def count_passed(x):
    m=re.findall(r'(\\d+) passed',x)
    return int(m[-1]) if m else 0
def scan(root):
    f=[]
    for p in list(root.glob('src/**/*.py'))+list(root.glob('scripts/**/*.py')):
        try: t=ast.parse(p.read_text(encoding='utf-8'))
        except Exception as e: f.append({'kind':'syntax','path':str(p.relative_to(root)),'detail':str(e)}); continue
        for n in ast.walk(t):
            if isinstance(n,ast.Call):
                name=n.func.id if isinstance(n.func,ast.Name) else (n.func.attr if isinstance(n.func,ast.Attribute) else '')
                if name in FORBIDDEN: f.append({'kind':'execution_call','path':str(p.relative_to(root)),'detail':name})
            if isinstance(n,ast.Import):
                for a in n.names:
                    if a.name.split('.')[0] in NETWORK: f.append({'kind':'network_import','path':str(p.relative_to(root)),'detail':a.name})
            if isinstance(n,ast.ImportFrom) and (n.module or '').split('.')[0] in NETWORK:
                f.append({'kind':'network_import','path':str(p.relative_to(root)),'detail':n.module or ''})
    return f
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--root',type=Path,required=True); ap.add_argument('--output',type=Path,required=True); ap.add_argument('--target-commit',required=True); ap.add_argument('--auditor-sid',required=True); ap.add_argument('--runner-sid',required=True); a=ap.parse_args()
    root=a.root.resolve(); before=manifest(root)
    docs={x:(root/x).is_file() for x in ['PHASE8_PLAN.md','PHASE9_PLAN.md','PROJECT_STATE.md','DECISIONS_LOG.md']}
    p8=(root/'PHASE8_PLAN.md').read_text(encoding='utf-8') if docs['PHASE8_PLAN.md'] else ''
    state=(root/'PROJECT_STATE.md').read_text(encoding='utf-8') if docs['PROJECT_STATE.md'] else ''
    decisions=(root/'DECISIONS_LOG.md').read_text(encoding='utf-8') if docs['DECISIONS_LOG.md'] else ''
    py=os.environ['PYTHON']
    focused=run([py,'-m','pytest','-q','-x','tests/unit/test_integration.py'],root,300)
    full=run([py,'-m','pytest','-q','-x'],root,900)
    comp=run([py,'-m','compileall','-q','src','scripts','tests'],root,180)
    findings=scan(root)
    probe=root/'.phase9-auditor-write-probe'
    try:
        with probe.open('xb') as h: h.write(b'probe')
        probe_created=True
    except (PermissionError,OSError): probe_created=False
    if probe.exists(): probe.unlink()
    unchanged=before==manifest(root)
    checks={
      'target_commit_exact':a.target_commit==TARGET,
      'required_docs':all(docs.values()),
      'phase8_acceptance_recorded':('D-052' in p8 and 'Status: ACCEPTED' in p8 and TARGET in p8 and 'D-052' in decisions),
      'phase9_pre_registered':('PHASE 9' in state and 'NOT STARTED' in state),
      'focused_tests':focused['exit_code']==0 and count_passed(focused['stdout']+focused['stderr'])>0,
      'full_suite':full['exit_code']==0 and count_passed(full['stdout']+full['stderr'])>0,
      'compileall':comp['exit_code']==0,
      'safety_scan_clean':not findings,
      'read_only_probe_denied':not probe_created,
      'source_unchanged':unchanged,
      'independent_identity':a.auditor_sid!=a.runner_sid}
    verdict='PASS' if all(checks.values()) else 'BLOCK'
    result={'verdict':verdict,'target_commit':a.target_commit,'auditor_identity':{'auditor_sid':a.auditor_sid,'runner_sid':a.runner_sid,'distinct':a.auditor_sid!=a.runner_sid},'checks':checks,'required_docs':docs,'focused':{'exit_code':focused['exit_code'],'passed':count_passed(focused['stdout']+focused['stderr'])},'full_suite':{'exit_code':full['exit_code'],'passed':count_passed(full['stdout']+full['stderr'])},'compileall_exit_code':comp['exit_code'],'safety_findings':findings,'source_files':len(before),'source_manifest_sha256':hashlib.sha256(json.dumps(before,sort_keys=True,separators=(',',':')).encode()).hexdigest(),'source_unchanged':unchanged,'logs':{'focused':focused,'full_suite':full,'compileall':comp}}
    a.output.parent.mkdir(parents=True,exist_ok=True); raw=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode(); a.output.write_bytes(raw); a.output.with_suffix(a.output.suffix+'.sha256').write_text(f'{hashlib.sha256(raw).hexdigest()}  {a.output.name}\n',encoding='ascii')
    print(json.dumps({'verdict':verdict,'checks':checks,'focused':result['focused'],'full_suite':result['full_suite'],'compileall_exit_code':comp['exit_code']},sort_keys=True))
    return 0 if verdict=='PASS' else 1
if __name__=='__main__': raise SystemExit(main())