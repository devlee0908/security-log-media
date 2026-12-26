import json,subprocess,urllib.request,pathlib
K=open('/root/.secrets/fish_key').read().strip();V=open('/root/.secrets/fish_reel_voice_id').read().strip()
# (tts text, caption, gap after)
U=[("사진만 지우고 판 휴대폰, 사진이 남아 있을 수 있어요.","사진만 지우고 판 휴대폰\n사진이 남아 있을 수 있어요",0.2),
("지운 사진은, 휴지통에 한동안 그대로 있거든요.","지운 사진은 휴지통에\n한동안 그대로 있어요",0.15),
("팔기 전에, 은행 앱과 인증 앱부터 새 폰으로 옮기세요.","팔기 전에 은행·인증 앱부터\n새 폰으로 옮기기",0.15),
("그다음 계정을 로그아웃하고, 전체 초기화하세요.","계정 로그아웃하고\n전체 초기화하기",0.15),
("업체에 팔 땐, 삭제 확인서도 받으세요.","업체에 팔 땐\n삭제 확인서도 받기",0.2),
("저장해 두고, 폰 바꿀 때 꺼내 보세요.","저장해 두고, 폰 바꿀 때 꺼내 보세요",0.4)]
caps=[];t=0;parts=[]
for i,(tt,cap,gap) in enumerate(U):
    f=pathlib.Path(f'u{i:02d}.wav')
    if not f.exists():
        req=urllib.request.Request('https://api.fish.audio/v1/tts',json.dumps({"text":tt,"reference_id":V,"format":"wav"}).encode(),{"Authorization":"Bearer "+K,"model":"s2.1-pro-free","Content-Type":"application/json"})
        f.write_bytes(urllib.request.urlopen(req,timeout=120).read())
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',str(f),'-af','silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,aresample=44100','-ac','1',f't{i:02d}.wav'],check=True)
    d=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f't{i:02d}.wav']))
    caps.append({"t0":round(t,2),"t1":round(t+d,2),"text":cap});t+=d+gap
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','lavfi','-i',f'anullsrc=r=44100:cl=mono','-t',str(gap),f'g{i:02d}.wav'],check=True)
    parts+= [f't{i:02d}.wav',f'g{i:02d}.wav']
open('list.txt','w').write(''.join(f"file '{p}'\n" for p in parts))
subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i','list.txt','-af','loudnorm=I=-14:TP=-1.5','-ar','44100','voice.wav'],check=True)
json.dump(caps,open('caps.json','w'),ensure_ascii=False,indent=0)
for c in caps:print(c['t0'],c['t1'],c['text'].replace('\n',' / '))
print('total',round(t,2))
