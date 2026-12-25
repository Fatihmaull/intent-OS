import math,random,json,sys
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from brainhub.signal import decode
out=[]
for scenario,noise,drift,line,weak in [('low-noise',.2,0,0,1),('normal',.45,0,0,1),('double-noise',.9,0,0,1),('drift-minus',.45,-.5,0,1),('drift-plus',.45,.5,0,1),('mains-50hz',.45,0,1,1),('weak-channel',.45,0,0,.1)]:
 matrix={}
 for label,freq in [('next',10),('select',12),('neutral',0)]:
  matrix[label]={}
  for seed in range(10):
   rng=random.Random(f'{scenario}-{label}-{seed}');phase=rng.uniform(0,math.tau);rows=[]
   for i in range(500):
    t=i/250;channels=[]
    for ch in range(2):
     signal=math.sin(math.tau*(freq+drift)*t+phase+.8*ch) if freq else 0
     channels.append(signal*(weak if ch else 1)+rng.gauss(0,noise)+line*math.sin(math.tau*50*t))
    rows.append((i,*channels))
   actual,_=decode(rows);matrix[label][actual]=matrix[label].get(actual,0)+1
 out.append(dict(scenario=scenario,matrix=matrix,trials=30))
Path('output/testing/noise-matrix.json').write_text(json.dumps(out,indent=2))
print(json.dumps(out,indent=2))
