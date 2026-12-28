import json,subprocess,urllib.request,pathlib
K=open('/root/.secrets/fish_key').read().strip();V=open('/root/.secrets/fish_reel_voice_id').read().strip()
# (tts text, caption, gap after)
U=[("제미나이는, 기록을 꺼도 대화가 두 달 남아요.","Gemini는 기록을 꺼도\n대화가 2개월 남아요",0.2),
("원래 칠십이 시간이었는데, 지난달에 늘어났어요.","원래 72시간이었는데\n지난달에 늘어났어요",0.15),
("대신 기록은 남기고, 에이아이 학습만 끌 수 있게 됐어요.","대신 기록은 남기고\nAI 학습만 끌 수 있게 됐어요",0.15),
("설정에서 제미나이 기록에 들어가, 채팅 콘텐츠 체크를 푸세요.","설정 › Gemini 기록에서\n'채팅 콘텐츠' 체크 풀기",0.15),
("임시 채팅도 두 달 남으니, 회사 기밀은 넣지 마세요.","임시 채팅도 2개월 남아요\n회사 기밀은 넣지 않기",0.2),
("저장하고, 지금 확인해 보세요.","저장하고, 지금 확인해 보세요",0.4)]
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
