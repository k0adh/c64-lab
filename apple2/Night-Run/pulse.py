"""Night Run. Score and synth instruments for a 480 frame bumper."""
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io.wavfile import write
S=48000;B=24024;N=32*B
pi=np.pi; rng=np.random.default_rng(42042)
def noise(t): return rng.standard_normal(t.shape)
def filt(x,f,b='low',o=2): return sosfilt(butter(o,f,b,fs=S,output='sos'),x)
def ts(d): return np.arange(round(S*d))/S
def hz(n):return 440*2.**((n-69)/12)
def soft(x):return np.tanh(x)
def saw(x): return 2*(x%1)-1
def sine(x): return np.sin(2*pi*x)
def fade(t,a=.006,r=.013):return np.minimum(t/a,1)*np.minimum((t[-1]-t)/r,1)
drums,pad,bass,arp,lead,air=[np.zeros((N,2)) for _ in range(6)]
def put(tr,bt,s,pan=0):
    idx=(round(bt*B)+np.arange(len(s)))%N
    tr[idx,0]+=s*np.sqrt(.5-.5*pan)
    tr[idx,1]+=s*np.sqrt(.5+.5*pan)
def kick(b,vel=1):
    t=ts(.43)
    sig=sine(51*t+2.5*(1-np.exp(-40*t))+0.48*(1-np.exp(-380*t)))*np.exp(-10*t)
    sig+=.17*noise(t)*np.exp(-330*t)
    put(drums,b,.78*vel*soft(1.43*sig)*fade(t,.0006,.04))
def clap(b,vel=1):
    t=ts(.39)
    x=noise(t);a=filt(x,[950,9200],'band')*.61+filt(x,[500,1500],'band')*.83
    a*=np.exp(-15*t)+.6*np.exp(-215*(t%.012))*(t<.036)
    body=(sine(184*t+.73*(1-np.exp(-90*t)))+.32*sine(315*t))*np.exp(-22*t)
    x=.54*a+.29*body
    put(drums,b,soft(1.52*x)*fade(t,.0004,.08)*vel)
    for s in (-1,1):
        t=ts(.31);q=filt(noise(t),[1200,5500],'band')*np.exp(-6*t)
        put(air,b+.045,.13*vel*q*fade(t,.016,.026),.91*s)
def hat(b,vel,openhat=False):
    t=ts(.27 if openhat else .089)
    x=filt(noise(t),[6800,13200],'band',3)
    x+=.18*(sine(t*8620)+sine(t*9270))
    put(drums,b,vel*.117*x*np.exp(-(14 if openhat else 54)*t)*fade(t,.001,.018),.34*np.sin(b*2.7))
def low(b,n,d,v):
    t=ts(d*B/S);p=hz(n)*t+.05*(1-np.exp(-t*40))
    raw=.52*saw(p)+.24*saw(p*2.006)+.25*np.sign(sine(p*1.001))+.53*sine(p-.23)
    x=.51*sine(p-.22)+.57*filt(raw,320)+.27*filt(raw,1260)*np.exp(-20*t)
    put(bass,b,.48*v*soft(1.34*x)*fade(t,.003,.03)*np.exp(-1.75*t))
def chord(b,notes,dur):
    t=ts((dur+.71)*B/S)
    vol=fade(t,.24,.43)*(.63+.37*np.exp(-t*1.1))
    for j,n in enumerate(notes):
        for k in (-1,1):
            p=hz(n)*t*(1+k*.0032)+.01*sine(t*2.3+j)+rng.random()
            s=.38*saw(p)+.42*sine(p-.09)+.25*saw(p*.502)
            y=filt(s,1630-100*j)
            put(pad,b-.075,.106*vol*y,(.68*k+.17*np.cos(j)))
def bell(b,n,v):
    t=ts(.344);p=t*hz(n)
    s=sine(p+.115*np.exp(-17*t)*sine(2*p))+.17*np.sign(sine(p))
    put(arp,b,v*.099*filt(s,3400)*fade(t,.003,.062)*np.exp(-9*t),.56*np.sin(3.4*b))
def melody(b,n,d,v=.9,slide=0):
    t=ts((d+.12)*B/S);p=hz(n)*(t+(.026*(2.**(slide/12)-1))*(1-np.exp(-t/.026)))+.042*sine(5.1*t)*np.minimum(t/.32,1)
    raw=(.31*saw(p)+.21*saw(p*1.004+.02)+.26*np.sign(sine(p)-.19*sine(.88*t))-.44*sine(p+.01))
    s=filt(raw,3000, o=3)*(.62+.38*np.exp(-5*t))+.12*sine(.5*p)
    put(lead,b,v*.35*soft(1.4*s)*fade(t,.011,.06),-.09)
def sweep(b,d):
    t=ts(d*B/S);p=t/t[-1]
    sig=filt(noise(t),[380,7300],'band')*p**3
    put(air,b,.17*sig*fade(t,.01,.02),-.1)
def wash(b):
    t=ts(1.43)
    put(air,b,.15*filt(noise(t),[4500,11100],'band')*fade(t,.002,.12)*np.exp(-3.55*t),.31)
notes=[(30,[54,57,61,68]),(26,[50,57,61,66]),(33,[52,57,61,71]),(28,[52,56,59,66]),(30,[54,57,61,68]),(26,[50,57,61,66]),(28,[52,59,64,68]),(30,[54,57,61,66])]
for i,(base,ns) in enumerate(notes):
    b=4*i
    chord(b,ns,4)
    for j in range(4):
        if b+j!=31:kick(b+j,1 if j%2==0 else .88)
        if j%2:clap(b+j,.92 if b+j<31 else .68)
        if b+j>=31:continue
        hat(b+j,.42)
        hat(b+j+.5,.79,j%2==0)
        if i>=2:hat(b+j+.26,.27);hat(b+j+.76,.32)
    for k in range(16):
        if b+.25*k>=31: continue
        if k%4==0 and i<2:continue
        if i in (3,7) and k in (10,11,12):continue
        a=(0,2,1,3,2,0,3,1)[k%8]
        bell(b+.25*k,ns[a]+12,(.95 if k%2==0 else .59)*(.67 if i<2 else .92))
    for u,n,d,v in [(0,0,.45,.92),(.5,0,.33,1),(.87,12,.19,.48),(1.27,0,.37,.95),(1.75,12,.20,.78),(2,0,.43,.9),(2.5,0,.4,1),(3,7,.24,.61),(3.25,12,.19,.65),(3.5,0,.36,.90)]:
        if b+u<31: low(b+u,base+n,d,v)
for t in (0,8,16,24):wash(t)
for t in (7,15,23):sweep(t,1)
for t in (7.78,15.52,15.78,23.78,30.74):clap(t,.43)
# A plucked square-wave answering phrase in the first four bars.
for t,n,d,a in [(0,66,.66,0),(.78,69,.53,0),(1.5,73,1.29,-2),(3,71,.45,0),(3.52,69,.36,0),(4,66,1.42,0),(5.8,64,.38,0),(6.5,61,.86,0),
(8,64,.63,0),(8.77,69,.45,0),(9.5,73,1.27,-2),(11,76,.52,0),(11.78,73,.49,0),(12.51,71,1.21,2),(14.25,68,.5,0),(15,64,.7,0),
(16,66,.58,0),(16.78,69,.45,0),(17.5,73,.92,-2),(18.51,78,.5,0),(19.25,76,.43,0),(19.76,73,.4,0),(20.25,69,.86,0),(21.5,66,.69,0),(22.5,61,.72,0),(23.4,64,.4,0),
(24,68,.64,0),(24.78,71,.5,0),(25.5,76,1.14,-3),(27,73,.49,0),(27.5,71,.42,0),(28,69,1.24,2),(29.52,68,.44,0),(30,66,1.56,-1)]:melody(t,n,d,1 if t>=16 else .92,a)
def echo(x,k):
    y=x.copy()
    for i in range(1,5):
        shift=round(.75*B*i)
        y[:,i%2]+=np.roll(np.mean(x,axis=1),shift)*(k**i)
    return y
for s in (0,1):
    ir=ts(.8);comb=filt(noise(ir),[520,6200],"band")*np.exp(-ir*6)*fade(ir,.018,.05)
    comb=comb/np.linalg.norm(comb)
    fx=fftconvolve(lead[:,s]+.23*drums[:,s],comb)
    air[:,s]+=.19*fx[:N]
    air[:len(fx)-N,s]+=.19*fx[N:]
pump=1-.32*np.exp(-(np.arange(N)[:,None]%B)/4900)
mix=(echo(lead,.43)+1.14*echo(arp,.52)+1.1*pad+bass)*pump+drums+air
mix=filt(mix.T,32,'high').T
mix=soft(mix*1.4)*.904
env=np.minimum(np.arange(N)/170,1)*np.minimum(np.arange(N)[::-1]/3500,1)
mix*=env[:,None]
write('pulse.wav',S,(mix*32767).astype(np.int16))
