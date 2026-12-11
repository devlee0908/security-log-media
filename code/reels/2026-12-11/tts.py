import json,subprocess,urllib.request,pathlib
K=open('/root/.secrets/fish_key').read().strip();V=open('/root/.secrets/fish_reel_voice_id').read().strip()
# (tts text, caption, gap after)
U=[("인증번호 하나 넣었을 뿐인데, 내 카드가 남의 폰에 들어갔어요.","인증번호 하나 넣었을 뿐인데\n내 카드가 남의 폰에 들어갔어요.",0.3),
("미납 통행료나 택배 사이트인 척, 카드번호와 인증번호를 받아 가고요,","미납 통행료·택배 사이트인 척\n카드번호와 인증번호를 받아 가고요,",0.15),
("그 번호로, 사기범 폰 지갑에 내 카드를 등록해요.","그 번호로 사기범 폰 지갑에\n내 카드를 등록해요.",0.35),
("그러면 공범이 다른 곳 매장에서, 폰만 대고 결제하는 거죠.","공범이 다른 곳 매장에서\n폰만 대고 결제하는 거죠.",0.35),
("인증번호는, 어떤 링크에도 넣지 마시고요,","① 인증번호는\n어떤 링크에도 넣지 않기",0.15),
("새 기기 등록 알림이 오면, 바로 카드사에 신고하세요.","② '새 기기 등록' 알림이 오면\n바로 카드사에 신고",0.35),
("문자 링크에 인증번호 넣어 본 적 있나요? 있다, 없다로 답해 주세요.","문자 링크에 인증번호 넣어 본 적 있나요?\n있다 / 없다로 답해 주세요 👇",0.7)]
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
