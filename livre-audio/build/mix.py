import numpy as np, wave, sys
SR=44100
def load(p):
    with wave.open(p) as w:
        return np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,2).astype(np.float32)/32768
def db(x): return 10**(x/20)
music=load('sfx/musique_boucle.wav'); car=load('sfx/carillon.wav'); coins=load('sfx/pieces.wav'); wh=load('sfx/souffle.wav')
voices=[load(f'voix/{i}.wav') for i in range(1,7)]
INTRO=7.0; GAP=4.0; OUTRO=10.0
events=[]; t=INTRO; vsegs=[]
for i,v in enumerate(voices):
    vsegs.append((t,t+len(v)/SR)); events.append((t,v,1.0)); t+=len(v)/SR
    if i<5: t+=GAP
total=t+OUTRO; N=int(total*SR)
out=np.zeros((N,2),np.float32)
for st,v,g in events:
    s=int(st*SR); out[s:s+len(v)]+=v*g
# effets sonores
def put(x,at,g):
    s=int(at*SR); e=min(s+len(x),N); out[s:e]+=x[:e-s]*g
put(coins,0.8,db(-12)); put(car,2.5,db(-10))
for i in range(5):
    end=vsegs[i][1]
    put(wh,end+0.2,db(-22)); put(car,end+0.9,db(-13))
put(car,vsegs[5][1]+1.0,db(-10)); put(coins,vsegs[5][1]+2.5,db(-14))
# musique en boucle avec ducking
reps=int(np.ceil(N/len(music)))+1
bg=np.tile(music,(reps,1))[:N]
lvl=np.full(N,db(-14),np.float32)
for a,b in vsegs:
    s=int((a-0.6)*SR); e=int((b+0.4)*SR); lvl[s:e]=db(-27)
k=int(0.8*SR); lvl=np.convolve(lvl,np.ones(k)/k,'same')  # transitions douces
fi=int(3*SR); lvl[:fi]*=np.linspace(0,1,fi)
fo=int(6*SR); lvl[-fo:]*=np.linspace(1,0,fo)
out+=bg*lvl[:,None]
out/=max(1.0,np.max(np.abs(out))/0.95)
with wave.open('final.wav','wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes())
print('durée', total)
