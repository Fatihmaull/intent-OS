import os,sys,time,json,unittest
from pathlib import Path
sys.path[:0]=[str(Path.cwd()),str(Path.cwd()/'tests')]
import test_hub
original=test_hub.await_value
measurements=[]
def measured(read,matches,label):
 started=time.monotonic();result=original(read,matches,label)
 measurements.append(dict(label=label,seconds=time.monotonic()-started))
 return result
test_hub.await_value=measured
result=unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite([test_hub.IntegrationTests('test_event_replay_and_daemon_restart')]))
Path('output/testing/sync-timing.json').write_text(json.dumps(measurements,indent=2))
sys.exit(not result.wasSuccessful())
