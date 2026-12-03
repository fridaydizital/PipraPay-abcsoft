#!/usr/bin/env python3
import os, subprocess, pathlib, json, time, fcntl, hashlib, shutil, urllib.request
ROOT=pathlib.Path('/home/fridaydizital.com/billing.fridaydizital.com')
STATE=pathlib.Path('/opt/piprapay-deploy')
REPO=STATE/'repo'
def git(*args):
    return subprocess.check_output(['git','-C',str(REPO),*args])
STATE.mkdir(exist_ok=True)
lock=open(STATE/'lock','w')
fcntl.flock(lock,fcntl.LOCK_EX)
requested=os.environ.get('SSH_ORIGINAL_COMMAND','').strip()
if len(requested)!=40 or any(c not in '0123456789abcdef' for c in requested):
    raise SystemExit('Expected an exact commit SHA')
if not REPO.exists():
    subprocess.check_call(['git','clone','--bare','https://github.com/fridaydizital/PipraPay-abcsoft.git',str(REPO)])
git('fetch','origin','main')
head=git('rev-parse','FETCH_HEAD').decode().strip()
if head!=requested: raise SystemExit('Requested commit is not current main')
old=(STATE/'deployed').read_text().strip()
paths=git('diff','--name-only',old,head).decode().splitlines()
excluded=('tests/','.github/','deploy/')
files=[]
for name in paths:
    if name.startswith(excluded) or name.endswith('.md'): continue
    if name in ('pp-config.php','.env') or name.startswith('pp-media/') or '..' in pathlib.PurePosixPath(name).parts:
        raise SystemExit('Protected path changed')
    target=ROOT/name
    def blob(rev):
        p=subprocess.run(['git','-C',str(REPO),'show',rev+':'+name],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL)
        return p.stdout if p.returncode==0 else None
    before,after=blob(old),blob(head)
    current=target.read_bytes() if target.exists() else None
    norm=lambda x: x.replace(b'\r\n',b'\n') if x is not None else None
    if norm(current)!=norm(before): raise SystemExit('Live conflict: '+name)
    if name.endswith('.php') and after is not None:
        lint=subprocess.run(['php','-n','-l'],input=after,stdout=subprocess.PIPE)
        if lint.returncode: raise SystemExit('PHP lint failed: '+name)
    files.append((target,current,after))
backup=STATE/'backups'/str(int(time.time()))
backup.mkdir(parents=True)
for target,before,after in files:
    if before is not None:
        dest=backup/target.relative_to(ROOT);dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(before)
def put(target,data):
    if data is None:
        
        if target.exists(): target.unlink()
        return
    target.parent.mkdir(parents=True,exist_ok=True)
    tmp=target.with_name(target.name+'.deploy-tmp');tmp.write_bytes(data)
    import pwd
    owner=pwd.getpwnam('frida2025');os.chown(tmp,owner.pw_uid,owner.pw_gid)
    os.chmod(tmp,0o644);os.replace(tmp,target)
try:
    for target,before,after in files: put(target,after)
    subprocess.check_call(['curl','--fail','--silent','--show-error','--max-time','30','--resolve','billing.fridaydizital.com:443:127.0.0.1','https://billing.fridaydizital.com/'],stdout=subprocess.DEVNULL)
    put(ROOT/'deployment-version.json',json.dumps({'commit':head}).encode())
    served=json.loads(subprocess.check_output(['curl','--fail','--silent','--show-error','--max-time','30','--resolve','billing.fridaydizital.com:443:127.0.0.1','https://billing.fridaydizital.com/deployment-version.json?t='+str(time.time())]))
    if served['commit']!=head: raise RuntimeError('Served version mismatch')
    (STATE/'deployed').write_text(head)
except Exception:
    for target,before,after in files: put(target,before)
    raise
print('DEPLOYED '+head+' files='+str(len(files)))
