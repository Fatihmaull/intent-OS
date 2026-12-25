import json,sys,time,unittest
from pathlib import Path
from unittest.mock import patch
sys.path[:0]=[str(Path.cwd()),str(Path.cwd()/'tests')]
import test_hub
from brainhub.control import Hub
results=[]
for mode in ('intent','samples'):
 counts={'next':0,'select':0,'neutral':0}
 class Counted(test_hub.Pilot):
  def __init__(self,hub,source=None):super().__init__(hub,mode)
  def input(self,label):
   counts[label]=counts.get(label,0)+1
   return super().input(label)
 hub=Hub(':memory:');started=time.perf_counter()
 with patch.object(test_hub,'Pilot',Counted):test_hub.walkthrough(unittest.TestCase(),hub)
 results.append(dict(mode=mode,counts=counts,seconds=time.perf_counter()-started,scope='local controller, no external agent delay'))
 hub.db.close()
Path('output/testing/interactions.json').write_text(json.dumps(results,indent=2));print(results)
