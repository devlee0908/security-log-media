"""Add earshot sound effects to a reel's mix. Usage: python tools/sfx.py reels/D   (needs voice.wav, bgm.wav, sfx.json)
sfx.json: [{"t":13.65,"want":"rubber stamp thud","gain":0.6,"at":"peak"|"start"(default)}]  -> writes sfx.wav + mix.m4a
earshot is installed from https://github.com/Leonxlnx/earshot (NOT PyPI: same name, other project)."""
import json,subprocess,sys,os,hashlib,re,numpy as np,wave
E=os.environ.get('EARSHOT','/home/claude/earshot/v/bin/earshot');SR=48000
D=sys.argv[1].rstrip('/');RD=json.load(open(f'{D}/reel.json'))['data'];dur=RD['dur'];BG=RD.get('bgm_gain',.55);os.makedirs(f'{D}/sfx',exist_ok=True)
def pcm(p):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2)
x=np.zeros((int(dur*SR),2),np.float32)
for c in json.load(open(f'{D}/sfx.json')):
    f=f"{D}/sfx/{hashlib.md5((c['want']+str(c.get('args'))).encode()).hexdigest()[:8]}.wav"
    if not os.path.exists(f):
        r=subprocess.run([E,'make',c['want'],'-o',f,*c.get('args',[])],capture_output=True,text=True)
        print(c['want'],'->',re.sub(r'\s+',' ',(r.stdout+r.stderr))[:230]);r.check_returncode()
    s=pcm(f);pk=np.abs(s).max();assert pk>1e-3,f'silent: {c["want"]}'
    s=s/pk*c.get('gain',.5);a=np.abs(s).max(1);lead=int(a.argmax()) if c.get('at')=='peak' else int((a>a.max()*.1).argmax())
    i=int(c['t']*SR)-lead
    if i<0:s,i=s[-i:],0
    n=min(len(s),len(x)-i);x[i:i+n]+=s[:n]
    print(f"{c['t']:6.2f}s {len(s)/SR:.2f}s {c['want']}")
x=np.clip(x,-1,1)
with wave.open(f'{D}/sfx.wav','wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*32767).astype('<i2').tobytes())
subprocess.run(['ffmpeg','-y','-v','error','-i',f'{D}/voice.wav','-i',f'{D}/bgm.wav','-i',f'{D}/sfx.wav','-filter_complex',
 f'[1]volume={BG}[b];[b][0]sidechaincompress=threshold=0.05:ratio=6:attack=20:release=300[bd];[bd][0][2]amix=inputs=3:duration=longest:normalize=0,loudnorm=I=-14:TP=-2.5,alimiter=limit=0.76:level=disabled','-t',str(dur),'-c:a','aac','-b:a','192k',f'{D}/mix.m4a'],check=True)
