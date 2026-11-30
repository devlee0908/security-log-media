import json,subprocess,urllib.request,pathlib
K=open('/root/.secrets/fish_key').read().strip();V=open('/root/.secrets/fish_reel_voice_id').read().strip()
# (tts text, caption, gap after)
U=[("등기 기다리던 중이었다면, 이 문자 조심하세요.","등기 기다리던 중이었다면\n이 문자 조심하세요.",0.3),
("인터넷우체국이 해킹돼, 배달 중이던 등기의 이름, 주소, 전화번호가 새어 나갔어요.","인터넷우체국 해킹, 배달 중이던 등기의\n이름·주소·전화번호가 새어 나갔어요.",0.3),
("하루치만 십일만 명이 넘어요. 다나와도 같은 날 뚫렸고요.","하루치만 11만 명이 넘어요.\n다나와도 같은 날 뚫렸고요.",0.35),
("진짜 내 등기 정보로, 재배송 문자가 오면 속기 쉬워요.","진짜 내 등기 정보로 '재배송' 문자가 오면\n속기 쉬워요.",0.35),
("배송 문자 링크는 누르지 말고, 우체국 앱에서 직접 조회하세요.","① 배송 문자 링크 대신\n우체국 앱에서 직접 조회",0.12),
("다나와라며 오는 전화나 문자도 의심하시고요.","② '다나와입니다' 전화·문자도 의심",0.3),
("요즘 이상한 배송 문자 받은 적 있나요? 댓글로 알려 주세요.","요즘 이상한 배송 문자 받은 적 있나요?\n댓글로 알려 주세요 👇",0.7)]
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
