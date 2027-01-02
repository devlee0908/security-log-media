"""Per sentence: 3 takes, keep the one whose pace and pitch sit closest to the rest; soft tails kept (no hard trim), static gain only. Writes voice.wav + caps.json"""
import json,subprocess,urllib.request,pathlib,re,sys,wave,numpy as np
K=open('/root/.secrets/fish_key').read().strip();V=open('/root/.secrets/fish_reel_voice_id').read().strip()
U=[("에이아이 비서가 회사 기밀을 밖으로 넘겼어요.","AI 비서가 회사 기밀을\n밖으로 넘겼어요"),
("시작은 열어 보지도 않은 메일 한 통이었어요.","시작은 [열어 보지도 않은]\n메일 한 통이었어요"),
("그 안에 에이아이한테 내리는 지시가 숨어 있었죠.","그 안에 [AI한테 내리는 지시]가\n숨어 있었죠"),
("회의 정리를 부탁받은 코파일럿이 그 메일까지 읽고, 그대로 따른 거예요.","회의 정리를 부탁받은 Copilot이\n그 메일까지 읽고 [그대로 따른 거예요]"),
("다행히 보안 업체의 실험이었고, 구멍 세 개는 모두 막혔어요.","다행히 보안 업체의 실험이었고\n구멍 3개는 [모두 막혔어요]"),
("에이아이에 메일을 연결했다면 꼭 필요한 권한만 남기세요.","AI에 메일을 연결했다면\n[꼭 필요한 권한만] 남기세요"),
("내 에이아이는 지금 뭘 읽고 있을까요?","내 AI는 지금\n뭘 읽고 있을까요?")]

SR=44100;h=441;GAP=.16
def take(i,n,t):
    f=pathlib.Path(f'u{i}_{n}.wav')
    if not f.exists():
        req=urllib.request.Request('https://api.fish.audio/v1/tts',json.dumps({"text":t,"reference_id":V,"format":"wav","temperature":.6,"top_p":.7}).encode(),{"Authorization":"Bearer "+K,"model":"s2.1-pro-free","Content-Type":"application/json"})
        f.write_bytes(urllib.request.urlopen(req,timeout=180).read())
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',str(f),'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True,check=True).stdout,np.float32).copy()
    e=np.array([np.sqrt((x[k:k+h]**2).mean()) for k in range(0,len(x)-h,h)]);p=np.percentile(e,90);on=np.where(e>p*.02)[0];a=max(0,on[0]-2)*h;b=min(len(x),(on[-1]+9)*h)
    x=x[a:b]*(.1/np.sqrt(np.mean(x[on[0]*h:on[-1]*h]**2)));x[:220]*=np.linspace(0,1,220);x[-2600:]*=np.linspace(1,0,2600)**1.5
    f0=[]
    for k in range(0,len(x)-2048,1024):
        w=x[k:k+2048]
        if np.sqrt((w**2).mean())<.05:continue
        r=np.correlate(w,w,'full')[2047:];lo,hi=SR//420,SR//130;q=lo+int(r[lo:hi].argmax())
        if r[q]>.5*r[0]:f0.append(SR/q)
    run=best=0
    for v in (e[on[0]:on[-1]]<p*.06):run=run+1 if v else 0;best=max(best,run)
    return x,len(re.sub(r'\W','',t))/(len(x)/SR),float(np.median(f0)),best/100
C=[[take(i,n,u[0]) for n in range(3)] for i,u in enumerate(U)]
mr=np.median([c[1] for r in C for c in r]);mf=np.median([c[2] for r in C for c in r]);out=[];caps=[];t=0
for i,r in enumerate(C):
    sc=[abs(c[1]/mr-1)*1.5+abs(c[2]/mf-1)*2+max(0,c[3]-.25)*2 for c in r];n=int(np.argmin(sc));x=r[n][0];d=len(x)/SR
    print(i,'take',n,[f'{c[1]:.1f}음절 {c[2]:.0f}Hz 쉼{c[3]:.2f}' for c in r],round(t,2),round(t+d,2))
    caps.append({"t0":round(t,2),"t1":round(t+d,2),"text":U[i][1]});out+=[x,np.zeros(int(GAP*SR),np.float32)];t+=d+GAP
x=np.concatenate(out+[np.zeros(int(.25*SR),np.float32)]);x=np.clip(x/np.abs(x).max()*.85,-1,1)
json.dump(caps,open('caps.json','w'),ensure_ascii=False,indent=0)
with wave.open('voice.wav','wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*32767).astype('<i2').tobytes())
print('total',len(x)/SR)
