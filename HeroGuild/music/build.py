"""python3 build.py [names]  ->  ../game/audio/*.mp3 + audio.json. Needs numpy, scipy, ffmpeg. About a minute, three processes at a time."""
import sys,os,json,subprocess,time;sys.dont_write_bytecode=True
os.environ.setdefault('OMP_NUM_THREADS','1');sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
from synth import *
import score
OUT=os.path.dirname(os.path.abspath(__file__))+"/../game/audio";PAD=.35
def mp3(x,name,rate='96k',mono=False):
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-']+(['-ac','1'] if mono else [])+['-c:a','libmp3lame','-b:a',rate,f'{OUT}/{name}.mp3'],input=x.T.astype(np.float32).tobytes(),check=True)
def loop(name,x):
    """a loop is written with a bit of its own end before it and its own start after it, so the seam never falls on the edge of the file"""
    p=int(PAD*SR);mp3(np.concatenate([x[:,-p:],x,x[:,:p]],1),name);return{name:[PAD,round(PAD+x.shape[1]/SR,5)]}
def job(n):
    a=time.time();ir=hall()
    if n in('title','town','tavern'): r=loop(n,getattr(score,n)(ir))
    elif n in('field','boss'):                                             # two layers over the same bars; the second fades in with the danger
        A,B=getattr(score,n)(ir,0),getattr(score,n)(ir,1);both=level(A+B,-18);k=np.sqrt((both**2).mean()/((A+B)**2).mean());f=lambda x:level(x*k,20*np.log10(np.sqrt((filt(x*k,'high',90,1)**2).mean())+1e-9),-1.5);r={**loop(n,f(A)),**loop(n+'2',f(B))}
    elif n=='film': x=score.film(ir);mp3(x,n);r={n:[0,round(x.shape[1]/SR,3)]}
    else: import sfx;r=sfx.write(mp3,ir)
    print(n,round(time.time()-a,1),'s',flush=True);return r
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True);J=sys.argv[1:] or['boss','film','field','title','town','tavern','sfx'];P=OUT+'/audio.json';M=json.load(open(P)) if os.path.exists(P) else {}
    with ProcessPoolExecutor(3) as X:
        for r in X.map(job,J): M.update(r)
    json.dump(M,open(P,'w'))
