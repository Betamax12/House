import numpy as np, wave
SR=44100; DUR=20.0; N=int(SR*DUR); out=np.zeros((N,2))
rng=np.random.default_rng(3)
def env(n,a=0.005,r=0.2):
    t=np.arange(n)/SR; e=np.minimum(1,t/a)*np.exp(-t/r); return e
def add(sig,t0,g=1.0,pan=0.0):
    i=int(t0*SR); j=min(N,i+len(sig)); s=sig[:j-i]*g
    out[i:j,0]+=s*(1-pan)*0.5*2**0.5; out[i:j,1]+=s*(1+pan)*0.5*2**0.5
def note(f,d,kind='sq',v=0.2):
    n=int(d*SR); t=np.arange(n)/SR
    if kind=='sq': w=np.sign(np.sin(2*np.pi*f*t))*0.5+0.5*np.sin(2*np.pi*f*t)
    elif kind=='tri': w=2/np.pi*np.arcsin(np.sin(2*np.pi*f*t))
    else: w=np.sin(2*np.pi*f*t)
    return w*env(n,0.004,d*0.6)*v
def mid(m): return 440*2**((m-69)/12)
BPM=118; B=60/BPM
# chords: G D Em C
prog=[(55,[67,71,74]),(50,[66,69,74]),(52,[67,71,76]),(48,[67,72,76])]
mel=[79,78,76,74, 76,74,71,74, 72,71,69,71, 72,74,76,79]
t=0.0; k=0
while t<DUR-0.5:
    root,ch=prog[(k//4)%4]
    add(note(mid(root-12),B*0.9,'tri',0.35),t)
    for m in ch: add(note(mid(m),B*0.45,'sq',0.05),t+B*0.5,pan=0.3)
    add(note(mid(mel[k%16]),B*0.4,'sq',0.07),t,pan=-0.25)
    if k%2==1: add(note(mid(mel[(k+3)%16]+12),B*0.25,'sine',0.05),t+B*0.5)
    # drums
    n=int(0.15*SR); tt=np.arange(n)/SR
    add(np.sin(2*np.pi*(110*np.exp(-tt*25)+45)*tt)*env(n,0.001,0.08)*0.6,t)  # kick
    if k%2==1: add(rng.normal(0,1,int(0.12*SR))*env(int(0.12*SR),0.001,0.05)*0.25,t)  # snare
    add(rng.normal(0,1,int(0.04*SR))*env(int(0.04*SR),0.001,0.01)*0.1,t+B*0.5)  # hat
    t+=B; k+=1
mus=out.copy(); out[:]=0
def step(t0,g=0.5):
    n=int(0.09*SR); x=rng.normal(0,1,n); x=np.convolve(x,np.ones(12)/12,'same')
    add(x*env(n,0.001,0.025)*g*3,t0,pan=rng.uniform(-.2,.2))
FPS=24
for f in range(72,193,15): step(f/FPS)
n=int(0.5*SR); tt=np.arange(n)/SR
wh=rng.normal(0,1,n); wh=np.convolve(wh,np.ones(30)/30,'same')*np.sin(np.pi*tt/0.5)*0.9
add(wh,276/FPS)
add(np.sin(2*np.pi*(90*np.exp(-np.arange(int(.3*SR))/SR*12)+40)*np.arange(int(.3*SR))/SR)*env(int(.3*SR),0.001,0.1)*0.9,306/FPS); step(306/FPS,1.0)
# sparkle at wave & finale
for t0 in (212/FPS,444/FPS):
    for i,m in enumerate([84,88,91,96]): add(note(mid(m),0.25,'sine',0.08),t0+i*0.06)
sfx=out.copy()
mix=mus*0.55+sfx
fade=np.ones(N); fl=int(1.2*SR); fade[-fl:]=np.linspace(1,0,fl); fade[:int(.05*SR)]=np.linspace(0,1,int(.05*SR))
mix*=fade[:,None]; mix/=np.abs(mix).max()/0.89
with wave.open('demo_audio.wav','wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix*32767).astype('<i2').tobytes())
print("ok")
