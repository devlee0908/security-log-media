// Shared cast + helpers for full-screen 3D reels (STYLE.md "3D 이야기 릴스"). Every pose is a pure function of t.
import * as T from 'three';import {RoundedBoxGeometry as R} from 'a/geometries/RoundedBoxGeometry.js';import {RoomEnvironment} from 'a/environments/RoomEnvironment.js';
export {T,R};
export const cl=x=>Math.max(0,Math.min(1,x)),k=(t,a,b)=>cl((t-a)/(b-a));
export const sm=(t,a,b)=>{const x=k(t,a,b);return x*x*(3-2*x)},out=(t,a,b)=>1-Math.pow(1-k(t,a,b),3),inn=(t,a,b)=>Math.pow(k(t,a,b),2.4);
export const back=(t,a,b)=>{const x=k(t,a,b)-1;return x<=-1?0:1+2.4*x*x*x+1.4*x*x};
export const hop=(t,a,b)=>{const x=k(t,a,b);return 4*x*(1-x)},mix=(a,b,x)=>a+(b-a)*x;
export const kick=(t,a,f=26,d=7)=>t<a?0:Math.sin((t-a)*f)*Math.exp(-(t-a)*d);
export const mat=(c,ro=.55,me=0,o={})=>new T.MeshPhysicalMaterial({color:c,roughness:ro,metalness:me,clearcoat:ro<.4?.7:.1,envMapIntensity:.45,...o});
export const add=(g,m,x,y,z,p,sh=true)=>{const o=new T.Mesh(g,m);o.position.set(x,y,z);o.castShadow=o.receiveShadow=sh;p.add(o);return o};
export const grp=(p,x=0,y=0,z=0)=>{const g=new T.Group();g.position.set(x,y,z);p.add(g);return g};
const sph=(r,a=36,b=28)=>new T.SphereGeometry(r,a,b);
export function tex(w,h,draw){const c=document.createElement('canvas');c.width=w;c.height=h;draw(c.getContext('2d'),w,h);const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;return t}
export const txt=(x,s,px,cx,cy,col,w=800)=>{x.font=`${w} ${px}px Pretendard`;x.fillStyle=col;x.textAlign='center';x.textBaseline='middle';x.fillText(s,cx,cy)};
export function stage(W,H,bg){
 const r=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});r.setSize(W,H);r.shadowMap.enabled=true;r.shadowMap.type=T.PCFSoftShadowMap;r.localClippingEnabled=true;
 const s=new T.Scene();s.background=new T.Color(bg);s.environment=new T.PMREMGenerator(r).fromScene(new RoomEnvironment(),.04).texture;
 const l=new T.DirectionalLight('#fff4e4',2.3);l.position.set(-4,9,10);l.castShadow=true;l.shadow.mapSize.set(1536,1536);l.shadow.radius=5;Object.assign(l.shadow.camera,{left:-7,right:7,top:8,bottom:-4,far:40});l.shadow.bias=-.0006;l.shadow.normalBias=.02;s.add(l);
 const cam=new T.PerspectiveCamera(30,W/H,.1,100);cam.setViewOffset(W,H,0,140,W,H);return{r,s,cam,l}}
export function panda(p){
 const o=mat('#E8753F',.75),d=mat('#8C4034',.75),c=mat('#FFF6EC',.7),b=mat('#33353D',.3),nv=mat('#3C5488',.6),g=grp(p),sq=grp(g);
 const body=add(sph(.82),o,0,1.05,0,sq);body.scale.set(1,1.12,.86);const be=add(sph(.58),mat('#EE9468',.8),0,.98,.27,sq);be.scale.set(1,1.1,.85);
 const head=grp(sq,0,2.02,.05),h=grp(head,0,.72,0);const sk=add(sph(1.06,56,44),mat('#fff',.75,0,{map:tex(16,512,(x,w,h)=>{const g=x.createLinearGradient(0,0,0,h);g.addColorStop(0,'#E8753F');g.addColorStop(.52,'#E06C3A');g.addColorStop(.62,'#C95A38');g.addColorStop(1,'#B94E33');x.fillStyle=g;x.fillRect(0,0,w,h)})}),0,0,0,h);sk.scale.set(1.14,.94,.92);
 [-1,1].forEach(q=>{const e=grp(h,q*.82,.74,-.05);e.rotation.z=-q*.5;const ea=add(sph(.4),c,0,.14,0,e);ea.scale.set(.95,1.2,.42);const ie=add(sph(.27),mat('#A8574A',.8),0,.14,.1,e);ie.scale.set(.9,1.25,.4);
  const ck=add(sph(.36),c,q*.86,-.17,.52,h);ck.scale.set(.62,1.12,.5);ck.rotation.set(0,q*.75,q*.18)});
 const eyes=[-.4,.4].map(x=>{const e=grp(h,x,.03,.88);add(sph(.155),b,0,0,0,e).scale.z=.55;add(sph(.045,12,10),new T.MeshBasicMaterial({color:'#fff'}),.05,.06,.085,e,false);return e});
 const brows=[-.34,.34].map(x=>{const e=add(sph(.105),c,x,.4,.87,h);e.scale.set(1.2,.72,.5);return e});
 const sn=add(sph(.35),c,0,-.24,.86,h);sn.scale.set(1.08,.86,.62);const no=add(sph(.13),b,0,-.1,1.08,h);no.scale.set(1.15,.8,.7);
 const mo=grp(h,0,-.27,1.07);[-1,1].forEach(q=>{const a=add(new T.TorusGeometry(.075,.018,8,18,Math.PI),b,q*.072,0,0,mo,false);a.rotation.z=Math.PI});const oh=add(sph(.11),mat('#6E1F25',.5),0,-.34,1.05,h,false);oh.scale.set(.8,0.01,.4);
 const arm=q=>{const a=grp(sq,q*.68,1.5,.12);add(new T.CapsuleGeometry(.235,.42,8,20),o,0,-.3,0,a);add(sph(.27),d,0,-.68,.03,a);a.rotation.z=q*.28;return a};
 const leg=q=>{const a=grp(g,q*.4,.42,.05);add(new T.CapsuleGeometry(.28,.14,8,20),d,0,-.1,0,a);const f=add(sph(.33),d,0,-.25,.13,a);f.scale.set(.95,.58,1.2);return a};
 const ta=grp(sq,-.35,.6,-.6);ta.rotation.set(-.5,0,1.05);for(let i=0;i<6;i++)add(sph(.34-.012*i*i*.5),i%2?d:mat('#F0A06A',.8),0,.18+i*.26,0,ta);
 const bp=add(new R(1.05,1.15,.5,6,.2),nv,0,1.28,-.78,sq);[-1,1].forEach(q=>{const st=add(new T.TorusGeometry(.5,.085,10,26,Math.PI*1.05),nv,q*.47,1.27,.02,sq);st.rotation.set(0,Math.PI/2,0);st.scale.set(1.45,1.0,.9);st.rotation.z=0});
 const o2={g,sq,head,eyes,brows,oh,mo,aL:arm(-1),aR:arm(1),lL:leg(-1),lR:leg(1),ta};
 // pose(t,{look,nod,tilt,shock,walk,aL:[x,z],aR:[x,z],sleepy})
 o2.pose=(t,q={})=>{const w=q.walk||0,ph=t*11,sh=q.shock||0;sq.position.y=Math.abs(Math.sin(ph))*.1*w;const br=1+.014*Math.sin(t*4.2);sq.scale.set(1/br,br,1/br);
  head.rotation.set((q.nod||0)-.12*sh,q.look||0,(q.tilt||0)+.05*Math.sin(ph)*w);o2.lL.rotation.x=Math.sin(ph)*.6*w;o2.lR.rotation.x=-Math.sin(ph)*.6*w;
  const bl=((t*.37+.13)%1)>.965&&!sh?.12:1;eyes.forEach(e=>{e.scale.set(1+.3*sh,bl*(1+.3*sh)*(1-.75*(q.sleepy||0)),1)});brows.forEach(e=>{e.position.y=.4+.14*sh});
  oh.scale.y=.01+1.25*sh;mo.visible=sh<.3;ta.rotation.y=.22*Math.sin(t*3);
  const A=q.aL||[0,.28],B=q.aR||[0,.28];o2.aL.rotation.set(A[0]+Math.sin(ph)*.5*w,0,-A[1]);o2.aR.rotation.set(B[0]-Math.sin(ph)*.5*w,0,B[1])};
 return o2}
export function robot(p){
 const wh=mat('#F4F6FA',.35),dk=mat('#1C2230',.3),bl=mat('#5B8CFF',.35),g=grp(p),f=grp(g);
 const wheel=add(sph(.5),dk,0,.42,0,g);wheel.scale.set(1.15,.85,.9);const ring=add(new T.TorusGeometry(.56,.09,12,40),bl,0,.62,0,g);ring.rotation.x=Math.PI/2;
 const body=add(new R(1.7,1.5,1.1,8,.42),wh,0,1.42,0,f);add(new R(.95,.52,.1,5,.05),new T.MeshStandardMaterial({map:tex(380,208,(x,w,h)=>{x.fillStyle='#5B8CFF';x.fillRect(0,0,w,h);txt(x,'AI',150,w/2,h/2+8,'#fff',900)}),roughness:.4}),0,1.45,.53,f);
 const head=grp(f,0,2.2,0),h=grp(head,0,.72,0);add(new R(2.15,1.55,1.3,8,.4),wh,0,0,0,h);add(new R(1.78,1.06,.2,8,.24),dk,0,-.02,.6,h);
 const em=new T.MeshStandardMaterial({color:'#5DF0FF',emissive:'#29D7F5',emissiveIntensity:.9});
 const eyes=[-.42,.42].map(x=>{const e=grp(h,x,0,.7);add(sph(.2),em,0,0,0,e,false).scale.set(1,1.15,.3);return e});
 const lid=[-1,1].map(q=>{const e=add(new R(.62,.3,.1,4,.04),dk,q*.42,.4,.74,h,false);return e});
 const bm=new T.MeshStandardMaterial({color:'#FF4F6D',emissive:'#FF2244',emissiveIntensity:.2,roughness:.3});add(new T.CylinderGeometry(.05,.05,.4,12),dk,0,.95,0,h);add(sph(.16),bm,0,1.2,0,h);
 [-1,1].forEach(q=>{const e=add(new T.CylinderGeometry(.3,.3,.24,32),bl,q*1.16,0,0,h);e.rotation.z=Math.PI/2});
 const arm=q=>{const a=grp(f,q*.95,1.92,.1);add(sph(.23),bl,0,0,0,a);add(new T.CapsuleGeometry(.15,.5,8,18),wh,0,-.42,0,a);add(sph(.25),dk,0,-.84,0,a);return a};
 const o={g,f,head,eyes,aL:arm(-1),aR:arm(1)},ca=new T.Color('#5DF0FF'),cb=new T.Color('#FF3B4E'),ea=new T.Color('#29D7F5'),eb=new T.Color('#FF1F35');
 o.pose=(t,q={})=>{f.position.y=.05*Math.sin(t*3.4);f.rotation.z=(q.lean||0)+.05*kick(t,q.jolt??99);head.rotation.set(q.nod||0,q.look||0,(q.tilt||0)+.16*kick(t,q.jolt??99));const e=q.evil||0;em.color.lerpColors(ca,cb,e);em.emissive.lerpColors(ea,eb,e);bm.emissiveIntensity=.2+e*(1.2+Math.sin(t*22));
  const b=((t*.31+.4)%1)>.965?.1:1;eyes.forEach(x=>x.scale.y=b);lid.forEach((x,i)=>{x.visible=e>.05;x.position.y=mix(.62,.27,e);x.rotation.z=(i?1:-1)*.42*e});
  const A=q.aL||[0,.15],B=q.aR||[0,.15];o.aL.rotation.set(A[0],0,-A[1]);o.aR.rotation.set(B[0],0,B[1])};
 return o}
export function hood(p){ // the outsider: an original purple cloak blob with a glowing grin, gloved hands
 const c=mat('#4B2C82',.7),d=new T.MeshStandardMaterial({color:'#120A20',roughness:1}),gv=mat('#1B1626',.4),g=grp(p);
 const b=add(sph(1.15),c,0,.35,0,g);b.scale.set(1.05,1.15,.8);const h=grp(g,0,1.75,.1);add(sph(.98),c,0,0,0,h).scale.set(1,1.08,.95);const tp=add(new T.ConeGeometry(.42,.8,26),c,.12,1.05,-.2,h);tp.rotation.set(-.35,0,-.3);
 const fa=add(sph(.8,48,36),d,0,-.08,.6,h,false);fa.scale.set(1,1,.42);const ri=add(new T.TorusGeometry(.82,.15,18,64),mat('#6A41B5',.6),0,-.08,.62,h);ri.scale.y=1.02;
 const gl=new T.MeshBasicMaterial({color:'#FFD94A'});[-1,1].forEach(q=>{const e=add(sph(.15),gl,q*.29,.06,.95,h,false);e.scale.set(1.15,.62,.4);e.rotation.z=q*.35});const sm=add(new T.TorusGeometry(.27,.045,10,26,Math.PI),gl,0,-.2,.95,h,false);sm.rotation.z=Math.PI;
 const arm=q=>{const a=grp(g,q*.72,.85,.4);add(new T.CapsuleGeometry(.24,1.2,8,20),c,0,-.72,0,a);const w=grp(a,0,-1.52,0);add(new R(.52,.42,.34,6,.15),gv,0,0,0,w);[-.17,0,.17].forEach(x=>add(new T.CapsuleGeometry(.085,.26,6,14),gv,x,-.3,.05,w));return a};
 return{g,h,aL:arm(-1),aR:arm(1)}}
export function folder(p,label='회사 기밀',col='#E5383F'){const g=grp(p),m=mat(col,.5);add(new R(1.75,1.25,.1,5,.06),mat('#B3232C',.6),0,.06,-.09,g);add(new R(.62,.3,.1,4,.05),mat('#B3232C',.6),-.5,.72,-.09,g);add(new R(1.55,1.15,.06,3,.02),mat('#fff',.8),.03,.12,-.01,g);add(new R(1.75,1.15,.09,5,.06),m,0,0,.07,g);
 const lb=add(new T.PlaneGeometry(1.38,.56),new T.MeshStandardMaterial({map:tex(690,280,(x,w,h)=>{x.fillStyle='#FFF7EA';x.beginPath();x.roundRect(0,0,w,h,36);x.fill();txt(x,label,142,w/2,h/2+8,'#B3232C',900)}),transparent:true,roughness:.7}),0,0,.125,g,false);return g}
export function envelope(p,w=1.5,h=1,col='#FFFDF7',seal='#8FA3BF',line='#A9B8CE',opt={}){const g=grp(p);const mm=mat(col,.7,0,opt),b=add(new R(w,h,.1,4,.04),mm,0,0,0,g);
 const pl=add(new T.PlaneGeometry(w*.98,h*.97),new T.MeshStandardMaterial({map:tex(900,Math.round(900*h/w),(x,W,H)=>{x.fillStyle=col;x.fillRect(0,0,W,H);x.strokeStyle=line;x.lineWidth=W*.018;x.lineJoin='round';x.beginPath();x.moveTo(0,H);x.lineTo(W*.4,H*.5);x.moveTo(W,H);x.lineTo(W*.6,H*.5);x.moveTo(0,0);x.lineTo(W/2,H*.6);x.lineTo(W,0);x.stroke()}),roughness:.75,...opt}),0,0,.056,g,false);
 const s=add(new T.CylinderGeometry(h*.14,h*.15,.07,32),mat(seal,.35,0,opt),0,-h*.09,.08,g);s.rotation.x=Math.PI/2;g.seal=s;return g}
