import json,subprocess,urllib.request,pathlib
K=open('/root/.secrets/fish_key').read().strip();V=open('/root/.secrets/fish_reel_voice_id').read().strip()
# (tts text, caption, gap after)
U=[("에이아이 비서가, 회사 기밀을 밖으로 넘겼어요!","AI 비서가 회사 기밀을\n밖으로 넘겼어요",0.2),
("시작은, 열어 보지도 않은 메일 한 통.","시작은 [열어 보지도 않은]\n메일 한 통",0.15),
("그 안에, 에이아이에게 내리는 지시가 숨어 있었어요.","그 안에 [AI에게 내리는 지시]가\n숨어 있었어요",0.15),
("회의 정리를 부탁받은 코파일럿이, 그 메일까지 읽고 그대로 따른 거예요.","회의 정리를 부탁받은 Copilot이\n그 메일까지 읽고 [그대로 따랐어요]",0.2),
("다행히 보안 업체의 실험이었고, 구멍 세 개는 모두 막혔어요.","다행히 보안 업체의 실험이었고\n구멍 3개는 [모두 막혔어요]",0.15),
("에이아이에 메일을 연결했다면, 꼭 필요한 권한만 남기세요.","AI에 메일을 연결했다면\n[꼭 필요한 권한만] 남기세요",0.15),
("내 에이아이는, 지금 뭘 읽고 있을까요?","내 AI는 지금\n뭘 읽고 있을까요?",0.5)]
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
