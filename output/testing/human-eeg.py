"""CCA on one human SSVEP recording (Wang2016, CC BY 4.0). Needs numpy and scipy:
.venv-ubm/bin/python output/testing/human-eeg.py .brainhub/data/wang2016/S1.mat
Limits are chosen on five blocks and scored on the sixth."""
import sys, collections
import numpy as np
from scipy.io import loadmat
from scipy.signal import butter, sosfilt
X = loadmat(sys.argv[1])["data"].astype(float); R = 250
F = np.concatenate([np.arange(8, 16) + .2*k for k in range(5)]).round(1); names = {10.: "next", 12.: "select"}
def refs(f, n, H):
    t = np.arange(n)/R; A = np.array([g(2*np.pi*f*h*t) for h in range(1, H+1) for g in (np.sin, np.cos)]).T; return np.linalg.qr(A - A.mean(0))[0]
def run(name, ch, sec, band, H, contrast):
    n = int(sec*R); st = list(range(160, 1375-n+1, 50)); Z = X[ch]
    if band: Z = sosfilt(butter(4, band, "band", fs=R, output="sos"), Z - Z[:, :1], axis=1)   # causal: usable live
    fr = [10, 12] + ([8.5, 9, 11, 13, 13.5] if contrast else []); Q = [refs(f, n, H) for f in fr]; S, f, blk = [], [], []
    for t, fv in enumerate(F):
        for b in range(6):
            for s in st:
                w = Z[:, s:s+n, t, b]; q = np.linalg.qr((w - w.mean(1, keepdims=True)).T)[0]
                r = np.array([np.linalg.svd(q.T @ k, compute_uv=False)[0] for k in Q])
                S.append(r[:2] - r[2:].mean() if contrast else r[:2]); f.append(fv); blk.append(b)
    S, f, blk = np.array(S), np.array(f), np.array(blk); y = np.array([names.get(v, "neutral") for v in f])
    pos = y != "neutral"; far = ~pos & (abs(f-10) > .5) & (abs(f-12) > .5); top = S.max(1); gap = abs(S[:, 0]-S[:, 1]); lab = np.where(S[:, 0] > S[:, 1], "next", "select"); out = np.empty(len(S), object)
    for b in range(6):
        tr = blk != b; th = np.quantile(top[tr & far], .99); te = ~tr; out[te] = np.where(top[te] > th, lab[te], "neutral")
    P, Y, Fa = out.reshape(-1, len(st)), y.reshape(-1, len(st))[:, 0], far.reshape(-1, len(st))[:, 0]
    first = [next(((a, i) for i, (a, c) in enumerate(zip(p, p[1:])) if a == c != "neutral"), (None, 0)) for p in P]
    h = [(a, i) for (a, i), l in zip(first, Y) if l != "neutral"]; L = [l for l in Y if l != "neutral"]
    good = [sec + .2*(i+1) for (a, i), l in zip(h, L) if a == l]
    print(f"{name:44s} right {sum(a==l for (a,_),l in zip(h,L)):2d}/12 wrong {sum(a not in (None,l) for (a,_),l in zip(h,L))} | median time {np.median(good) if good else float('nan'):.1f} s | false picks elsewhere {np.mean([a is not None for (a,_),k in zip(first,Fa) if k]):4.0%} of {Fa.sum()}", flush=True)
two, three, nine = [60, 62], [60, 61, 62], [47, 53, 54, 55, 56, 57, 60, 61, 62]
B = (7, 45)
for nm, ch in (("O1+O2",[60,62]),("O1+Oz",[60,61]),("Oz+O2",[61,62]),("Oz+POz",[61,55])):
    for lab_, band, c in (("raw",None,0),("band",B,0),("band+contrast",B,1)): run(f"{nm} 2s {lab_}", ch, 2, band, 2, c)

# The shipped decoder itself: brainhub.signal.decode with its own limits, two agreeing windows.
sys.path.insert(0, ".")
from brainhub.signal import decode
from brainhub.stream import calibrate
far = (abs(F-10) > .5) & (abs(F-12) > .5)
for nm, ch in (("O1+O2",[60,62]),("O1+Oz",[60,61]),("Oz+O2",[61,62]),("Oz+POz",[61,55])):
    for how, profile in (("default limits", None), ("synthetic calibration", calibrate())):
        right = wrong = false = neutral = windows = 0
        for t, fv in enumerate(F):
            if fv not in names and not far[t]: continue
            for b in range(6):
                got = [decode([(i, *v) for i, v in enumerate(X[ch, s:s+500, t, b].T.tolist())], profile)[0] for s in range(160, 876, 50)]
                pick = next((a for a, c in zip(got, got[1:]) if a == c and a in names.values()), None)
                if fv in names: right += pick == names[fv]; wrong += pick not in (None, names[fv])
                else: false += pick is not None; neutral += got.count("neutral"); windows += len(got)
        print(f"shipped {nm:7s} {how:22s} right {right:2d}/12 wrong {wrong} | false picks elsewhere {false}/{far.sum()*6} | neutral windows elsewhere {neutral/windows:.0%}", flush=True)
