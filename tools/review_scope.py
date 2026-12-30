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
def parse_raw(raw, oid_length):
    if oid_length not in (40,64):
        raise ValueError('invalid object ID length')
    if not raw.endswith(b'\0'):
        raise ValueError('unterminated change set')
    fields=raw[:-1].split(b'\0')
    if len(fields)<2 or len(fields)%2:
        raise ValueError('empty or malformed change set')
    mode=r'(?:000000|100644|100755|120000|160000)'
    oid=r'[0-9a-f]{'+str(oid_length)+r'}'
    pattern=re.compile(r':('+mode+r') ('+mode+r') ('+oid+r') ('+oid+r') ([AMDT])')
    seen=set()
    for i in range(0,len(fields),2):
        meta=pattern.fullmatch(fields[i].decode('ascii'))
        path=fields[i+1].decode('utf-8')
        if meta is None or not path or path in seen:
            raise ValueError('invalid raw entry')
        old,new,old_oid,new_oid,status=meta.groups()
        absent='0'*oid_length
        if ((old=='000000')!=(old_oid==absent) or
            (new=='000000')!=(new_oid==absent) or
            (status=='A')!=(old=='000000') or
            (status=='D')!=(new=='000000')):
            raise ValueError('inconsistent raw entry')
        seen.add(path)
        mode_for_review=old if old not in ('100644','000000') else new
        yield path,status,mode_for_review

def main():
    if len(sys.argv)!=4:raise SystemExit('usage: review_scope.py Bxx BASE_SHA HEAD_SHA')
    task,base,head=sys.argv[1:]
    if task not in scopes or not all(re.fullmatch(r'[0-9a-f]{40}|[0-9a-f]{64}',s) for s in (base,head)):raise SystemExit('invalid input')
    def git(*args):
        return subprocess.check_output(['git','--no-pager','--literal-pathspecs',*args],env={**os.environ,'GIT_NO_REPLACE_OBJECTS':'1'})
    git('merge-base','--is-ancestor',base,head)
    diff=['diff','--no-ext-diff','--no-textconv','--no-renames','--ignore-submodules=none']
    if len(base)!=len(head):raise SystemExit('inconsistent object ID length')
    raw=git(*diff,'--raw','--no-abbrev','-z',base,head)
    changes=[]
    for path,status,mode in parse_raw(raw,len(base)):
        patch=git(*diff,'-U0',base,head,'--',path).decode(errors='replace')
        changes.append((path,status,mode,patch))
    flags=assess(task,changes)
    print(json.dumps(dict(task=task,base=base,head=head,files=len(changes),status='HOLD' if flags else 'REVIEW_REQUIRED',flags=flags),indent=2))
    return 1 if flags else 0
if __name__=='__main__':sys.exit(main())
