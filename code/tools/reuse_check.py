"""Design-repetition gate (STYLE.md 'v2 반복 금지'). Usage: python tools/reuse_check.py <posts/X.json | reels/D/reel.json>
Fails (exit 1) when the new post: reuses an anim from any earlier post, repeats an archetype inside itself,
uses an anim with no archetype in tools/archetypes.json, or uses an archetype that already appeared in each of the last 3 posts."""
import json,glob,re,sys,collections
ALLOW={'weekcase'}  # brand frame approved by the user (WEEKLY)
arch=json.load(open('tools/archetypes.json'))
def anims(f):
    d=json.load(open(f));sl=d.get('slides') or d['data']['scenes'];return [s['anim'] for s in sl if s.get('anim')]
def date(f):return re.search(r'2026-\d\d-\d\d',f).group()
target=sys.argv[1];td=date(target)
hist=sorted([f for f in glob.glob('posts/2026-*.json')+glob.glob('reels/2026-*/reel.json') if date(f)<=td and f!=target],key=date)
used=collections.defaultdict(list)
for f in hist:
    for a in anims(f):used[a].append(date(f))
new=anims(target);errs=[]
for a in new:
    if a not in arch:errs.append(f'{a}: archetype 미등록 -> tools/archetypes.json 에 추가')
    if a in used and a not in ALLOW:errs.append(f'{a}: 이전 게시물에서 사용함 {used[a][-3:]} -> 새 장면으로')
c=collections.Counter(arch.get(a) for a in new if a not in ALLOW)
errs+=[f'archetype "{k}" 이 게시물 안에서 {v}회 -> 1회만' for k,v in c.items() if k and v>1]
last3=[set(arch.get(a) for a in anims(f)) for f in hist[-3:]]
for k in c:
    if k and len(last3)==3 and all(k in s for s in last3):errs.append(f'archetype "{k}" 최근 3개 게시물 연속 사용 -> 다른 형식으로')
# cover gate (12/22): bg / layout / mascot pose must differ from each of the last 3 covers ('none' mascot may repeat)
CV=json.load(open('tools/covers.json'));cur=CV.get(td)
if not cur:errs.append(f'표지 미등록 -> tools/covers.json 에 {td} 추가')
else:
    for k in sorted(x for x in CV if x<td)[-3:]:
        errs+=[f'표지 {a} "{cur[a]}" 이 {k} 와 같음 -> 변경' for a in ('bg','layout','mascot') if cur[a]==CV[k][a]!='none']
# BGM gate (12/28): reel must name a tools/bgm.py style not used in the previous 3 reels
if target.startswith('reels/'):
    b=json.load(open(target))['data'].get('bgm');prev=[json.load(open(f))['data'].get('bgm','old') for f in hist if f.startswith('reels/')][-3:]
    if not b:errs.append('bgm 스타일 미지정 -> data.bgm')
    elif b in prev:errs.append(f'bgm "{b}" 최근 릴스 {prev} 에서 사용 -> 다른 스타일')
print('\n'.join(errs) if errs else 'OK: 반복 없음');sys.exit(1 if errs else 0)
