"""Offline triage from a trusted copy. Never imports or runs candidate code."""
import csv,json,subprocess,sys,re,os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
with (ROOT/'ops/work.csv').open() as f:
    scopes={r['id']:r['exclusive_root'] for r in csv.DictReader(f)}
def assess(task,changes):
    allowed=(scopes[task],'tests/cases/'+task+'/')
    flags=[]
    for path,status,mode,patch in changes:
        reasons=[]
        if not path.startswith(allowed):reasons.append('outside lease')
        if status not in ('A','M'):reasons.append('deletion or type change needs owner check')
        if mode not in ('100644','000000'):reasons.append('executable, link or special entry')
        if path.startswith(('.github/','ops/','tools/','qa/','vendor/','policy/','release/','packaging/')) or path.endswith(('.lock','LICENSE','AGENTS.md')):reasons.append('controlled path')
        if 'Binary files ' in patch or len(patch)>120000:reasons.append('opaque or large change')
        lines=patch.splitlines()
        if any(re.search(r'(?i)^\+.*\b(skip|xfail|ignore|disable|allow_failure|todo|fixme|noqa)\b',s) for s in lines):reasons.append('possible suppression or incomplete work')
        if path.startswith('tests/') and any(s.startswith('-') and not s.startswith('--- ') for s in lines):reasons.append('test content removed or replaced')
        if reasons:flags.append(dict(path=path,signals=reasons))
    return flags
def main():
    if len(sys.argv)!=4:raise SystemExit('usage: review_scope.py Bxx BASE_SHA HEAD_SHA')
    task,base,head=sys.argv[1:]
    if task not in scopes or not all(re.fullmatch(r'[0-9a-f]{40}|[0-9a-f]{64}',s) for s in (base,head)):raise SystemExit('invalid input')
    def git(*args):
        return subprocess.check_output(['git','--no-pager','--literal-pathspecs',*args],env={**os.environ,'GIT_NO_REPLACE_OBJECTS':'1'})
    git('merge-base','--is-ancestor',base,head)
    diff=['diff','--no-ext-diff','--no-textconv','--no-renames','--ignore-submodules=none']
    raw=git(*diff,'--raw','-z',base,head).split(b'\0')
    if len(raw)<3 or len(raw)%2!=1:raise SystemExit('empty or malformed change set')
    changes=[]
    for i in range(0,len(raw)-1,2):
        meta=raw[i].decode().split()
        path=raw[i+1].decode()
        patch=git(*diff,'-U0',base,head,'--',path).decode(errors='replace')
        changes.append((path,meta[-1],meta[1],patch))
    flags=assess(task,changes)
    print(json.dumps(dict(task=task,base=base,head=head,files=len(changes),status='HOLD' if flags else 'REVIEW_REQUIRED',flags=flags),indent=2))
    return 1 if flags else 0
if __name__=='__main__':sys.exit(main())
