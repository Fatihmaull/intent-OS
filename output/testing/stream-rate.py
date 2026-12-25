import sys,time,json
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from brainhub.stream import Stream
stream=Stream();start=time.monotonic();stream.tick('neutral',start)
while time.monotonic()-start<60:
 time.sleep(.1);stream.tick('neutral',time.monotonic())
elapsed=time.monotonic()-start
result=dict(seconds=elapsed,samples_per_channel=stream.offset,rate=stream.offset/elapsed,dropped=stream.dropped)
assert abs(result['rate']-250)<=5 and stream.dropped==0,result
Path('output/testing/stream-rate.json').write_text(json.dumps(result,indent=2));print(result)
