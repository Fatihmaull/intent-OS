import json,sys,time,uuid
from pathlib import Path
sys.path[:0]=[str(Path.cwd()),str(Path.cwd()/'tests')]
from brainhub.control import Hub
from test_hub import Pilot
results=[]
for block in range(2):
 hub=Hub(':memory:');pilot=Pilot(hub)
 if block:
  pilot.confirm('delegate');pilot.choose('advance');pilot.choose('diff')
 baseline=len(hub.snapshot()['sessions']);start=time.monotonic();ticks=0;events={}
 while time.monotonic()-start<1800:
  state=hub.snapshot()
  result=hub.tick(dict(id=str(uuid.uuid4()),version=state['version'],session=state['selected'],signal='neutral'))
  assert len(result['sessions'])==baseline
  assert result['selected']==state['selected']
  ticks+=1
  time.sleep(.1)
 elapsed=time.monotonic()-start
 outcomes=dict(hub.db.execute('SELECT outcome,count(*) FROM inputs WHERE source="stream" GROUP BY outcome').fetchall())
 assert all(k in ('neutral','hold','abstain') for k in outcomes),outcomes
 results.append(dict(block=block+1,elapsed_seconds=elapsed,ticks=ticks,outcomes=outcomes,dispatches=0))
 Path('output/testing/idle-results.json').write_text(json.dumps(results,indent=2))
 print(json.dumps(results[-1]),flush=True);hub.db.close()
