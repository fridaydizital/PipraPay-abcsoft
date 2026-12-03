import os, pathlib, subprocess, tempfile, unittest
SOURCE = pathlib.Path(__file__).resolve().parents[1] / 'deploy/server-deploy.py'
class DeploymentTest(unittest.TestCase):
 def test_deploy_conflict_and_rollback(self):
  with tempfile.TemporaryDirectory() as directory:
   base=pathlib.Path(directory); repo=base/'origin'; live=base/'live'; state=base/'state'; bin=base/'bin'
   for p in [repo,live,state,bin]: p.mkdir()
   def git(*args): return subprocess.check_output(['git','-C',str(repo),*args],stderr=subprocess.DEVNULL).decode().strip()
   git('init','-b','main');git('config','user.email','test@example.invalid');git('config','user.name','Test')
   (repo/'sample.txt').write_text('old');git('add','.');git('commit','-m','old');old=git('rev-parse','HEAD')
   (repo/'sample.txt').write_text('new');git('commit','-am','new');new=git('rev-parse','HEAD')
   code=SOURCE.read_text().replace("ROOT=pathlib.Path('/home/fridaydizital.com/billing.fridaydizital.com')",'ROOT=pathlib.Path('+repr(str(live))+')').replace("STATE=pathlib.Path('/opt/piprapay-deploy')",'STATE=pathlib.Path('+repr(str(state))+')').replace('https://github.com/fridaydizital/PipraPay-abcsoft.git',str(repo)).replace("owner=pwd.getpwnam('frida2025');os.chown(tmp,owner.pw_uid,owner.pw_gid)",'pass')
   runner=base/'runner.py';runner.write_text(code)
   curl=bin/'curl';curl.write_text('#!/usr/bin/env python3\nimport os,sys,pathlib\nif os.environ.get("FAIL_HEALTH"): sys.exit(22)\nif "deployment-version.json" in sys.argv[-1]: print(pathlib.Path(os.environ["LIVE"]+"/deployment-version.json").read_text())\n');curl.chmod(0o755)
   env=dict(os.environ,PATH=str(bin)+':'+os.environ['PATH'],LIVE=str(live),SSH_ORIGINAL_COMMAND=new)
   def run(): return subprocess.run(['python3',str(runner)],env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
   (state/'deployed').write_text(old);(live/'sample.txt').write_text('old')
   result=run();self.assertEqual(result.returncode,0,result.stderr);self.assertEqual((live/'sample.txt').read_text(),'new');self.assertEqual((state/'deployed').read_text(),new)
   # Live edits block deployment without overwriting them.
   (state/'deployed').write_text(old);(live/'sample.txt').write_text('custom')
   self.assertNotEqual(run().returncode,0);self.assertEqual((live/'sample.txt').read_text(),'custom')
   # Health failure restores the previous file and retains the previous revision.
   (live/'sample.txt').write_text('old');env['FAIL_HEALTH']='1'
   self.assertNotEqual(run().returncode,0);self.assertEqual((live/'sample.txt').read_text(),'old');self.assertEqual((state/'deployed').read_text(),old)
if __name__ == '__main__': unittest.main()
