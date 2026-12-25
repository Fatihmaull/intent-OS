import sys,json
from pathlib import Path
sys.path[:0]=[str(Path.cwd()),str(Path.cwd()/'tests')]
from brainhub.ao_lab import laboratory
from brainhub.control import Hub,selected
from test_hub import Pilot
with laboratory(Path('.brainhub/bin/ao').resolve()) as lab:
 hub=Hub(lab.root/'inspect.sqlite3',lab=lab)
 try:
  p=Pilot(hub);p.confirm('delegate');p.choose('advance');worker=selected(hub.snapshot())['worker']
  manifest=lab.ao.request(lab.ao.session_path(worker)+'/workspace/manifest')
  Path('output/testing/manifest-schema.json').write_text(json.dumps(manifest,indent=2))
 finally:hub.db.close()
