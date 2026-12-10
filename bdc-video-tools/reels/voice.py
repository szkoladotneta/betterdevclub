"""Who speaks, for a mixed (single-track) window: MFCC + logistic regression trained on sure monologues of K and P.
Usage: python3 voice.py w1 w2 ...  (needs voice_lab.json in BDC_EPDIR or VOICE_LAB=path). With separate Riverside tracks use spk.py instead."""
import numpy as np, subprocess, json, sys, os
import bdcenv
from scipy.fft import dct
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
SR=16000
def load(name):
    raw=subprocess.run(['ffmpeg','-v','error','-i',f'{bdcenv.WDIR}/{name}.flac','-ac','1','-ar',str(SR),'-f','s16le','-'],capture_output=True).stdout
    return np.frombuffer(raw,np.int16).astype(np.float32)/32768
def melfb(n=40,nfft=512):
    f=np.linspace(0,SR/2,nfft//2+1); m=lambda x:2595*np.log10(1+x/700); im=lambda y:700*(10**(y/2595)-1)
    pts=im(np.linspace(m(60),m(7600),n+2)); fb=np.zeros((n,len(f)))
    for i in range(n):
        l,c,r=pts[i],pts[i+1],pts[i+2]; fb[i]=np.clip(np.minimum((f-l)/(c-l),(r-f)/(r-c)),0,None)
    return fb
FB=melfb()
def mfcc(x):
    hop,win=160,400; n=(len(x)-win)//hop
    idx=np.arange(win)[None,:]+hop*np.arange(n)[:,None]
    fr=x[idx]*np.hamming(win); sp=np.abs(np.fft.rfft(fr,512))**2
    e=np.log(sp@FB.T+1e-10); c=dct(e,norm='ortho')[:,1:20]
    en=10*np.log10((fr**2).mean(1)+1e-10)
    return c,en
def feats(name):
    x=load(name); c,en=mfcc(x)
    return c,en
def seg_feat(c,en,s,e):
    i0,i1=int(s*100),int(e*100); cc=c[i0:i1]; ee=en[i0:i1]
    v=ee>np.percentile(en,40)
    cc=cc[v] if v.sum()>5 else cc
    if len(cc)<3: return None
    return np.concatenate([cc.mean(0),cc.std(0)])
from pathlib import Path
names = [n for n in sys.argv[1:] if Path(f'{bdcenv.SRC}/{n}_words.json').is_file()]
# training monologues, chosen by content (not by side of the frame): {"K": [["w1", 10.3, 18.64], ...], "P": [...]}
LAB = json.load(open(os.environ.get('VOICE_LAB', f'{bdcenv.EPDIR}/voice_lab.json')))
F={n:feats(n) for n in sorted(set(names+[r[0] for regs in LAB.values() for r in regs]))}
X,y=[],[]
for lab,regs in LAB.items():
    for n,a,b in regs:
        for s in np.arange(a,b-1,0.5):
            f=seg_feat(*F[n],s,s+1.0)
            if f is not None: X.append(f); y.append(1 if lab=='K' else 0)
X=np.array(X); y=np.array(y); sc=StandardScaler().fit(X)
clf=LogisticRegression(C=0.3,max_iter=2000).fit(sc.transform(X),y)
print('train acc',clf.score(sc.transform(X),y), 'nK',y.sum(),'nP',(1-y).sum())
import pickle; pickle.dump((sc,clf),open(f'{bdcenv.WORK}/voice_clf.pkl','wb'))
for n in names:
    words=json.load(open(f'{bdcenv.SRC}/{n}_words.json'))
    print('===',n); line=[]; ps=[]
    for w,s,e,p in words:
        f=seg_feat(*F[n],s-0.15,e+0.15)
        pk=clf.predict_proba(sc.transform([f]))[0,1] if f is not None else 0.5
        line.append(w); ps.append(pk)
        if (w[-1:] in '.?!,' and len(line)>3) or len(line)>12:
            m=np.mean(ps); print(f"{s:6.1f} {'K' if m>0.5 else 'P'} {m:.2f}  {' '.join(line)}"); line,ps=[],[]
    if line: print(f"{'':6} {'K' if np.mean(ps)>0.5 else 'P'} {np.mean(ps):.2f}  {' '.join(line)}")
