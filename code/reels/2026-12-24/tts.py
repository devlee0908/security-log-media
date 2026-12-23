import json,subprocess,urllib.request,pathlib
K=open('/root/.secrets/fish_key').read().strip();V=open('/root/.secrets/fish_reel_voice_id').read().strip()
# (tts text, caption, gap after)
U=[("결제 업체가 해킹돼서, 카드번호가 유출됐어요.","결제 업체가 해킹돼서\n카드번호가 유출됐어요",0.2),
("이름과 휴대폰 번호, 병원 환자 정보까지 나갔어요.","이름·휴대폰 번호\n병원 환자 정보까지",0.15),
("카드번호는 암호화돼 있었지만, 암호를 푸는 기능까지 실행됐어요.","암호화돼 있었지만\n암호 푸는 기능까지 실행됐어요",0.15),
("유효기간과 뒷면 번호는, 아직 유출 목록에 없어요.","유효기간·뒷면 번호(CVC)는\n아직 유출 목록에 없어요",0.15),
("오늘 카드 앱에서, 해외 결제부터 잠그세요.","오늘 카드 앱에서\n해외 결제부터 잠그세요",0.2),
("저장해 두고, 가족에게도 알려 주세요.","저장해 두고, 가족에게도 알려 주세요",0.4)]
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
