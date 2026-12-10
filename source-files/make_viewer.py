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


# Clickable items: [card id or info key, search text for the shop link (in the English shopping list), boxes [x0,x1,y0,y1,z0,z1]...]
# The smallest box that contains the clicked point wins.
CLICK = {
 'room': dict(board=('board.html','board-bg.html'), shop='shopping.html', items=[
  ('k_front', None, [[0,.6,0,.88,3.07,4.47],[.6,1.77,0,.88,3.87,4.47],[1.77,2.37,0,2.7,3.86,4.47]]),
  ('a_dish', 'LAGAN', [[0,.6,0,.88,2.46,3.07]]),
  ('k_F235', 'F235', [[0,.64,.86,.945,2.44,4.47],[.6,1.77,.86,.945,3.83,4.47],[0,.025,.92,1.56,2.47,4.47],[0,1.77,.92,1.56,4.445,4.47]]),
  ('k_sink2', 'KILSVIKEN', [[.08,.56,.89,.95,3.1,3.84]]),
  ('k_tap', 'DELSJÖN', [[.04,.36,.92,1.32,3.26,3.42]]),
  ('a_hob', 'VILSTA', [[1.03,1.57,.91,.945,3.91,4.43]]),
  ('a_hood', 'RULLBO', [[.99,1.61,1.54,2.45,3.96,4.47]]),
  ('a_oven', 'SPJUTBO', [[1.79,2.35,.87,1.49,3.85,3.91]]),
  ('a_micro', 'MATTRADITION', [[1.79,2.35,1.49,1.87,3.85,3.91]]),
  ('a_fridge2', 'TINAD', [[2.79,3.41,0,2.7,3.86,4.47]]),
  ('up_floor', 'Midnight Oak', [[-.2,7.4,-.02,.006,-.2,4.6],[.02,.05,0,2.45,.27,2.43]]),
  ('m_led', 'ACA Super Slim', [[0,.025,0,2.45,.25,.272],[0,.025,0,2.45,2.428,2.45]]),
  ('m_skirting', 'Hidden aluminium', [[0,.02,0,.065,0,4.47],[0,7.19,0,.065,0,.02],[0,4.99,0,.065,4.45,4.47],[4.97,4.99,0,.065,2.83,4.47],[4.99,7.19,0,.065,2.83,2.85]]),
  ('m_ac', 'Gree', [[4.77,4.99,1.94,2.26,2.88,3.91]]),
  ('up_spot', 'DN065B', [[x-.11,x+.11,2.0,2.5,z-.11,z+.11] for x,z in [(.6,2.77),(.6,3.47),(.6,3.87),(1.3,3.87),(2.07,3.87),(1.9,1.38)]]),
  ('up_sofa', 'EGENSE', [[2.54,3.36,0,.81,.36,2.39]]),
  ('f_bench', 'JÄTTESTA', [[.06,.47,0,.5,.57,2.18]]),
  ('i_tv', None, [[.05,.09,.59,1.32,.75,2.0]]),
  ('up_table', 'lift-top', [[1.64,2.16,0,.44,.86,1.89]]),
  ('f_rug', 'VODSKOV', [[.99,2.71,0,.016,.17,2.58]]),
  ('up_gateleg', 'Homcom', [[5.76,6.54,0,.75,2.59,2.84],[5.29,6.71,0,.75,2.07,2.84]]),
  ('f_chair', 'VIHALS', [[6.99,7.18,0,.83,2.04,2.51],[4.83,5.27,0,.86,2.24,2.67],[6.73,7.17,0,.86,2.24,2.67],[5.43,5.87,0,.86,1.62,2.06],[6.13,6.57,0,.86,1.64,2.08]]),
  ('f_frame', 'LOMVIKEN', [[5.69,6.61,1.03,1.66,2.79,2.84]]),
  ('t_curtain', 'SILVERLÖNN', [[0,.63,0,2.2,.01,.2],[4.67,5.29,0,2.2,.01,.2],[7.0,7.17,0,2.4,2.32,2.84]]),
  ('t_track', 'VIDGA', [[0,5.3,2.0,2.3,.03,.21],[6.99,7.17,2.0,2.4,1.42,2.84]]),
  ('up_pendant', 'VITO', [[5.88,6.22,1.49,2.45,2.26,2.6],[5.13,5.47,1.94,2.45,1.33,1.67]]),
  ('i_stair', None, [[5.85,7.25,-3,1.0,-.05,1.35]]),
  ('i_window', None, [[0,7.19,.97,2.13,-.13,.035],[7.16,7.31,.97,2.33,1.41,2.84]]),
  ('i_walls', None, [[-.2,7.4,0,2.6,-.2,4.7]]),
  ('i_ceiling', None, [[-.2,7.4,2.05,2.6,-.2,4.7]]),
 ], info={
  'i_tv': ('TV', 'Your own TV (about 55"), fixed to the oak panel with anchors for AAC block; cables run inside the panel.', 'Телевизор', 'Вашият телевизор (ок. 55"), монтиран на дъбовата облицовка с анкери за газобетон; кабелите минават в облицовката.'),
  'i_stair': ('Spiral stair', 'Ø120 cm, going down to the floor below, black railing. Done separately, not in this list.', 'Вита стълба', 'Ø120 см, към долния етаж, черен парапет. Прави се отделно, не е в този списък.'),
  'i_window': ('Windows', 'Existing windows, brown frames, sill at about 1 m. Sheer curtains on the north and west; the ones by the stair stay bare.', 'Прозорци', 'Съществуващи прозорци, кафяви рамки, парапет на ок. 1 м. Тюлени пердета на север и запад; тези до стълбата остават без пердета.'),
  'i_walls': ('Walls', 'Plain neutral white, matt. Skim and paint is in the labour list.', 'Стени', 'Неутрално бяло, мат. Шпакловка и боя са в труда.'),
  'i_ceiling': ('Ceiling', 'White plasterboard, sloping from 2.40 m at the kitchen to 2.12 m at the windows, with a curtain pocket along the windows.', 'Таван', 'Бял гипскартон, скосен от 2,40 м при кухнята до 2,12 м при прозорците, с ниша за пердетата.')}),
 'bath': dict(board=('bath-board.html','bath-board-bg.html'), shop='bath-shopping.html', items=[
  ('b_bath.jpg', 'SuperLux', [[.76,2.47,0,.57,-.01,.71]]),
  ('b_bathmix.jpg', 'Roca L20', [[2.3,2.48,.7,.8,.28,.42],[2.43,2.48,.84,1.06,.49,.54]]),
  ('b_shower.jpg', 'City Black', [[1.66,2.47,0,2.01,1.02,1.84]]),
  ('b_showersys.jpg', 'Ceratherm', [[2.04,2.48,.85,2.0,1.18,1.58]]),
  ('b_wc.jpg', 'Tesi', [[.65,1.03,0,.47,1.28,1.79],[.74,.94,.94,1.12,1.77,1.81]]),
  ('i_false', None, [[.2,1.68,0,1.15,1.77,2.02]]),
  ('b_ceil.png', 'Rettenmeier', [[.2,1.68,1.14,1.2,1.77,2.02],[-.1,2.6,2.14,2.18,-.1,2.1]]),
  ('b_led.jpg', 'ORLO', [[1.77,2.07,1.04,1.38,1.8,1.85],[.2,1.68,1.135,1.15,1.77,1.8]]),
  ('b_black.jpg', 'Neutro', [[-.1,2.6,-.02,.006,-.1,2.1],[1.66,2.48,0,2.5,1.82,2.02],[2.43,2.48,0,2.5,1.02,1.84]]),
  ('b_wood.jpg', 'Willow', [[-.1,2.6,0,2.5,-.1,2.1]]),
  ('b_rail.png', 'Nero', [[1.16,1.66,.29,1.11,1.77,1.83]]),
  ('b_vanity2.jpg', 'Blake', [[0,.47,.43,.87,.94,1.56]]),
  ('b_basinmix.jpg', 'Ceralife', [[.03,.15,.85,1.03,1.21,1.29]]),
  ('b_mirror.jpg', 'Metavak', [[0,.035,1.0,1.82,.96,1.54]]),
  ('b_spot.jpg', 'RS071B', [[x-.07,x+.07,2.10,2.18,z-.07,z+.07] for x,z in [(.55,1.25),(1.25,1.05),(1.6,.35),(2.07,1.43)]]),
  ('b_fan.jpg', 'Vents', [[2.0,2.22,1.9,2.12,-.01,.05]]),
  ('i_window', None, [[.64,1.48,1.28,1.91,-.13,.04]]),
  ('i_door', None, [[0,.71,0,2.01,.09,.15]]),
 ], info={
  'i_false': ('False wall', '18 cm deep along the whole bottom wall: hides the cistern and pipes, closes the slot behind the shower, and carries one long thermowood shelf with a warm LED strip.', 'Предстенна обшивка', 'Дълбока 18 см по цялата долна стена: скрива казанчето и тръбите, затваря процепа зад душа и носи един дълъг рафт от термодърво с топла LED лента.'),
  'i_window': ('Window', 'Existing window above the bath, brown frame like the main room.', 'Прозорец', 'Съществуващ прозорец над ваната, кафява рамка като в основното помещение.'),
  'i_door': ('Door', 'Existing 70 cm door, opens in.', 'Врата', 'Съществуваща врата 70 см, отваря навътре.')}),
}

def cards(board):
    out = {}
    for f in board:
        txt = open(f, encoding='utf-8').read()
        for m in re.finditer(r"^\['([^']*)','([^']*)','([^']*)','([^']*)','([^']*)'", txt, re.M):
            out.setdefault(m.group(1), []).append(m.groups()[1:])
    return out

def shop_links(shop):
    txt = open(shop, encoding='utf-8').read()
    pre = dict(re.findall(r"([A-Z])='(https://[^']*)'", txt))
    rows = []
    for m in re.finditer(r"^\['([^']*)','([^']*)',[\d.]+,[\d.]+,(?:([A-Z])\+)?'([^']*)'\]", txt, re.M):
        url = (pre.get(m.group(3), '') + m.group(4)) if m.group(4) else ''
        if url: rows.append((m.group(1) + ' ' + m.group(2), url))
    return rows

def click_data(key):
    c = CLICK[key]; cd = cards(c['board']); rows = shop_links(c['shop']); out = []
    for cid, term, boxes in c['items']:
        if cid.startswith('i_'):
            t = c['info'][cid]; rec = dict(en=[t[0], t[1], '', ''], bg=[t[2], t[3], '', ''], photo='', url='')
        else:
            en, bg = cd[cid][0], cd[cid][1]
            url = next((u for r, u in rows if term and term in r), '')
            photo = cid if '.' in cid else cid + ('.png' if cid == 'm_switch' else '.jpg')
            rec = dict(en=[en[0], en[1], en[2], en[3]], bg=[bg[0], bg[1], bg[2], bg[3]], photo=photo, url=url)
        rec['boxes'] = boxes; rec['id'] = cid; out.append(rec)
    return out

VIEWER = r'''
const MIRROR=__MIRROR__, BOUND=__BOUNDS__, EYE=__EYE__, VIEWS=__VIEWS__, ORBIT=__ORBIT__;
const L=(localStorage.getItem('lang3d')||'bg');
const cv=document.getElementById('v');
const R=new THREE.WebGLRenderer({canvas:cv,antialias:true});R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFSoftShadowMap;
R.setPixelRatio(Math.min(window.devicePixelRatio||1,2));
const cam=new THREE.PerspectiveCamera(62,1,.03,100);
let mode='look', opt=false, scenes={};
function scene(){const k=mode+(opt?1:0);if(!scenes[k]){const s=mode==='look'?build(true,false,__THIRD__):build(false,true,__THIRD__);s.background=new THREE.Color(mode==='look'?__BG__:0x141414);if(typeof applyVar==='function')applyVar(s);scenes[k]=s;}return scenes[k];}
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
let down=null;cv.addEventListener('pointerdown',e=>{down=[e.clientX,e.clientY,ptr.size];});
const up=e=>{ptr.delete(e.pointerId);if(down&&down[2]===1&&Math.hypot(e.clientX-down[0],e.clientY-down[1])<6)pick(e);down=null;};cv.addEventListener('pointerup',up);cv.addEventListener('pointercancel',up);
function zoom(d){if(mode==='look')st.fov=Math.min(Math.max(st.fov+d*.05,30),95);else st.o.r=Math.min(Math.max(st.o.r+d*.01,2.5),16);req();}
cv.addEventListener('wheel',e=>{e.preventDefault();zoom(e.deltaY);},{passive:false});
const keys=new Set();addEventListener('keydown',e=>{if(/^(Arrow|Key[WASD])/.test(e.code)){keys.add(e.code);e.preventDefault();tick();}});addEventListener('keyup',e=>keys.delete(e.code));
let tk=0;function tick(){if(tk)return;const step=()=>{if(!keys.size||mode!=='look'){tk=0;return;}const f=new THREE.Vector3(Math.sin(st.yaw),0,Math.cos(st.yaw)),r=new THREE.Vector3(-Math.cos(st.yaw),0,Math.sin(st.yaw)).multiplyScalar(sx),m=new THREE.Vector3();
 if(keys.has('KeyW')||keys.has('ArrowUp'))m.add(f);if(keys.has('KeyS')||keys.has('ArrowDown'))m.sub(f);if(keys.has('KeyD')||keys.has('ArrowRight'))m.add(r);if(keys.has('KeyA')||keys.has('ArrowLeft'))m.sub(r);
 if(m.lengthSq())st.pos.addScaledVector(m.normalize(),.04);BOUND(st.pos);st.pos.y=EYE;draw();tk=requestAnimationFrame(step);};tk=requestAnimationFrame(step);}
const T={en:{look:'Inside',top:'From above',help:'Drag to look around · click an item for details · scroll or pinch to zoom · arrows / WASD to walk',other:'Other room'},bg:{look:'Отвътре',top:'Отгоре',help:'Плъзнете, за да се огледате · кликнете върху предмет за подробности · колелце или два пръста за приближаване · стрелки / WASD за разходка',other:'Другата стая'}};
function ui(){const t=T[L];document.getElementById('title').textContent=__TITLE__[L];document.getElementById('help').textContent=t.help;
 const b=document.getElementById('btns');b.innerHTML='';
 const add=(txt,on,fn)=>{const e=document.createElement('button');e.textContent=txt;if(on)e.className='on';e.onclick=fn;b.appendChild(e);};
 VIEWS.forEach(v=>add(L==='bg'?v[2]:v[1],false,()=>setView(v)));
 add(t.top,mode==='orbit',()=>{mode='orbit';ui();draw();});
 if(__TOG__)add(__TOG__[L],opt,()=>{opt=!opt;ui();draw();});
 if(typeof VARS!=='undefined')add(L==='bg'?'Варианти':'Options',varOpen,()=>{varOpen=!varOpen;ui();varPanel();});
 add(L==='bg'?'EN':'BG',false,()=>{localStorage.setItem('lang3d',L==='bg'?'en':'bg');location.reload();});
 document.querySelectorAll('#links a').forEach(a=>a.textContent=a.dataset[L]+' →');}

const ITEMS=__ITEMS__, rc=new THREE.Raycaster();
function pick(e){const r=cv.getBoundingClientRect();let x=(e.clientX-r.left)/r.width*2-1;if(MIRROR)x=-x;const y=-((e.clientY-r.top)/r.height*2-1);
 rc.setFromCamera({x,y},cam);const hit=rc.intersectObjects(scene().children,false).find(h=>h.object.isMesh&&!(h.object.material.transparent&&h.object.material.opacity<.5)&&!h.object.material.isMeshBasicMaterial||h.object.isMesh&&h.object.material.isMeshBasicMaterial&&h.distance>0);
 if(!hit){card(null);return;}const p=hit.point;let best=null,bv=1e9;
 ITEMS.forEach(it=>it.boxes.forEach(b=>{const e=.02;if(p.x>=b[0]-e&&p.x<=b[1]+e&&p.y>=b[2]-e&&p.y<=b[3]+e&&p.z>=b[4]-e&&p.z<=b[5]+e){const v=(b[1]-b[0]+.01)*(b[3]-b[2]+.01)*(b[5]-b[4]+.01);if(v<bv){bv=v;best=it;}}}));
 card(best);}
function card(it){const c=document.getElementById('card');if(!it){c.style.display='none';return;}const V=typeof VARS!=='undefined'&&VARS.find(x=>x.id===it.id);if(V)it=Object.assign({},it,varCur(V));const t=it[L];
 const price=t[2]?(L==='bg'?t[2]+' €':'€'+t[2]):'';
 c.innerHTML=(it.photo?`<img src="../source-files/photos/${it.photo}">`:'')+`<b>${t[0]}</b><p>${t[1]}</p>`+(price?`<div class="pr">${price}<span>${t[3]}</span></div>`:'')+(it.note?`<p class="nt">${it.note[L]}</p>`:'')+(it.url?`<a href="${it.url}" target="_blank" rel="noopener">${L==='bg'?'Виж в магазина':'Open in the shop'} →</a>`:'')+(V?varChips(V,true):'')+`<button class="x">×</button>`;
 c.querySelector('.x').onclick=()=>card(null);if(V)varWire(c,it);c.style.display='block';}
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
#links{position:fixed;right:12px;bottom:10px;display:flex;gap:6px}#links a{color:#8fb8f0;text-decoration:none;background:rgba(20,20,20,.7);padding:5px 10px;border-radius:8px}
#card{display:none;position:fixed;right:12px;top:56px;width:290px;max-width:calc(100% - 24px);background:rgba(20,20,20,.92);border:1px solid #444;border-radius:10px;padding:12px 14px;box-shadow:0 6px 24px rgba(0,0,0,.5)}
#card img{width:100%;height:170px;object-fit:contain;background:#fff;border-radius:6px;margin-bottom:8px}
#card b{font-size:16px}#card p{margin:4px 0 8px;color:#c9c9c4}
#card .pr{font-size:20px;font-weight:700;color:#e2622f}#card .pr span{font-size:12.5px;color:#a3a39e;font-weight:400;margin-left:8px}
#card a{display:inline-block;margin-top:8px;color:#8fb8f0;text-decoration:none}
#card .x{position:absolute;right:6px;top:6px;border:0;background:none;font-size:20px;padding:0 6px}
#card .nt{font-size:12.5px;color:#a3a39e;margin:6px 0 0}
#var{display:none;position:fixed;left:12px;top:56px;bottom:46px;width:340px;max-width:calc(100% - 24px);overflow:auto;background:rgba(20,20,20,.93);border:1px solid #444;border-radius:10px;padding:10px 12px;box-shadow:0 6px 24px rgba(0,0,0,.5)}
#var .vtop{display:flex;justify-content:space-between;align-items:center;font-size:16px}#var .vtop .x{border:0;background:none;font-size:20px;padding:0 6px}
#var .vsub{color:#a3a39e;font-size:12px;margin:4px 0 8px}
#var .vtot{position:sticky;top:-10px;background:#1b1b1b;border:1px solid #3a3a3a;border-radius:8px;padding:8px 10px;margin-bottom:8px;font-size:14px}#var .vtot b{color:#e2622f;font-size:18px}#var .vtot span{color:#a3a39e;margin-left:6px}
#var .vr{display:block;margin-top:6px;padding:3px 10px;font-size:12px}
#var .vi{border-top:1px solid #333;padding:8px 0}#var .vn{font-weight:600;margin-bottom:4px}
.vcs{display:flex;flex-direction:column;gap:4px;margin-top:6px}.vh{font-size:12px;color:#a3a39e}
.vc{display:flex;justify-content:space-between;gap:8px;text-align:left;border-radius:8px;padding:5px 9px;font-size:12.5px}.vc em{font-style:normal;color:#c9c9c4;white-space:nowrap}.vc.on em{color:#fff}
</style></head><body><canvas id="v"></canvas><div id="card"></div><div id="var"></div>
<div class="bar"><span id="title"></span><span id="btns" style="display:contents"></span></div>
<div id="help"></div><div id="links">__LINKS__</div>
<script src="../source-files/three.min.js"></script>
<script>{
__CODE__
}</script></body></html>'''

import json

# ---------------------------------------------------------------------------
# Options ("Варианти"): every product card can switch to 2-3 alternatives (alternatives.json). The current pick stays the
# default. A choice recolours its part of the 3D scene (rule: hex = materials of that colour, maps = textures, recoloured
# keeping their grain, box = the item's click boxes) and moves the running total (price difference + the 15% reserve).
RULES = {
 'room': {'up_floor': {'maps': ['floorTex', 'veneerTex']}, 'k_front': {'hex': [0x3a3b3d]}, 'k_F235': {'maps': ['stoneTex']},
          'k_sink2': {'hex': [0x090909, 0x1b1b1b, 0x0e0e0e]}, 'up_sofa': {'hex': [0x4a4846]}, 'f_bench': {'hex': [0x141414]},
          'up_table': {}, 'f_rug': {'maps': ['rugTex']}, 'up_gateleg': {'box': 1}, 'f_chair': {'hex': [0x1c1c1c]},
          'f_frame': {'box': 1}, 't_curtain': {'hex': [0xdcdbd7]}, 'up_pendant': {'hex': [0x121212]}, 'up_spot': {'hex': [0xf4f4f2]},
          'm_skirting': {'hex': [0x0d0d0d]}, 'm_ac': {'hex': [0xf2f2f0]}},
 'bath': {'b_wood.jpg': {'maps': ['woodV']}, 'b_black.jpg': {'maps': ['blackTile']}, 'b_ceil.png': {'maps': ['slatTex'], 'hex': [0x96683f]},
          'b_vanity2.jpg': {'hex': [0x161616, 0x1c1c1c, 0x0f0f0f]}, 'b_rail.png': {'box': 1}},
}
TOTALS = {'room': 18883, 'bath': 9666}

def num(x): return float(str(x).replace(',', '').replace(' ', '').replace(' ', ''))
def money(v, bg):
    v = round(v); t = f'{v:,}'
    return t.replace(',', ' ') if bg else t

def var_data(key):
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'alternatives.json')
    if not os.path.exists(path): return None
    alts = json.load(open(path, encoding='utf-8')).get(key, {})
    c = CLICK[key]; cd = cards(c['board']); items = {i['id']: i for i in click_data(key)}; out = []
    for cid, (en, bg) in ((k, v[:2]) for k, v in cd.items()):
        if not alts.get(cid): continue
        it = items.get(cid, {})
        base = dict(en=list(en), bg=list(bg), photo=it.get('photo') or (cid if '.' in cid else cid + ('.png' if cid == 'm_switch' else '.jpg')), url=it.get('url', ''), note=None, color=None)
        rows = []
        for a in alts[cid]:
            pr = float(a['price_eur'])
            rows.append(dict(en=[a['name_en'], a['product_en'], money(pr, False), a['shop']], bg=[a['name_bg'], a['product_bg'], money(pr, True), a['shop']],
                             photo=a.get('photo', ''), url=a['url'], color=a.get('color_hex'), shape=a.get('shape'), note=dict(en=a.get('note_en', ''), bg=a.get('note_bg', '')), price=pr))
        for lg in ('en', 'bg'):
            labs = [re.split(r'[,(:]', r[lg][1])[0].strip() for r in rows]
            for r, lab in zip(rows, labs):
                r['lab_' + lg] = lab if len(lab) <= 40 and labs.count(lab) == 1 else r[lg][0]
        out.append(dict(id=cid, price=num(en[2]), base=base, alts=rows, rule=RULES[key].get(cid, {})))
    return out


# Shape builders: an option with a "shape" in alternatives.json is rebuilt, not only recoloured. Each builder removes the
# item's current meshes and adds new ones (keep=1 marks parts with a fixed colour; the rest still take the option's colour).
SHAPES_JS = {'room': r"""
const SHP={
up_sofa:(S,s)=>{VH.rm(S,o=>{const p=o.position;return p.x>2.5&&p.x<3.4&&p.z>.3&&p.z<2.45&&p.y<.9&&[0x4a4846,0xc8a77e,0x2e2d2c].includes(VH.hx(o))});
 const f=VH.M(0x4a4846,{roughness:1}),lg=VH.M(VH.c(s.leg),{roughness:.6}),xb=3.35,xf=xb-s.d,z0=1.375-s.w/2,z1=1.375+s.w/2,lh=s.legH,aw=.15;
 [[xf+.06,z0+.06],[xb-.06,z0+.06],[xf+.06,z1-.06],[xb-.06,z1-.06]].forEach(([x,z])=>VH.keep(VH.box(S,x-.02,x+.02,0,lh,z-.02,z+.02,lg)));
 VH.box(S,xf,xb,lh,lh+.16,z0,z1,f);const n=3,cw=(s.w-2*aw-.02)/n;
 for(let i=0;i<n;i++){const a=z0+aw+.01+i*cw;VH.box(S,xf+.02,xb-.2,lh+.16,lh+.29,a+.005,a+cw-.005,f);VH.box(S,xb-.33,xb-.2,lh+.29,s.back-.04,a+.005,a+cw-.005,f);}
 VH.box(S,xb-.2,xb,lh+.16,s.back,z0+aw,z1-aw,f);
 [[z0,z0+aw],[z1-aw,z1]].forEach(([a,b],k)=>{const top=lh+.46;
  if(s.arm==='soft'){VH.box(S,xf,xb,lh+.16,top-aw/2,a,b,f);const c=new THREE.Mesh(new THREE.CylinderGeometry(aw/2,aw/2,s.d,24),f);c.rotation.z=Math.PI/2;c.position.set((xf+xb)/2,top-aw/2,(a+b)/2);c.castShadow=true;S.add(c);}
  else if(s.arm==='flared'){VH.box(S,xf,xb,lh+.16,top-.06,a+(k?0:.02),b-(k?.02:0),f);VH.box(S,xf-.02,xb,top-.06,top,a-(k?0:.03),b+(k?.03:0),f);}
  else VH.box(S,xf,xb,lh+.16,top,a,b,f);});},
f_bench:(S,s)=>{VH.rm(S,o=>VH.hx(o)===0x141414);const z0=1.375-s.w/2,z1=1.375+s.w/2,body=VH.M(0x141414,{roughness:.55}),ln=VH.keep;
 if(s.doors){const fr=VH.M(VH.c(s.frame),{roughness:.45});[[.09,z0+.03],[.43,z0+.03],[.09,z1-.03],[.43,z1-.03]].forEach(([x,z])=>ln(VH.box(S,x-.012,x+.012,0,.12,z-.012,z+.012,fr)));
  VH.box(S,.06,.46,.12,.48,z0+.02,z1-.02,body);ln(VH.box(S,.06,.46,.48,.50,z0,z1,fr));ln(VH.box(S,.06,.46,.12,.48,z0,z0+.02,fr));ln(VH.box(S,.06,.46,.12,.48,z1-.02,z1,fr));
  [z0+s.w/3,z0+2*s.w/3].forEach(z=>ln(VH.box(S,.46,.462,.13,.47,z-.002,z+.002,fr)));ln(VH.box(S,.46,.462,.40,.402,z0+s.w/3,z0+2*s.w/3,fr));}
 else{const lg=VH.M(VH.c(s.leg),{roughness:.6});[[.1,z0+.08],[.42,z0+.08],[.1,z1-.08],[.42,z1-.08]].forEach(([x,z])=>ln(VH.box(S,x-.018,x+.018,0,.10,z-.018,z+.018,lg)));
  VH.box(S,.06,.46,.10,.50,z0,z1,body);const gr=VH.M(0x000000,{transparent:true,opacity:.35});if(s.fluted)for(let z=z0+.03;z<z1-.02;z+=.03)ln(VH.box(S,.46,.463,.12,.48,z,z+.006,gr));
  ln(VH.box(S,.46,.464,.12,.48,1.374,1.376,VH.M(0x0a0a0a)));}},
up_table:(S,s)=>{VH.rm(S,o=>{const h=VH.hx(o);return (h===0x161616||h===0x2a2a2a)&&o.position.x>1.5&&o.position.x<2.3});
 const t=VH.M(VH.c(s.top),{roughness:.6}),fr=VH.M(VH.c(s.frame),{roughness:.4,metalness:.3}),cx=1.9,cz=1.375,x0=cx-s.W/2,x1=cx+s.W/2,z0=cz-s.L/2,z1=cz+s.L/2,k=VH.keep;
 k(VH.box(S,x0,x1,s.H-.03,s.H,z0,z1,t));
 if(s.style==='box'){k(VH.box(S,x0+.02,x1-.02,.14,s.H-.03,z0+.02,z1-.02,t));[[x0+.04,z0+.04],[x1-.04,z0+.04],[x0+.04,z1-.04],[x1-.04,z1-.04]].forEach(([x,z])=>k(VH.box(S,x-.012,x+.012,0,.14,z-.012,z+.012,fr)));
  k(VH.box(S,x0+.03,x1-.03,.12,.14,z0+.03,z1-.03,fr));}
 else{const L=Math.hypot(s.W-.1,s.H-.04),a=Math.atan2(s.H-.04,s.W-.1);[z0+.08,z1-.08].forEach(z=>[a,-a].forEach(r=>{const m=new THREE.Mesh(new THREE.BoxGeometry(L,.03,.03),fr);m.rotation.z=r;m.position.set(cx,(s.H-.03)/2,z);m.castShadow=true;k(m);S.add(m);}));
  k(VH.box(S,cx-.015,cx+.015,(s.H-.03)/2-.015,(s.H-.03)/2+.015,z0+.08,z1-.08,fr));}},
f_rug:(S,s)=>{S.children.forEach(o=>{if(o.isMesh&&o.material.map&&o.material.map.image===rugTex.image){o.scale.x=s.rug[0]/1.7;o.scale.z=s.rug[1]/2.4;}});},
up_pendant:(S,s)=>{S.children.filter(o=>o.isMesh&&o.geometry.type==='LatheGeometry').forEach(o=>{const y0=o.position.y,pts=[];
  for(let i=0;i<=16;i++){const t=i/16;pts.push(s.pend==='cone'?new THREE.Vector2(.025+(s.r-.025)*t,s.h*(1-t)):new THREE.Vector2(.025+(s.r-.025)*Math.sin(t*Math.PI/2),s.h*Math.cos(t*Math.PI/2)));}
  o.geometry=new THREE.LatheGeometry(pts,40);o.position.y=y0+.22-s.h;
  if(s.pend==='dome'){const w=new THREE.Mesh(new THREE.LatheGeometry(pts.map(p=>new THREE.Vector2(p.x-.004,p.y)),40),VH.M(0xf2f2f0,{side:THREE.BackSide,roughness:.6}));w.position.copy(o.position);VH.keep(w);S.add(w);}
  S.children.forEach(b=>{if(b.isMesh&&b.material.isMeshBasicMaterial&&b.material.color.getHex()===0xfff0cc&&Math.abs(b.position.x-o.position.x)<.01&&Math.abs(b.position.z-o.position.z)<.01){const k=s.r*.85/.12;b.scale.set(k,k,1);b.position.y=o.position.y+.02;}});});},
up_spot:(S,s)=>{S.children.forEach(o=>{if(!o.isMesh)return;const ring=o.geometry.type==='CylinderGeometry'&&VH.hx(o)===0xf4f4f2,disc=o.material.isMeshBasicMaterial&&o.material.color.getHex()===0xfff3cf;
  if(s.scale&&(ring||disc))o.scale.set(s.scale,1,s.scale);if(s.lens&&disc)o.scale.set(s.lens/.07,1,s.lens/.07);});},
f_frame:(S,s)=>{VH.rm(S,o=>{const p=o.position;return p.x>5.6&&p.x<6.7&&p.z>2.79&&p.y>1.0&&p.y<1.7&&(VH.hx(o)===0x111111||o.material.map&&o.material.map.image===artTex.image)});
 const cx=6.15,cy=1.345,w=s.fw,h=s.fh,fr=VH.M(0x111111,{roughness:.5});let tx=artTex;
 if(s.art==='city'){tx=VH.tex(700,490,(g,W,H)=>{g.fillStyle='#ecebe7';g.fillRect(0,0,W,H);g.strokeStyle='#1a1a1a';let sd=3;const r=()=>(sd=sd*16807%2147483647)/2147483647;
  for(let i=0;i<70;i++){g.lineWidth=.6+r()*2.4;g.beginPath();if(r()<.5){const y=r()*H;g.moveTo(0,y);g.lineTo(W,y+(r()-.5)*60)}else{const x=r()*W;g.moveTo(x,0);g.lineTo(x+(r()-.5)*90,H)}g.stroke()}
  g.fillStyle='#1a1a1a';g.beginPath();g.moveTo(0,H*.72);g.bezierCurveTo(W*.3,H*.6,W*.6,H*.95,W,H*.8);g.lineTo(W,H);g.lineTo(0,H);g.fill();});}
 else VH.box(S,cx-w/2,cx+w/2,cy-h/2,cy+h/2,2.805,2.83,fr);
 const b=s.art==='city'?0:.02;VH.keep(VH.box(S,cx-w/2+b,cx+w/2-b,cy-h/2+b,cy+h/2-b,2.80,2.806,new THREE.MeshStandardMaterial({map:tx,roughness:s.art==='city'?.35:.9,metalness:s.art==='city'?.3:0}),false));},
k_sink2:(S,s)=>{VH.rm(S,o=>[0x1b1b1b,0x090909,0x0e0e0e].includes(VH.hx(o))&&o.position.z>3.0&&o.position.z<3.9&&o.position.x<.6);
 const z0=3.47-s.L/2,z1=3.47+s.L/2;VH.box(S,.08,.56,.925,.935,z0,z1,VH.M(0x1b1b1b,{roughness:.55}));VH.box(S,.13,.51,.90,.937,z0+.04,z0+.04+s.bowlL,VH.M(0x090909,{roughness:.5}));
 if(s.drainer)for(let z=z0+.04+s.bowlL+.05;z<z1-.04;z+=.03)VH.box(S,.16,.5,.936,.938,z,z+.008,VH.M(0x0e0e0e),false);},
a_hob:(S,s)=>{if(!s.downdraft)return;VH.rm(S,o=>{const p=o.position;return VH.hx(o)===0x111111&&p.x>.95&&p.x<1.65&&p.y>1.5&&p.z>3.9});
 VH.keep(VH.box(S,1.06,1.54,.93,.934,4.13,4.21,VH.M(0x2a2a2a,{roughness:.4,metalness:.4}),false));},
a_hood:(S,s)=>{VH.rm(S,o=>{const p=o.position;return VH.hx(o)===0x111111&&p.x>.95&&p.x<1.65&&p.y>1.5&&p.z>3.9});const bl=VH.M(0x111111,{roughness:.25,metalness:.2});
 VH.box(S,1.2,1.4,1.95,2.40,4.30,4.47,bl);VH.box(S,1.0,1.6,1.62,1.95,4.30,4.47,bl);const g=new THREE.Mesh(new THREE.BoxGeometry(.6,.015,.42),VH.M(0x050505,{roughness:.08,metalness:.5}));g.rotation.x=-.75;g.position.set(1.3,1.74,4.17);g.castShadow=true;VH.keep(g);S.add(g);},
k_F235:(S,s,col)=>{S.children.forEach(o=>{if(!o.isMesh||!o.material.map||o.material.map.image!==stoneTex.image||o.position.y<1.0)return;
  if(s.splash){const m=o.material.clone(),t=new THREE.CanvasTexture(retint(stoneTex.image,VH.c(s.splash)));t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.copy(o.material.map.repeat);m.map=t;o.material=m;VH.keep(o);}
  if(s.splashH){o.scale.y=s.splashH/.63;o.position.y=.92+s.splashH/2;}});}
};""", 'bath': r"""
const SHP={
'b_bath.jpg':(S,s)=>{if(s.front!=='tiled')return;VH.rm(S,o=>VH.hx(o)===0xf7f7f5&&Math.abs(o.position.x-1.62)<.02&&Math.abs(o.position.z-.35)<.02&&o.position.y<.4);
 const w=M0(0xf7f7f5,{roughness:.25});VH.box(S,.77,2.47,.50,.56,0,.70,w);VH.box(S,.80,2.44,0,.50,.02,.66,w);
 VH.box(S,.81,2.47,0,.50,.66,.70,tiled(woodV,1.2/1.66,1.2/.5,{roughness:.5}));VH.box(S,.77,.81,0,.50,0,.70,tiled(woodV,1.2/.7,1.2/.5,{roughness:.5}));},
'b_shower.jpg':(S,s)=>{VH.rm(S,o=>{const p=o.position,m=o.material;return (m.transparent&&p.x>1.6&&p.x<2.48&&p.z>1.0&&p.z<1.9)||(VH.hx(o)===0x111111&&((p.x<1.7&&p.z>1.0&&p.z<1.85)||(p.z>1.02&&p.z<1.05&&p.x>1.6&&p.x<2.48&&p.y>1.9)))});
 const top=.04+(s.glassH||1.96),t=s.frameT||.02,bl=M0(0x111111,{roughness:.45,metalness:.3}),gl=new THREE.MeshStandardMaterial({color:C.glass,transparent:true,opacity:s.frameT?.2:.16,roughness:.05});
 VH.box(S,1.67,1.68,.04,top,1.03,1.83,gl,false);VH.box(S,1.67,2.47,.04,top,1.03,1.04,gl,false);
 VH.box(S,1.675-t/2,1.675+t/2,top-t,top,1.03,1.83,bl);VH.box(S,1.67,2.47,top-t,top,1.035-t/2,1.035+t/2,bl);VH.box(S,1.675-t/2,1.675+t/2,.04,top,1.035-t/2,1.035+t/2,bl);VH.box(S,1.675-t/2,1.675+t/2,.04,top,1.83-t,1.83,bl);},
'b_showersys.jpg':(S,s)=>{S.children.forEach(o=>{if(o.isMesh&&o.geometry.type==='CylinderGeometry'&&o.geometry.parameters.radiusTop===.13)o.geometry=new THREE.BoxGeometry(.25,.012,.25);});},
'b_wc.jpg':(S,s)=>{if(!s.bowl)return;const m=M0(VH.c(s.bowl),{roughness:.35});S.children.forEach(o=>{const p=o.position;if(o.isMesh&&VH.hx(o)===0xf7f7f5&&p.x>.6&&p.x<1.0&&p.z>1.3&&p.y<.5){o.material=m;VH.keep(o);}});},
'b_vanity2.jpg':(S,s)=>{VH.rm(S,o=>{const p=o.position;return p.x<.47&&p.y>.43&&p.y<1.03&&p.z>.9&&p.z<1.6});
 const zc=1.25,w=s.vw,d=s.vd,z0=zc-w/2,z1=zc+w/2,bl=M0(0x111111,{roughness:.45,metalness:.3});
 VH.box(S,0,d,.26,.82,z0,z1,M0(0x161616,{roughness:.75}));VH.box(S,0,d,.82,.86,z0,z1,M0(0x1c1c1c,{roughness:.4}));VH.box(S,.04,d-.03,.855,.861,z0+.04,z1-.04,M0(0x0f0f0f,{roughness:.25}),false);
 VH.box(S,.02,.045,.86,1.0,zc-.015,zc+.015,bl);VH.box(S,.02,.10,.975,.995,zc-.01,zc+.01,bl);VH.box(S,d-.012,d-.002,.255,.26,z0+.02,z1-.02,new THREE.MeshBasicMaterial({color:0xffc98a}),false);},
'b_mirror.jpg':(S,s)=>{VH.rm(S,o=>{const p=o.position;return p.x<.03&&p.y>1.0&&p.y<1.82&&p.z>.97&&p.z<1.53});const bl=M0(0x111111,{roughness:.45,metalness:.3}),mi=M0(0xd9e1e5,{roughness:.1,metalness:.6}),gw=new THREE.MeshBasicMaterial({color:0xffd7a6});
 if(s.mirror==='round'){const c=new THREE.Mesh(new THREE.CylinderGeometry(s.d/2,s.d/2,.02,64),mi);c.rotation.z=Math.PI/2;c.position.set(.012,1.42,1.25);S.add(c);
  const f=new THREE.Mesh(new THREE.TorusGeometry(s.d/2,.012,10,64),bl);f.rotation.y=Math.PI/2;f.position.set(.02,1.42,1.25);S.add(f);const g=new THREE.Mesh(new THREE.TorusGeometry(s.d/2-.03,.004,6,64),gw);g.rotation.y=Math.PI/2;g.position.set(.024,1.42,1.25);S.add(g);}
 else{const y0=1.42-s.h/2,y1=1.42+s.h/2,z0=1.25-s.w/2,z1=1.25+s.w/2;VH.box(S,0,.02,y0,y1,z0,z1,bl);VH.box(S,.0,.024,y0+.02,y1-.02,z0+.02,z1-.02,mi);VH.box(S,0,.026,y1-.06,y1-.05,z0+.06,z1-.06,gw,false);}},
'b_rail.png':(S,s)=>{const rm=VH.rm(S,o=>{const p=o.position;return VH.hx(o)===0x111111&&p.x>1.17&&p.x<1.65&&p.y>.29&&p.y<1.11&&p.z>1.7});if(!rm.length)return;
 const zs=rm.map(o=>o.position.z),zf=Math.min(...zs)-.0125,zb=zf+.025,cx=1.41,x0=cx-s.rw/2,x1=cx+s.rw/2,y0=.30,y1=.30+s.rh,bl=M0(0x111111,{roughness:.45,metalness:.3});
 [x0,x1].forEach(x=>VH.box(S,x-.012,x+.012,y0,y1,zf,zb,bl));for(let y=y0+.06;y<y1-.02;y+=.1)VH.box(S,x0,x1,y,y+.02,zf+.005,zb,bl);},
'b_black.jpg':(S,s,col)=>{const tw=s.tile[0],th=s.tile[1],c=col||0x1a1a1a,r=(c>>16)&255,g0=(c>>8)&255,b=c&255;
 const T=VH.tex(1024,1024,(g,W,Hh)=>{g.fillStyle=`rgb(${r},${g0},${b})`;g.fillRect(0,0,W,Hh);for(let i=0;i<12000;i++){const v=rnd()*14-7|0;g.fillStyle=`rgba(${r+v},${g0+v},${b+v},.35)`;g.fillRect(rnd()*W,rnd()*Hh,3,3)}
  g.fillStyle='rgba(12,12,12,.9)';for(let k=0;k<2;k++){g.fillRect(0,k*Hh/2,W,3);g.fillRect(k*W/2,0,3,Hh)}});
 S.children.forEach(o=>{if(!o.isMesh||!o.material.map||o.material.map.image!==blackTile.image)return;const m=o.material.clone(),t=T.clone();t.needsUpdate=true;t.repeat.set(o.material.map.repeat.x*1.2/(2*tw),o.material.map.repeat.y*1.2/(2*th));m.map=t;o.material=m;VH.keep(o);});},
'b_spot.jpg':(S,s)=>{const bl=M0(0x111111,{roughness:.5});S.children.filter(o=>o.isMesh&&o.material.isMeshBasicMaterial&&o.material.color.getHex()===0xffe0b0).forEach(o=>{
 if(s.square){o.geometry=new THREE.BoxGeometry(.06,.01,.06);VH.box(S,o.position.x-.05,o.position.x+.05,H-.004,H-.001,o.position.z-.05,o.position.z+.05,bl,false);}
 else{const r=new THREE.Mesh(new THREE.CylinderGeometry(.06,.06,.004,32),bl);r.position.set(o.position.x,H-.003,o.position.z);S.add(r);}});}
};"""}


SHAPES_JS['room'] += r"""
Object.assign(SHP,{
k_front:(S,s,col)=>{const R=[['x',.58,2.47,3.07,.08,.88],['x',.58,3.07,3.47,.08,.88],['x',.58,3.47,3.87,.08,.88],['x',.58,3.87,4.47,.08,.88],['z',3.89,.6,1.0,.08,.48],['z',3.89,.6,1.0,.48,.88],['z',3.89,1.0,1.6,.08,.48],['z',3.89,1.0,1.6,.48,.88],['z',3.89,1.6,1.77,.08,.88],['z',3.89,1.77,2.37,.08,.48],['z',3.89,1.77,2.37,.48,.88],['z',3.89,2.80,3.40,.08,.88],['z',3.89,2.80,3.40,.88,2.28]];
 const c=col||0x3a3b3d,dk=VH.M(VH.mul(c,.55),{roughness:.8}),hd=VH.M(0x111111,{roughness:.35,metalness:.4});
 const face=(ax,f,a0,a1,y0,y1,d,m)=>VH.keep(ax==='x'?VH.box(S,f,f+d,y0,y1,a0,a1,m,false):VH.box(S,a0,a1,y0,y1,f-d,f,m,false));
 R.forEach(([ax,f,a0,a1,y0,y1])=>{
  if(s.grip)face(ax,f,a0+.003,a1-.003,y1-.024,y1-.004,.005,dk);
  if(s.framed){const b=.05,t=.014;face(ax,f,a0+b,a1-b,y1-b-t,y1-b,.006,dk);face(ax,f,a0+b,a1-b,y0+b,y0+b+t,.006,dk);face(ax,f,a0+b,a0+b+t,y0+b,y1-b,.006,dk);face(ax,f,a1-b-t,a1-b,y0+b,y1-b,.006,dk);
   const m=(a0+a1)/2;if(y1-y0>1)face(ax,f,a0+.035,a0+.05,y0+.45,y0+.75,.025,hd);else face(ax,f,m-.06,m+.06,y1-.085,y1-.07,.025,hd);}});},
k_F235:(S,s,col)=>{const c=col||0x141414,r=c>>16&255,g0=c>>8&255,b=c&255;let T=null;
 if(s.top)T=VH.tex(1024,512,(g,W,H)=>{g.fillStyle=`rgb(${r},${g0},${b})`;g.fillRect(0,0,W,H);
  if(s.top==='oak'){for(let k=0;k<260;k++){const y0=Math.random()*H,a=.05+Math.random()*.12;g.strokeStyle=Math.random()<.5?`rgba(30,20,12,${a})`:`rgba(170,130,95,${a})`;g.lineWidth=.6+Math.random()*2.2;g.beginPath();g.moveTo(0,y0);for(let x=0;x<=W;x+=40)g.lineTo(x,y0+Math.sin(x/(90+k)+k)*4);g.stroke()}
   for(let i=0;i<7;i++){const x=Math.random()*W,y=Math.random()*H;g.fillStyle='rgba(40,26,16,.45)';g.beginPath();g.ellipse(x,y,14,5,0,0,7);g.fill()}}
  else{for(let i=0;i<9000;i++){const v=Math.random()*18|0;g.fillStyle=`rgba(${r+v},${g0+v},${b+v},.25)`;g.fillRect(Math.random()*W,Math.random()*H,2,2)}
   if(s.top==='fleck')for(let i=0;i<900;i++){g.fillStyle=`rgba(235,235,230,${.25+Math.random()*.6})`;g.fillRect(Math.random()*W,Math.random()*H,1.2+Math.random()*1.6,1.2+Math.random()*1.6)}}});
 S.children.forEach(o=>{if(!o.isMesh||!o.material.map||o.material.map.image!==stoneTex.image)return;const back=o.position.y>1.0;
  if(back&&s.splash){const m=o.material.clone(),t=new THREE.CanvasTexture(retint(stoneTex.image,VH.c(s.splash)));t.wrapS=t.wrapT=THREE.RepeatWrapping;m.map=t;o.material=m;VH.keep(o);}
  else if(T){const m=o.material.clone();m.map=T;m.roughness=s.top==='fleck'?.35:.6;o.material=m;VH.keep(o);}
  if(back&&s.splashH){o.scale.y=s.splashH/.63;o.position.y=.92+s.splashH/2;}});},
k_tap:(S,s)=>{VH.rm(S,o=>VH.hx(o)===0x111111&&o.position.x<.36&&o.position.z>3.28&&o.position.z<3.46&&o.position.y>.93);const bl=VH.M(0x111111,{roughness:.3,metalness:.3});
 const cyl=(r,h,x,y,z,rz)=>{const m=new THREE.Mesh(new THREE.CylinderGeometry(r,r,h,16),bl);m.position.set(x,y,z);if(rz)m.rotation.z=rz;m.castShadow=true;S.add(m);return m;};
 if(s.tap==='swivel'){cyl(.024,.16,.1,1.01,3.34);cyl(.013,.24,.21,1.10,3.34,Math.PI/2+.12);cyl(.016,.04,.32,1.07,3.34);cyl(.008,.09,.1,1.12,3.30,0).rotation.x=-.6;}
 else{cyl(.022,.40,.1,1.13,3.34);cyl(.02,.16,.17,1.31,3.34,Math.PI/2+.5);cyl(.026,.09,.24,1.26,3.34,.5);VH.box(S,.075,.09,1.05,1.12,3.36,3.40,bl);}},
a_hob:(S,s)=>{const ln=VH.M(0x5a5a5a,{roughness:.4}),ring=(x,z,r)=>{const t=new THREE.Mesh(new THREE.TorusGeometry(r,.0025,6,40),ln);t.rotation.x=Math.PI/2;t.position.set(x,.9315,z);VH.keep(t);S.add(t);};
 if(s.downdraft){VH.rm(S,o=>{const p=o.position;return VH.hx(o)===0x111111&&p.x>.95&&p.x<1.65&&p.y>1.5&&p.z>3.9});
  VH.keep(VH.box(S,1.06,1.54,.93,.934,4.13,4.21,VH.M(0x2a2a2a,{roughness:.4,metalness:.4}),false));[[1.17,3.99],[1.43,3.99],[1.17,4.35],[1.43,4.35]].forEach(([x,z])=>ring(x,z,.07));}
 if(s.frame){VH.keep(VH.box(S,1.025,1.575,.913,.927,3.905,4.435,VH.M(0x8c8c8c,{roughness:.3,metalness:.7}),false));[[1.17,4.04,.08],[1.43,4.04,.06],[1.17,4.30,.06],[1.43,4.30,.09]].forEach(([x,z,r])=>ring(x,z,r));VH.keep(VH.box(S,1.16,1.44,.93,.9325,3.94,3.955,ln,false));}
 if(s.flex)[[1.07,1.28],[1.32,1.53]].forEach(([a,b])=>{[[a,b,3.96,3.964],[a,b,4.376,4.38],[a,a+.004,3.96,4.38],[b-.004,b,3.96,4.38]].forEach(([x0,x1,z0,z1])=>VH.keep(VH.box(S,x0,x1,.93,.9315,z0,z1,ln,false)));});},
a_oven:(S,s)=>{const hm=VH.M(VH.c(s.handle),{roughness:.3,metalness:.6});VH.keep(VH.box(S,1.86,2.28,1.395,1.415,3.857,3.872,hm));[1.88,2.26].forEach(x=>VH.keep(VH.box(S,x-.006,x+.006,1.40,1.41,3.872,3.88,hm)));
 if(s.display)VH.keep(VH.box(S,1.98,2.16,1.43,1.465,3.879,3.8815,new THREE.MeshBasicMaterial({color:s.display==='steam'?0x7fd6ff:0xffa040}),false));},
a_micro:(S,s)=>{if(s.panel)VH.keep(VH.box(S,2.20,2.335,1.51,1.85,3.878,3.882,VH.M(VH.c(s.panel),{roughness:.4,metalness:.3}),false));
 if(s.handle){const hm=VH.M(0x111111,{roughness:.3,metalness:.5});VH.keep(VH.box(S,1.86,2.28,1.80,1.815,3.86,3.874,hm));}
 if(s.buttons)for(let i=0;i<4;i++)VH.keep(VH.box(S,2.25,2.29,1.76-i*.06,1.78-i*.06,3.874,3.878,new THREE.MeshBasicMaterial({color:0x9a9a9a}),false));},
a_hood:(S,s)=>{VH.rm(S,o=>{const p=o.position;return VH.hx(o)===0x111111&&p.x>.95&&p.x<1.65&&p.y>1.5&&p.z>3.9});const bl=VH.M(0x111111,{roughness:.25,metalness:.2});
 if(s.hood==='angled'){VH.box(S,1.2,1.4,1.95,2.40,4.30,4.47,bl);VH.box(S,1.0,1.6,1.62,1.95,4.30,4.47,bl);const g=new THREE.Mesh(new THREE.BoxGeometry(.6,.015,.42),VH.M(0x050505,{roughness:.08,metalness:.5}));g.rotation.x=-.75;g.position.set(1.3,1.74,4.17);g.castShadow=true;VH.keep(g);S.add(g);}
 else{VH.box(S,1.0,1.6,1.58,1.625,3.97,4.47,bl);VH.box(S,1.21,1.39,1.625,2.40,4.25,4.47,bl);VH.keep(VH.box(S,1.05,1.55,1.578,1.58,4.0,4.42,VH.M(0x2a2a2a,{roughness:.6}),false));}},
up_floor:(S,s,col)=>{const c=col||0x2d221b,r0=c>>16&255,g0=c>>8&255,b0=c&255,ppm=512;
 const T=VH.tex(2048,2048,(g,W,H)=>{const rows=Math.max(1,Math.round(4/s.pw)),ph=H/rows;
  for(let r=0;r<rows;r++){let x=-Math.random()*s.Lmax*ppm;while(x<W){const L=(s.Lmin+Math.random()*(s.Lmax-s.Lmin))*ppm,v=Math.random()*.3+.85;
   g.fillStyle=`rgb(${r0*v|0},${g0*v|0},${b0*v|0})`;g.fillRect(x,r*ph,L,ph);
   for(let k=0;k<(s.grain||26);k++){const y0=r*ph+Math.random()*ph,a=.04+Math.random()*.08;g.strokeStyle=Math.random()<.5?`rgba(15,10,8,${a})`:`rgba(${Math.min(255,r0*2.4)|0},${Math.min(255,g0*2.4)|0},${Math.min(255,b0*2.4)|0},${a})`;g.lineWidth=.6+Math.random()*1.6;g.beginPath();g.moveTo(x,y0);for(let q=0;q<=L;q+=60)g.lineTo(x+q,y0+Math.sin(q/(90+k*7)+k)*2.2);g.stroke()}
   for(let k=0;k<(s.knots||0);k++)if(Math.random()<.5){g.fillStyle='rgba(20,12,8,.45)';g.beginPath();g.ellipse(x+Math.random()*L,r*ph+Math.random()*ph,9+Math.random()*8,4,0,0,7);g.fill()}
   g.fillStyle='rgba(12,9,7,.6)';g.fillRect(x,r*ph,s.bevel?4:2,ph);x+=L}
   g.fillStyle='rgba(12,9,7,.55)';g.fillRect(0,r*ph,W,s.bevel?3:1.5)}});T.repeat.set(.25,.25);
 S.children.forEach(o=>{if(o.isMesh&&o.material.map&&o.material.map.image===floorTex.image){const m=o.material.clone();m.map=T;m.roughness=s.rough||.55;o.material=m;VH.keep(o);}});},
m_skirting:(S,s,col)=>{const gl=new THREE.MeshBasicMaterial({color:0xffd59a});S.children.filter(o=>o.isMesh&&VH.hx(o)===0x0d0d0d).forEach(o=>{const p=o.geometry.parameters,thinX=p.width<p.depth,t=thinX?p.width:p.depth,len=thinX?p.depth:p.width;
  const c=thinX?o.position.x:o.position.z;let wf=c<(thinX?3.5:2.2)?c-t/2:c+t/2;const dir=c<(thinX?3.5:2.2)?1:-1;if(!thinX&&c>2.8&&c<2.86)wf=2.83;
  const nt=s.thick||t,nh=s.h||.06;o.geometry=thinX?new THREE.BoxGeometry(nt,nh,len):new THREE.BoxGeometry(len,nh,nt);o.position.y=nh/2;if(thinX)o.position.x=wf+dir*nt/2;else o.position.z=wf+dir*nt/2;
  if(s.led){const f=wf+dir*(nt+.001);const e=thinX?new THREE.Mesh(new THREE.BoxGeometry(.002,.008,len-.02),gl):new THREE.Mesh(new THREE.BoxGeometry(len-.02,.008,.002),gl);e.position.set(thinX?f:o.position.x,.03,thinX?o.position.z:f);S.add(e);}
  if(s.top){const tp=thinX?new THREE.Mesh(new THREE.BoxGeometry(nt,.006,len),VH.M(VH.mul(col||0x1c1c1c,1.6))):new THREE.Mesh(new THREE.BoxGeometry(len,.006,nt),VH.M(VH.mul(col||0x1c1c1c,1.6)));tp.position.set(o.position.x,nh-.003,o.position.z);VH.keep(tp);S.add(tp);}});},
m_led:(S,s,col)=>{S.children.forEach(o=>{if(o.isMesh&&o.material.isMeshBasicMaterial&&o.material.color.getHex()===0xffd59a){o.material=new THREE.MeshBasicMaterial({color:VH.c(s.glow)});const p=o.geometry.parameters;if(s.wide){if(p.width<p.depth&&p.width<.03)o.scale.x=2.2;else if(p.depth<.03)o.scale.z=2.2;}}});
 S.children.filter(o=>o.isPointLight).forEach(l=>l.intensity*=s.boost||1);},
m_switch:(S,s)=>{const fr=VH.M(VH.c(s.frame),{roughness:s.gloss?.25:.55}),ins=VH.M(VH.c(s.insert),{roughness:.5}),dk=VH.M(0x0a0a0a,{roughness:.6});
 const plate=(ax,f,u,y,n,kind)=>{const w=s.size*n,h=s.size,t=.01,u0=u-w/2,dir=ax==='zs'?-1:ax==='zn'?1:1;
  const B=(a0,a1,y0,y1,d0,d1,m)=>VH.keep(ax==='x'?VH.box(S,f+d0,f+d1,y0,y1,a0,a1,m,false):VH.box(S,a0,a1,y0,y1,f+dir*d1,f+dir*d0,m,false));
  const Bn=(a0,a1,y0,y1,d0,d1,m)=>ax==='zs'?VH.keep(VH.box(S,a0,a1,y0,y1,f-d1,f-d0,m,false)):B(a0,a1,y0,y1,d0,d1,m);
  Bn(u0,u0+w,y-h/2,y+h/2,0,t,fr);
  for(let i=0;i<n;i++){const a=u0+i*s.size+s.border,b=u0+(i+1)*s.size-s.border;
   if(kind==='s'){Bn(a,b,y-h/2+s.border,y+h/2-s.border,t,t+.004,ins);Bn(a+.004,b-.004,y-.001,y+.001,t+.004,t+.005,dk);}
   else{Bn(a,b,y-h/2+s.border,y+h/2-s.border,t,t+.003,ins);const m=(a+b)/2;Bn(m-.017,m+.017,y-.017,y+.017,t+.003,t+.0035,dk);}}};
 plate('zs',4.47,4.60,1.05,3,'s');plate('zs',4.455,.45,1.10,2,'s');plate('zs',2.83,5.29,1.05,1,'s');plate('zs',4.455,.80,1.10,2,'p');plate('zs',4.47,4.75,.30,1,'p');
 plate('x',.015,2.70,1.10,2,'p');plate('x',.015,4.15,1.10,2,'p');},
m_ac:(S,s)=>{VH.rm(S,o=>{const p=o.position;return p.x>4.7&&p.x<5.0&&p.y>1.9&&p.y<2.3&&p.z>2.85&&p.z<3.95});
 const w=s.w,h=s.h,d=s.d,z0=3.395-w/2,z1=3.395+w/2,x1=4.99,x0=x1-d,y1=2.25,y0=y1-h,bd=VH.M(0xf2f2f0,{roughness:.35});
 VH.box(S,x0+(s.round?d/2:0),x1,y0,y1,z0,z1,bd);if(s.round){const c=new THREE.Mesh(new THREE.CylinderGeometry(d/2,d/2,w,32,1,false,0,Math.PI),bd);c.rotation.x=Math.PI/2;c.rotation.z=Math.PI/2;c.position.set(x0+d/2,(y0+y1)/2,3.395);c.scale.set(1,1,h/d);S.add(c);}
 if(s.front)VH.keep(VH.box(S,x0-.004,x0+.002,y0+.07,y1-.01,z0+.01,z1-.01,VH.M(VH.c(s.front),{roughness:.3}),false));
 VH.keep(VH.box(S,x0+.01,x0+.05,y0-.002,y0+.004,z0+.06,z1-.06,VH.M(0x3a3a3a),false));if(s.led)VH.keep(VH.box(S,x0-.005,x0,y0+.04,y0+.05,z1-.12,z1-.08,new THREE.MeshBasicMaterial({color:0x6fd0ff}),false));},
f_chair:(S,s,col)=>{const stack=S.children.some(o=>o.isMesh&&VH.hx(o)===0x1c1c1c&&o.position.x>6.98&&Math.abs(o.position.y-.41)<.01);VH.rm(S,o=>VH.hx(o)===0x1c1c1c&&o.position.x>4.7);
 const seat=VH.M(0x1c1c1c,{roughness:s.soft?1:.6}),fr=VH.keep,frm=VH.M(VH.c(s.frame),{roughness:.4,metalness:.3});
 if(stack){const th=s.soft?.055:.035;for(let i=0;i<4;i++){const x1=7.17-th*i,x0=x1-th+.005;VH.box(S,x0,x1,.06,.82,2.05,2.5,seat);fr(VH.box(S,x0-.002,x1+.002,0,.86,2.06,2.08,frm));fr(VH.box(S,x0-.002,x1+.002,0,.86,2.47,2.49,frm));}return;}
 const chair=(cx,cz,bx,bz)=>{[[-.18,-.18],[.18,-.18],[-.18,.18],[.18,.18]].forEach(([dx,dz])=>fr(VH.box(S,cx+dx-.012,cx+dx+.012,0,.44,cz+dz-.012,cz+dz+.012,frm)));
  VH.box(S,cx-.2,cx+.2,.44,.44+(s.soft?.06:.02),cz-.2,cz+.2,seat);const y0=s.low?.62:.5,y1=s.low?.84:.86,bt=s.soft?.05:.02;
  if(bz){fr(VH.box(S,cx-.19,cx-.17,.44,.86,cz+bz*.19-.01,cz+bz*.19+.01,frm));fr(VH.box(S,cx+.17,cx+.19,.44,.86,cz+bz*.19-.01,cz+bz*.19+.01,frm));VH.box(S,cx-.18,cx+.18,y0,y1,cz+bz*.19-bt/2,cz+bz*.19+bt/2,seat);}
  else{fr(VH.box(S,cx+bx*.19-.01,cx+bx*.19+.01,.44,.86,cz-.19,cz-.17,frm));fr(VH.box(S,cx+bx*.19-.01,cx+bx*.19+.01,.44,.86,cz+.17,cz+.19,frm));VH.box(S,cx+bx*.19-bt/2,cx+bx*.19+bt/2,y0,y1,cz-.18,cz+.18,seat);}};
 chair(5.05,2.455,-1,0);chair(6.95,2.455,1,0);chair(5.65,1.84,0,-1);chair(6.35,1.86,0,-1);},
t_curtain:(S,s,col)=>{const m=new THREE.MeshStandardMaterial({color:col||0xdcdbd7,roughness:1,transparent:!!s.sheer,opacity:s.sheer||1});
 S.children.forEach(o=>{if(!o.isMesh||VH.hx(o)!==0xdcdbd7)return;o.material=m;VH.keep(o);if(s.heavy){const p=o.geometry.parameters;if(p.width<p.depth)o.scale.x=1.7;else o.scale.z=1.7;}});},
t_track:(S,s,col)=>{const m=VH.M(col||0xdddddd,{roughness:.4,metalness:.2}),zs=s.double?[.10,.15]:[.125];
 zs.forEach(z=>{VH.keep(VH.box(S,.05,5.25,hc(z)-.03,hc(z)-.02,z-.006,z+.006,m,false));for(let x=.15;x<5.2;x+=.07)VH.keep(VH.box(S,x,x+.012,hc(z)-.045,hc(z)-.03,z-.004,z+.004,m,false));});
 (s.double?[7.06,7.11]:[7.085]).forEach(x=>{for(let z=1.45;z<2.8;z+=.25)VH.keep(VH.box(S,x-.006,x+.006,hc(z)-.03,hc(z)-.02,z,Math.min(z+.25,2.8),m,false));});},
up_spot:(S,s)=>{S.children.forEach(o=>{if(!o.isMesh)return;const ring=o.geometry.type==='CylinderGeometry'&&VH.hx(o)===0xf4f4f2,disc=o.material.isMeshBasicMaterial&&o.material.color.getHex()===0xfff3cf;
  if(s.scale&&(ring||disc))o.scale.set(s.scale,1,s.scale);if(s.lens&&disc)o.scale.set(s.lens/.07,1,s.lens/.07);if(s.flat){if(disc)o.scale.set(1.2,1,1.2);if(ring)o.visible=false;}});},
f_rug:(S,s,col)=>{const c=col||0x96846a,r=c>>16&255,g0=c>>8&255,b=c&255;let T=null;
 if(s.pat)T=VH.tex(512,512,(g,W,H)=>{g.fillStyle=`rgb(${r},${g0},${b})`;g.fillRect(0,0,W,H);
  if(s.pat==='jute'){for(let y=0;y<H;y+=8)for(let x=(y/8%2)*6;x<W;x+=12){g.fillStyle=`rgba(${r*.7|0},${g0*.7|0},${b*.7|0},.6)`;g.beginPath();g.ellipse(x,y,6,3.5,.5,0,7);g.fill()}}
  else if(s.pat==='woven'){g.strokeStyle=`rgba(${r*.82|0},${g0*.82|0},${b*.82|0},.8)`;g.lineWidth=2;for(let k=-H;k<W;k+=32){g.beginPath();g.moveTo(k,0);g.lineTo(k+H,H);g.stroke();g.beginPath();g.moveTo(k+H,0);g.lineTo(k,H);g.stroke()}}
  else{for(let y=0;y<H;y+=6)for(let x=0;x<W;x+=6){const v=Math.random()*30-15|0;g.fillStyle=`rgba(${r+v},${g0+v},${b+v},.7)`;g.fillRect(x,y,5,5)}}});
 S.children.forEach(o=>{if(o.isMesh&&o.material.map&&o.material.map.image===rugTex.image){if(s.rug){o.scale.x=s.rug[0]/1.7;o.scale.z=s.rug[1]/2.4;}if(T){const m=o.material.clone();T.repeat.set(2,2);m.map=T;o.material=m;VH.keep(o);}}});}
});

const BASESW={frame:'#3c3c3e',insert:'#47474b',size:.084,border:.01};
function ALWAYS(S){if(!(vsel.m_switch|0))SHP.m_switch(S,BASESW);}
"""
SHAPES_JS['bath'] += r"""
function bathSel(id){const V=VARS.find(x=>x.id===id);if(!V)return null;const i=vsel[id]|0;return i?V.alts[i-1]:null;}
const TIMG={};Object.keys(TEXIMG).forEach(k=>{TIMG[k]=TEXIMG[k].map(u=>{if(!u)return null;const im=new Image();im.onload=()=>{scenes={};draw();};im.src=u;return im;});});
const timg=(id,i)=>{const a=TIMG[id];const im=a&&(a[i]||null);return im&&im.complete&&im.naturalWidth?im:null;};
function bathTiles(S){if(S.userData.tilesDone)return;S.userData.tilesDone=1;
 const iw=vsel['b_wood.jpg']|0,ib=vsel['b_black.jpg']|0,W=bathSel('b_wood.jpg'),B=bathSel('b_black.jpg'),A=bathSel('');const ga=A&&A.shape||{};
 const gw=ga.groutWood?VH.c(ga.groutWood):0x1e1712,gb=ga.groutBlack?VH.c(ga.groutBlack):0x2e2e2e,rgb=c=>`rgb(${c>>16&255},${c>>8&255},${c&255})`;
 const pw=timg('b_wood.jpg',iw);
 if(pw){const T=VH.tex(1024,1024,(g,Wd,Hh)=>{const n=6,s=Wd/n;let sd=5;const r=()=>(sd=sd*16807%2147483647)/2147483647;
   for(let c=0;c<n;c++){const off=(c%3)*Hh/3;for(let k=-1;k<2;k++){const y0=off+k*Hh;g.save();g.translate(c*s+s/2,y0+Hh/2);if(r()<.5)g.scale(-1,1);if(r()<.5)g.scale(1,-1);g.drawImage(pw,-s/2,-Hh/2,s,Hh);g.restore();
     g.fillStyle=rgb(gw);g.fillRect(c*s,y0-1,s,3);}
    g.fillStyle=rgb(gw);g.fillRect(c*s,0,2,Hh);}});
  S.children.forEach(o=>{if(o.isMesh&&o.material.map&&o.material.map.image===woodV.image){const m=o.material.clone(),t=T.clone();t.needsUpdate=true;t.repeat.copy(o.material.map.repeat);m.map=t;m.color.setHex(0xffffff);o.material=m;VH.keep(o);}});}
 const pb=timg('b_black.jpg',ib),bs=B&&B.shape||{},tw=(bs.tile||[.6,.6])[0],th=(bs.tile||[.6,.6])[1];
 if(pb){const T=VH.tex(1024,Math.round(1024*th/tw),(g,Wd,Hh)=>{let sd=9;const r=()=>(sd=sd*16807%2147483647)/2147483647;
   for(let a=0;a<2;a++)for(let b=0;b<2;b++){g.save();g.translate(a*Wd/2+Wd/4,b*Hh/2+Hh/4);const q=r();if(tw===th)g.rotate(Math.floor(q*4)*Math.PI/2);else if(q<.5)g.rotate(Math.PI);g.drawImage(pb,-Wd/4,-Hh/4,Wd/2,Hh/2);g.restore();}
   g.fillStyle=rgb(gb);for(let k=0;k<2;k++){g.fillRect(0,k*Hh/2-1,Wd,3);g.fillRect(k*Wd/2-1,0,3,Hh);}});
  S.children.forEach(o=>{if(!o.isMesh||!o.material.map||o.material.map.image!==blackTile.image)return;const m=o.material.clone(),t=T.clone();t.needsUpdate=true;t.repeat.set(o.material.map.repeat.x*1.2/(2*tw),o.material.map.repeat.y*1.2/(2*th));m.map=t;m.color.setHex(0xffffff);o.material=m;VH.keep(o);});}}
Object.assign(SHP,{
'b_wood.jpg':S=>bathTiles(S),'b_black.jpg':S=>bathTiles(S),'':S=>bathTiles(S),
'b_bath.jpg':(S,s)=>{if(s.front==='panel'){[1.2,1.75].forEach(x=>VH.keep(VH.box(S,x-.002,x+.002,.03,.53,.70,.705,M0(0xd8d8d6),false)));VH.keep(VH.box(S,.77,2.47,.02,.04,.70,.705,M0(0xd8d8d6),false));return;}
 if(s.front!=='tiled')return;VH.rm(S,o=>VH.hx(o)===0xf7f7f5&&Math.abs(o.position.x-1.62)<.02&&Math.abs(o.position.z-.35)<.02&&o.position.y<.4);
 const w=M0(0xf7f7f5,{roughness:.25});VH.box(S,.77,2.47,.50,.56,0,.70,w);VH.box(S,.80,2.44,0,.50,.02,.66,w);
 VH.box(S,.81,2.47,0,.50,.66,.70,tiled(woodV,1.2/1.66,1.2/.5,{roughness:.5}));VH.box(S,.77,.81,0,.50,0,.70,tiled(woodV,1.2/.7,1.2/.5,{roughness:.5}));},
'b_bathmix.jpg':(S,s)=>{VH.rm(S,o=>VH.hx(o)===0x111111&&o.position.x>2.36&&o.position.y>.7&&o.position.y<1.06&&o.position.z>.25&&o.position.z<.56);const bl=M0(0x111111,{roughness:.45,metalness:.3});
 const cyl=(r,h,x,y,z,rot)=>{const m=new THREE.Mesh(new THREE.CylinderGeometry(r,r,h,20),bl);m.position.set(x,y,z);if(rot==='x')m.rotation.x=Math.PI/2;if(rot==='z')m.rotation.z=Math.PI/2;S.add(m);return m;};
 if(s.mix==='bar'){cyl(.028,.32,2.44,.75,.35,'x');[.19,.51].forEach(z=>cyl(.034,.05,2.43,.75,z,'z'));cyl(.014,.12,2.38,.72,.35,'z');}
 else{cyl(s.slim?.022:.03,s.slim?.12:.16,2.44,.75,.35,'x');[.27,.43].forEach(z=>cyl(.008,.05,2.43,.78,z));cyl(.012,s.slim?.15:.12,2.38,.74,.35,'z');}
 VH.box(S,2.445,2.47,.85,1.05,.50,.53,bl);if(s.slim)cyl(.016,.2,2.43,.95,.515);},
'b_wc.jpg':(S,s)=>{S.children.forEach(o=>{const p=o.position;if(!(o.isMesh&&VH.hx(o)===0xf7f7f5&&p.x>.6&&p.x<1.0&&p.z>1.3&&p.y<.5))return;
  if(s.bowl){o.material=M0(VH.c(s.bowl),{roughness:.35});VH.keep(o);}
  if(o.geometry.type==='CylinderGeometry'){const pr=o.geometry.parameters;if(s.form==='square')o.geometry=pr.height>.1?new THREE.BoxGeometry(.34,.2,.36):new THREE.BoxGeometry(.36,.025,.37);if(s.form==='round'){o.scale.set(.93,1,1.38);}}});},
'b_basinmix.jpg':(S,s)=>{VH.rm(S,o=>VH.hx(o)===0x111111&&o.position.x<.15&&o.position.y>.85&&o.position.y<1.2&&o.position.z>1.2&&o.position.z<1.3);const bl=M0(0x111111,{roughness:.4,metalness:.3});
 const vx=S.children.some(o=>o.isMesh&&VH.hx(o)===0x161616&&o.position.x<.2&&o.geometry.parameters&&o.geometry.parameters.width<.3)?.03:.055;
 const c=(r,h,x,y,z,rz)=>{const m=new THREE.Mesh(new THREE.CylinderGeometry(r,r,h,20),bl);m.position.set(x,y,z);if(rz)m.rotation.z=rz;S.add(m);};
 if(s.tall){c(.017,.26,vx,.99,1.25);const t=new THREE.Mesh(new THREE.TorusGeometry(.05,.012,10,24,Math.PI),bl);t.position.set(vx+.05,1.12,1.25);S.add(t);c(.012,.04,vx+.1,1.10,1.25);}
 else{c(.022,.15,vx,.935,1.25);c(.011,.11,vx+.06,.99,1.25,Math.PI/2+.15);VH.box(S,vx-.012,vx+.012,1.01,1.02,1.25,1.33,bl);}},
'b_acc.jpg':(S,s)=>{const bl=M0(0x111111,{roughness:.45,metalness:.3}),c=(r,h,x,y,z,rot)=>{const m=new THREE.Mesh(new THREE.CylinderGeometry(r,r,h,s.square?4:20),bl);m.position.set(x,y,z);if(rot==='z')m.rotation.z=Math.PI/2;if(rot==='x')m.rotation.x=Math.PI/2;if(s.square)m.rotation.y=Math.PI/4;S.add(m);return m;};
 const zf=1.83;
 if(s.square){VH.box(S,.33,.37,.66,.70,zf-.012,zf,bl);VH.box(S,.33,.50,.66,.68,zf-.07,zf-.05,bl);VH.box(S,.48,.50,.62,.68,zf-.07,zf-.05,bl);}
 else{c(.018,.012,.35,.68,zf-.006,'x');c(.008,.15,.42,.68,zf-.06,'z');c(.008,.05,.35,.68,zf-.03,'x');}
 const roll=new THREE.Mesh(new THREE.CylinderGeometry(.055,.055,.1,24),M0(0xf4f4f2,{roughness:.9}));roll.rotation.z=Math.PI/2;roll.position.set(.43,.62,zf-.06);S.add(roll);
 [.32,.48].forEach(x=>{if(s.square)VH.box(S,x-.012,x+.012,1.55,1.60,1.96,2.01,bl);else{c(.012,.05,x,1.58,1.985,'x');}});
 VH.box(S,.22,.31,.06,.40,zf-.09,zf-.01,s.square?bl:M0(0x111111,{roughness:.3,metalness:.4}));if(!s.square)c(.04,.34,.265,.23,zf-.05);},
'b_fan.jpg':(S,s)=>{VH.rm(S,o=>{const p=o.position;return p.x>2.0&&p.x<2.22&&p.y>1.9&&p.y<2.12&&p.z<.04});const m=M0(VH.c(s.col),{roughness:.5});
 if(s.round){const c=new THREE.Mesh(new THREE.CylinderGeometry(.085,.085,.03,40),m);c.rotation.x=Math.PI/2;c.position.set(2.11,2.01,.015);S.add(c);for(let i=-2;i<=2;i++)VH.box(S,2.05,2.17,2.01+i*.025-.003,2.01+i*.025+.003,.03,.034,M0(0x050505),false);}
 else{VH.box(S,1.99,2.23,1.90,2.14,0,.022,m);VH.box(S,2.01,2.21,1.92,2.12,.022,.026,M0(0x1e1e1e,{roughness:.4}));VH.keep(VH.box(S,2.20,2.21,2.10,2.11,.026,.028,new THREE.MeshBasicMaterial({color:0x6fd0ff}),false));}},
'b_ceil.png':(S,s,col)=>{const c=col||0x96683f,r0=c>>16&255,g0=c>>8&255,b0=c&255;
 const T=VH.tex(1024,256,(g,W,Hh)=>{const n=Math.round(1/s.slat),w=W/n;for(let i=0;i<n;i++){const v=Math.random()*.16+.92;g.fillStyle=`rgb(${Math.min(255,r0*v)|0},${Math.min(255,g0*v)|0},${Math.min(255,b0*v)|0})`;g.fillRect(i*w,0,w,Hh);
  for(let q=0;q<14;q++){g.fillStyle=Math.random()<.5?`rgba(60,35,18,${.08+Math.random()*.12})`:`rgba(255,220,180,${.05+Math.random()*.08})`;g.fillRect(i*w+Math.random()*w,0,1+Math.random()*2,Hh)}
  g.fillStyle='rgba(30,18,10,.95)';g.fillRect(i*w,0,Math.max(2,w*s.gap),Hh)}});
 S.children.forEach(o=>{if(o.isMesh&&o.material.map&&o.material.map.image===slatTex.image){const m=o.material.clone(),t=T.clone();t.needsUpdate=true;t.repeat.copy(o.material.map.repeat);m.map=t;o.material=m;VH.keep(o);}});},
'b_led.jpg':(S,s)=>{S.children.forEach(o=>{if(o.isMesh&&o.material.isMeshBasicMaterial&&o.material.color.getHex()===0xffc98a)o.material=new THREE.MeshBasicMaterial({color:VH.c(s.glow)});if(o.isPointLight&&o.color.getHex()===0xffb36b)o.intensity*=s.boost;});}
});

function ALWAYS(S){bathTiles(S);if(!(vsel['b_acc.jpg']|0))SHP['b_acc.jpg'](S,{});}
"""

# Real product photos for the bathroom wall and floor tiles (cropped to the tile face), embedded as data URLs because a
# page opened from disk may not put local image files into WebGL. Index 0 = current pick, then the alternatives in order.
def tex_images(key):
    if key != 'bath': return {}
    from PIL import Image
    import base64, io
    here = os.path.dirname(os.path.abspath(__file__)); alts = json.load(open(os.path.join(here, 'alternatives.json'), encoding='utf-8'))['bath']
    out = {}
    for cid, plank in (('b_wood.jpg', True), ('b_black.jpg', False)):
        lst = []
        for ph in [cid] + [a.get('photo', '') for a in alts.get(cid, [])]:
            if not ph: lst.append(''); continue
            im = Image.open(os.path.join(here, 'photos', ph)).convert('RGB')
            bb = im.convert('L').point(lambda v: 255 if v < 232 else 0).getbbox() or (0, 0, im.width, im.height)
            im = im.crop(bb); w, h = im.size; m = .04
            im = im.crop((int(w * m), int(h * m), int(w * (1 - m)), int(h * (1 - m))))
            if plank:
                if im.width > im.height: im = im.rotate(90, expand=True)
                im = im.resize((170, 1024), Image.LANCZOS)
            else:
                im = im.resize((512, 512) if abs(im.width - im.height) < .2 * im.width else ((512, 256) if im.width > im.height else (256, 512)), Image.LANCZOS)
                if im.height > im.width: im = im.rotate(90, expand=True)
                tgt = [0x24, 0x3a, 0x44][len(lst)] if len(lst) < 3 else 0x30   # matt black as it looks laid (shop photos read grey)
                from PIL import ImageStat
                k = tgt / max(1, ImageStat.Stat(im.convert('L')).mean[0]); im = im.point(lambda v: min(255, int(v * k)))
            b = io.BytesIO(); im.save(b, 'JPEG', quality=86); lst.append('data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode())
        out[cid] = lst
    return out

VAR_JS = r'''
var RTC=new Map();
const TEXIMG=__TEXIMG__;
const VARS=__VARS__, VKEY='var3d___KEY__', VT0=__T0__, TEXN={__TEXN__};
let varOpen=false;const vsel=JSON.parse(localStorage.getItem(VKEY)||'{}');
const varCur=V=>{const i=vsel[V.id]|0;return i?V.alts[i-1]:V.base;};
const vfmt=n=>{n=Math.round(n);const a=Math.abs(n).toLocaleString('en-US');return L==='bg'?(n<0?'−':'')+a.replace(/,/g,' ')+' €':(n<0?'−':'')+'€'+a;};
function retint(img,hex){const k=hex+'|'+img.width+'|'+(img.__id||(img.__id=Math.random()));if(RTC.has(k))return RTC.get(k);
 const W=img.width,H=img.height,c=document.createElement('canvas');c.width=W;c.height=H;const g=c.getContext('2d');g.drawImage(img,0,0);const d=g.getImageData(0,0,W,H),p=d.data;
 let s=[0,0,0],n=0;for(let i=0;i<p.length;i+=64){s[0]+=p[i];s[1]+=p[i+1];s[2]+=p[i+2];n++;}
 const t=[(hex>>16)&255,(hex>>8)&255,hex&255],a=s.map(v=>v/n),la=(a[0]+a[1]+a[2])/3,lt=(t[0]+t[1]+t[2])/3,kk=Math.min(Math.max(lt/Math.max(la,1),.6),1.6);
 for(let i=0;i<p.length;i+=4)for(let j=0;j<3;j++)p[i+j]=Math.min(255,Math.max(0,t[j]+(p[i+j]-a[j])*kk));
 g.putImageData(d,0,0);RTC.set(k,c);return c;}
const M0=(c,o={})=>new THREE.MeshStandardMaterial(Object.assign({color:c,roughness:.8,metalness:0},o));
const VH={M:M0,c:h=>parseInt(h.slice(1),16),hx:o=>o.material&&o.material.color?o.material.color.getHex():-1,mul:(c,k)=>(Math.min(255,(c>>16&255)*k)<<16)|(Math.min(255,(c>>8&255)*k)<<8)|Math.min(255,(c&255)*k),keep:o=>{o.userData.keep=1;return o;},
 box:(S,x0,x1,y0,y1,z0,z1,m,cast=true)=>{const o=new THREE.Mesh(new THREE.BoxGeometry(x1-x0,y1-y0,z1-z0),m);o.position.set((x0+x1)/2,(y0+y1)/2,(z0+z1)/2);o.castShadow=cast;o.receiveShadow=true;S.add(o);return o;},
 rm:(S,f)=>{const r=S.children.filter(o=>o.isMesh&&!Array.isArray(o.material)&&f(o));r.forEach(o=>S.remove(o));return r;},
 tex:(w,h,draw)=>{const c=document.createElement('canvas');c.width=w;c.height=h;draw(c.getContext('2d'),w,h);const t=new THREE.CanvasTexture(c);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.anisotropy=8;return t;}};
function applyVar(S){VARS.forEach(V=>{const i=vsel[V.id]|0;if(!i)return;const A=V.alts[i-1];if(A.shape&&typeof SHP!=='undefined'&&SHP[V.id])SHP[V.id](S,A.shape,A.color?parseInt(A.color.slice(1),16):0);});
if(typeof ALWAYS==='function')ALWAYS(S);
const ms=[];S.traverse(o=>{if(o.isMesh&&o.material&&!Array.isArray(o.material))ms.push(o);});
 VARS.forEach(V=>{const i=vsel[V.id]|0;if(!i)return;const col=V.alts[i-1].color;if(!col)return;const hex=parseInt(col.slice(1),16),R=V.rule;
  const imgs=(R.maps||[]).map(n=>TEXN[n]&&TEXN[n].image).filter(Boolean),hx=R.hex||[];
  const bx=R.box?(ITEMS.find(x=>x.id===V.id)||{boxes:[]}).boxes:[];const swapped=new Map();
  ms.forEach(o=>{const m=o.material;if(m.isMeshBasicMaterial||o.userData.keep)return;
   if(m.map&&imgs.includes(m.map.image)){let nm=swapped.get(m);if(!nm){nm=m.clone();const t=new THREE.CanvasTexture(retint(m.map.image,hex));t.wrapS=m.map.wrapS;t.wrapT=m.map.wrapT;t.repeat.copy(m.map.repeat);t.offset.copy(m.map.offset);t.anisotropy=8;nm.map=t;swapped.set(m,nm);}o.material=nm;return;}
   if(m.map)return;
   const p=o.position,inBox=bx.some(b=>p.x>=b[0]-.02&&p.x<=b[1]+.02&&p.y>=b[2]-.02&&p.y<=b[3]+.02&&p.z>=b[4]-.02&&p.z<=b[5]+.02);
   if(hx.includes(m.color.getHex())||inBox){let nm=swapped.get(m);if(!nm){nm=m.clone();nm.color.setHex(hex);swapped.set(m,nm);}o.material=nm;}});});}
function varTotal(){let d=0;VARS.forEach(V=>{const i=vsel[V.id]|0;if(i)d+=V.alts[i-1].price-V.price;});return d;}
function varChips(V,small){const i=vsel[V.id]|0;const ch=(k,lbl,pr)=>`<button class="vc${k===i?' on':''}" data-v="${V.id}" data-k="${k}"><span>${lbl}</span><em>${pr}</em></button>`;
 return `<div class="vcs">${small?`<div class="vh">${L==='bg'?'Варианти':'Options'}</div>`:''}`+ch(0,(L==='bg'?'Сегашен: ':'Current: ')+V.base[L][1].split(/[,(:]/)[0].trim(),vfmt(V.price))+V.alts.map((a,k)=>ch(k+1,a['lab_'+L],(a.price>=V.price?'+':'')+vfmt(a.price-V.price))).join('')+'</div>';}
function varSet(id,k){if(k)vsel[id]=k;else delete vsel[id];localStorage.setItem(VKEY,JSON.stringify(vsel));scenes={};draw();varPanel();}
function varWire(root,it){root.querySelectorAll('.vc').forEach(b=>b.onclick=()=>{varSet(b.dataset.v,+b.dataset.k);const V=VARS.find(x=>x.id===b.dataset.v);card(ITEMS.find(x=>x.id===V.id)||Object.assign({id:V.id,boxes:[]},V.base));});}
function varPanel(){const P=document.getElementById('var');if(!varOpen){P.style.display='none';return;}const d=varTotal(),dt=Math.round(d*1.15);
 P.innerHTML=`<div class="vtop"><b>${L==='bg'?'Варианти':'Options'}</b><button class="x">×</button></div><p class="vsub">${L==='bg'?'Сегашният избор е по подразбиране. Кликнете вариант: стаята се променя и сумата се преизчислява (с 15% резерв).':'The current pick is the default. Click an option: the room changes and the total is recalculated (with the 15% reserve).'}</p>
 <div class="vtot">${L==='bg'?'Общо':'Total'}: <b>${vfmt(VT0+dt)}</b> <span>${dt?((dt>0?'+':'')+vfmt(dt)):(L==='bg'?'без промяна':'no change')}</span>${Object.keys(vsel).length?`<button class="vr">${L==='bg'?'Върни всички':'Reset all'}</button>`:''}</div>`+
 VARS.map(V=>`<div class="vi"><div class="vn">${V.base[L][0]}</div>${varChips(V,false)}</div>`).join('');
 P.querySelector('.x').onclick=()=>{varOpen=false;ui();varPanel();};const r=P.querySelector('.vr');if(r)r.onclick=()=>{Object.keys(vsel).forEach(k=>delete vsel[k]);varSet('',0);};
 varWire(P);P.style.display='block';}
'''
NAMES = {'room': ('Main room', 'Основно помещение'), 'bath': ('Bathroom', 'Баня'), 'house': ('Whole house', 'Цялата къща')}
def links(key):
    return ''.join(f'<a href="{k}.html" data-en="{NAMES[k][0]}" data-bg="{NAMES[k][1]}"></a>' for k in NAMES if k != key)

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
                 ('__TOG__', json.dumps(cfg['toggles'], ensure_ascii=False)), ('__ITEMS__', json.dumps(click_data(key), ensure_ascii=False))]:
        v = v.replace(a, b)
    if kimg:  # the room's worktop texture: load it, then start
        v = "const kimg=new Image();kimg.onload=()=>{const c=stoneTex.image,g=c.getContext('2d');g.drawImage(kimg,0,0,915,457,0,0,c.width,c.height);stoneTex.needsUpdate=true;scenes={};draw();};kimg.src='" + kimg.group(1) + "';\n" + v
    page = PAGE.replace('__FLIP__', 'transform:scaleX(-1)' if cfg['mirror'] else '').replace('__LINKS__', links(key))
    vd = var_data(key); vj = ''
    if vd:
        names = sorted({n for r in RULES[key].values() for n in r.get('maps', [])})
        vj = VAR_JS.replace('__VARS__', json.dumps(vd, ensure_ascii=False)).replace('__KEY__', key).replace('__T0__', str(TOTALS[key])).replace('__TEXN__', ','.join(names)).replace('__TEXIMG__', json.dumps(tex_images(key))) + SHAPES_JS.get(key, '')
        v = v.replace("scenes={};draw();};kimg.src=", "RTC.clear();scenes={};draw();};kimg.src=")
    page = page.replace('__CODE__', code + vj + v)
    open(os.path.join(out_dir, key + '.html'), 'w', encoding='utf-8').write(page)
    print('wrote', key)


# ---------------------------------------------------------------------------
# Whole house (../3d-view/house.html), laid out like the owner's Floor I / Floor II plans (1000010160 /
# 1000010159; not to scale), seen the same way: X across (corridor side = 0), Z down the plan (stair end = 0).
# Upstairs: the measured main room (its unmeasured 2.20 x 1.64 corner is the top of the upstairs corridor),
# the corridor running down to the exit, and a second living room (~20-25 m2, owner) behind the main
# room's south door. Downstairs: a wider corridor with the stair in the corner (room to pass it to the
# bathroom), the measured bathroom, two storage rooms and the bedroom. Everything but the two designed
# rooms is a grey placeholder. Floor level upstairs U = 2.70 (2.50 ceiling + slab).
# Main room: its model is mirrored (see the CSS flip of room.html), so X = 7.19 - its x, Z = its z.
# Bathroom: X = 2.20 + its x, Z = its z.
U, RL, HL, BX = 2.36, 7.19, 8.4, 2.20
def room_pt(p): return [round(RL - p[0], 3), round(p[1] + U, 3), round(p[2], 3)]
def room_box(b): return [round(v, 3) for v in (RL - b[1], RL - b[0], b[2] + U, b[3] + U, b[4], b[5])]
def bath_box(b): return [round(b[0] + BX, 3), round(b[1] + BX, 3), b[2], b[3], b[4], b[5]]

PLACEHOLDERS = [
 ('Corridor and stair', 'Entrance hall with the spiral stair (Ø1.2 m) in the corner; there is room to walk past it to the bathroom. Placeholder: not designed yet.',
  'Коридор и стълба', 'Входно антре с витата стълба (Ø1,2 м) в ъгъла; покрай нея се минава към банята. Засега само обем, не е проектирано.', [[0, 2.08, 0, 2.16, 0, HL]]),
 ('Storage: boiler, washer, wardrobe', 'Below the bathroom on the plan: the boiler, the washing machine and the wardrobe go here (not in this budget). Placeholder; size approximate.',
  'Склад: бойлер, пералня, гардероб', 'Под банята на плана: тук отиват бойлерът, пералнята и гардеробът (не са в бюджета). Засега само обем, размерът е приблизителен.', [[2.2, 4.67, 0, 2.16, 2.11, 4.25]]),
 ('Storage', 'Placeholder, door from outside. The house plan is not to scale, so its size is approximate.',
  'Склад', 'Засега само обем, вход отвън. Планът на къщата не е в мащаб, затова размерът е приблизителен.', [[4.77, 7.19, 0, 2.16, 0, 4.25]]),
 ('Bedroom', 'Placeholder: not designed yet. Size approximate (about 5.0 × 4.0 m).',
  'Спалня', 'Засега само обем, не е проектирана. Размерът е приблизителен (ок. 5,0 × 4,0 м).', [[2.2, 7.19, 0, 2.16, 4.35, HL]]),
 ('Open terrace', 'Open, roofed space at the top of the outside stair, with a railing and no outer walls; door into the second living room. Size approximate.',
  'Открита тераса', 'Открито пространство под покрива на върха на външната стълба, с парапет и без външни стени; врата към втората всекидневна. Размерът е приблизителен.', [[-.12, 2.08, U, U + 2.5, 5.9, HL + 1.1]]),
 ('Second living room', 'Behind the main room’s door, next to the kitchen. L-shaped, reaching back to the west wall, where it has a window. About 25 m² as drawn (you estimated 20–25). Placeholder.',
  'Втора всекидневна', 'Зад вратата на основното помещение, до кухнята. Г-образна, стига до западната стена, където има прозорец. Ок. 25 м² както е начертана (по ваша преценка 20–25). Засега само обем.', [[2.2, 7.19, U, U + 2.4, 4.59, HL], [0, 2.08, U, U + 2.4, 2.95, 5.8]]),
]

def house_items():
    out = []
    for r in click_data('room'):
        out.append(dict(r, boxes=[room_box(b) for b in r['boxes']]))
    for r in click_data('bath'):
        out.append(dict(r, boxes=[bath_box(b) for b in r['boxes']]))
    for en, ed, bg, bd, boxes in PLACEHOLDERS:
        out.append(dict(en=[en, ed, '', ''], bg=[bg, bd, '', ''], photo='', url='', boxes=boxes))
    return out

def scene_code(src):
    s = open(src, encoding='utf-8').read()
    code = s[s.index('<script>{') + len('<script>{'):]
    return s, code[:code.index('function render(')]

HOUSE_JS = r'''
const ROOMX=(function(){__RCODE__
return {build,stoneTex:typeof stoneTex!=='undefined'?stoneTex:null};})();
const BATHX=(function(){__BCODE__
return {build};})();
const U=2.36,HW=7.19,HL=8.4,HG=2.16,CW=2.08;   // house 7.19 x 8.4 (length a guess), corridor 2.08 wide on both floors
function lbl(t,x,y,z){const c=document.createElement('canvas'),g=c.getContext('2d'),f='600 40px "Segoe UI",system-ui,sans-serif';g.font=f;const w=Math.ceil(g.measureText(t).width)+48;c.width=w;c.height=72;
 if(MIRROR){g.translate(w,0);g.scale(-1,1);}g.fillStyle='rgba(20,20,20,.8)';g.beginPath();if(g.roundRect)g.roundRect(0,0,w,72,18);else g.rect(0,0,w,72);g.fill();
 g.font=f;g.fillStyle='#fff';g.textAlign='center';g.textBaseline='middle';g.fillText(t,w/2,38);
 const sp=new THREE.Sprite(new THREE.SpriteMaterial({map:new THREE.CanvasTexture(c),depthTest:false,transparent:true}));sp.scale.set(.42*w/72,.42,1);sp.position.set(x,y,z);sp.renderOrder=9;sp.raycast=()=>{};return sp;}
function take(src,g){[...src.children].forEach(c=>{if(c.isHemisphereLight||c.isDirectionalLight)return;if(c.isLight)c.castShadow=false;g.add(c);});}
function build(withCeiling,cut,o){   // o: 0 inside from above, 1 ground floor only, 2 outside with the roofs
 const groundOnly=o===1,outside=withCeiling||o===2;
 const S=new THREE.Scene(),upper=withCeiling||!groundOnly,lab=!withCeiling&&o!==2,T=(en,bg)=>L==='bg'?bg:en;
 const M=(c,o={})=>new THREE.MeshStandardMaterial(Object.assign({color:c,roughness:.85,metalness:0},o));
 const box=(x0,x1,y0,y1,z0,z1,mat,cast=true)=>{const m=new THREE.Mesh(new THREE.BoxGeometry(x1-x0,y1-y0,z1-z0),mat);m.position.set((x0+x1)/2,(y0+y1)/2,(z0+z1)/2);m.castShadow=cast;m.receiveShadow=true;S.add(m);return m;};
 const ext=M(0xebe7e0),part=M(0xd6d2cb),flr=M(0xb3ada4),brn=M(0x5a3a26,{roughness:.55}),gl=new THREE.MeshStandardMaterial({color:0xcfe0e8,transparent:true,opacity:.18,roughness:.05});
 // a wall along x (ax 'x': u = x, thickness z c0..c1) or along z; holes [u0,u1,y0,y1]
 const P=(ax,a,b,ya,yb,c0,c1,m,cs)=>ax==='x'?box(a,b,ya,yb,c0,c1,m,cs):box(c0,c1,ya,yb,a,b,m,cs);
 const wall=(ax,c0,c1,u0,u1,y0,y1,holes,m)=>{const B=(a,b,ya,yb)=>{if(b-a>.001&&yb-ya>.001)P(ax,a,b,ya,yb,c0,c1,m);};let u=u0;
  holes.slice().sort((p,q)=>p[0]-q[0]).forEach(([a,b,ya,yb])=>{B(u,a,y0,y1);B(a,b,y0,ya);B(a,b,yb,y1);u=b;});B(u,u1,y0,y1);};
 const win=(ax,c,a,b,ya,yb)=>{const d=.04;P(ax,a,b,ya,ya+.05,c-d,c+d,brn);P(ax,a,b,yb-.05,yb,c-d,c+d,brn);P(ax,a,a+.05,ya,yb,c-d,c+d,brn);P(ax,b-.05,b,ya,yb,c-d,c+d,brn);P(ax,a,b,ya,yb,c-.004,c+.004,gl,false);};
 const door=(ax,c,a,b)=>P(ax,a,b,0,2.0,c-.025,c+.025,brn);
 // ---- ground floor
 box(-.12,HW+.12,-.25,0,-.12,HL+.12,M(0x7d776f),false);
 box(0,CW,0,.004,0,HL,flr,false);box(2.2,HW,0,.004,2.11,HL,flr,false);box(4.77,HW,0,.004,0,2.11,flr,false);
 wall('x',-.12,-.005,-.12,HW+.12,0,U,[[2.85,3.67,1.30,1.90],[5.6,6.4,0,2.0]],ext);door('x',-.065,5.6,6.4);         // top: bathroom window, storage door
 wall('x',HL,HL+.12,-.12,HW+.12,0,U,[[.6,1.5,0,2.05],[5.9,7.0,.9,2.1]],ext);door('x',HL+.06,.6,1.5);win('x',HL+.06,5.9,7.0,.9,2.1);   // bottom: entrance, bedroom window
 {const ws=[[4.6,5.5],[5.9,6.8],[7.2,8.1]];wall('z',-.12,0,0,HL,0,U,ws.map(([a,b])=>[a,b,.9,2.0]),ext);ws.forEach(([a,b])=>win('z',-.06,a,b,.9,2.0));}
 wall('z',HW,HW+.12,0,HL,0,U,[],ext);   // east: no windows
 wall('z',CW,2.195,0,HL,0,HG,[[.10,.80,0,2.02],[2.9,3.7,0,2.02],[5.6,6.4,0,2.02]],part);       // corridor wall: bathroom, storage, bedroom doors
 box(4.675,4.77,0,HG,-.005,4.25,part);box(2.2,4.675,0,HG,2.015,2.11,part);box(2.2,2.405,0,HG,1.685,2.015,part);box(4.375,4.675,0,HG,1.835,2.015,part);
 box(2.2,HW,0,HG,4.25,4.35,part);
 {const b=BATHX.build(withCeiling,false,true),g=new THREE.Group();take(b,g);g.position.set(2.2,0,0);S.add(g);}
 if(lab&&groundOnly){[[T('Corridor','Коридор'),1.05,1.5,5.0],[T('Entrance','Вход'),1.05,1.1,8.0],[T('Stair','Стълба'),.65,2.0,.65],[T('Bathroom','Баня'),3.4,1.8,1.0],[T('Storage','Склад'),5.98,1.5,2.0],
  [T('Storage: boiler, washer, wardrobe','Склад: бойлер, пералня, гардероб'),3.45,1.5,3.2],[T('Bedroom','Спалня'),4.7,1.5,6.6]].forEach(a=>S.add(lbl(...a)));}
 // ---- slab with the stair opening, the main room (mirrored model), the upstairs corridor and the second living room
 if(upper){const sh=new THREE.Shape();sh.moveTo(-.12,-.12);sh.lineTo(HW+.12,-.12);sh.lineTo(HW+.12,HL+.12);sh.lineTo(-.12,HL+.12);sh.lineTo(-.12,-.12);
  const h=new THREE.Path();h.absarc(.645,.65,.62,0,Math.PI*2,true);sh.holes.push(h);const sg=new THREE.ExtrudeGeometry(sh,{depth:U-.015-HG,bevelEnabled:false,curveSegments:40});sg.rotateX(Math.PI/2);
  const sl=new THREE.Mesh(sg,M(0xf2f1ee));sl.position.y=U-.01;sl.receiveShadow=true;S.add(sl);
  const r=ROOMX.build(withCeiling,false,false),g=new THREE.Group();take(r,g);g.scale.x=-1;g.position.set(7.19,U,0);S.add(g);
  wall('z',-.12,0,2.95,5.9,U,U+2.5,[[4.2,5.4,U+.9,U+2.1]],ext);win('z',-.06,4.2,5.4,U+.9,U+2.1);   // west window of the second living room (photo), corridor window
  wall('x',HL,HL+.12,CW,HW+.12,U,U+2.5,[[3.6,5.6,U+1.0,U+2.1]],ext);
  win('x',HL+.06,3.6,5.6,U+1.0,U+2.1);
  wall('z',HW,HW+.12,4.59,HL+.12,U,U+2.5,[],ext);   // east: no windows
  wall('z',CW,2.2,5.8,HL+.12,U,U+2.5,[[6.5,7.9,U+.9,U+2.1]],ext);win('z',2.14,6.5,7.9,U+.9,U+2.1);wall('x',5.8,5.9,-.12,CW,U,U+2.5,[[.6,1.4,U,U+2.05]],ext);P('x',.6,1.4,U,U+2.0,5.925,5.975,brn);   // open roofed terrace at the top of the outside stair; door into the living room
  box(0,CW,U,U+.004,2.95,HL,flr,false);box(2.2,HW,U,U+.004,4.59,HL,flr,false);
  if(withCeiling){box(0,2.2,U+2.38,U+2.4,2.95,5.8,part);box(2.2,HW,U+2.38,U+2.4,4.59,HL,part);}
  if(lab)[[T('Main room: kitchen + living','Основно помещение: кухня + хол'),3.6,U+1.6,2.0],[T('Open terrace','Открита тераса'),1.05,U+1.3,7.4],
   [T('Second living room (~25 m²)','Втора всекидневна (~25 м²)'),4.7,U+1.4,6.4]].forEach(a=>S.add(lbl(...a)));}
 // ---- outside (photos): cream render with an ochre band upstairs, covered porch at the upstairs exit, outside stair along the front, roofs
 const con=M(0xc9c4bb),rl=M(0x6a5a3c,{roughness:.6,metalness:.3});
 if(upper){const och=M(0xd9a74a,{roughness:.9});box(CW,HW+.13,U+.5,U+.85,HL+.12,HL+.13,och,false);box(HW+.12,HW+.13,U+.5,U+.85,4.59,HL+.13,och,false);box(-.13,-.12,U+.5,U+.85,4.47,5.8,och,false);
  box(-.12,2.75,U-.15,U,HL+.12,HL+1.1,con);box(-.12,2.75,U+.9,U+.94,HL+1.06,HL+1.1,rl);box(-.12,-.08,U+.9,U+.94,5.9,HL+1.1,rl);for(let z=6.1;z<HL+1.05;z+=.3)box(-.11,-.09,U,U+.9,z,z+.02,rl);
  for(let x=0;x<2.7;x+=.3)box(x,x+.02,U,U+.9,HL+1.07,HL+1.09,rl);
  box(-.12,-.02,U,U+2.58,HL+1.0,HL+1.1,brn);box(2.65,2.75,U,U+2.58,HL+1.0,HL+1.1,brn);
}
 {const n=15,x0=5.7,run=(x0-2.75)/n,rise=U/n;for(let i=1;i<=n;i++)box(x0-i*run,x0-(i-1)*run,0,i*rise,HL+.12,HL+1.0,con);
  const r=new THREE.Mesh(new THREE.BoxGeometry(Math.hypot(x0-2.75,U),.04,.04),rl);r.position.set((x0+2.75)/2,U/2+.95,HL+.98);r.rotation.z=Math.atan2(U,-(x0-2.75));S.add(r);}
 if(outside){const rf=new THREE.MeshStandardMaterial({color:0x6b3a2c,roughness:.8,side:THREE.DoubleSide});
  const tri=(pts)=>{const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pts.flat(),3));g.computeVertexNormals();const m=new THREE.Mesh(g,rf);m.castShadow=true;m.receiveShadow=true;S.add(m);};
  // hipped roof over the old house (front part, porch included); ridge along the front
  const x0=-.6,x1=HW+.6,z0=4.45,z1=HL+1.35,y=U+2.58,d=(z1-z0)/2,zc=(z0+z1)/2,yr=y+d*.47;
  const A=[x0,y,z0],B=[x1,y,z0],C=[x1,y,z1],D=[x0,y,z1],E=[x0+d,yr,zc],F=[x1-d,yr,zc];
  tri([A,B,F,A,F,E,D,E,F,D,F,C,A,E,D,B,C,F]);
  // low mono-pitch roof over the main room, falling to the north (2.40 -> 2.12 m inside)
  const yz=z=>U+2.27+.0626*z;tri([[-.5,yz(-.5),-.5],[HW+.5,yz(-.5),-.5],[HW+.5,yz(4.6),4.6],[-.5,yz(-.5),-.5],[HW+.5,yz(4.6),4.6],[-.5,yz(4.6),4.6]]);
  box(-12,20,-.32,-.27,-10,22,M(0x7f9a5a,{roughness:1}),false);}
 S.add(new THREE.HemisphereLight(0xf3f1ec,0xd8cfc4,.72));
 const sun=new THREE.DirectionalLight(0xfff1dc,.55);sun.position.set(12,14,-4);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);sun.shadow.bias=-.0005;
 Object.assign(sun.shadow.camera,{left:-9,right:9,top:9,bottom:-9,near:1,far:45});sun.target.position.set(3.6,0,4.5);S.add(sun,sun.target);
 const fill=new THREE.DirectionalLight(0xffffff,.25);fill.position.set(-6,8,12);S.add(fill);
 return S;}
'''

hv = [('entry', 'Entrance', 'Входът', [1.0, 1.6, 8.1], [.9, 1.3, 1.0], 64),
      ('bedroom', 'Bedroom', 'Спалнята', [2.7, 1.6, 4.75], [6.8, 1.0, 8.0], 72),
      ('bath', 'Bathroom', 'Банята', [BX + .3, 1.62, .48], [BX + 2.4, 1.0, 1.25], 74)]
for k, en, bg, p, t, f in ROOMS['room']['views']:
    if k in ('door', 'kitchen'):
        hv.append(('m' + k, 'Main room' if k == 'door' else en, 'Основно помещение' if k == 'door' else bg, room_pt(p), room_pt(t), f))
hv.append(('terrace', 'Open terrace', 'Терасата', [1.6, U + 1.6, HL + .8], [.6, U + 1.1, 5.9], 70))
hv.append(('uliving', 'Second living room', 'Втората всекидневна', [6.6, U + 1.6, 8.0], [.5, U + 1.2, 4.0], 70))
hv.append(('street', 'From the street', 'От улицата', [10.5, 1.65, 17.0], [3.4, 2.6, 6.5], 58))
_, rcode = scene_code('room3d.html'); _, bcode = scene_code('bath3d.html')
rtail = open('room3d.html', encoding='utf-8').read()
kimg = re.search(r"const kimg=new Image\(\);.*?kimg\.src='(data:[^']*)';", rtail[rtail.index('function render('):], re.S)
v = VIEWER
for a, b in [('__MIRROR__', 'false'), ('__EYE__', '1.6'), ('__VIEWS__', json.dumps(hv, ensure_ascii=False)),
             ('__BOUNDS__', 'p=>{p.x=Math.min(Math.max(p.x,-8),15);p.z=Math.min(Math.max(p.z,-6),20);}'),
             ('const k=mode+(opt?1:0);', 'const k=mode+(+opt);'),
             ("if(__TOG__)add(__TOG__[L],opt,()=>{opt=!opt;ui();draw();});", "add(L==='bg'?'Само долният етаж':'Ground floor only',opt===1,()=>{opt=opt===1?0:1;mode='orbit';st.o=Object.assign({},ORBIT);ui();draw();});add(L==='bg'?'Отвън':'Outside',opt===2,()=>{opt=opt===2?0:2;mode='orbit';st.o=Object.assign({},opt===2?{t:[3.6,2.4,5.5],r:21,az:.45,el:.35}:ORBIT);ui();draw();});"),
             ('__ORBIT__', '{t:[3.6,1.3,4.5],r:17,az:.55,el:.9}'), ('__THIRD__', 'opt'), ('__BG__', '0xdde5ea'),
             ('__TITLE__', json.dumps({'en': 'Whole house in 3D (other rooms are placeholders)', 'bg': 'Цялата къща в 3D (другите стаи са условни)'}, ensure_ascii=False)),
             ('__ITEMS__', json.dumps(house_items(), ensure_ascii=False)),
             ('st.pos.y=EYE;', 'st.pos.y=st.pos.y>2.2?U+1.6:1.6;'),
             ('intersectObjects(scene().children,false)', 'intersectObjects(scene().children,true)')]:
    assert a in v, a
    v = v.replace(a, b)
if kimg:
    v = "const kimg=new Image();kimg.onload=()=>{const t=ROOMX.stoneTex;if(t){const c=t.image,g=c.getContext('2d');g.drawImage(kimg,0,0,915,457,0,0,c.width,c.height);t.needsUpdate=true;}scenes={};draw();};kimg.src='" + kimg.group(1) + "';\n" + v
page = PAGE.replace('__FLIP__', '').replace('__LINKS__', links('house'))
page = page.replace('__CODE__', HOUSE_JS.replace('__RCODE__', rcode).replace('__BCODE__', bcode) + v)
open(os.path.join(out_dir, 'house.html'), 'w', encoding='utf-8').write(page)
print('wrote house')
