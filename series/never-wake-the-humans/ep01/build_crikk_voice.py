import numpy as np, soundfile as sf, subprocess, json
SR=48000; D="/home/claude/nwh/ep01v7"
segs=json.load(open("segs.json")); src={k:np.load(k+".npy") for k in segs}
old=json.load(open(D+"/timing.json"))
FX={  # pitch (semitones), tempo (<1 = slower), chain
 "narr":(-2,0.88,"highpass=f=60,equalizer=f=180:t=q:w=1:g=3,equalizer=f=3200:t=q:w=1.5:g=2,acompressor=threshold=0.12:ratio=3:attack=5:release=120,aecho=0.8:0.5:60|110:0.18|0.10"),
 "kade":(-2.5,0.86,"highpass=f=60,equalizer=f=150:t=q:w=1:g=4,equalizer=f=2800:t=q:w=1.5:g=2.5,acompressor=threshold=0.1:ratio=4:attack=3:release=100,aecho=0.8:0.4:40:0.12"),
 "cap":(-3.5,0.9,"highpass=f=70,equalizer=f=250:t=q:w=1:g=2,equalizer=f=1400:t=q:w=2:g=3,acrusher=bits=12:mix=0.12,chorus=0.6:0.8:25:0.25:0.3:2,acompressor=threshold=0.12:ratio=3:attack=5:release=120"),
}
def proc(k, i, tempo=None):
    a,b=segs[k][i]; x=src[k][max(0,int((a-0.04)*SR)):int((b+0.06)*SR)]
    sf.write("/tmp/_s.wav",x,SR); p,t,ch=FX[k]; t=tempo or t
    subprocess.run(["ffmpeg","-v","error","-y","-i","/tmp/_s.wav","-af",
        f"rubberband=tempo={t}:pitch={2**(p/12):.5f}:formant=preserved:pitchq=quality,{ch},silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse",
        "-ar",str(SR),"-ac","1","/tmp/_o.wav"],check=True)
    y,_=sf.read("/tmp/_o.wav",dtype="float32"); y/=np.sqrt(np.mean(y**2))+1e-9; return y*0.1
# plan: (scene, speaker, [(seg_idx, start_time or None)])
tL, tOP = 14.5, 15.98
plan=[("eye","narr",[(0,0.25)]),("title","narr",[(1,3.64)]),("vault","narr",[(2,6.05)]),("crew","narr",[(3,10.56)]),
      ("captain","cap",[(0,12.98),(1,tOP)]),("open","narr",[(4,17.13)]),("wake","narr",[(5,20.0)]),("dark","narr",[(6,22.47)]),
      ("grave","kade",[(0,25.36)]),("kneel","kade",[(1,29.53),(2,"END")])]
TOT=old["total"]; out=np.zeros(int((TOT+1)*SR),np.float32); lines=[]
for (scene,spk,parts),ol in zip(plan,old["lines"]):
    s0=None; e=None
    for idx,at in parts:
        y=proc(spk,idx, 0.8 if (scene=="kneel" and idx==1) else None)
        if at=="END": at=ol["end"]-len(y)/SR
        i0=int(at*SR); out[i0:i0+len(y)]+=y; s0=at if s0 is None else s0; e=at+len(y)/SR
    d=dict(ol); d["start"]=round(s0,4); d["end"]=round(e,4); lines.append(d); print(scene,round(s0,2),round(e,2))
out*=0.5/np.abs(out).max()
sf.write(D+"/voice.wav",out[:int(TOT*SR)],SR)
json.dump(dict(total=TOT,lines=lines),open(D+"/timing.json","w"),indent=1)
