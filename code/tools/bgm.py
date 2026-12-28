"""BGM bank: `python tools/bgm.py <style> <dur> <twist> <out.wav> [key]`. twist = hook->body cut (riser + hit). No style may repeat within the last 4 reels (reuse_check)."""
import numpy as np,sys,wave
SR=44100;TAU=2*np.pi
MAJ,MIN,M7,m7,D7=[0,4,7],[0,3,7],[0,4,7,11],[0,3,7,10],[0,4,7,10]
# chords: (root midi, quality) per bar | drums: 16-step strings k/s/h | lead: 16-step chord-tone index (- rest) | bass: 16-step 1=root 5=fifth 8=octave
S={
'lofi':   dict(bpm=78,swing=.18,ch=[(50,m7),(55,D7),(48,M7),(57,m7)],k='x......x..x.....',s='....x.......x...',h='x.x.x.x.x.x.x.x.',b='1......5..1.....',l='3-..2...1..2....',lt='ep',pad=.10,dr='soft'),
'funk':   dict(bpm=104,swing=.06,ch=[(52,m7),(52,m7),(57,D7),(55,D7)],k='x..x..x...x..x..',s='....x..x.x..x...',h='x.xxx.xxx.xxx.xx',b='1..1.8.1..5.8.1.',l='..2.3..2..1.3...',lt='clav',pad=.0,dr='tight'),
'tension':dict(bpm=92,swing=0,ch=[(48,MIN),(44,MAJ),(41,MIN),(43,MAJ)],k='x.........x.....',s='............x...',h='..x...x...x...x.',b='1.1.1.1.1.1.1.1.',l='0...1...2...1...',lt='bell',pad=.13,dr='deep'),
'house':  dict(bpm=124,swing=0,ch=[(53,m7),(56,M7),(51,MAJ),(58,m7)],k='x...x...x...x...',s='....x.......x...',h='..x...x...x...x.',b='..1...1..1..1.8.',l='x..x..x...x..x..',lt='stab',pad=.05,dr='tight'),
'chip':   dict(bpm=138,swing=0,ch=[(60,MAJ),(67,MAJ),(57,MIN),(65,MAJ)],k='x...x...x...x.x.',s='....x.......x...',h='x.x.x.x.x.x.x.x.',b='1.8.1.8.1.8.1.8.',l='0121012201210212',lt='chip',pad=.0,dr='chip'),
'marimba':dict(bpm=100,swing=.10,ch=[(55,MAJ),(52,MIN),(48,MAJ),(50,MAJ)],k='x.....x.x.......',s='....x.......x..x',h='x..xx..xx..xx..x',b='1.....5.1...5...',l='0.2.1.2.0.21.2.1',lt='marimba',pad=.04,dr='clap'),
}
hz=lambda m:440*2**((m-69)/12)
def tone(t,f,kind):
    s=np.sin
    if kind=='ep':return (s(TAU*f*t+.9*np.exp(-t*4)*s(TAU*f*2*t)))*np.exp(-t*2.2)*(1+.12*s(TAU*5*t))
    if kind=='clav':return np.tanh(3*sum(s(TAU*f*k*t)/k for k in range(1,8)))*np.exp(-t*13)*.6
    if kind=='bell':return (s(TAU*f*t)+.5*s(TAU*f*2.76*t)*np.exp(-t*5)+.25*s(TAU*f*5.4*t)*np.exp(-t*9))*np.exp(-t*2.6)
    if kind=='stab':return sum(s(TAU*f*k*t)/k for k in range(1,6))*np.exp(-t*8)*.6
    if kind=='chip':return np.sign(s(TAU*f*t))*np.exp(-t*9)*.45
    return (s(TAU*f*t)+.35*s(TAU*f*3.93*t)*np.exp(-t*22))*np.exp(-t*8)   # marimba
def make(style,dur,twist,key=0,seed=1):
    c=S[style];rng=np.random.default_rng(seed);N=int(SR*dur);x=np.zeros((N,2));st=60/c['bpm']/4
    def add(sig,t0,g=1.,pan=.5):
        i=int(t0*SR);j=min(N,i+len(sig))
        if 0<=i<j:s=sig[:j-i]*g;x[i:j,0]+=s*np.sqrt(1-pan)*1.414;x[i:j,1]+=s*np.sqrt(pan)*1.414
    T=lambda d:np.arange(int(d*SR))/SR
    noise=lambda d,k:rng.standard_normal(int(d*SR))*np.exp(-T(d)*k)
    hp=lambda s:np.diff(s,prepend=0)
    kt=T(.3);kick={'soft':np.sin(TAU*(46*kt+3*(1-np.exp(-kt*28))))*np.exp(-kt*11)*.8,'tight':np.sin(TAU*(52*kt+4*(1-np.exp(-kt*40))))*np.exp(-kt*15),'deep':np.sin(TAU*(38*kt+3*(1-np.exp(-kt*20))))*np.exp(-kt*7)*1.1,'chip':np.sign(np.sin(TAU*(60*kt+5*(1-np.exp(-kt*30)))))*np.exp(-kt*22)*.5,'clap':np.sin(TAU*(50*kt+3*(1-np.exp(-kt*35))))*np.exp(-kt*14)*.85}[c['dr']]
    sn={'soft':noise(.18,24)*.28,'tight':noise(.16,26)*.42+np.sin(TAU*190*T(.16))*np.exp(-T(.16)*30)*.4,'deep':noise(.5,9)*.3,'chip':noise(.1,34)*.35,'clap':(noise(.16,30)+np.roll(noise(.16,40),500))*.32}[c['dr']]
    hat=hp(noise(.05,95))*{'soft':.10,'tight':.17,'deep':.08,'chip':.10,'clap':.12}[c['dr']]
    bars=int(dur/(16*st))+1
    for bar in range(bars):
        root,q=c['ch'][bar%4];root+=key;b0=bar*16*st;low=root-12 if root-12>=33 else root
        while low>50:low-=12
        if c['pad']:
            t=T(16*st);e=np.minimum(1,t/.25)*np.minimum(1,(16*st-t)/.25)
            for k,m in enumerate(q):add(sum(np.sin(TAU*hz(root+m)*t*d) for d in(.997,1,1.003))*e/3,b0,c['pad'],.3+.13*k)
        for i in range(16):
            tt=b0+i*st+(c['swing']*st*2 if i%2 else 0)
            intro=tt<twist-.02  # hook: no drums except hats, so the hit lands
            if c['k'][i]=='x' and not intro:add(kick,tt,.55)
            if c['s'][i]=='x' and not intro:add(sn,tt,.6)
            if c['h'][i]=='x':add(hat,tt,.9,.62)
            if c['b'][i] in '158':
                f=hz(low+{'1':0,'5':7,'8':12}[c['b'][i]]);t=T(min(.45,st*2.6));add((np.sin(TAU*f*t)+.3*np.sin(TAU*2*f*t))*np.minimum(1,t/.006)*np.exp(-t*5),tt,.30)
            l=c['l'][i]
            if l=='x':
                t=T(.28);[add(tone(t,hz(root+12+m),c['lt']),tt,.085,.35+.1*k) for k,m in enumerate(q)]
            elif l.isdigit():
                n=int(l);m=q[n%len(q)]+12*(n//len(q));up=12 if root+m<66 else 0;t=T(1.0 if c['lt'] in('ep','bell') else .35);add(tone(t,hz(root+m+12+(up if c['lt']!='chip' else 0)),c['lt']),tt,.15,.3+.4*(i%2))
    r=T(min(1.4,twist));u=r/r[-1];add((rng.standard_normal(len(r))*.35+np.sin(TAU*(180+520*u)*r))*u**2,twist-r[-1],.12)
    h=T(1.3);add((np.sin(TAU*44*h)+.4*rng.standard_normal(len(h))*np.exp(-h*9))*np.exp(-h*3),twist,.45)
    t=np.arange(N)/SR;x*=np.minimum(1,(dur-t)/1.2)[:,None]
    return x/np.abs(x).max()*.89
if __name__=='__main__':
    st,d,tw,out=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),sys.argv[4];x=make(st,d,tw,int(sys.argv[5]) if len(sys.argv)>5 else 0)
    with wave.open(out,'wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*32767).astype('<i2').tobytes())
