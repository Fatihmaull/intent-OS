import sys,os,time,json,subprocess
from pathlib import Path
sys.path[:0]=[str(Path.cwd()),str(Path.cwd()/'tests')]
from brainhub.ao_lab import laboratory
from brainhub.control import Hub,selected
from test_hub import Pilot
results=[]
def alive(pid):
 try:os.kill(pid,0);return True
 except ProcessLookupError:return False
with laboratory(Path('.brainhub/bin/ao').resolve(),codex=True) as lab:
 hub=Hub(lab.root/'pilot.sqlite3',lab=lab);p=Pilot(hub);planner=hub.snapshot()['selected']
 try:
  first=selected(p.confirm('codex'));deadline=time.monotonic()+270
  while time.monotonic()<deadline:
   hub.reconnect();s=selected(hub.snapshot())
   if s['status'] in ('selesai','gagal','dihentikan'):break
   time.sleep(.5)
  assert s['status']=='selesai',s
  info=json.loads((lab.root/first['marker']).with_suffix('.process.json').read_text());workspace=Path(info['workspace'])
  result=subprocess.run([sys.executable,'-B','-m','unittest','test_ledger','-v'],cwd=workspace,capture_output=True,text=True,timeout=30)
  assert result.returncode==0,result.stderr
  check="from ledger import total; assert total([])==0; assert total([('a',20),('a',20)])==20; assert total([('a',20),('b',20)])==40; assert total([('a',20),('a',30),('b',5)])==25"
  subprocess.run([sys.executable,'-B','-c',check],cwd=workspace,check=True)
  assert subprocess.check_output(['git','rev-list','--count','HEAD'],cwd=workspace,text=True).strip()=='1'
  files=subprocess.check_output(['git','status','--porcelain'],cwd=workspace,text=True)
  assert all(line[3:] in ('ledger.py','test_ledger.py','__pycache__/') for line in files.splitlines()),files
  results.append(dict(task='success',status='pass',tests=result.stderr,files=files))
  p.switch(planner);companion=selected(p.confirm('delegate'));p.switch(planner)
  second=selected(p.confirm('codex'));marker=(lab.root/second['marker']).with_suffix('.process.json');deadline=time.monotonic()+30
  while not marker.exists() and time.monotonic()<deadline:time.sleep(.1)
  info=json.loads(marker.read_text());assert alive(info['pid'])
  started=time.monotonic();p.choose('stop')
  deadline=time.monotonic()+10
  while alive(info['pid']) and time.monotonic()<deadline:time.sleep(.1)
  assert not alive(info['pid'])
  lab.wait_turn(companion,'running')
  results.append(dict(task='stop',status='pass',seconds=time.monotonic()-started,companion='running'))
 finally:
  Path('output/testing/codex-results.json').write_text(json.dumps(results,indent=2));hub.db.close()
print(json.dumps(results,indent=2))
