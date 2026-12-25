import sys,json,socket
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from brainhub.ao_lab import laboratory
results=[]
for i in range(10):
 with laboratory(Path('.brainhub/bin/ao').resolve()) as lab:
  proc=lab.process();port=lab.ao.port;root=lab.root
 assert proc.poll() is not None
 assert not root.exists()
 with socket.socket() as sock:
  sock.settimeout(1);assert sock.connect_ex(('127.0.0.1',port))!=0
 results.append(dict(cycle=i+1,pid=proc.pid,process_stopped=True,port_closed=True,temporary_directory_removed=True))
 Path('output/testing/lifecycle-results.json').write_text(json.dumps(results,indent=2))
 print(i+1,flush=True)
