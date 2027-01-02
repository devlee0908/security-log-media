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
 const l=new T.DirectionalLight('#fff4e4',2.3);l.position.set(-4,9,10);l.castShadow=true;l.shadow.mapSize.set(1536,1536);l.shadow.radius=5;Object.assign(l.shadow.camera,{left:-7,right:7,top:8,bottom:-4,far:40});l.shadow.bias=-.0006;l.shadow.normalBias=.02;s.add(l);s.add(new T.HemisphereLight('#FFF6F0','#D6A08C',.5));
 const cam=new T.PerspectiveCamera(30,W/H,.1,100);cam.setViewOffset(W,H,0,140,W,H);return{r,s,cam,l}}
// --- panda: matches covers/mascot.png (matte clay, triangular white ears, teardrop cheeks, thick limbs). One displaced mesh per part, colours painted per vertex.
const ss=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)};
let _bump;const bump=()=>_bump||=(()=>{const t=tex(256,256,(x,w,h)=>{const d=x.createImageData(w,h);for(let i=0;i<w*h;i++){const n=Math.sin(i*12.9898)*43758.5453,v=110+40*(n-Math.floor(n));d.data.set([v,v,v,255],i*4)}x.putImageData(d,0,0);x.filter='blur(2px)';x.drawImage(x.canvas,0,0)});t.wrapS=t.wrapT=T.RepeatWrapping;t.repeat.set(5,4);return t})();
const clay=(c='#fff',o={})=>new T.MeshPhysicalMaterial({color:c,roughness:.92,envMapIntensity:.7,sheen:.15,sheenRoughness:.6,sheenColor:new T.Color('#FFD9BF'),bumpMap:bump(),bumpScale:.6,...o});
const shape=(f,su=200,sv=150)=>{const g=new T.SphereGeometry(1,su,sv),P=g.attributes.position,C=new Float32Array(P.count*3),c=new T.Color(),v=new T.Vector3();for(let i=0;i<P.count;i++){v.fromBufferAttribute(P,i);f(v,c);P.setXYZ(i,v.x,v.y,v.z);C.set([c.r,c.g,c.b],i*3)}g.setAttribute('color',new T.BufferAttribute(C,3));
 g.computeVertexNormals();const N=g.attributes.normal,W=su+1;for(let j=0;j<=sv;j++){const a=j*W,b=a+su,n=new T.Vector3().fromBufferAttribute(N,a).add(new T.Vector3().fromBufferAttribute(N,b)).normalize();N.setXYZ(a,n.x,n.y,n.z);N.setXYZ(b,n.x,n.y,n.z)}return g};
const sweep=(pts,rad,col,seg=90,rs=28,fl=1)=>{const cv=new T.CatmullRomCurve3(pts.map(p=>new T.Vector3(...p))),g=new T.TubeGeometry(cv,seg,1,rs,false),P=g.attributes.position,C=new Float32Array(P.count*3),c=new T.Color(),v=new T.Vector3(),q=new T.Vector3();for(let i=0;i<=seg;i++){cv.getPointAt(i/seg,q);for(let j=0;j<=rs;j++){const n=i*(rs+1)+j;v.fromBufferAttribute(P,n).sub(q).multiplyScalar(rad(i/seg)).add(q);P.setXYZ(n,v.x,v.y,v.z);col(i/seg,c);C.set([c.r,c.g,c.b],n*3)}}g.setAttribute('color',new T.BufferAttribute(C,3));g.computeVertexNormals();return g};
const K={o:new T.Color('#D4603A'),m:new T.Color('#AE4430'),w:new T.Color('#FFF6EE'),be:new T.Color('#E88A60'),d:new T.Color('#7E3B32'),t:new T.Color('#E79A66')};
export function panda(p){
 const V=clay('#fff',{vertexColors:true}),wh=clay('#FFF8F0'),dk=mat('#3A3A42',.55,0,{clearcoat:.15}),nv=clay('#44609A'),nv2=clay('#3A5388'),g=grp(p),sq=grp(g);
 const bodyAt=(d,off=0)=>{const q=1-.27*ss(-.25,1,d.y);return new T.Vector3(d.x*(.95*q+off),1.06+d.y*(.92+off),d.z*(.84*q+off))};
 add(shape((v,c)=>{const e=Math.hypot(v.x/.62,(v.y+.12)/.66);c.copy(K.o).lerp(K.be,v.z>0?1-ss(.72,1.02,e):0).lerp(K.m,.35*ss(-.35,-.95,v.y));v.copy(bodyAt(v))}),V,0,0,0,sq);
 const head=grp(sq,0,1.9,.05),h=grp(head,0,.78,0);
 add(shape((v,c)=>{const lon=Math.atan2(v.x,v.z),lat=Math.asin(cl((v.y+1)/2)*2-1),al=Math.abs(lon);
  c.copy(K.o).lerp(K.m,ss(.16,-.16,lat+.10*Math.cos(lon*2))*(.25+.75*ss(2.0,1.2,al)));
  const dy=lat+.13,dn=dy<0?-dy:0,ck=1-Math.hypot((al-.90+.16*dn)/(.235*(1-.35*dn)),dy/(dy>0?.34:.52)),br=1-Math.hypot((al-.35)/.125,(lat-.50)/.10);
  const k1=ss(0,.07,ck),k2=ss(0,.16,br);c.lerp(K.w,Math.max(k1,k2));const off=.055*ss(-.02,.4,ck)+.05*ss(-.05,.7,br);
  const lo=ss(.1,-.7,v.y);v.set(Math.sign(v.x)*Math.pow(Math.abs(v.x),.94)*(1.24+.05*lo+off),v.y*(v.y<0?.90:1.0)+off*.3,v.z*(1.0+off))},420,300),V,0,0,0,h);
 const earS=(w,hh)=>{const q=new T.Shape();q.moveTo(-w,0);q.bezierCurveTo(-w*1.02,hh*.55,-w*.42,hh*1.02,0,hh);q.bezierCurveTo(w*.42,hh*1.02,w*1.02,hh*.55,w,0);q.bezierCurveTo(w*.5,-hh*.16,-w*.5,-hh*.16,-w,0);return q};
 const ears=[-1,1].map(q=>{const e=grp(h,q*.80,.62,-.02);e.rotation.set(-.08,q*.22,-q*.50);add(new T.ExtrudeGeometry(earS(.34,.62),{depth:.12,bevelEnabled:true,bevelSize:.10,bevelThickness:.10,bevelSegments:10,curveSegments:40}),wh,0,0,-.1,e);add(new T.ExtrudeGeometry(earS(.235,.44),{depth:.02,bevelEnabled:true,bevelSize:.035,bevelThickness:.03,bevelSegments:6,curveSegments:40}),clay('#B98078'),0,.055,.105,e);add(sph(.13),wh,q*.36,-.06,.06,e);return e});
 const eyes=[-.46,.46].map(x=>{const e=grp(h,x,.0,.875);e.rotation.y=x*.9;add(sph(.19),dk,0,0,0,e).scale.set(1,1.03,.48);add(sph(.03,12,10),new T.MeshBasicMaterial({color:'#fff'}),.05,.07,.075,e,false);return e});
 const sr=[.42,.345,.34],sc=[0,-.27,.84];add(sph(1,48,36),wh,...sc,h).scale.set(...sr);const no=add(sph(.155,32,24),dk,0,-.115,1.13,h);no.scale.set(1.12,.82,.7);
 const on=(x,y)=>[x,y,sc[2]+sr[2]*Math.sqrt(Math.max(0,1-(x/sr[0])**2-((y-sc[1])/sr[1])**2))+.004];
 const mo=grp(h);add(sweep([on(-.19,-.30),on(-.15,-.345),on(-.08,-.35),on(0,-.318),on(.08,-.35),on(.15,-.345),on(.19,-.30)],u=>.019,(u,c)=>c.set('#3A3A42'),50,10),V,0,0,0,mo,false);
 const oh=add(sph(.12),mat('#7A2630',.6),0,-.36,1.115,h,false);oh.scale.set(.85,.01,.5);
 const limb=(L,r0,r1)=>shape((v,c)=>{const u=ss(-.1,-.62,v.y);c.copy(K.o).lerp(K.d,u);const r=mix(r0,r1,ss(.6,-.5,v.y)),y=v.y,f=y<0?Math.sqrt(1-y*y*y*y)/Math.max(.02,Math.sqrt(1-y*y)):1;v.set(v.x*r*f,y>0?y*r0:y*L,v.z*r*f)},64,80);
 const arm=q=>{const a=grp(sq,q*.66,1.50,.10);add(limb(.86,.29,.285),V,0,0,0,a);const pw=clay('#7E3B32');add(sph(.315,40,30),pw,0,-.72,.03,a).scale.set(1,1.02,1.02);add(sph(.13,24,18),pw,-q*.22,-.68,.17,a);return a};
 const leg=q=>{const a=grp(g,q*.44,.44,.03);add(shape((v,c)=>{c.copy(K.d);v.set(v.x*.36,v.y*.42-.1,v.z*.36)},40,30),V,0,0,0,a);const f=add(sph(.37,40,30),clay('#7E3B32'),0,-.24,.17,a);f.scale.set(1.02,.56,1.18);[-.1,.1].forEach(x=>{const t=add(new T.CapsuleGeometry(.018,.1,4,10),clay('#5A2822'),x,-.2,.565,a,false);t.rotation.x=.35});return a};
 const ta=grp(sq,-.25,.55,-.55);add(sweep([[0,0,0],[-.35,-.02,-.28],[-.78,.12,-.36],[-1.12,.48,-.34],[-1.22,.92,-.30]],u=>mix(.17,.39,ss(0,.6,u))*(u>.8?Math.sqrt(Math.max(.0001,1-((u-.8)/.2)**2)):1),(u,c)=>c.copy(K.t).lerp(K.m,ss(-.25,.25,Math.sin(u*Math.PI*7+.6))),140,32),V,0,0,0,ta);
 const bp=grp(sq,0,1.2,-.86);add(new R(1.15,1.2,.55,8,.24),nv,0,0,0,bp);add(new R(.86,.5,.24,6,.11),nv2,0,-.24,-.27,bp);add(new R(1.2,.12,.6,5,.05),nv2,0,.16,0,bp);const hd=add(new T.TorusGeometry(.15,.045,10,26,Math.PI),nv2,0,.58,0,bp);
 [-1,1].forEach(q=>{const pt=[[.50,.55,-.85],[.50,.95,-.35],[.50,.92,.15],[.56,.66,.62],[.66,.34,.80],[.84,.10,.62],[1,.0,.05]].map(a=>{const v=bodyAt(new T.Vector3(q*a[0],a[1],a[2]).normalize(),.02);return[v.x,v.y,v.z]});add(sweep(pt,u=>.115,(u,c)=>c.set('#44609A'),80,18),V,0,0,0,sq)});
 const o2={g,sq,head,eyes,oh,mo,aL:arm(-1),aR:arm(1),lL:leg(-1),lR:leg(1),ta};
 o2.pose=(t,q={})=>{const w=q.walk||0,ph=t*11,sh=q.shock||0;sq.position.y=Math.abs(Math.sin(ph))*.1*w;const br=1+.014*Math.sin(t*4.2);sq.scale.set(1/br,br,1/br);
  head.rotation.set((q.nod||0)-.10*sh,q.look||0,(q.tilt||0)+.05*Math.sin(ph)*w);o2.lL.rotation.x=Math.sin(ph)*.5*w;o2.lR.rotation.x=-Math.sin(ph)*.5*w;
  const b=(t*.37+.13)%1,bl=b>.95&&!sh?1-.88*Math.sin(Math.PI*(b-.95)/.05):1;eyes.forEach(e=>e.scale.set(1+.22*sh,bl*(1+.22*sh)*(1-.72*(q.sleepy||0)),1));
  ears.forEach((e,i)=>e.rotation.z=(i?-1:1)*(.50-.16*sh+.05*Math.max(0,Math.sin(t*2.3+i))));oh.scale.y=.01+1.1*sh;oh.visible=sh>.05;mo.visible=sh<.3;ta.rotation.y=.16*Math.sin(t*3);
  const A=q.aL||[0,.28],B=q.aR||[0,.28];o2.aL.rotation.set(A[0]+Math.sin(ph)*.45*w,0,-A[1]-.06);o2.aR.rotation.set(B[0]-Math.sin(ph)*.45*w,0,B[1]+.06)};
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
  const b=((t*.31+.4)%1)>.965?.1:1;eyes.forEach(x=>x.scale.y=b);lid.forEach((x,i)=>{x.visible=e>.05;x.position.y=mix(.42,.27,e);x.scale.y=Math.max(.01,e);x.rotation.z=(i?1:-1)*.42*e});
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
