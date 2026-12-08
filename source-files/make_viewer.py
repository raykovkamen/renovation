# Builds the interactive 3D viewers (../3d-view/*.html) from the 3D pages (room3d.html, bath3d.html).
# Run again after changing a 3D page:  python make_viewer.py
import os, re
here = os.path.dirname(os.path.abspath(__file__)); os.chdir(here)
out_dir = os.path.join('..', '3d-view'); os.makedirs(out_dir, exist_ok=True)

ROOMS = {
 'room': dict(src='room3d.html', mirror=True, bg='0xdde5ea', third='guests',
   title={'en': 'Main room: walk around in 3D', 'bg': 'Основно помещение: разходка в 3D'},
   bounds='p=>{p.x=Math.min(Math.max(p.x,.2),7.0);const zmax=p.x<4.95?4.25:2.65;p.z=Math.min(Math.max(p.z,.2),zmax);}',
   eye=1.6, orbit='{t:[3.0,0,2.3],r:8.6,az:2.44,el:.78}',
   views=[('door', 'From the door', 'От вратата', [4.35,1.6,3.35],[0.6,1.0,0.5],60),
          ('window', 'From the window', 'От прозореца', [3.9,1.5,0.25],[1.2,0.95,4.2],62),
          ('sofa', 'From the sofa', 'От дивана', [3.15,1.2,1.4],[0,1.15,1.3],60),
          ('kitchen', 'Kitchen', 'Кухнята', [2.0,1.6,1.6],[0.6,0.9,4.0],64),
          ('guests', 'Guest corner', 'Кътът за гости', [3.3,1.75,0.7],[6.1,0.6,2.4],58)],
   toggles={'en': 'Guest table open', 'bg': 'Масата за гости отворена'}),
 'bath': dict(src='bath3d.html', mirror=False, bg='0xdde5ea', third='fill',
   title={'en': 'Bathroom: look around in 3D', 'bg': 'Баня: разглеждане в 3D'},
   bounds='p=>{p.x=Math.min(Math.max(p.x,.25),2.3);p.z=Math.min(Math.max(p.z,.2),1.75);}',
   eye=1.6, orbit='{t:[1.24,0,1.02],r:4.8,az:0,el:1.15}',
   views=[('door', 'From the door', 'От вратата', [.3,1.62,.48],[2.4,1.0,1.25],74),
          ('shower', 'From the shower corner', 'От ъгъла с душа', [2.2,1.62,1.2],[0.1,0.95,1.45],76),
          ('end', 'The end wall', 'Челната стена', [.45,1.5,1.25],[2.47,1.1,.9],72),
          ('shelf', 'The long shelf', 'Дългият рафт', [1.35,1.55,.35],[1.35,0.85,2.0],76)],
   toggles=None),
}

VIEWER = r'''
const MIRROR=__MIRROR__, BOUND=__BOUNDS__, EYE=__EYE__, VIEWS=__VIEWS__, ORBIT=__ORBIT__;
const L=(localStorage.getItem('lang3d')||'bg');
const cv=document.getElementById('v');
const R=new THREE.WebGLRenderer({canvas:cv,antialias:true});R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFSoftShadowMap;
R.setPixelRatio(Math.min(window.devicePixelRatio||1,2));
const cam=new THREE.PerspectiveCamera(62,1,.03,100);
let mode='look', opt=false, scenes={};
function scene(){const k=mode+(opt?1:0);if(!scenes[k]){const s=mode==='look'?build(true,false,__THIRD__):build(false,true,__THIRD__);s.background=new THREE.Color(mode==='look'?__BG__:0x141414);scenes[k]=s;}return scenes[k];}
const st={pos:new THREE.Vector3(),yaw:0,pitch:0,fov:62,o:Object.assign({},ORBIT)};
function setView(v){const[,,,p,t,f]=v;st.pos.set(...p);const d=new THREE.Vector3(t[0]-p[0],t[1]-p[1],t[2]-p[2]).normalize();st.yaw=Math.atan2(d.x,d.z);st.pitch=Math.asin(d.y);st.fov=f;mode='look';ui();draw();}
function draw(){const w=cv.clientWidth,h=cv.clientHeight;R.setSize(w,h,false);cam.aspect=w/h;
 if(mode==='look'){cam.fov=st.fov;cam.position.copy(st.pos);const c=Math.cos(st.pitch);cam.lookAt(st.pos.x+Math.sin(st.yaw)*c,st.pos.y+Math.sin(st.pitch),st.pos.z+Math.cos(st.yaw)*c);}
 else{const o=st.o;cam.fov=45;cam.position.set(o.t[0]+o.r*Math.sin(o.az)*Math.cos(o.el),o.t[1]+o.r*Math.sin(o.el),o.t[2]+o.r*Math.cos(o.az)*Math.cos(o.el));cam.lookAt(...o.t);}
 cam.updateProjectionMatrix();R.render(scene(),cam);}
let raf=0;const req=()=>{if(!raf)raf=requestAnimationFrame(()=>{raf=0;draw();});};
const sx=MIRROR?-1:1, ptr=new Map();let pinch=0;
cv.addEventListener('pointerdown',e=>{cv.setPointerCapture(e.pointerId);ptr.set(e.pointerId,[e.clientX,e.clientY]);if(ptr.size===2){const[a,b]=[...ptr.values()];pinch=Math.hypot(a[0]-b[0],a[1]-b[1]);}});
cv.addEventListener('pointermove',e=>{if(!ptr.has(e.pointerId))return;const[px,py]=ptr.get(e.pointerId);const dx=e.clientX-px,dy=e.clientY-py;ptr.set(e.pointerId,[e.clientX,e.clientY]);
 if(ptr.size===2){const[a,b]=[...ptr.values()];const d=Math.hypot(a[0]-b[0],a[1]-b[1]);zoom((pinch-d)*.6);pinch=d;return;}
 const k=Math.PI/cv.clientHeight*(mode==='look'?st.fov/90:1.3);
 if(mode==='look'){st.yaw+=sx*dx*k;st.pitch=Math.min(Math.max(st.pitch+dy*k,-1.45),1.45);}
 else{st.o.az-=sx*dx*k;st.o.el=Math.min(Math.max(st.o.el+dy*k,.15),1.5);}req();});
const up=e=>{ptr.delete(e.pointerId);};cv.addEventListener('pointerup',up);cv.addEventListener('pointercancel',up);
function zoom(d){if(mode==='look')st.fov=Math.min(Math.max(st.fov+d*.05,30),95);else st.o.r=Math.min(Math.max(st.o.r+d*.01,2.5),16);req();}
cv.addEventListener('wheel',e=>{e.preventDefault();zoom(e.deltaY);},{passive:false});
const keys=new Set();addEventListener('keydown',e=>{if(/^(Arrow|Key[WASD])/.test(e.code)){keys.add(e.code);e.preventDefault();tick();}});addEventListener('keyup',e=>keys.delete(e.code));
let tk=0;function tick(){if(tk)return;const step=()=>{if(!keys.size||mode!=='look'){tk=0;return;}const f=new THREE.Vector3(Math.sin(st.yaw),0,Math.cos(st.yaw)),r=new THREE.Vector3(-Math.cos(st.yaw),0,Math.sin(st.yaw)).multiplyScalar(sx),m=new THREE.Vector3();
 if(keys.has('KeyW')||keys.has('ArrowUp'))m.add(f);if(keys.has('KeyS')||keys.has('ArrowDown'))m.sub(f);if(keys.has('KeyD')||keys.has('ArrowRight'))m.add(r);if(keys.has('KeyA')||keys.has('ArrowLeft'))m.sub(r);
 if(m.lengthSq())st.pos.addScaledVector(m.normalize(),.04);BOUND(st.pos);st.pos.y=EYE;draw();tk=requestAnimationFrame(step);};tk=requestAnimationFrame(step);}
const T={en:{look:'Inside',top:'From above',help:'Drag to look around · scroll or pinch to zoom · arrows / WASD to walk',other:'Other room'},bg:{look:'Отвътре',top:'Отгоре',help:'Плъзнете, за да се огледате · колелце или два пръста за приближаване · стрелки / WASD за разходка',other:'Другата стая'}};
function ui(){const t=T[L];document.getElementById('title').textContent=__TITLE__[L];document.getElementById('help').textContent=t.help;
 const b=document.getElementById('btns');b.innerHTML='';
 const add=(txt,on,fn)=>{const e=document.createElement('button');e.textContent=txt;if(on)e.className='on';e.onclick=fn;b.appendChild(e);};
 VIEWS.forEach(v=>add(L==='bg'?v[2]:v[1],false,()=>setView(v)));
 add(t.top,mode==='orbit',()=>{mode='orbit';ui();draw();});
 if(__TOG__)add(__TOG__[L],opt,()=>{opt=!opt;ui();draw();});
 add(L==='bg'?'EN':'BG',false,()=>{localStorage.setItem('lang3d',L==='bg'?'en':'bg');location.reload();});
 const o=document.getElementById('other');o.textContent=t.other+' →';}
addEventListener('resize',req);
setView(VIEWS[0]);
'''

PAGE = '''<!DOCTYPE html><html lang="bg"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>3D</title><style>
html,body{margin:0;height:100%;background:#141414;color:#f2f2ef;font:14px/1.4 "Segoe UI",system-ui,sans-serif;overflow:hidden}
#v{position:fixed;inset:0;width:100%;height:100%;touch-action:none;cursor:grab;__FLIP__}
#v:active{cursor:grabbing}
.bar{position:fixed;left:12px;right:12px;top:10px;display:flex;flex-wrap:wrap;gap:6px;align-items:center;pointer-events:none}
.bar>*{pointer-events:auto}
#title{font-weight:700;font-size:17px;margin-right:8px;text-shadow:0 1px 4px #000}
button{background:rgba(20,20,20,.78);color:#f2f2ef;border:1px solid #555;border-radius:16px;padding:6px 12px;font:inherit;cursor:pointer}
button.on{background:#e2622f;border-color:#e2622f}
#help{position:fixed;left:12px;bottom:10px;background:rgba(20,20,20,.7);padding:5px 10px;border-radius:8px;color:#ccc;font-size:12.5px}
#other{position:fixed;right:12px;bottom:10px;color:#8fb8f0;text-decoration:none;background:rgba(20,20,20,.7);padding:5px 10px;border-radius:8px}
</style></head><body><canvas id="v"></canvas>
<div class="bar"><span id="title"></span><span id="btns" style="display:contents"></span></div>
<div id="help"></div><a id="other" href="__OTHER__"></a>
<script src="../source-files/three.min.js"></script>
<script>{
__CODE__
}</script></body></html>'''

import json
for key, cfg in ROOMS.items():
    s = open(cfg['src'], encoding='utf-8').read()
    code = s[s.index('<script>{') + len('<script>{'):]
    code = code[:code.index('function render(')]
    tail = s[s.index('function render('):]
    kimg = re.search(r"const kimg=new Image\(\);.*?kimg\.src='(data:[^']*)';", tail, re.S)
    third = 'opt' if cfg['toggles'] else 'true'
    v = VIEWER
    for a, b in [('__MIRROR__', 'true' if cfg['mirror'] else 'false'), ('__BOUNDS__', cfg['bounds']), ('__EYE__', str(cfg['eye'])),
                 ('__VIEWS__', json.dumps(cfg['views'], ensure_ascii=False)), ('__ORBIT__', cfg['orbit']), ('__THIRD__', third),
                 ('__BG__', cfg['bg']), ('__TITLE__', json.dumps(cfg['title'], ensure_ascii=False)),
                 ('__TOG__', json.dumps(cfg['toggles'], ensure_ascii=False))]:
        v = v.replace(a, b)
    if kimg:  # the room's worktop texture: load it, then start
        v = "const kimg=new Image();kimg.onload=()=>{const c=stoneTex.image,g=c.getContext('2d');g.drawImage(kimg,0,0,915,457,0,0,c.width,c.height);stoneTex.needsUpdate=true;scenes={};draw();};kimg.src='" + kimg.group(1) + "';\n" + v
    page = PAGE.replace('__FLIP__', 'transform:scaleX(-1)' if cfg['mirror'] else '').replace('__OTHER__', 'bath.html' if key == 'room' else 'room.html')
    page = page.replace('__CODE__', code + v)
    open(os.path.join(out_dir, key + '.html'), 'w', encoding='utf-8').write(page)
    print('wrote', key)
