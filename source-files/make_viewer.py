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
  ('k_F235', 'F235', [[0,.64,.86,.945,2.44,4.47],[.6,1.77,.86,.945,3.83,4.47]]),
  ('v_splash', None, [[0,.025,.92,1.56,2.47,4.47],[0,1.77,.92,1.56,4.445,4.47]]),
  ('k_sink2', 'KILSVIKEN', [[.08,.56,.89,.95,3.1,3.84]]),
  ('k_tap', 'DELSJÖN', [[.04,.36,.92,1.32,3.26,3.42]]),
  ('a_hob', 'VILSTA', [[1.03,1.57,.91,.945,3.91,4.43]]),
  ('a_hood', 'RULLBO', [[.99,1.61,1.54,2.45,3.96,4.47]]),
  ('a_oven', 'SPJUTBO', [[1.79,2.35,.87,1.49,3.85,3.91]]),
  ('a_micro', 'MATTRADITION', [[1.79,2.35,1.49,1.87,3.85,3.91]]),
  ('a_fridge2', 'TINAD', [[2.79,3.41,0,2.7,3.86,4.47]]),
  ('v_wallunits', None, [[.02,1.0,1.45,2.3,4.06,4.47]]),
  ('up_floor', 'Midnight Oak', [[-.2,7.4,-.02,.006,-.2,4.6]]),
  ('v_tvwall', None, [[.02,.05,0,2.45,.27,2.43]]),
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
  ('v_paint', None, [[-.2,7.4,0,2.6,-.2,4.7]]),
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
        elif cid in VIRTUAL[key]:
            en, bg = VIRTUAL[key][cid]; rec = dict(en=list(en), bg=list(bg), photo='', url='')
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
const R=new THREE.WebGLRenderer({canvas:cv,antialias:true,preserveDrawingBuffer:true});R.outputEncoding=THREE.sRGBEncoding;R.toneMapping=THREE.ACESFilmicToneMapping;R.toneMappingExposure=1.05;R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFSoftShadowMap;
R.setPixelRatio(Math.min(window.devicePixelRatio||1,2));
const cam=new THREE.PerspectiveCamera(62,1,.03,100);
let mode='look', opt=false, scenes={}, night=localStorage.getItem('night3d')==='1', decorOn=localStorage.getItem('decor3d')!=='0';
// Look layer (viewer only): colour-managed, filmic tone mapping, soft reflections from a small studio environment,
// and an evening mode where the LED strips, spots and pendants light the room.
// scenes being replaced go to STALE; after the next build, whatever the new scene no longer uses (geometry, textures,
// the old reflection map) is freed on the GPU. Shared textures and materials stay, so nothing is re-uploaded or recompiled.
let STALE=[];function clearScenes(){STALE.push(...Object.values(scenes));scenes={};}
function gpuRefs(S,g,t){S.traverse(o=>{if(o.geometry)g.add(o.geometry);(Array.isArray(o.material)?o.material:o.material?[o.material]:[]).forEach(m=>['map','bumpMap','emissiveMap','alphaMap','envMap'].forEach(k=>{if(m[k])t.add(m[k]);}));});}
function freeStale(){if(!STALE.length)return;const g=new Set(),t=new Set(),og=new Set(),ot=new Set();Object.values(scenes).forEach(S=>gpuRefs(S,g,t));
 STALE.forEach(S=>{gpuRefs(S,og,ot);if(S.userData.envRT)S.userData.envRT.dispose();});og.forEach(x=>{if(!g.has(x))x.dispose();});ot.forEach(x=>{if(!t.has(x)&&x!==GLOWT)x.dispose();});STALE=[];}
let PMG=null,CRT=null,CCAM=null;
const LIN=new WeakSet();let ENVD=null,ENVN=null,GLOWT=null;
function envTex(n){const pm=new THREE.PMREMGenerator(R),es=new THREE.Scene(),B=(c,k,x,y,z,a,b,d)=>{const m=new THREE.Mesh(new THREE.BoxGeometry(a,b,d),new THREE.MeshBasicMaterial({color:new THREE.Color(c).multiplyScalar(k),side:THREE.BackSide}));m.position.set(x,y,z);es.add(m);};
 B(n?0x2a2420:0xbfb8ae,n?.35:1,0,0,0,12,8,12);const P=(c,k,x,y,z,a,b,d)=>{const m=new THREE.Mesh(new THREE.BoxGeometry(a,b,d),new THREE.MeshBasicMaterial({color:new THREE.Color(c).multiplyScalar(k)}));m.position.set(x,y,z);es.add(m);};
 if(n){P(0xffc890,6,0,3.6,0,4,.1,.5);P(0xffc890,4,2.5,3.6,2,.4,.1,.4);P(0xffc890,4,-2.5,3.6,-2,.4,.1,.4);}else{P(0xffffff,5,0,2,-5.8,6,2.5,.1);P(0xfff4e6,3,5.8,2,0,.1,2.5,5);P(0xffffff,2,0,3.9,0,5,.1,5);}
 const t=pm.fromScene(es,.03).texture;pm.dispose();return t;}
function glowTex(){if(GLOWT)return GLOWT;const c=document.createElement('canvas');c.width=c.height=128;const g=c.getContext('2d'),r=g.createRadialGradient(64,64,0,64,64,64);
 r.addColorStop(0,'rgba(255,214,160,1)');r.addColorStop(.25,'rgba(255,190,120,.45)');r.addColorStop(1,'rgba(255,170,90,0)');g.fillStyle=r;g.fillRect(0,0,128,128);GLOWT=new THREE.CanvasTexture(c);return GLOWT;}
const NWARM=new THREE.Color(0xfff1e2);const FXT={};const FXK={exp:.72,nexp:1.25,nwt:.7,hemi:.6,sun:1.6,env:.55,glow:3.2,pl:.35,dpt:.45,npt:1.5,bump:.004};window.FXD={R,FXK,FXT,redraw:()=>{clearScenes();draw();},night:v=>{night=v;clearScenes();draw();},at:(x,y)=>{const r=cv.getBoundingClientRect();let X=(x-r.left)/r.width*2-1;if(MIRROR)X=-X;const c=new THREE.Raycaster();c.setFromCamera({x:X,y:-((y-r.top)/r.height*2-1)},cam);return c.intersectObjects(scene().children,true).slice(0,3).map(h=>({t:h.object.type,m:h.object.material&&h.object.material.type,c:h.object.material&&h.object.material.color&&h.object.material.color.getHexString(),e:h.object.material&&h.object.material.emissive&&h.object.material.emissive.getHexString(),map:!!(h.object.material&&h.object.material.map),d:+h.distance.toFixed(2),p:h.point.toArray().map(v=>+v.toFixed(2))}));}};
function enhance(S){R.toneMappingExposure=night?FXK.nexp:(typeof FXDAY!=='undefined'?FXDAY:FXK.exp);if(!ENVD){ENVD=envTex(0);ENVN=envTex(1);}S.environment=night?ENVN:ENVD;
 if(S.background&&S.background.isColor){if(night)S.background.setHex(0x0d1522);S.background.convertSRGBToLinear();}
 const glows=[],lights=[];S.updateMatrixWorld(true);
 S.traverse(o=>{if(o.isLight){lights.push(o);return;}if(!o.isMesh)return;(Array.isArray(o.material)?o.material:[o.material]).forEach(m=>{if(!m)return;
  if(!LIN.has(m)){LIN.add(m);if(m.color&&m.isMeshStandardMaterial&&(!m.map||m.userData.wood)&&!(m.metalness>.5)){const h={};m.color.getHSL(h);if(h.h>.025&&h.h<.14&&h.s>.3)m.color.setHSL(h.h,h.s*.7,h.l);}/* flat wood and leather tones: filmic tone mapping pushes them to orange */if(m.color)m.color.convertSRGBToLinear();if(m.emissive)m.emissive.convertSRGBToLinear();
   ['map','emissiveMap'].forEach(k=>{const t=m[k];if(t&&t.encoding!==THREE.sRGBEncoding){t.encoding=THREE.sRGBEncoding;t.needsUpdate=true;}});
   if(m.isMeshStandardMaterial){const mir=m.color&&Math.abs(m.color.r-0.6939)<.02&&Math.abs(m.color.b-0.7835)<.03&&m.roughness<=.16;
    if(mir){m.color.setRGB(.9,.92,.93);m.metalness=1;m.roughness=.02;m.envMapIntensity=1.25;m.userData.mir=1;}
    else m.envMapIntensity=FXK.env*(m.metalness>.3?1:m.roughness<.35?.8:.45);
    if(m.map&&!m.bumpMap&&!m.transparent&&!mir){m.bumpMap=m.map;m.bumpScale=FXK.bump;}}m.needsUpdate=true;}
  if(m.isMeshBasicMaterial&&m.color){const c=m.color;if(c.r>.6&&c.r>=c.g&&c.g>=c.b&&c.b<c.r*.85)glows.push(o);else if(night&&c.b>=c.r*.97&&c.r+c.g+c.b>1.6&&!m.map&&!o.userData.sky){o.userData.sky=1;o.material=m.clone();o.material.color.setHex(0x101a28).convertSRGBToLinear();}}});});
 lights.forEach(l=>{l.color.convertSRGBToLinear();if(l.groundColor)l.groundColor.convertSRGBToLinear();
  if(l.isHemisphereLight)l.intensity*=FXK.hemi;if(night){if(l.isHemisphereLight)l.intensity*=.16;else if(l.isDirectionalLight)l.intensity=0;else if(l.isPointLight){l.intensity*=FXK.npt;l.distance*=1.4;l.decay=1.6;if(!l.userData.wt){l.userData.wt=1;l.color.lerp(NWARM,FXK.nwt);}}}
  else if(l.isPointLight)l.intensity*=FXK.dpt;
  else if(l.isDirectionalLight&&l.castShadow){l.intensity*=FXK.sun;l.shadow.radius=3;}});
 if(night){const seen=[];glows.forEach(o=>{const m=o.material;if(!o.userData.gl){m.color.multiplyScalar(FXK.glow);o.userData.gl=1;}
  if(!o.geometry.boundingBox)o.geometry.computeBoundingBox();const bs=new THREE.Vector3();o.geometry.boundingBox.getSize(bs).multiply(o.getWorldScale(new THREE.Vector3()));if(Math.max(bs.x,bs.y,bs.z)>.35)return;
  const p=new THREE.Vector3();o.getWorldPosition(p);if(seen.some(q=>q.distanceToSquared(p)<.36))return;seen.push(p);
  const sp=new THREE.Sprite(new THREE.SpriteMaterial({map:glowTex(),blending:THREE.AdditiveBlending,depthWrite:false,transparent:true,opacity:.55}));sp.scale.set(.55,.55,1);sp.position.copy(p);S.add(sp);
  if(seen.length<=10){const pl=new THREE.PointLight(0xffc488,FXK.pl,4.2,1.7);pl.color.convertSRGBToLinear();pl.position.copy(p).add(new THREE.Vector3(0,-.12,0));S.add(pl);}});}
 if(typeof VARS!=='undefined'&&mode==='look'){try{if(!PMG){PMG=new THREE.PMREMGenerator(R);PMG.compileCubemapShader();CRT=new THREE.WebGLCubeRenderTarget(256,{generateMipmaps:true,minFilter:THREE.LinearMipmapLinearFilter});CCAM=new THREE.CubeCamera(.05,30,CRT);}const cc=CCAM;
  const c=typeof CUBEP!=='undefined'?CUBEP:[ORBIT.t[0],1.3,ORBIT.t[2]];cc.position.set(...c);let t=performance.now();const tm=R.toneMapping;R.toneMapping=THREE.NoToneMapping;const au=R.shadowMap.autoUpdate;R.shadowMap.autoUpdate=false;R.shadowMap.needsUpdate=true;cc.update(R,S);R.toneMapping=tm;R.shadowMap.autoUpdate=au;FXT.cube=performance.now()-t;t=performance.now();
  const er=PMG.fromCubemap(CRT.texture);S.userData.envRT=er;S.environment=er.texture;FXT.pmrem=performance.now()-t;}catch(e){console.warn(e);}}
 return S;}

function buildScene(){let t=performance.now();const s=mode==='look'?build(true,false,__THIRD__):build(false,true,__THIRD__);FXT.build=performance.now()-t;t=performance.now();s.background=new THREE.Color(mode==='look'?__BG__:0x141414);if(typeof applyVar==='function')applyVar(s);FXT.var=performance.now()-t;t=performance.now();enhance(s);FXT.enh=performance.now()-t;return s;}
function scene(){const k=mode+(opt?1:0);if(!scenes[k]){scenes[k]=buildScene();freeStale();}return scenes[k];}
function sceneSel(sel){const k=mode+(opt?1:0)+'|'+JSON.stringify(sel);if(!scenes[k]){const keep=Object.assign({},vsel);Object.keys(vsel).forEach(x=>delete vsel[x]);Object.assign(vsel,sel);try{scenes[k]=buildScene();}finally{Object.keys(vsel).forEach(x=>delete vsel[x]);Object.assign(vsel,keep);}}return scenes[k];}
let split=null;
const st={pos:new THREE.Vector3(),yaw:0,pitch:0,fov:62,o:Object.assign({},ORBIT)};
let anim=0,touring=false;
function glide(P,Y,Pi,F,ms,done){cancelAnimationFrame(anim);const a={p:st.pos.clone(),y:st.yaw,pi:st.pitch,f:st.fov},t0=performance.now();let dy=Y-a.y;dy=Math.atan2(Math.sin(dy),Math.cos(dy));
 const step=now=>{const k=Math.min((now-t0)/ms,1),e=k<.5?4*k*k*k:1-Math.pow(-2*k+2,3)/2;st.pos.lerpVectors(a.p,P,e);st.yaw=a.y+dy*e;st.pitch=a.pi+(Pi-a.pi)*e;st.fov=a.f+(F-a.f)*e;draw();if(k<1)anim=requestAnimationFrame(step);else{anim=0;if(done)done();}};anim=requestAnimationFrame(step);}
function viewPose(v){const[,,,p,t,f]=v;const d=new THREE.Vector3(t[0]-p[0],t[1]-p[1],t[2]-p[2]).normalize();return [new THREE.Vector3(...p),Math.atan2(d.x,d.z),Math.asin(d.y),f];}
function setView(v,instant){const[P,Y,Pi,F]=viewPose(v);if(instant||mode!=='look'){cancelAnimationFrame(anim);anim=0;st.pos.copy(P);st.yaw=Y;st.pitch=Pi;st.fov=F;mode='look';ui();draw();return;}ui();glide(P,Y,Pi,F,1100);}
function tour(on){touring=on;if(!on){cancelAnimationFrame(anim);anim=0;ui();return;}if(mode!=='look'){mode='look';}ui();let i=0;
 const next=()=>{if(!touring)return;const[P,Y,Pi,F]=viewPose(VIEWS[i++%VIEWS.length]);glide(P,Y-.35*sx,Pi,F,2600,()=>{if(touring)glide(P,Y+.35*sx,Pi,F,5200,next);});};next();}
['pointerdown','wheel'].forEach(t=>cv.addEventListener(t,()=>{if(touring)tour(false);else if(anim&&!touring){cancelAnimationFrame(anim);anim=0;}},{passive:true}));
addEventListener('keydown',e=>{if(touring&&/^(Arrow|Key[WASD]|Escape)/.test(e.code))tour(false);});
function snap(){const pr=R.getPixelRatio();R.setPixelRatio(Math.min(3,Math.max(2,pr)));draw();const c=document.createElement('canvas');c.width=cv.width;c.height=cv.height;const g=c.getContext('2d');
 if(MIRROR){g.translate(c.width,0);g.scale(-1,1);}g.drawImage(cv,0,0);g.setTransform(1,0,0,1,0,0);R.setPixelRatio(pr);draw();
 const k=c.width/1600,H=Math.round(64*k),title=document.getElementById('title').textContent;g.fillStyle='rgba(16,16,16,.72)';g.fillRect(0,c.height-H,c.width,H);
 g.fillStyle='#f2f2ef';g.font=`600 ${Math.round(24*k)}px "Segoe UI",system-ui,sans-serif`;g.textBaseline='middle';g.fillText(title,Math.round(24*k),c.height-H/2);
 if(typeof VARS!=='undefined'){const t=(L==='bg'?'Общо: ':'Total: ')+vfmt(VT0+Math.round(varTotal()*1.15));g.font=`700 ${Math.round(24*k)}px "Segoe UI",system-ui,sans-serif`;g.fillStyle='#e2622f';g.textAlign='right';g.fillText(t,c.width-Math.round(24*k),c.height-H/2);}
 const a=document.createElement('a');a.download=title.replace(/[^\w\u0400-\u04ff]+/g,'-').replace(/^-|-$/g,'')+(night?'-evening':'')+'.jpg';a.href=c.toDataURL('image/jpeg',.92);document.body.appendChild(a);a.click();a.remove();}
function draw(){const w=cv.clientWidth,h=cv.clientHeight;R.setSize(w,h,false);cam.aspect=w/h;
 if(mode==='look'){cam.fov=st.fov;cam.position.copy(st.pos);const c=Math.cos(st.pitch);cam.lookAt(st.pos.x+Math.sin(st.yaw)*c,st.pos.y+Math.sin(st.pitch),st.pos.z+Math.cos(st.yaw)*c);}
 else{const o=st.o;cam.fov=45;cam.position.set(o.t[0]+o.r*Math.sin(o.az)*Math.cos(o.el),o.t[1]+o.r*Math.sin(o.el),o.t[2]+o.r*Math.cos(o.az)*Math.cos(o.el));cam.lookAt(...o.t);}
 cam.updateProjectionMatrix();
 if(split&&typeof vsel!=='undefined'){const xs=Math.round(w*split.x),A=sceneSel(split.a);R.render(scene(),cam);R.setScissorTest(true);R.setScissor(MIRROR?w-xs:0,0,xs,h);R.autoClear=true;R.render(A,cam);R.setScissorTest(false);splitUI();}
 else R.render(scene(),cam);}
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
const keys=new Set();addEventListener('keydown',e=>{if((typeof overVar!=='undefined'&&overVar)||/INPUT|TEXTAREA/.test(e.target.tagName))return;if(/^(Arrow|Key[WASD])/.test(e.code)){keys.add(e.code);e.preventDefault();tick();}});addEventListener('keyup',e=>keys.delete(e.code));
let tk=0;function tick(){if(tk)return;const step=()=>{if(!keys.size||mode!=='look'){tk=0;return;}const f=new THREE.Vector3(Math.sin(st.yaw),0,Math.cos(st.yaw)),r=new THREE.Vector3(-Math.cos(st.yaw),0,Math.sin(st.yaw)).multiplyScalar(sx),m=new THREE.Vector3();
 if(keys.has('KeyW')||keys.has('ArrowUp'))m.add(f);if(keys.has('KeyS')||keys.has('ArrowDown'))m.sub(f);if(keys.has('KeyD')||keys.has('ArrowRight'))m.add(r);if(keys.has('KeyA')||keys.has('ArrowLeft'))m.sub(r);
 if(m.lengthSq())st.pos.addScaledVector(m.normalize(),.04);BOUND(st.pos);st.pos.y=EYE;draw();tk=requestAnimationFrame(step);};tk=requestAnimationFrame(step);}
const T={en:{look:'Inside',top:'From above',help:'Drag to look around · click an item for details · scroll or pinch to zoom · arrows / WASD to walk',other:'Other room'},bg:{look:'Отвътре',top:'Отгоре',help:'Плъзнете, за да се огледате · кликнете върху предмет за подробности · колелце или два пръста за приближаване · стрелки / WASD за разходка',other:'Другата стая'}};
function ui(){const t=T[L];document.getElementById('title').textContent=__TITLE__[L];document.getElementById('help').innerHTML=`<span class="hl">${t.help}</span><span class="hs">${L==='bg'?'Плъзнете за оглед · докоснете предмет':'Drag to look · tap an item · pinch to zoom'}</span>`;
 const b=document.getElementById('btns');b.innerHTML='';let g;const grp=c=>{g=document.createElement('div');g.className='grp '+c;b.appendChild(g);};
 const add=(txt,on,fn,c)=>{const e=document.createElement('button');const m=txt.match(/^([^\p{L}\d\s])\s(.+)$/u);if(m){e.innerHTML=`<i>${m[1]}</i><span>${m[2]}</span>`;e.title=m[2];}else e.textContent=txt;e.className=(on?'on ':'')+(c||'');e.onclick=fn;g.appendChild(e);};
 grp('acts');add(touring?(L==='bg'?'■ Стоп':'■ Stop'):(L==='bg'?'▶ Обиколка':'▶ Tour'),touring,()=>tour(!touring));
 if(typeof VARS!=='undefined')add(L==='bg'?'⇆ Преди / след':'⇆ Before / after',!!split,()=>{split=split?null:{x:.5,a:{}};ui();draw();splitUI();});
 add(L==='bg'?'⤓ Снимка':'⤓ Picture',false,snap);
 if(typeof DECOR==='function')add(L==='bg'?'✿ Декор':'✿ Styling',decorOn,()=>{decorOn=!decorOn;localStorage.setItem('decor3d',decorOn?'1':'0');clearScenes();ui();draw();});
 add(night?(L==='bg'?'☀ Ден':'☀ Day'):(L==='bg'?'☾ Вечер':'☾ Evening'),night,()=>{night=!night;localStorage.setItem('night3d',night?'1':'0');clearScenes();ui();draw();});
 grp('opts');if(typeof VARS!=='undefined')add(L==='bg'?'☰ Варианти':'☰ Options',varOpen,()=>{varOpen=!varOpen;ui();varPanel();},'pri');
 if(typeof VARS!=='undefined'&&Object.keys(vsel).length)add(L==='bg'?'↺ Сегашният план':'↺ Back to plan',false,()=>{Object.keys(vsel).forEach(k=>delete vsel[k]);vsave();});
 add(L==='bg'?'EN':'BG',false,()=>{localStorage.setItem('lang3d',L==='bg'?'en':'bg');location.reload();},'lg');
 const br=document.createElement('div');br.className='brk';b.appendChild(br);grp('views');
 VIEWS.forEach(v=>add(L==='bg'?v[2]:v[1],false,()=>setView(v)));
 add(t.top,mode==='orbit',()=>{mode='orbit';ui();draw();});
 if(__TOG__)add(__TOG__[L],opt,()=>{opt=!opt;ui();draw();});
 document.querySelectorAll('#links a').forEach(a=>a.textContent=a.dataset[L]+' →');}

function splitUI(){let D=document.getElementById('split');if(!split){if(D)D.style.display='none';return;}
 if(!D){D=document.createElement('div');D.id='split';D.innerHTML='<div class="sl"></div><div class="sh">⟷</div><div class="sa"></div><div class="sb"></div>';document.body.appendChild(D);
  const h=D.querySelector('.sh');h.addEventListener('pointerdown',e=>{h.setPointerCapture(e.pointerId);e.stopPropagation();h.onpointermove=ev=>{split.x=Math.min(.95,Math.max(.05,ev.clientX/innerWidth));req();};});h.addEventListener('pointerup',()=>h.onpointermove=null);}
 D.style.display='block';D.style.left=(split.x*100)+'%';
 const opts=[[{},L==='bg'?'Сегашният план':'Plan now']].concat(typeof vmix!=='undefined'?vmix.map(m=>[m.picks,m.name]):[]).concat(typeof PRESETS!=='undefined'?PRESETS.map(p=>[p.picks,tl(STN[p.st])+' · '+tl(LVN[p.lv])]):[]);
 const cur=JSON.stringify(split.a),sa=D.querySelector('.sa');
 if(sa.dataset.k!==cur+L+opts.length){sa.dataset.k=cur+L+opts.length;const si=opts.findIndex(o=>JSON.stringify(o[0])===cur);sa.innerHTML=`${L==='bg'?'Преди':'Before'}: <select>${opts.map((o,i)=>`<option value="${i}"${i===si?' selected':''}>${o[1]}</option>`).join('')}</select>`;
  sa.querySelector('select').onchange=e=>{split.a=opts[+e.target.value][0];req();};['pointerdown','wheel'].forEach(t=>sa.addEventListener(t,e=>e.stopPropagation()));}
 D.querySelector('.sb').textContent=(L==='bg'?'След: вашият избор':'After: your choice')+' · '+vfmt(VT0+Math.round(varTotal()*1.15));}
const ITEMS=__ITEMS__, rc=new THREE.Raycaster();
function pick(e){const r=cv.getBoundingClientRect();let x=(e.clientX-r.left)/r.width*2-1;if(MIRROR)x=-x;const y=-((e.clientY-r.top)/r.height*2-1);
 rc.setFromCamera({x,y},cam);const hit=rc.intersectObjects(scene().children,false).find(h=>h.object.isMesh&&!(h.object.material.transparent&&h.object.material.opacity<.5)&&!h.object.material.isMeshBasicMaterial||h.object.isMesh&&h.object.material.isMeshBasicMaterial&&h.distance>0);
 if(!hit){card(null);return;}const p=hit.point;let best=null,bv=1e9;
 ITEMS.forEach(it=>it.boxes.forEach(b=>{const e=.02;if(p.x>=b[0]-e&&p.x<=b[1]+e&&p.y>=b[2]-e&&p.y<=b[3]+e&&p.z>=b[4]-e&&p.z<=b[5]+e){const v=(b[1]-b[0]+.01)*(b[3]-b[2]+.01)*(b[5]-b[4]+.01);if(v<bv){bv=v;best=it;}}}));
 card(best);}
function card(it){const c=document.getElementById('card');if(!it){c.style.display='none';return;}const V=typeof VARS!=='undefined'&&VARS.find(x=>x.id===it.id);if(V)it=Object.assign({},it,varCur(V));const t=it[L];
 const price=t[2]?(L==='bg'?t[2]+' €':'€'+t[2]):'';
 c.innerHTML=(it.photo?`<img src="../source-files/photos/${it.photo}">`:'')+`<b>${t[0]}</b><p>${t[1]}</p>`+(price?`<div class="pr">${price}<span>${t[3]}</span></div>`:'')+(it.note?`<p class="nt">${it.note[L]}</p>`:'')+(it.url?`<a href="${it.url}" target="_blank" rel="noopener">${L==='bg'?'Виж в магазина':'Open in the shop'} →</a>`:'')+(V?varChips(V,true):'')+`<button class="x">×</button>`;
 c.querySelector('.x').onclick=()=>card(null);if(V)varWire(c,it);const same=c.dataset.id===it.id&&c.style.display==='block',sc=c.scrollTop;c.dataset.id=it.id;c.style.display='block';c.scrollTop=same?sc:0;
 if(!c.dataset.w){c.dataset.w=1;['wheel','touchmove','pointerdown'].forEach(t=>c.addEventListener(t,e=>e.stopPropagation(),{passive:true}));c.addEventListener('mouseenter',()=>overVar=true);c.addEventListener('mouseleave',()=>overVar=false);}}
addEventListener('resize',req);
setView(VIEWS[0],true);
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
#card{display:none;z-index:10;max-height:calc(100% - 110px);overflow:hidden auto;overscroll-behavior:contain;touch-action:pan-y;-webkit-overflow-scrolling:touch;position:fixed;right:12px;top:56px;width:290px;max-width:calc(100% - 24px);background:rgba(20,20,20,.92);border:1px solid #444;border-radius:10px;padding:12px 14px;box-shadow:0 6px 24px rgba(0,0,0,.5)}
#card>img{width:100%;height:170px;object-fit:contain;background:#fff;border-radius:6px;margin-bottom:8px}
#card b{font-size:16px}#card p{margin:4px 0 8px;color:#c9c9c4}
#card .pr{font-size:20px;font-weight:700;color:#e2622f}#card .pr span{font-size:12.5px;color:#a3a39e;font-weight:400;margin-left:8px}
#card a{display:inline-block;margin-top:8px;color:#8fb8f0;text-decoration:none}
#card .x{position:absolute;right:6px;top:6px;border:0;background:none;font-size:20px;padding:0 6px}
#card .nt{font-size:12.5px;color:#a3a39e;margin:6px 0 0}
#split{display:none;position:fixed;top:0;bottom:0;width:0;z-index:5;pointer-events:none}#split .sl{position:absolute;top:0;bottom:0;left:-1px;width:2px;background:rgba(255,255,255,.85);box-shadow:0 0 8px rgba(0,0,0,.6)}
#split .sh{position:absolute;top:50%;left:-22px;width:44px;height:44px;margin-top:-22px;border-radius:50%;background:#e2622f;color:#fff;display:flex;align-items:center;justify-content:center;font-size:20px;pointer-events:auto;cursor:ew-resize;touch-action:none;box-shadow:0 2px 10px rgba(0,0,0,.5)}
#split .sa,#split .sb{position:absolute;bottom:52px;white-space:nowrap;background:rgba(20,20,20,.85);border:1px solid #555;border-radius:14px;padding:5px 10px;font-size:13px;pointer-events:auto}#split .sa{right:14px}#split .sb{left:14px;color:#f2f2ef}
#split select{background:#1b1b1b;color:#f2f2ef;border:1px solid #555;border-radius:8px;font:inherit;padding:2px 4px;max-width:200px}
#var{display:none;z-index:10;overscroll-behavior:contain;touch-action:pan-y;-webkit-overflow-scrolling:touch;position:fixed;left:12px;top:56px;bottom:46px;width:400px;max-width:calc(100% - 24px);overflow:auto;background:rgba(20,20,20,.93);border:1px solid #444;border-radius:10px;padding:10px 12px;box-shadow:0 6px 24px rgba(0,0,0,.5)}
#var .vtop{display:flex;justify-content:space-between;align-items:center;font-size:16px}#var .vtop .x{border:0;background:none;font-size:20px;padding:0 6px}
#var .vsub{color:#a3a39e;font-size:12px;margin:4px 0 8px}
#var .vtot{position:sticky;top:-10px;background:#1b1b1b;border:1px solid #3a3a3a;border-radius:8px;padding:8px 10px;margin-bottom:8px;font-size:14px}#var .vtot b{color:#e2622f;font-size:18px}#var .vtot span{color:#a3a39e;margin-left:6px}
#var .vr{display:block;margin-top:6px;padding:3px 10px;font-size:12px}
#var .vi{border-top:1px solid #333;padding:4px 0}#var .vih{display:flex;width:100%;align-items:center;gap:8px;text-align:left;border:0;border-radius:6px;background:none;padding:6px 4px}#var .vih:hover{background:#262626}#var .vih span{flex:1;min-width:0}#var .vih small{display:block;color:#a3a39e;font-size:11.5px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}#var .vih small b{color:#e2622f;font-weight:600}#var .vih em{font-style:normal;color:#888;font-size:12px;white-space:nowrap}#var .vih.op em{color:#e2622f}
@media (max-width:600px){#var{left:6px;right:6px;width:auto;max-width:none;bottom:40px}}#var .vn{font-weight:600;margin-bottom:4px}
.vcs{display:flex;flex-direction:column;gap:4px;margin-top:6px}.vh{font-size:12px;color:#a3a39e}
.vc{display:flex;align-items:center;gap:8px;text-align:left;border-radius:8px;padding:4px 8px 4px 4px;font-size:12.5px}.vc span{flex:1}.vc img,.vc i{width:34px;height:34px;object-fit:cover;border-radius:5px;background:#fff;flex:none;display:block}
.vc u{text-decoration:none;font-size:10px;margin-left:6px;padding:0 5px;border-radius:6px;vertical-align:1px}.vc .t-budget{background:#2f4a33}.vc .t-mid{background:#3b3b55}.vc .t-premium{background:#5a4320}
#var .vtop span{font-weight:400;color:#a3a39e;font-size:12px;margin-left:6px}#var h4{margin:14px 0 2px;font-size:13px;color:#e2622f;text-transform:uppercase;letter-spacing:.06em}
#var .vp{width:100%;border-collapse:collapse;font-size:12px;margin-bottom:6px}#var .vp th{color:#a3a39e;font-weight:400}#var .vp td{padding:2px}#var .vp td:first-child{white-space:nowrap;padding-right:6px}#var .vp small{display:block;color:#888;font-size:10px}
#var .pb{width:100%;padding:5px 4px;font-size:12px}
.vf{color:#6a6a66;font-size:16px;line-height:1;padding:2px 3px;cursor:pointer;flex:none}.vf.on{color:#f2c14e}.vf:hover{color:#f2c14e}
#var .vih .fc{color:#f2c14e;font-style:normal;margin-right:4px}
.vcmp{margin:4px 0 2px;padding:4px 10px;font-size:12px;border-color:#f2c14e;color:#f2c14e}
#var .mx{display:flex;align-items:center;gap:6px;padding:3px 0;font-size:12.5px}#var .mx span{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}#var .mx b{color:#e2622f;font-weight:600}#var .mx button{padding:2px 9px;font-size:12px}#var .mx.on span{color:#e2622f}
#var .mxs{display:flex;gap:6px;margin:4px 0}#var .mxs input{flex:1;min-width:0;background:#1b1b1b;border:1px solid #555;border-radius:14px;color:#f2f2ef;padding:4px 10px;font:inherit;font-size:12.5px}#var .mxs button{padding:3px 10px;font-size:12px}
#cmp{display:none;position:fixed;left:12px;right:12px;bottom:46px;max-height:58%;overflow:auto;z-index:20;overscroll-behavior:contain;touch-action:pan-x pan-y;background:rgba(20,20,20,.96);border:1px solid #555;border-radius:10px;padding:10px 12px;box-shadow:0 -6px 24px rgba(0,0,0,.5)}
#cmp .ch{display:flex;justify-content:space-between;align-items:center;font-size:15px;margin-bottom:8px}#cmp .ch .x{border:0;background:none;font-size:22px;padding:0 6px}
#cmp .cg{display:grid;grid-auto-flow:column;grid-auto-columns:minmax(200px,1fr);gap:10px}
#cmp .cc{border:1px solid #3a3a3a;border-radius:8px;padding:8px;font-size:12.5px;display:flex;flex-direction:column;gap:4px}#cmp .cc.on{border-color:#e2622f}
#cmp .cc img,#cmp .cc i{width:100%;height:120px;object-fit:contain;background:#fff;border-radius:6px;display:block}#cmp .cc p{margin:0;color:#c9c9c4}#cmp .cc .nt{color:#a3a39e;font-size:11.5px}
#cmp .pr{font-size:17px;font-weight:700;color:#e2622f}#cmp .pr span{font-size:12px;color:#a3a39e;font-weight:400;margin-left:6px}#cmp a{color:#8fb8f0;text-decoration:none}#cmp .cs{margin-top:auto}#cmp .cc.on .cs{background:#e2622f}
#cmp u{text-decoration:none;font-size:10px;padding:0 5px;border-radius:6px;align-self:flex-start}#cmp .t-budget{background:#2f4a33}#cmp .t-mid{background:#3b3b55}#cmp .t-premium{background:#5a4320}
#cmp table{border-collapse:collapse;font-size:12.5px;width:100%}#cmp td,#cmp th{border-top:1px solid #333;padding:5px 8px;text-align:left;vertical-align:top}#cmp th{color:#a3a39e;font-weight:400}#cmp td small{display:block;color:#a3a39e}#cmp tr.tt td{font-size:15px;font-weight:700;color:#e2622f}#var .pb.on,#var .vst .on{background:#e2622f;color:#fff}
#var .vst{display:flex;flex-wrap:wrap;gap:4px;margin-bottom:4px}#var .vst button{padding:3px 9px;font-size:12px}.vc em{font-style:normal;color:#c9c9c4;white-space:nowrap}.vc.on em{color:#fff}

/* look v2: glass toolbar groups and a calmer options panel */
.bar{gap:8px}.bar .brk{flex-basis:100%;height:0}
.grp{display:flex;flex-wrap:wrap;gap:2px;padding:3px;background:rgba(24,24,26,.62);-webkit-backdrop-filter:blur(14px) saturate(1.4);backdrop-filter:blur(14px) saturate(1.4);border:1px solid rgba(255,255,255,.1);border-radius:14px;box-shadow:0 4px 18px rgba(0,0,0,.28)}
.grp button{background:transparent;border:0;border-radius:11px;padding:6px 12px;font-size:13.5px;transition:background .15s}.grp button:hover{background:rgba(255,255,255,.1)}.grp button.on{background:#e2622f;color:#fff}
.grp.opts{margin-left:auto}.grp .pri{font-weight:600;color:#ffb38f}.grp .pri.on{color:#fff}.grp .lg{color:#a3a39e;font-size:12.5px}
.grp.views button{font-size:13px;padding:5px 11px;color:#dcdcd7}
#title{font-size:16.5px;letter-spacing:.01em;padding:0 4px}
#help,#links a{-webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px);background:rgba(24,24,26,.6);border:1px solid rgba(255,255,255,.08);border-radius:10px}
#var{background:rgba(22,22,24,.86);-webkit-backdrop-filter:blur(18px) saturate(1.3);backdrop-filter:blur(18px) saturate(1.3);border:1px solid rgba(255,255,255,.1);border-radius:16px;padding:0 14px 14px;width:390px;box-shadow:0 12px 40px rgba(0,0,0,.45);scrollbar-width:thin;scrollbar-color:#444 transparent}
#var .vhd{position:sticky;top:0;z-index:2;margin:0 -14px;padding:12px 14px 10px;background:#18181a;border-bottom:1px solid rgba(255,255,255,.07)}
#var .vtot{position:static;display:flex;align-items:center;justify-content:space-between;gap:8px;margin:8px 0 0;padding:10px 12px;background:linear-gradient(135deg,rgba(226,98,47,.16),rgba(226,98,47,.04));border:1px solid rgba(226,98,47,.35);border-radius:12px}
#var .vtot small{display:block;color:#a3a39e;font-size:11px;letter-spacing:.03em}#var .vtot b{font-size:22px;color:#fff;font-weight:700}#var .vtot span{font-size:12.5px;margin-left:6px;color:#a3a39e}#var .vtot span.up{color:#f0a37f}#var .vtot span.dn{color:#8fd19e}
#var .vr{display:inline-block;margin:0;padding:5px 11px;font-size:12px;white-space:nowrap;border-color:rgba(255,255,255,.2)}
#var h4{margin:18px 0 2px;font-size:11.5px;color:#8e8e89;letter-spacing:.1em;font-weight:600}#var .vsub{margin:2px 0 8px;font-size:12px;color:#8e8e89}
#var h5{margin:10px 0 6px;font-size:12px;font-weight:600;color:#d8d8d3}#var h5.poth{cursor:pointer;user-select:none;margin-top:12px}#var h5.poth:hover{color:#fff}#var h5 small{font-weight:400;color:#8a8a86}#var .pcs{display:grid;gap:8px}#var .pc{border:1px solid rgba(255,255,255,.08);background:rgba(255,255,255,.03);border-radius:12px;padding:9px 10px}#var .pc.on{border-color:rgba(226,98,47,.6);background:rgba(226,98,47,.07)}
#var .pch{display:flex;align-items:baseline;justify-content:space-between;gap:6px}#var .pch b{font-size:14px}#var .pch small{color:#8e8e89;font-size:11px}
#var .pd{margin:3px 0 0;font-size:11.5px;line-height:1.35;color:#a3a39e}#var .sw{display:flex;gap:3px;margin:7px 0 8px}#var .sw i{flex:1;height:18px;border-radius:5px;border:1px solid rgba(255,255,255,.12);background:#333}
#var .pt{display:grid;grid-template-columns:repeat(3,1fr);gap:5px}#var .pb{display:flex;flex-direction:column;align-items:center;gap:0;padding:5px 4px;border-radius:9px;border:1px solid rgba(255,255,255,.12);background:rgba(255,255,255,.04)}#var .pb:hover{background:rgba(255,255,255,.1)}
#var .pb span{font-size:10.5px;color:#a3a39e}#var .pb b{font-size:13px;font-weight:600}#var .pb.on{background:#e2622f;border-color:#e2622f}#var .pb.on span{color:#fde3d6}
#var .vst{gap:4px;padding:3px;background:rgba(255,255,255,.05);border-radius:12px;margin-bottom:6px}#var .vst button{border:0;background:none;border-radius:9px;padding:4px 9px}#var .vst button:hover{background:rgba(255,255,255,.08)}
#var .vi{border-top:1px solid rgba(255,255,255,.06)}#var .vih{border-radius:9px;padding:7px 6px}#var .vih:hover{background:rgba(255,255,255,.06)}
#var .mxs input{border-radius:10px;border-color:rgba(255,255,255,.15);background:rgba(255,255,255,.05)}#var .mxs button{border-radius:10px}
.vc{border:1px solid rgba(255,255,255,.1);background:rgba(255,255,255,.03)}.vc:hover{background:rgba(255,255,255,.08)}.vc.on{background:rgba(226,98,47,.9);border-color:#e2622f}
#card{background:rgba(22,22,24,.9);-webkit-backdrop-filter:blur(18px);backdrop-filter:blur(18px);border:1px solid rgba(255,255,255,.1);border-radius:16px}
.grp button i{font-style:normal;margin-right:5px}.hs{display:none}
@media (max-width:600px){
 .bar{left:8px;right:8px;top:8px;gap:6px}#title{font-size:14px;flex-basis:100%;padding:0 2px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
 .grp{border-radius:12px;padding:2px}.grp button{padding:7px 9px;font-size:13px;border-radius:10px}
 .grp.acts button span,.grp.opts button:not(.pri) span{display:none}.grp button i{margin:0;font-size:15px;display:inline-block;min-width:16px;text-align:center}.grp .pri i{font-size:13px}.grp .pri i{margin-right:5px}
 .grp.opts{margin-left:auto}
 .grp.views{flex-wrap:nowrap;overflow-x:auto;max-width:100%;scrollbar-width:none;-webkit-overflow-scrolling:touch}.grp.views::-webkit-scrollbar{display:none}.grp.views button{white-space:nowrap;flex:none}
 #help{left:8px;right:8px;bottom:46px;text-align:center;font-size:12px;padding:5px 8px}.hl{display:none}.hs{display:inline}
 #links{left:8px;right:8px;bottom:8px;justify-content:center}#links a{font-size:13px;padding:6px 12px}
 #var{left:0;right:0;bottom:0;top:auto!important;width:auto;max-width:none;max-height:72%;border-radius:20px 20px 0 0;border-bottom:0;padding:0 12px 16px;box-shadow:0 -10px 40px rgba(0,0,0,.5)}
 #var .vhd{margin:0 -12px;padding:16px 12px 10px;border-radius:20px 20px 0 0}#var .vhd:before{content:'';position:absolute;left:50%;top:6px;width:40px;height:4px;margin-left:-20px;border-radius:2px;background:rgba(255,255,255,.25)}
 #var .vtot b{font-size:20px}#var .pb{padding:7px 4px}#var .vih{padding:10px 6px}.vc{padding:6px 8px 6px 6px}
 #card{left:0;right:0;bottom:0;top:auto;width:auto;max-width:none;max-height:70%;border-radius:20px 20px 0 0;padding:16px 16px 18px;box-shadow:0 -10px 40px rgba(0,0,0,.5)}#card>img{height:140px}
 #cmp{left:0;right:0;bottom:0;max-height:75%;border-radius:20px 20px 0 0}
 #split .sa,#split .sb{bottom:96px}
}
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
 'room': {'up_floor': {'maps': ['floorTex']}, 'k_front': {'hex': [0x3a3b3d]}, 'k_F235': {'maps': ['stoneTex']},
          'k_sink2': {'hex': [0x090909, 0x1b1b1b, 0x0e0e0e]}, 'up_sofa': {'hex': [0x4a4846]}, 'f_bench': {'hex': [0x141414]},
          'up_table': {}, 'f_rug': {'maps': ['rugTex']}, 'up_gateleg': {'box': 1}, 'f_chair': {'hex': [0x1c1c1c]},
          't_curtain': {'hex': [0xdcdbd7]}, 'up_pendant': {'hex': [0x121212]}, 'up_spot': {'hex': [0xf4f4f2]},
          'm_skirting': {'hex': [0x0d0d0d]}, 'm_ac': {'hex': [0xf2f2f0]}, 'v_paint': {'maps': ['plasterTex']}, 'k_tap': {'box': 1, 'only': [0x111111]}},
 'bath': {'b_wood.jpg': {'maps': ['woodV']}, 'b_black.jpg': {'maps': ['blackTile']}, 'b_ceil.png': {'maps': ['slatTex'], 'hex': [0x96683f]},
          'b_vanity2.jpg': {'hex': [0x161616, 0x1c1c1c, 0x0f0f0f]}, 'b_rail.png': {'box': 1, 'only': [0x111111]}, 'b_shower.jpg': {'box': 1, 'only': [0x111111]},
          'b_bathmix.jpg': {'box': 1, 'only': [0x111111]}, 'b_basinmix.jpg': {'box': 1, 'only': [0x111111]}, 'b_showersys.jpg': {'box': 1, 'only': [0x111111]}, 'b_acc.jpg': {'box': 1, 'only': [0x111111]}, 'b_mirror.jpg': {'box': 1, 'only': [0x111111]}, 'b_spot.jpg': {'box': 1, 'only': [0x111111]}},
}
TOTALS = {'room': 18883, 'bath': 9666}

# Viewer-only items: not on the board, only in the Options panel (base = what the plan has now).
VIRTUAL = {'room': {
    'v_paint': (['Wall paint', 'White paint (in the labour line)', '120', ''], ['Боя за стените', 'Бяла боя (в реда за труд)', '120', '']),
    'v_tvwall': (['TV wall finish', 'Today\'s dark oak boards, same as today\'s floor (priced in the floor line); change it here on its own', '250', ''], ['Стената с телевизора', 'Сегашните тъмни дъбови дъски като днешния под (цената е в реда за пода); сменя се тук отделно', '250', '']),
    'v_splash': (['Splashback', 'Same stone as the worktop (in the worktop line). The worktop prices include their matching splashback, so a different one here is on top of that', '0', ''], ['Гръб на кухнята', 'Същият камък като плота (в реда за плота). Цените на плотовете включват съответния гръб, затова друг гръб тук е допълнително', '0', '']),
    'v_wallunits': (['Kitchen wall storage', 'None: open wall left of the hood', '0', ''], ['Горни шкафове / рафтове', 'Няма: открита стена вляво от аспиратора', '0', ''])}, 'bath': {}}
# Style tags of the current picks (the Options panel can filter by style; presets pick by style and price level).
BASE_STYLE = {'room': ['modern'], 'bath': ['modern', 'sauna']}
STYLES = [('modern', 'Modern dark', 'Модерно тъмно'), ('m_warm', 'Modern warm', 'Модерно топло'), ('m_contrast', 'Modern contrast', 'Модерно контрастно'), ('m_noir', 'Modern noir', 'Модерно черно'),
          ('m_concrete', 'Modern concrete', 'Модерно бетон'),
          ('m_steel', 'Smoked oak & steel', 'Опушен дъб и стомана'), ('m_green', 'Forest green & oak', 'Горско зелено и дъб'), ('m_mocha', 'Mocha tonal', 'Мока в тон'), ('m_trav', 'Travertine & graphite', 'Травертин и графит'), ('minimal', 'Minimal light', 'Минимализъм, светло'), ('cozy', 'Cozy warm', 'Уютно, топло'), ('sauna', 'Sauna / spa', 'Сауна / спа')]
TAGS = ['modern', 'minimal', 'cozy', 'sauna']   # style tags the options carry (filter tabs); m_* are modern looks built from them
TIERS = ['budget', 'mid', 'premium']
FINPREF = {'modern': ['black'], 'minimal': ['black', 'steel', 'white', 'chrome'], 'cozy': ['brass', 'black'], 'sauna': ['black', 'brass']}
HIDDEN = {'a_dish', 'a_fridge2', 'b_membrane.jpg', 'b_heat2.png'}
GROUPS = {'room': [('kitchen', 'Kitchen', 'Кухня', ('k_', 'a_', 'v_splash', 'v_wallunits')), ('surf', 'Floor and walls', 'Под и стени', ('up_floor', 'm_skirting', 'v_paint', 'v_tvwall')),
                   ('light', 'Light, switches, AC', 'Осветление, ключове, климатик', ('m_', 'up_spot', 'up_pendant')), ('living', 'Living and textiles', 'Дневна и текстил', ('up_', 'f_', 't_'))],
          'bath': [('surf', 'Tiles, ceiling, light', 'Плочки, таван, светлина', ('b_wood', 'b_black', 'b_ceil', 'b_spot', 'b_led', 'b_membrane', 'b_heat')),
                   ('wet', 'Bath and shower', 'Вана и душ', ('b_bath', 'b_shower')), ('basin', 'Basin, mirror, toilet', 'Мивка, огледало, тоалетна', ('b_wc', 'b_vanity', 'b_basinmix', 'b_mirror')),
                   ('acc', 'Rail, accessories, fan', 'Лира, аксесоари, вентилатор', ('b_',))]}
def group_of(key, cid):
    if cid == '': return 'surf'
    for g, en, bg, pre in GROUPS[key]:
        if any(cid == x or cid.startswith(x) for x in pre): return g
    return GROUPS[key][-1][0]

# Colours of today's picks, for the swatch strips on the preset cards (the options carry their own colour).
BASE_COLOR = {'up_floor': '#3b302a', 'k_front': '#3a3b3c', 'k_F235': '#1f1f1f', 'v_paint': '#f3f1ec', 'v_tvwall': '#3b302a', 'v_splash': '#1f1f1f', 'up_sofa': '#4a4a4e', 'k_tap': '#1b1b1b',
              'b_wood.jpg': '#4e3a2a', 'b_black.jpg': '#2a2a2b', 'b_ceil.png': '#8a5a3a', 'b_vanity2.jpg': '#1f1f1f', 'b_shower.jpg': '#1c1c1c', 'b_basinmix.jpg': '#1e1e1e'}

def style_names(key):
    # style labels for the panel; presets.json can rename a style for one room (the main room's 'sauna' is Japandi)
    names = {st: [en, bg] for st, en, bg in STYLES}; names.update({'modern': ['Modern dark', 'Модерно тъмно'], 'minimal': ['Minimal', 'Минимализъм'], 'cozy': ['Cozy warm', 'Уютно'], 'sauna': ['Sauna / spa', 'Сауна / спа']})
    pj = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'presets.json')
    if os.path.exists(pj):
        for st, v in json.load(open(pj, encoding='utf-8')).get(key, {}).items():
            if isinstance(v, dict) and v.get('name'): names[st] = v['name']
    return names

def presets(vd, key=None):
    # hand-composed presets (presets.json): one coherent palette per style and price level; the scoring below is only a
    # fallback for a combination the file does not cover
    pj = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'presets.json')
    cur = json.load(open(pj, encoding='utf-8')).get(key, {}) if key and os.path.exists(pj) else {}
    if cur:
        out = []
        for st, en, bg in STYLES:
            for lv in TIERS:
                spec = cur.get(st, {}).get(lv, {}) if not (st == 'modern' and lv == 'mid') else {}
                picks = {}
                for cid, name in spec.items():
                    V = next((v for v in vd if v['id'] == cid), None)
                    if V is None: raise SystemExit(f'presets.json: unknown item {key}/{cid}')
                    nm, _, occ = name.partition('#'); occ = int(occ or 1)
                    hits = [k + 1 for k, a in enumerate(V['alts']) if a['en'][0] == nm]
                    if len(hits) < occ: raise SystemExit(f'presets.json: no option "{name}" for {key}/{cid}')
                    picks[cid] = hits[occ - 1]
                out.append(dict(st=st, lv=lv, en=en, bg=bg, picks=picks, d=cur.get(st, {}).get('idea')))
        return out
    out = []
    for st, en, bg in STYLES:
        for lv in TIERS:
            picks = {}
            if not (st == 'modern' and lv == 'mid'):
                for V in vd:
                    if V['id'] in HIDDEN: continue
                    cands = [(0, V['price'], V['st'], V['tier'], '')] + [(k + 1, a['price'], a['st'], a['tier'], a['fin']) for k, a in enumerate(V['alts'])]
                    c = [x for x in cands if (st if st in TAGS else 'modern') in x[2]]
                    if not c: continue
                    def score(x):
                        td = abs(TIERS.index(x[3]) - TIERS.index(lv)) if x[3] in TIERS else 1
                        return (td, 0 if (not x[4] or x[4] in FINPREF[st]) else 1, 0 if x[2][0] == st else 1, x[1] if lv == 'budget' else -x[1] if lv == 'premium' else abs(x[1] - V['price']))
                    best = min(c, key=score)
                    if best[0]: picks[V['id']] = best[0]
            out.append(dict(st=st, lv=lv, en=en, bg=bg, picks=picks))
    return out

def num(x): return float(str(x).replace(',', '').replace(' ', '').replace(' ', ''))
def money(v, bg):
    v = round(v); t = f'{v:,}'
    return t.replace(',', ' ') if bg else t

def var_data(key):
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'alternatives.json')
    if not os.path.exists(path): return None
    alts = json.load(open(path, encoding='utf-8')).get(key, {})
    c = CLICK[key]; cd = cards(c['board']); items = {i['id']: i for i in click_data(key)}; out = []
    cd = dict(cd); cd.update(VIRTUAL[key])
    for cid, (en, bg) in ((k, v[:2]) for k, v in cd.items()):
        if not alts.get(cid): continue
        it = items.get(cid, {})
        base = dict(en=list(en), bg=list(bg), photo=it.get('photo') or (cid if '.' in cid else cid + ('.png' if cid == 'm_switch' else '.jpg')), url=it.get('url', ''), note=None, color=None)
        rows = []
        for a in alts[cid]:
            pr = float(a['price_eur'])
            rows.append(dict(en=[a['name_en'], a['product_en'], money(pr, False), a['shop']], bg=[a['name_bg'], a['product_bg'], money(pr, True), a['shop']],
                             photo=a.get('photo', ''), url=a['url'], color=a.get('color_hex'), shape=a.get('shape'), note=dict(en=a.get('note_en', ''), bg=a.get('note_bg', '')), price=pr,
                             st=a.get('style') or ['modern'], tier=a.get('tier') or 'mid', fin=a.get('finish', '')))
        for lg in ('en', 'bg'):
            labs = [re.split(r'[,(:]', r[lg][1])[0].strip() for r in rows]
            for r, lab in zip(rows, labs):
                r['lab_' + lg] = lab if len(lab) <= 40 and labs.count(lab) == 1 else r[lg][0]
        if cid in VIRTUAL[key]: base['photo'] = ''
        base['color'] = BASE_COLOR.get(cid)
        out.append(dict(id=cid, price=num(en[2]), base=base, alts=rows, rule=RULES[key].get(cid, {}), st=BASE_STYLE[key], tier='mid', g=group_of(key, cid)))
    order = [g[0] for g in GROUPS[key]]
    out.sort(key=lambda V: order.index(V['g']))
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
'b_showersys.jpg':(S,s)=>{S.children.forEach(o=>{if(o.isMesh&&o.geometry.type==='CylinderGeometry'&&o.geometry.parameters.radiusTop===.13){if(s.square)o.geometry=new THREE.BoxGeometry(.25,.012,.25);else if(s.d)o.scale.set(s.d/.26,1,s.d/.26);}});},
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
up_gateleg:(S,s,col)=>{if(!s.t)return;const open=S.children.some(o=>o.isMesh&&Math.abs(o.position.y-.73)<.006&&Math.abs(o.position.x-6)<.01&&Math.abs(o.position.z-2.455)<.01);
 VH.rm(S,o=>{const p=o.position,h=VH.hx(o);return(h===0x161616||h===0x111111)&&p.x>5.25&&p.x<6.75&&p.z>2.0&&p.z<2.86&&p.y<.8;});
 const m=VH.M(col||0x161616,{roughness:.45});if(s.wood)woodify(m);const dk=VH.M(VH.mul(col||0x161616,.75),{roughness:.5});if(s.wood)woodify(dk);
 const B=(x0,x1,y0,y1,z0,z1,mm)=>VH.keep(VH.box(S,x0,x1,y0,y1,z0,z1,mm||m)),leg=(x,z,y1,t)=>B(x-t,x+t,0,y1,z-t,z+t,s.wood?m:VH.M(0x161616,{roughness:.4,metalness:.3}));
 const cyl=(r,y0,y1,cx,cz,half)=>{const o=new THREE.Mesh(new THREE.CylinderGeometry(r,r,y1-y0,48,1,false,half?Math.PI/2:0,half?Math.PI:Math.PI*2),m);o.position.set(cx,(y0+y1)/2,cz);o.castShadow=true;o.receiveShadow=true;S.add(o);VH.keep(o);};
 if(s.t==='fold'){if(open){B(5.4,6.6,.72,.745,2.13,2.83);[[5.45,2.18],[6.55,2.18],[5.45,2.78],[6.55,2.78]].forEach(([x,z])=>leg(x,z,.72,s.wood?.02:.012));}
  else{B(5.45,6.55,.06,.80,2.79,2.815);leg(5.55,2.825,.78,.01);leg(6.45,2.825,.78,.01);}}
 else if(s.t==='cab'){const z0=2.68,t=1.17;B(5.6,6.4,.30,.32,z0,2.84,dk);B(5.6,6.4,t-.02,t,z0,2.84,dk);B(5.6,5.62,.30,t,z0,2.84,dk);B(6.38,6.4,.30,t,z0,2.84,dk);B(5.62,6.38,.32,t-.02,2.825,2.84,dk);
  B(5.62,6.38,.95,.965,2.70,2.825,dk);if(open){B(5.6,6.4,.72,.745,1.98,z0);leg(6.0,2.02,.72,.015);}else B(5.6,6.4,.32,t-.02,z0-.02,z0,m);}
 else if(s.t==='drop'){B(5.5,6.5,.70,.745,2.79,2.84,dk);if(open){B(5.5,6.5,.72,.745,2.19,2.84);[5.65,6.35].forEach(x=>{B(x-.012,x+.012,.45,.72,2.80,2.84,dk);const b=B(x-.012,x+.012,.45,.72,2.55,2.80,dk);b.scale.y=.3;b.position.y=.62;});}
  else B(5.5,6.5,.12,.70,2.765,2.79);}
 else if(s.t==='half'){if(open){cyl(.46,.72,.745,6.0,2.38);cyl(.05,0,.72,6.0,2.38);cyl(.22,0,.025,6.0,2.38);}
  else{cyl(.42,.72,.745,6.0,2.84,true);cyl(.42,.745,.77,6.0,2.84,true);[[5.72,2.80],[6.28,2.80],[5.85,2.6],[6.15,2.6]].forEach(([x,z])=>leg(x,z,.72,s.wood?.018:.012));}}},
f_chair:(S,s,col)=>{const stack=S.children.some(o=>o.isMesh&&VH.hx(o)===0x1c1c1c&&o.position.x>6.98&&Math.abs(o.position.y-.41)<.01);VH.rm(S,o=>VH.hx(o)===0x1c1c1c&&o.position.x>4.7);
 const seat=VH.M(0x1c1c1c,{roughness:s.soft?1:.6}),fr=VH.keep,frm=VH.M(VH.c(s.frame),{roughness:.4,metalness:.3});
 if(stack){const th=s.soft?.055:.035;for(let i=0;i<4;i++){const x1=7.17-th*i,x0=x1-th+.005;VH.box(S,x0,x1,.06,.82,2.05,2.5,seat);fr(VH.box(S,x0-.002,x1+.002,0,.86,2.06,2.08,frm));fr(VH.box(S,x0-.002,x1+.002,0,.86,2.47,2.49,frm));}return;}
 const lt=s.wood?.017:.012,chair=(cx,cz,bx,bz)=>{[[-.18,-.18],[.18,-.18],[-.18,.18],[.18,.18]].forEach(([dx,dz])=>fr(VH.box(S,cx+dx-lt,cx+dx+lt,0,.44,cz+dz-lt,cz+dz+lt,frm)));
  VH.box(S,cx-.2,cx+.2,.44,.44+(s.soft?.06:.02),cz-.2,cz+.2,seat);const y0=s.low?.62:.5,y1=s.low?.84:.86,bt=s.soft?.05:.02;
  const ux=bz?0:bx*.19,uz=bz?bz*.19:0,post=(o)=>fr(bz?VH.box(S,cx+o-.01,cx+o+.01,.44,.86,cz+uz-.01,cz+uz+.01,frm):VH.box(S,cx+ux-.01,cx+ux+.01,.44,.86,cz+o-.01,cz+o+.01,frm));post(-.18);post(.18);
  const pan=(a,b)=>bz?VH.box(S,cx-.18,cx+.18,a,b,cz+uz-bt/2,cz+uz+bt/2,seat):VH.box(S,cx+ux-bt/2,cx+ux+bt/2,a,b,cz-.18,cz+.18,seat);
  if(s.wood){pan(.58,.63);pan(.70,.75);pan(.80,.86);}else pan(y0,y1);};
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

{const _uf=SHP.up_floor,_wt=SHP.k_F235,_fr=SHP.k_front,_rg=SHP.f_rug;
SHP.up_floor=(S,s,col)=>{const r=tsel('up_floor');if(!r)return _uf(S,s,col);const e=r.e;if(e.lay==='photo'){const T=slabTex(r,1024,Math.round(1024*e.h/e.w));swapMap(S,floorTex.image,T,1/e.w,1/e.h,true,{roughness:.55});return;}const {T,sx,sy}=layTex(r,e.w,e.h,'hr',4,2048,e.g,.0015);
 swapMap(S,floorTex.image,T,1/sx,1/sy,true,{roughness:s.rough||.55});};
SHP.k_F235=(S,s,col)=>{const r=tsel('k_F235');_wt(S,r?Object.assign({},s,{top:null}):s,col);if(!r)return;const T=slabTex(r,1024,512);
 S.children.forEach(o=>{if(!o.isMesh||!o.material.map||o.material.map.image!==stoneTex.image||o.userData.keep)return;const m=o.material.clone(),t=T.clone();t.needsUpdate=true;t.repeat.copy(o.material.map.repeat);m.map=t;m.color.setHex(0xffffff);m.roughness=.45;o.material=m;VH.keep(o);});};
SHP.k_front=(S,s,col)=>{_fr(S,s,col);const r=tsel('k_front');if(!r)return;const T=slabTex(r,256,512);
 S.children.forEach(o=>{if(!o.isMesh||o.userData.keep||VH.hx(o)!==0x3a3b3d)return;const m=o.material.clone();m.map=T;m.color.setHex(0xffffff);o.material=m;VH.keep(o);});};
SHP.f_rug=(S,s,col)=>{_rg(S,s,col);const r=tsel('f_rug');if(!r)return;const T=slabTex(r,512,720);
 S.children.forEach(o=>{if(o.isMesh&&o.material.map&&(o.material.map.image===rugTex.image||o.userData.rug)){const m=o.material.clone();m.map=T;m.color.setHex(0xffffff);o.material=m;o.userData.rug=1;VH.keep(o);}});};}
{const _fm=SHP.f_frame;SHP.f_frame=(S,s,col)=>{_fm(S,Object.assign({},s,{art:s.art==='city'?'city':''}));const cx=6.15,cy=1.345,w=s.fw,h=s.fh,r=tsel('f_frame');
 if(s.art==='mirror'||r){VH.rm(S,o=>{const p=o.position;return p.x>5.6&&p.x<6.7&&p.z>2.79&&p.y>1.0&&p.y<1.7&&o.userData.keep&&p.z<2.807;});
  const m=s.art==='mirror'?new THREE.MeshStandardMaterial({color:0xcfd8dc,roughness:.05,metalness:.9}):new THREE.MeshStandardMaterial({map:slabTex(r,512,Math.round(512*h/w)),roughness:.8});
  if(s.round){VH.rm(S,o=>{const p=o.position;return p.x>5.6&&p.x<6.7&&p.z>2.79&&p.y>1.0&&p.y<1.7&&VH.hx(o)===0x111111;});const fm=VH.M(VH.c(s.col||'#c9a676'),{roughness:.6});
   const d=new THREE.Mesh(new THREE.CylinderGeometry(w/2-.03,w/2-.03,.01,64),m);d.rotation.x=Math.PI/2;d.position.set(cx,cy,2.80);VH.keep(d);S.add(d);const t=new THREE.Mesh(new THREE.TorusGeometry(w/2-.015,.02,10,64),fm);t.position.set(cx,cy,2.805);t.material=VH.M(col||0xc9a676,{roughness:.6});VH.keep(t);S.add(t);return;}
  VH.keep(VH.box(S,cx-w/2+.02,cx+w/2-.02,cy-h/2+.02,cy+h/2-.02,2.80,2.806,m,false));}};}
{const _ov=SHP.a_oven,_mw=SHP.a_micro,_hd=SHP.a_hood,_hb=SHP.a_hob,_pd=SHP.up_pendant;
const face=(S,y0,y1,c,fin,win)=>{const m=VH.M(c,Object.assign({roughness:.3},METAL[fin]||{}));VH.keep(VH.box(S,1.80,2.34,y0,y1,3.874,3.879,m,false));
 if(win)VH.keep(VH.box(S,1.88,2.26,y0+(y1-y0)*.12,y0+(y1-y0)*(win==='low'?.6:.72),3.872,3.874,VH.M(0x060606,{roughness:.1,metalness:.4}),false));};
SHP.a_oven=(S,s,col)=>{if(s.front)face(S,.88,1.48,VH.c(s.front),s.fin,'low');if(s.handle)_ov(S,s,col);else if(s.display)VH.keep(VH.box(S,1.98,2.16,1.43,1.465,3.872,3.8735,new THREE.MeshBasicMaterial({color:0xffa040}),false));};
SHP.a_micro=(S,s,col)=>{if(s.front)face(S,1.50,1.86,VH.c(s.front),s.fin,'mw');_mw(S,s,col);};
SHP.a_hob=(S,s,col)=>{if(s.glass)VH.keep(VH.box(S,1.025,1.575,.9285,.9305,3.905,4.435,VH.M(VH.c(s.glass),{roughness:.15}),false));_hb(S,s,col);};
SHP.a_hood=(S,s,col)=>{if(s.hood==='cyl'||s.hood==='wallcyl'||s.hood==='ring'){VH.rm(S,o=>{const p=o.position;return VH.hx(o)===0x111111&&p.x>.95&&p.x<1.65&&p.y>1.5&&p.z>3.9});
  const m=VH.M(s.col?VH.c(s.col):0x151515,Object.assign({roughness:.35,metalness:.2},METAL[s.fin]||{})),r=(s.d||.45)/2,z=s.hood==='wallcyl'?4.47-r-.01:4.15,cyl=(rt,rb,h,y,mm)=>{const c=new THREE.Mesh(new THREE.CylinderGeometry(rt,rb,h,40),mm);c.position.set(1.3,y,z);c.castShadow=true;VH.keep(c);S.add(c);return c;};
  if(s.hood==='ring'){const t=new THREE.Mesh(new THREE.TorusGeometry(r,.035,16,48),m);t.rotation.x=Math.PI/2;t.position.set(1.3,1.78,z);VH.keep(t);S.add(t);cyl(r-.02,r-.02,.02,1.78,VH.M(0x222222,{roughness:.6}));
   const led=cyl(r-.03,r-.03,.004,1.765,new THREE.MeshBasicMaterial({color:0xfff0d6}));cyl(.004,.004,.6,2.08,VH.M(0x111111,{}));return;}
  const top=2.38,bot=s.hood==='wallcyl'?1.62:1.66;cyl(r,r,top-bot,(top+bot)/2,m);cyl(r-.01,r-.01,.006,bot-.003,VH.M(0x2a2a2a,{roughness:.4,metalness:.5}));return;}
 if(s.hood==='hidden'){VH.rm(S,o=>{const p=o.position;return VH.hx(o)===0x111111&&p.x>.95&&p.x<1.65&&p.y>1.5&&p.z>3.9});const c=0x3a3b3d;
  VH.box(S,1.0,1.6,1.62,2.22,4.10,4.47,VH.M(c,{roughness:.9}));VH.keep(VH.box(S,1.0,1.6,1.58,1.62,4.10,4.47,VH.M(0x2a2a2a,{roughness:.5}),false));return;}
 if(s.hood)_hd(S,s,col);if(s.col){const m=VH.M(VH.c(s.col),Object.assign({roughness:.35},METAL[s.fin]||{}));S.children.forEach(o=>{const p=o.position;if(o.isMesh&&VH.hx(o)===0x111111&&p.x>.95&&p.x<1.65&&p.y>1.5&&p.z>3.9){o.material=m;VH.keep(o);}});}};
SHP.up_pendant=(S,s,col)=>{_pd(S,s,col);if(!s.mat)return;S.children.forEach(o=>{if(o.isMesh&&o.geometry.type==='LatheGeometry'){const m=o.material.clone();
 if(s.mat==='woven'){m.map=VH.tex(256,256,g=>{g.fillStyle=rgbS(col||0xc9ad7c);g.fillRect(0,0,256,256);g.strokeStyle='rgba(60,40,20,.45)';g.lineWidth=2;for(let k=-256;k<256;k+=10){g.beginPath();g.moveTo(k,0);g.lineTo(k+256,256);g.stroke();g.beginPath();g.moveTo(k+256,0);g.lineTo(k,256);g.stroke();}});m.color.setHex(0xffffff);}
 else if(s.mat==='glass'){m.transparent=true;m.opacity=.45;m.roughness=.05;}else if(s.mat==='metal')Object.assign(m,METAL.brass);m.side=THREE.DoubleSide;o.material=m;VH.keep(o);}});};}
Object.assign(SHP,{
v_tvwall:(S,s,col)=>{const r=tsel('v_tvwall'),c=col||0xdedbd5;let T=null;
 if(r)T=slabTex(r,1024,1024,s.slats?(g,W,H)=>{const n=Math.round(2.16/s.slats);g.fillStyle='rgba(8,6,5,.85)';for(let k=0;k<n;k++)g.fillRect(k*W/n,0,Math.max(3,W/n*.18),H);}:null);
 else if(s.slats)T=VH.tex(1024,1024,(g,W,H)=>{const n=Math.round(2.16/s.slats);g.fillStyle=rgbS(c);g.fillRect(0,0,W,H);for(let k=0;k<n;k++){g.fillStyle=`rgba(255,255,255,${Math.random()*.08})`;g.fillRect(k*W/n,0,W/n,H);g.fillStyle='rgba(8,6,5,.85)';g.fillRect(k*W/n,0,Math.max(3,W/n*.18),H);}});
 S.children.forEach(o=>{if(!o.isMesh||!o.material.map||o.material.map.image!==veneerTex.image)return;const m=o.material.clone();if(T){m.map=T;m.color.setHex(0xffffff);}else{m.map=null;m.color.setHex(c);}m.roughness=s.gloss?.3:.8;o.material=m;VH.keep(o);});},
v_splash:(S,s,col)=>{const r=tsel('v_splash');let T=null,sx=1,sy=1;
 if(r){const e=r.e;({T,sx,sy}=layTex(r,e.w,e.h,e.lay||'stack',1.2,1024,s.grout?VH.c(s.grout):0x8a8680,e.w<1?.002:0));}
 S.children.forEach(o=>{const g=o.geometry&&o.geometry.parameters,p=o.position;if(!o.isMesh||!g||!o.material.map||!(p.y>1.0&&p.y<1.6&&(p.x<.04||p.z>4.43)&&g.height*o.scale.y>.3&&g.height*o.scale.y<.9&&Math.max(g.width,g.depth)>1.2))return;
  const m=VH.M(T?0xffffff:(col||0x1f1f1f),{roughness:s.gloss?.18:s.metal?.35:.6,metalness:s.metal?.8:0});if(s.wood&&!T)woodify(m);if(T){const t=T.clone();t.needsUpdate=true;t.repeat.set(Math.max(g.width,g.depth)/sx,g.height/sy);m.map=t;}
  o.material=m;VH.keep(o);});},
v_wallunits:(S,s,col)=>{const z1=4.47,x0=.02,x1=s.w?x0+s.w:.98,c=col||0x3a3b3d,mt=VH.M(c,{roughness:.6}),bl=VH.M(0x111111,{roughness:.35,metalness:.4});
 if(s.kind==='cab'){const y0=1.50,y1=Math.min(2.22,hc(z1)-.08),d=s.d||.37,n=Math.max(1,Math.round((x1-x0)/.4));VH.keep(VH.box(S,x0,x1,y0,y1,z1-d,z1,VH.M(VH.mul(c,.8),{roughness:.7})));
  for(let k=0;k<n;k++){const a=x0+(x1-x0)*k/n+.002,b=x0+(x1-x0)*(k+1)/n-.002;VH.keep(VH.box(S,a,b,y0+.002,y1-.002,z1-d-.018,z1-d,mt,false));
   if(s.handle)VH.keep(VH.box(S,k%2?a+.03:b-.045,k%2?a+.045:b-.03,y0+.03,y0+.2,z1-d-.04,z1-d-.018,bl,false));}
  if(s.led)VH.keep(VH.box(S,x0+.02,x1-.02,y0-.004,y0,z1-d+.03,z1-d+.05,new THREE.MeshBasicMaterial({color:0xffd59a}),false));}
 else if(s.kind==='shelf'){[1.62,1.95].forEach((y,k)=>{VH.box(S,x0,x1,y,y+(s.t||.03),z1-(s.d||.25),z1,mt);
   if(s.brackets)[x0+.1,x1-.1].forEach(x=>VH.keep(VH.box(S,x-.01,x+.01,y-.12,y,z1-.2,z1,bl)));
   [[.12,.16,.1],[.3,.22,.09],[.5,.12,.12],[.7,.18,.08]].forEach(([u,h,w],q)=>{if((q+k)%2)return;VH.keep(VH.box(S,x0+u,x0+u+w,y+(s.t||.03),y+(s.t||.03)+h,z1-.18,z1-.06,VH.M([0xe8e2d6,0x6a7a62,0x8f8578,0x222222][q],{roughness:.5})));});});
  if(s.led)VH.keep(VH.box(S,x0+.02,x1-.02,1.615,1.62,z1-.2,z1-.18,new THREE.MeshBasicMaterial({color:0xffd59a}),false));}
 else if(s.kind==='rail'){VH.keep(VH.box(S,x0+.05,x1-.05,1.60,1.615,z1-.06,z1-.045,bl));for(let k=0;k<5;k++){const x=x0+.12+k*(x1-x0-.24)/4;VH.keep(VH.box(S,x-.003,x+.003,1.52,1.60,z1-.07,z1-.064,bl));}}}
});
const BASESW={frame:'#3c3c3e',insert:'#47474b',size:.084,border:.01};
function ALWAYS(S){if(!(vsel.m_switch|0))SHP.m_switch(S,BASESW);}
"""
SHAPES_JS['bath'] += r"""
function bathSel(id){const V=VARS.find(x=>x.id===id);if(!V)return null;const i=vsel[id]|0;return i?V.alts[i-1]:null;}
function bathTiles(S){if(S.userData.tilesDone)return;S.userData.tilesDone=1;const A=bathSel(''),ga=A&&A.shape||{};
 [['b_wood.jpg',woodV,ga.groutWood],['b_black.jpg',blackTile,ga.groutBlack]].forEach(([id,base,gr])=>{const r=tsel(id);if(!r)return;const e=r.e;
  const {T,sx,sy}=layTex(r,e.w,e.h,e.lay,1.2,1024,gr?VH.c(gr):e.g,.002);swapMap(S,base.image,T,1.2/sx,1.2/sy,false,{roughness:.45});});}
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

{const _sh=SHP['b_shower.jpg'],_va=SHP['b_vanity2.jpg'],_ce=SHP['b_ceil.png'];
SHP['b_shower.jpg']=(S,s,col)=>{_sh(S,s,col);if(!s.walkin)return;
 VH.rm(S,o=>{const p=o.position,m=o.material;return (m.transparent&&p.x>1.6&&p.x<1.7&&p.z>1.0&&p.z<1.9)||(VH.hx(o)===0x111111&&p.x>1.6&&p.x<1.72&&p.z>1.06&&p.z<1.85)||(VH.hx(o)===0x111111&&p.y>1.9&&p.x>1.6&&p.x<1.72&&p.z>1.06&&p.z<1.85);});
 VH.box(S,1.67,1.67+.02,1.9,1.92,1.04,1.83,M0(0x111111,{roughness:.45,metalness:.3}));
 if(s.tray==='tiled')S.children.forEach(o=>{const p=o.position;if(o.isMesh&&VH.hx(o)===0xf7f7f5&&p.x>2&&p.x<2.12&&p.y<.05&&p.z>1.3&&p.z<1.6){o.material=blackTile?M0(0x2a2a2a,{roughness:.6}):o.material;o.scale.y=.2;o.position.y=.004;VH.keep(o);}
  if(o.isMesh&&VH.hx(o)===0x111111&&p.y<.06&&p.x>2.0&&p.x<2.15&&p.z>1.35)o.scale.set(1,.2,8);});};
SHP['b_vanity2.jpg']=(S,s,col)=>{if(s.vw)_va(S,s,col);if(!s.counter)return;VH.rm(S,o=>{const p=o.position;return p.x<.47&&p.y>.43&&p.y<1.03&&p.z>.9&&p.z<1.6&&!o.isLight;});
 const zc=1.25,w=s.vw||.6,d=s.vd||.46,z0=zc-w/2,z1=zc+w/2,wd=VH.M(col||0x8a5a35,{roughness:.6}),bs=VH.M(s.basin?VH.c(s.basin):0xf7f7f5,{roughness:.3}),bl=M0(s.mix?VH.c(s.mix):0x111111,{roughness:.35,metalness:.5});
 VH.keep(VH.box(S,0,d,.80,.84,z0,z1,wd));if(s.cab!==0)VH.keep(VH.box(S,0,d-.02,.45,.80,z0,z1,VH.M(VH.mul(col||0x8a5a35,.85),{roughness:.7})));
 const b=new THREE.Mesh(s.square?new THREE.BoxGeometry(.36,.13,.36):new THREE.CylinderGeometry(.19,.15,.13,40),bs);b.position.set(d/2+.02,.905,zc);b.castShadow=true;VH.keep(b);S.add(b);
 VH.keep(VH.box(S,.02,.045,1.0,1.06,zc-.015,zc+.015,bl));VH.keep(VH.box(S,.02,.22,1.04,1.06,zc-.01,zc+.01,bl));
 VH.keep(VH.box(S,d-.012,d-.002,.795,.80,z0+.02,z1-.02,new THREE.MeshBasicMaterial({color:0xffc98a}),false));};
{const _mi=SHP['b_mirror.jpg'];SHP['b_mirror.jpg']=(S,s,col)=>{if(s.mirror!=='oval')return _mi(S,s,col);VH.rm(S,o=>{const p=o.position;return p.x<.03&&p.y>1.0&&p.y<1.82&&p.z>.97&&p.z<1.53});
 const k=s.h/s.w,mi=M0(0xd9e1e5,{roughness:.1,metalness:.6}),bl=M0(0x111111,{roughness:.45,metalness:.3}),c=new THREE.Mesh(new THREE.CylinderGeometry(s.w/2,s.w/2,.02,64),mi);c.rotation.z=Math.PI/2;c.scale.set(k,1,1);c.position.set(.012,1.42,1.25);S.add(c);
 const f=new THREE.Mesh(new THREE.TorusGeometry(s.w/2,.012,10,64),bl);f.rotation.y=Math.PI/2;f.scale.set(1,k,1);f.position.set(.02,1.42,1.25);S.add(f);};}
SHP['b_ceil.png']=(S,s,col)=>{const r=tsel('b_ceil.png');
 if(s.plain){S.children.forEach(o=>{if(o.isMesh&&o.material.map&&o.material.map.image===slatTex.image){o.material=M0(col||0xf1f0ec,{roughness:.9,side:THREE.DoubleSide});VH.keep(o);}});return;}
 if(!r)return _ce(S,Object.assign({slat:.09,gap:.03},s),col);const e=r.e,sl=(s.slat||.09)+(s.gap||.01);const {T,sx,sy}=layTex(r,sl,1.2,'v3',1,1024,0x1e120a,s.gap||.01);swapMap(S,slatTex.image,T,1/sx,1/sy,true);};}
function ALWAYS(S){bathTiles(S);if(!(vsel['b_acc.jpg']|0))SHP['b_acc.jpg'](S,{});if(decorOn)DECOR(S);}
const CUBEP=[1.15,1.35,1.0],FXDAY=.9;
function DECOR(S){const Mt=(c,o)=>new THREE.MeshStandardMaterial(Object.assign({color:c,roughness:.9},o||{}));
 const add=(g,m,x,y,z)=>{const o=new THREE.Mesh(g,m);o.position.set(x,y,z);o.castShadow=true;o.receiveShadow=true;o.userData.keep=1;o.userData.decor=1;S.add(o);return o;};
 let sh=null;S.children.forEach(o=>{if(o.isMesh&&o.material&&o.material.color&&o.material.color.getHex()===0x96683f)sh=o;});
 if(sh){const b=new THREE.Box3().setFromObject(sh),y=b.max.y,zc=(b.min.z+b.max.z)/2,x0=b.min.x,tw=[0xece6da,0xd6c8b0,0xb8a383];
  // rolled towels, a stack of three with one on top
  [0,1,2].forEach(i=>{const t=add(new THREE.CylinderGeometry(.048,.048,.17,28),Mt(tw[i]),x0+.08+i*.1,y+.048,zc);t.rotation.x=Math.PI/2;});
  const t4=add(new THREE.CylinderGeometry(.048,.048,.17,28),Mt(tw[0]),x0+.13,y+.13,zc);t4.rotation.x=Math.PI/2;
  // plant in a black pot
  const px=b.max.x-.1;add(new THREE.CylinderGeometry(.06,.048,.12,28),Mt(0x1e1e1e,{roughness:.5}),px,y+.06,zc);add(new THREE.CylinderGeometry(.055,.055,.01,24),Mt(0x3b2a1e),px,y+.115,zc);
  const lf=Mt(0x55703f,{roughness:.65,side:THREE.DoubleSide});for(let i=0;i<11;i++){const a=i/11*Math.PI*2,l=.13+.05*((i*5)%3),leaf=add(new THREE.SphereGeometry(.03,12,8),lf,px+Math.cos(a)*.035,y+.12+l*.45,zc+Math.sin(a)*.035);
   leaf.scale.set(.45,l/.06,1.25);leaf.rotation.set(Math.sin(a)*.45,-a,Math.cos(a)*.45);}
  // small diffuser
  add(new THREE.CylinderGeometry(.025,.03,.09,20),Mt(0x6b4a2e,{roughness:.2,transparent:true,opacity:.85}),x0+.36,y+.045,zc+.03);
  [[-.012,.004],[.008,-.01],[0,.012]].forEach(([dx,dz],i)=>{const st=add(new THREE.CylinderGeometry(.002,.002,.2,6),Mt(0x2a2018),x0+.36+dx,y+.17,zc+.03+dz);st.rotation.z=dx*8;st.rotation.x=dz*8;});}
 // bath tray across the rims: candles, a book, a small towel
 add(new THREE.BoxGeometry(.2,.022,.8),Mt(0x6e5a48,{roughness:.55}),1.6,.577,.35);
 add(new THREE.BoxGeometry(.14,.028,.19),Mt(0x34414b),1.6,.602,.52);
 [[.16,.075],[.26,.05]].forEach(([z,h])=>{add(new THREE.CylinderGeometry(.03,.03,h,24),Mt(0xf2ede3),1.6,.588+h/2,z);const f=add(new THREE.SphereGeometry(.008,10,8),new THREE.MeshBasicMaterial({color:0xffb860}),1.6,.588+h+.014,z);f.scale.y=1.9;f.castShadow=false;});
 // folded towel on the bath edge at the tap end and a bath mat
 add(new THREE.BoxGeometry(.24,.05,.16),Mt(0xd6c8b0),2.25,.59,.6);
 const mat=add(new THREE.BoxGeometry(.72,.012,.44),Mt(0xddd3c2,{roughness:1}),1.2,.006,.97);mat.castShadow=false;}
"""

# Real product photos for the bathroom wall and floor tiles (cropped to the tile face), embedded as data URLs because a
# page opened from disk may not put local image files into WebGL. Index 0 = current pick, then the alternatives in order.
# How each surface item is laid from its photo: kind, default tile size (m) and layout.
SURF = {'room': {'up_floor': ('plank', 'hr'), 'k_F235': ('slab', ''), 'k_front': ('slab', ''), 'f_rug': ('slab', ''), 'v_tvwall': ('slab', ''), 'v_splash': ('tile', ''), 'f_frame': ('art', '')},
        'bath': {'b_wood.jpg': ('tile', ''), 'b_black.jpg': ('tile', 'stack'), 'b_ceil.png': ('plank', 'v3')}}
def tile_size(txt):
    m = re.search(r'(\d+(?:[.,]\d+)?)\s*[x×х]\s*(\d+(?:[.,]\d+)?)\s*(cm|см)?', txt or '')
    if not m: return None
    a, b = float(m.group(1).replace(',', '.')), float(m.group(2).replace(',', '.'))
    if max(a, b) > 400: a, b = a / 10, b / 10   # mm
    return (a / 100, b / 100) if 3 <= min(a, b) and max(a, b) <= 200 else None
# Texture photos of the options are written as files (3d-view/tex/<hash>.jpg, named by content so browsers can cache
# them for good) and loaded only when an option is picked; stale ones are removed after a build.
TEX_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '3d-view', 'tex'); TEX_USED = set()
def tex_file(data):
    import hashlib
    n = hashlib.sha1(data).hexdigest()[:12] + '.jpg'; os.makedirs(TEX_DIR, exist_ok=True); TEX_USED.add(n)
    f = os.path.join(TEX_DIR, n)
    if not os.path.exists(f): open(f, 'wb').write(data)
    return 'tex/' + n

def tex_images(key):
    from PIL import Image, ImageStat
    import base64, io
    here = os.path.dirname(os.path.abspath(__file__)); alts = json.load(open(os.path.join(here, 'alternatives.json'), encoding='utf-8'))[key]
    cd = cards(CLICK[key]['board']); out = {}
    for cid, (kind, lay0) in SURF[key].items():
        base_txt = cd.get(cid, [[''] * 3])[0][1] if cid in cd else ''
        rows = [dict(photo=cid if key == 'bath' and cid != 'b_ceil.png' else '', product_en=base_txt, look='', color_hex='', tex='')] + alts.get(cid, [])
        lst = []
        for a in rows:
            ph = a.get('tex') or (a.get('photo', '') if kind in ('tile', 'art') and cid != 'v_splash' else '')
            if not ph or not os.path.exists(os.path.join(here, 'photos', ph)): lst.append(''); continue
            im = Image.open(os.path.join(here, 'photos', ph)).convert('RGB')
            # shop photo on white: crop to the product; skip photos that are still mostly background (angled shots)
            bb = im.convert('L').point(lambda v: 255 if v < 232 else 0).getbbox() or (0, 0, im.width, im.height)
            im = im.crop(bb); w, h = im.size; m = .04; im = im.crop((int(w * m), int(h * m), int(w * (1 - m)), int(h * (1 - m))))
            if kind != 'art' and ImageStat.Stat(im.convert('L').point(lambda v: 255 if v > 249 else 0)).mean[0] / 255 > .12: lst.append(''); continue
            look = (a.get('look', '') + ' ' + a.get('product_en', '') + ' ' + a.get('name_en', '')).lower()
            sz = tile_size(a.get('product_en', '')); e = {}
            if kind == 'tile':
                tw, th = sz or ((.2, 1.2) if 'wood' in look else (.6, .6))
                wood = 'wood' in look or 'oak' in look or 'plank' in look or max(tw, th) / min(tw, th) >= 4
                if cid == 'v_splash':   # kitchen splashback: tiles vertical in a stack bond; panels without a size as one big sheet
                    tw, th, lay = (min(sz), max(sz), 'stack') if sz else (1.2, .64, 'stack')
                elif cid == 'b_wood.jpg':   # walls: long tiles vertical; small ones horizontal in a brick bond
                    if wood or min(tw, th) >= .3: tw, th, lay = min(tw, th), max(tw, th), 'v3' if wood else 'stack'
                    else: tw, th, lay = max(tw, th), min(tw, th), 'h2'
                else:
                    lay = 'hr' if wood else 'stack'
                    if wood: tw, th = max(tw, th), min(tw, th)
                e = dict(w=round(tw, 3), h=round(th, 3), lay=lay)
            elif kind == 'plank':
                if cid == 'up_floor':
                    sh = a.get('shape') or {}; e = dict(w=sh.get('Lmax') or (max(sz) if sz else 1.4), h=sh.get('pw') or (min(sz) if sz else .2), lay='hr')
                    r0 = im.width / im.height
                    if 1 / 3 < r0 < 3:   # a photo of a laid floor, not one plank: repeat it as it is
                        bb = im.convert('L').point(lambda v: 255 if v < 240 else 0).getbbox()
                        if bb: im = im.crop(bb)
                        e = dict(w=1.2, h=round(1.2 * im.height / im.width, 3), lay='photo')
                else: e = dict(w=.1, h=1.2, lay='v3')
            asp = (e['w'] / e['h']) if e and e.get('lay') != 'photo' else (im.width / im.height) if e else (2 if cid == 'k_F235' else .5 if cid == 'k_front' else 1)
            if kind == 'art': asp = im.width / im.height
            # orient the photo like the tile as laid, then size it
            if (im.width > im.height) != (asp > 1) and abs(im.width / im.height - 1) > .25: im = im.rotate(90, expand=True)
            W = 512 if asp >= 1 else max(64, int(512 * asp)); H = max(64, int(W / asp)) if asp >= 1 else 512
            if max(W, H) > 512: W, H = (512, max(48, int(512 / asp))) if asp >= 1 else (max(48, int(512 * asp)), 512)
            r = im.width / im.height
            if r > asp * 1.6: cw = int(im.height * asp * 1.6); im = im.crop(((im.width - cw) // 2, 0, (im.width + cw) // 2, im.height))
            elif r < asp / 1.6: ch = int(im.width / asp * 1.6); im = im.crop((0, (im.height - ch) // 2, im.width, (im.height + ch) // 2))
            im = im.resize((W, H), Image.LANCZOS)
            mean = ImageStat.Stat(im.convert('L')).mean[0]
            if a.get('color_hex') and kind == 'tile':   # shop photos of dark tiles read grey: darken to the installed look
                c = int(a['color_hex'][1:], 16); tl = (.3 * (c >> 16 & 255) + .59 * (c >> 8 & 255) + .11 * (c & 255))
                if tl < mean * .8: k = tl / max(1, mean); im = im.point(lambda v: min(255, int(v * k))); mean = tl
            if cid == 'b_black.jpg' and not a.get('color_hex'): k = 0x24 / max(1, mean); im = im.point(lambda v: min(255, int(v * k))); mean = 0x24
            avg = ImageStat.Stat(im).mean; f = .55 if mean > 110 else 1.5 if mean < 50 else .7
            e['g'] = (min(255, int(avg[0] * f)) << 16) | (min(255, int(avg[1] * f)) << 8) | min(255, int(avg[2] * f))
            b = io.BytesIO(); im.save(b, 'JPEG', quality=82); e['u'] = tex_file(b.getvalue()); lst.append(e)
        out[cid] = lst
    return out

VAR_JS = r'''
var RTC=new Map();
const TEXIMG=__TEXIMG__,PRESETS=__PRESETS__,GRN=__GROUPS__;let vstyle='';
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
const VH={M:M0,c:h=>h?parseInt(String(h).slice(1),16):0x111111,hx:o=>o.material&&o.material.color?o.material.color.getHex():-1,mul:(c,k)=>(Math.min(255,(c>>16&255)*k)<<16)|(Math.min(255,(c>>8&255)*k)<<8)|Math.min(255,(c&255)*k),keep:o=>{o.userData.keep=1;return o;},
 box:(S,x0,x1,y0,y1,z0,z1,m,cast=true)=>{const o=new THREE.Mesh(new THREE.BoxGeometry(x1-x0,y1-y0,z1-z0),m);o.position.set((x0+x1)/2,(y0+y1)/2,(z0+z1)/2);o.castShadow=cast;o.receiveShadow=true;S.add(o);return o;},
 rm:(S,f)=>{const r=S.children.filter(o=>o.isMesh&&!Array.isArray(o.material)&&f(o));r.forEach(o=>S.remove(o));return r;},
 tex:(w,h,draw)=>{const c=document.createElement('canvas');c.width=w;c.height=h;draw(c.getContext('2d'),w,h);const t=new THREE.CanvasTexture(c);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.anisotropy=8;return t;}};
let texT=0;const texDirty=()=>{clearTimeout(texT);texT=setTimeout(()=>{clearScenes();draw();},30);};const TIMG={},TEXOK=location.protocol!=='file:';
function timg(k,i){const a=TIMG[k]||(TIMG[k]=[]);if(a[i]!==undefined)return a[i];const e=TEXIMG[k]&&TEXIMG[k][i];if(!e||!TEXOK)return a[i]=null;const im=new Image();im.onload=()=>{if((vsel[k]|0)===i)texDirty();};im.src=e.u;return a[i]={im,e};}
function tsel(id){if(!TEXIMG[id])return null;const r=timg(id,vsel[id]|0);return r&&r.im.complete&&r.im.naturalWidth?r:null;}
const rgbS=c=>`rgb(${c>>16&255},${c>>8&255},${c&255})`;
// lay one tile photo as a tiled surface: tile tw x th m, lay stack | v3 (columns offset by thirds) | h2 (brick) | hr (random rows); span m; gm = joint m
function layTex(r,tw,th,lay,span,px,grout,gm){const nC=Math.max(1,Math.round(span/tw)),nR=Math.max(1,Math.round(span/th)),sx=nC*tw,sy=nR*th,W=px,H=Math.min(4096,Math.round(px*sy/sx));
 let sd=11;const rn=()=>(sd=sd*16807%2147483647)/2147483647;
 const T=VH.tex(W,H,g=>{const cw=W/nC,rh=H/nR,gp=Math.max(1,gm*W/sx);g.fillStyle=rgbS(grout);g.fillRect(0,0,W,H);
  const put=(x,y,w,h)=>{g.save();g.beginPath();g.rect(x+gp/2,y+gp/2,w-gp,h-gp);g.clip();g.translate(x+w/2,y+h/2);if(rn()<.5)g.scale(-1,1);if(rn()<.5)g.scale(1,-1);g.drawImage(r.im,-w/2,-h/2,w,h);g.restore();};
  if(lay==='v3')for(let c=0;c<nC;c++){const off=(c%3)*rh/3;for(let k=-1;k<nR;k++)put(c*cw,off+k*rh,cw,rh);}
  else if(lay==='h2'||lay==='hr')for(let q=0;q<nR;q++){const off=lay==='h2'?(q%2)*cw/2:rn()*cw;for(let k=-1;k<nC;k++)put(off+k*cw,q*rh,cw,rh);}
  else for(let q=0;q<nR;q++)for(let c=0;c<nC;c++)put(c*cw,q*rh,cw,rh);});
 return {T,sx,sy};}
function slabTex(r,W,H,draw2){return VH.tex(W,H,g=>{const ir=r.im.width/r.im.height,tr=W/H;let sw=r.im.width,sh=r.im.height,sx=0,sy=0;if(ir>tr){sw=sh*tr;sx=(r.im.width-sw)/2;}else{sh=sw/tr;sy=(r.im.height-sh)/2;}g.drawImage(r.im,sx,sy,sw,sh,0,0,W,H);if(draw2)draw2(g,W,H);});}
// put texture T on every mesh whose map is img (repeat scaled by rx, ry; or set absolutely by abs)
function swapMap(S,img,T,rx,ry,abs,extra){S.children.forEach(o=>{if(!o.isMesh||!o.material.map||o.material.map.image!==img||o.userData.keep)return;const m=o.material.clone(),t=T.clone();t.needsUpdate=true;
 if(abs)t.repeat.set(rx,ry);else t.repeat.set(o.material.map.repeat.x*rx,o.material.map.repeat.y*ry);t.offset.copy(o.material.map.offset);m.map=t;m.color.setHex(0xffffff);if(extra)Object.assign(m,extra);o.material=m;VH.keep(o);});}
const METAL={brass:{metalness:.75,roughness:.32},steel:{metalness:.8,roughness:.35},chrome:{metalness:.95,roughness:.12}};
// Wood grain for items that are only a colour (benches, tables, vanities, shelves, wood ceilings): one generated
// greyscale grain, tinted by the option's colour and used as bump too
let WT=null;function woodTex(){if(WT)return WT;const N=512,c=document.createElement('canvas');c.width=c.height=N;const g=c.getContext('2d'),D=g.createImageData(N,N),d=D.data;let sd=9;const rnd=()=>(sd=sd*16807%2147483647)/2147483647;
 const ph=[...Array(6)].map(()=>rnd()*6.28),fq=[.045,.11,.23,.017,.6,1.3];
 for(let y=0;y<N;y++)for(let x=0;x<N;x++){const u=x/N*6.283,yy=y+7*Math.sin(u+ph[0])+3*Math.sin(2*u+ph[1])+1.5*Math.sin(5*u+ph[2]);
  let v=.5*Math.sin(yy*fq[0]+ph[3])+.3*Math.sin(yy*fq[1]+ph[4])+.2*Math.sin(yy*fq[2]+ph[5]);v=Math.pow(Math.abs(v),.6);const l=255*(.8+.2*v-.06*Math.max(0,Math.sin(yy*fq[4]))+(rnd()-.5)*.05);const i=4*(y*N+x);d[i]=d[i+1]=d[i+2]=Math.max(0,Math.min(255,l));d[i+3]=255;}
 g.putImageData(D,0,0);WT=new THREE.CanvasTexture(c);WT.wrapS=WT.wrapT=THREE.RepeatWrapping;WT.anisotropy=8;return WT;}
const WOODRX=/oak|walnut|wood|mango|beech|pine|ash|teak|spruce|aspen|cedar|thermo|rattan|dub|орех/i,WOODIT=new Set(['f_bench','up_table','up_gateleg','v_wallunits','b_vanity2.jpg','b_ceil.png','f_chair']),WOODHEX=new Set([0x96683f,0x6e5a48]);
function woodify(m){if(m.map||m.isMeshBasicMaterial)return;m.map=woodTex();m.userData.wood=1;m.color.multiplyScalar(1.12);m.needsUpdate=true;}
function applyVar(S){VARS.forEach(V=>{const i=vsel[V.id]|0;if(!i)return;const A=V.alts[i-1];if((A.shape||tsel(V.id))&&typeof SHP!=='undefined'&&SHP[V.id])SHP[V.id](S,A.shape||{},A.color?parseInt(A.color.slice(1),16):0);});
if(typeof ALWAYS==='function')ALWAYS(S);
const ms=[];S.traverse(o=>{if(o.isMesh&&o.material&&!Array.isArray(o.material))ms.push(o);});
 VARS.forEach(V=>{const i=vsel[V.id]|0;if(!i)return;const col=V.alts[i-1].color;if(!col)return;const hex=parseInt(col.slice(1),16),R=V.rule;
  const imgs=(R.maps||[]).map(n=>TEXN[n]&&TEXN[n].image).filter(Boolean),hx=R.hex||[];
  const bx=R.box?(ITEMS.find(x=>x.id===V.id)||{boxes:[]}).boxes:[];const swapped=new Map();
  ms.forEach(o=>{const m=o.material;if(m.isMeshBasicMaterial||o.userData.keep)return;
   if(m.map&&imgs.includes(m.map.image)){let nm=swapped.get(m);if(!nm){nm=m.clone();const t=new THREE.CanvasTexture(retint(m.map.image,hex));t.wrapS=m.map.wrapS;t.wrapT=m.map.wrapT;t.repeat.copy(m.map.repeat);t.offset.copy(m.map.offset);t.anisotropy=8;nm.map=t;swapped.set(m,nm);}o.material=nm;return;}
   if(m.map)return;
   const p=o.position,inBox=bx.some(b=>p.x>=b[0]-.02&&p.x<=b[1]+.02&&p.y>=b[2]-.02&&p.y<=b[3]+.02&&p.z>=b[4]-.02&&p.z<=b[5]+.02);
   if(R.only?(inBox&&R.only.includes(m.color.getHex())):(hx.includes(m.color.getHex())||inBox)){let nm=swapped.get(m);if(!nm){nm=m.clone();nm.color.setHex(hex);const fm=METAL[V.alts[i-1].fin];if(fm)Object.assign(nm,fm);else if(WOODIT.has(V.id)&&WOODRX.test(V.alts[i-1].en[0]+' '+V.alts[i-1].en[1])&&((hex>>16&255)*.3+(hex>>8&255)*.59+(hex&255)*.11)<200)woodify(nm);swapped.set(m,nm);}o.material=nm;}});});
 const wc=new Map();S.traverse(o=>{if(!o.isMesh||!o.material||Array.isArray(o.material))return;const m=o.material;if(m.map||m.isMeshBasicMaterial||!m.color||!WOODHEX.has(m.color.getHex()))return;let nm=wc.get(m);if(!nm){nm=m.clone();woodify(nm);wc.set(m,nm);}o.material=nm;});}
function varTotal(){let d=0;VARS.forEach(V=>{const i=vsel[V.id]|0;if(i)d+=V.alts[i-1].price-V.price;});return d;}
let pOther=localStorage.getItem('pother3d')==='1';const STN=__STN__,LVN={budget:['Budget','Бюджет'],mid:['Mid','Среден'],premium:['Premium','Премиум']};
const tl=x=>x[L==='bg'?1:0];
const FKEY=VKEY.replace('var3d','fav3d'),MKEY=VKEY.replace('var3d','mix3d');
const vfav=JSON.parse(localStorage.getItem(FKEY)||'{}'),vmix=JSON.parse(localStorage.getItem(MKEY)||'[]');let vfonly=false,cmpOpen=null;
const isFav=(id,k)=>(vfav[id]||[]).includes(k),favs=V=>(vfav[V.id]||[]).slice().sort((a,b)=>a-b);
function favToggle(id,k){const a=vfav[id]||(vfav[id]=[]);const j=a.indexOf(k);if(j<0)a.push(k);else a.splice(j,1);if(!a.length)delete vfav[id];localStorage.setItem(FKEY,JSON.stringify(vfav));}
const mixSave=()=>localStorage.setItem(MKEY,JSON.stringify(vmix));
function cmpBox(){let O=document.getElementById('cmp');if(!O){O=document.createElement('div');O.id='cmp';document.body.appendChild(O);['wheel','touchmove','pointerdown'].forEach(t=>O.addEventListener(t,e=>e.stopPropagation(),{passive:true}));O.addEventListener('mouseenter',()=>overVar=true);O.addEventListener('mouseleave',()=>overVar=false);}return O;}
function cmpClose(){cmpOpen=null;const O=document.getElementById('cmp');if(O)O.style.display='none';}
function cmpRefresh(){if(cmpOpen)cmpOpen();}
function vcompare(V){cmpOpen=()=>vcompare(V);const keys=favs(V),i=vsel[V.id]|0,O=cmpBox();if(keys.length<1){cmpClose();return;}
 const col=k=>{const a=k?V.alts[k-1]:null,t=a?a[L]:V.base[L],ph=a?a.photo:V.base.photo,url=a?a.url:V.base.url,d=a?a.price-V.price:0,note=a&&a.note?a.note[L]:'';
  return `<div class="cc${k===i?' on':''}">${ph?`<img src="../source-files/photos/${ph}">`:`<i style="background:${a&&a.color||'#333'}"></i>`}<b>${t[0]}</b><p>${t[1]}</p><div class="pr">${vfmt(a?a.price:V.price)}<span>${k?((d>=0?'+':'')+vfmt(d)):(L==='bg'?'сегашният':'current')}</span></div>${a&&a.tier?`<u class="t-${a.tier}">${tl(LVN[a.tier])}</u>`:''}${note?`<p class="nt">${note}</p>`:''}${url?`<a href="${url}" target="_blank" rel="noopener">${L==='bg'?'Виж в магазина':'Open in the shop'} →</a>`:''}<button class="cs" data-k="${k}">${k===i?(L==='bg'?'✓ Показан в 3D':'✓ Shown in 3D'):(L==='bg'?'Покажи в 3D':'Show in 3D')}</button><button class="cu" data-k="${k}">${L==='bg'?'★ Махни от любими':'★ Remove from favourites'}</button></div>`;};
 O.innerHTML=`<div class="ch"><b>${L==='bg'?'Сравнение':'Compare'}: ${V.base[L][0]}</b><button class="x">×</button></div><div class="cg">${keys.map(col).join('')}</div>`;O.style.display='block';
 O.querySelector('.x').onclick=cmpClose;O.querySelectorAll('.cs').forEach(b=>b.onclick=()=>varSet(V.id,+b.dataset.k));
 O.querySelectorAll('.cu').forEach(b=>b.onclick=()=>{favToggle(V.id,+b.dataset.k);vrefresh();});}
function mixCompare(){cmpOpen=mixCompare;const O=cmpBox();if(vmix.length<2){cmpClose();return;}
 const lab=(V,k)=>k?V.alts[k-1]['lab_'+L]:(L==='bg'?'сегашният':'current'),diff=VARS.filter(V=>new Set(vmix.map(m=>m.picks[V.id]|0)).size>1);
 O.innerHTML=`<div class="ch"><b>${L==='bg'?'Сравнение на моите комбинации':'Compare my mixes'}</b><button class="x">×</button></div><table><tr><th>${L==='bg'?'Различия':'Differences'} (${diff.length})</th>${vmix.map((m,j)=>`<th>${m.name}<br><button class="ml" data-j="${j}">${L==='bg'?'Покажи в 3D':'Show in 3D'}</button></th>`).join('')}</tr>
 <tr class="tt"><td>${L==='bg'?'Общо':'Total'}</td>${vmix.map(m=>`<td>${vfmt(presetTotal(m))}</td>`).join('')}</tr>`+diff.map(V=>`<tr><td>${V.base[L][0]}</td>${vmix.map(m=>{const k=m.picks[V.id]|0,p=k?V.alts[k-1].price:V.price;return `<td>${lab(V,k)}<small>${vfmt(p)}</small></td>`;}).join('')}</tr>`).join('')+'</table>';
 O.style.display='block';O.querySelector('.x').onclick=cmpClose;O.querySelectorAll('.ml').forEach(b=>b.onclick=()=>mixLoad(+b.dataset.j));}
function mixLoad(j){Object.keys(vsel).forEach(k=>delete vsel[k]);Object.assign(vsel,vmix[j].picks);vsave();}
let cardIt=null;
function vrefresh(){const P=document.getElementById('var'),sc=P.scrollTop;varPanel();P.scrollTop=sc;const c=document.getElementById('card');if(cardIt&&c.style.display==='block')card(cardIt);cmpRefresh();}
function vsave(){localStorage.setItem(VKEY,JSON.stringify(vsel));clearScenes();draw();vrefresh();ui();}
function presetTotal(P){let d=0;VARS.forEach(V=>{const k=P.picks[V.id]|0;if(k)d+=V.alts[k-1].price-V.price;});return VT0+Math.round(d*1.15);}
const presetOn=P=>VARS.every(V=>(vsel[V.id]|0)===(P.picks[V.id]|0));
function varChips(V,small){const i=vsel[V.id]|0;
 const ch=(k,lbl,pr,a)=>{const hide=!small&&k!==i&&((vstyle&&k&&!(a.st||[]).includes(vstyle))||(vfonly&&!isFav(V.id,k)));return hide?'':`<button class="vc${k===i?' on':''}" data-v="${V.id}" data-k="${k}">${a.photo?`<img loading="lazy" src="../source-files/photos/${a.photo}">`:a.color?`<i style="background:${a.color}"></i>`:'<i></i>'}<span>${lbl}${k&&a.tier?`<u class="t-${a.tier}">${tl(LVN[a.tier])}</u>`:''}</span><em>${pr}</em><b class="vf${isFav(V.id,k)?' on':''}" data-v="${V.id}" data-k="${k}" title="${L==='bg'?'Любим':'Favourite'}">${isFav(V.id,k)?'★':'☆'}</b></button>`;};
 const nf=favs(V).length;return `<div class="vcs">${small?`<div class="vh">${L==='bg'?'Варианти':'Options'} (${V.alts.length+1}) · ${L==='bg'?'☆ = любим':'☆ = favourite'}</div>`:''}${nf>=2?`<button class="vcmp" data-v="${V.id}">${L==='bg'?'Сравни любимите':'Compare favourites'} (${nf}) →</button>`:''}`+ch(0,(L==='bg'?'Сегашен: ':'Current: ')+V.base[L][1].split(/[,(:]/)[0].trim(),vfmt(V.price),V.base)+V.alts.map((a,k)=>ch(k+1,a['lab_'+L],(a.price>=V.price?'+':'')+vfmt(a.price-V.price),a)).join('')+'</div>';}
function varSet(id,k){if(k)vsel[id]=k;else delete vsel[id];vsave();}
function varWire(root,it){if(it)cardIt=it;root.querySelectorAll('.vf').forEach(f=>f.onclick=e=>{e.stopPropagation();favToggle(f.dataset.v,+f.dataset.k);vrefresh();});
 root.querySelectorAll('.vcmp[data-v]').forEach(b=>b.onclick=()=>vcompare(VARS.find(x=>x.id===b.dataset.v)));
 root.querySelectorAll('.vc').forEach(b=>b.onclick=()=>{varSet(b.dataset.v,+b.dataset.k);const V=VARS.find(x=>x.id===b.dataset.v);if(document.getElementById('card').style.display!=='none'||it)card(ITEMS.find(x=>x.id===V.id)||Object.assign({id:V.id,boxes:[]},V.base));});}
let vopen=null,overVar=false;
function varPanel(){const P=document.getElementById('var');if(!varOpen){P.style.display='none';return;}const d=varTotal(),dt=Math.round(d*1.15),n=VARS.reduce((s,V)=>s+V.alts.length,0);
 const SWI={room:['up_floor','k_front','k_F235','v_paint','v_tvwall','up_sofa','k_tap'],bath:['b_wood.jpg','b_black.jpg','b_ceil.png','b_vanity2.jpg','b_shower.jpg','b_basinmix.jpg']}['__KEY__']||[];
 const swc=c=>{const o=new THREE.Color(c),h={};o.getHSL(h);if(h.h>.025&&h.h<.14&&h.s>.3)o.setHSL(h.h,h.s*.6,h.l*.85);return '#'+o.getHexString();};
 const sw=Pp=>SWI.map(id=>{const V=VARS.find(v=>v.id===id);if(!V)return '';const k=Pp.picks[id]|0,a=k?V.alts[k-1]:V.base;return `<i title="${V.base[L][0]}: ${k?a['lab_'+L]:(L==='bg'?'сегашният':'current')}" style="${a.color?'background:'+swc(a.color):a.photo?`background:#fff url(../source-files/photos/${a.photo}) center/cover`:''}"></i>`;}).join('');
 const card=st=>{const ks=['budget','mid','premium'].map(lv=>PRESETS.findIndex(x=>x.st===st&&x.lv===lv)),on=ks.find(k=>presetOn(PRESETS[k])),shown=PRESETS[on!==undefined?on:ks[1]];
  return `<div class="pc${on!==undefined?' on':''}"><div class="pch"><b>${tl(STN[st])}</b>${st==='modern'?`<small>${L==='bg'?'сегашният план = Среден':'current plan = Mid'}</small>`:''}</div>${PRESETS[ks[1]].d?`<p class="pd">${tl(PRESETS[ks[1]].d)}</p>`:''}<div class="sw">${sw(shown)}</div><div class="pt">`+ks.map((k,j)=>`<button class="pb${k===on?' on':''}" data-p="${k}"><span>${tl(LVN[['budget','mid','premium'][j]])}</span><b>${vfmt(presetTotal(PRESETS[k]))}</b></button>`).join('')+'</div></div>';};
 const sts=[...new Set(PRESETS.map(p=>p.st))],modS=sts.filter(st=>st==='modern'||st.startsWith('m_')),othS=sts.filter(st=>!modS.includes(st));
 const pg=`<h5>${L==='bg'?'Модерни':'Modern'}</h5><div class="pcs">${modS.map(card).join('')}</div>`+(othS.length?`<h5 class="poth">${pOther?'▾':'▸'} ${L==='bg'?'Други стилове':'Other styles'} <small>(${othS.map(st=>tl(STN[st])).join(', ')})</small></h5>${pOther?`<div class="pcs">${othS.map(card).join('')}</div>`:''}`:'');
 const tabs=`<div class="vst">${['','modern','minimal','cozy','sauna'].map(st=>`<button class="${vstyle===st?'on':''}" data-s="${st}">${st?(st==='modern'?(L==='bg'?'Модерно':'Modern'):tl(STN[st])):(L==='bg'?'Всички':'All')}</button>`).join('')}<button class="vfo${vfonly?' on':''}">★ ${L==='bg'?'Само любими':'Favourites only'}</button></div>`;
 let g0='';const items=VARS.map(V=>{const h=V.g!==g0?`<h4>${tl(GRN[V.g])}</h4>`:'';g0=V.g;const i=vsel[V.id]|0,a=i?V.alts[i-1]:null,op=vopen===V.id;return h+`<div class="vi"><button class="vih${op?' op':''}" data-o="${V.id}"><span class="vn">${V.base[L][0]}<small>${a?`<b>${a['lab_'+L]}</b> · ${(a.price>=V.price?'+':'')+vfmt(a.price-V.price)}`:(L==='bg'?'сегашният':'current')}</small></span><em>${favs(V).length?`<i class="fc">★${favs(V).length}</i>`:''}${V.alts.length+1} ${op?'▾':'▸'}</em></button>${op?varChips(V,false):''}</div>`;}).join('');
 P.innerHTML=`<div class="vhd"><div class="vtop"><b>${L==='bg'?'Варианти':'Options'} <span>${n} ${L==='bg'?'алтернативи':'alternatives'}</span></b><button class="x">×</button></div>
 <div class="vtot"><div><small>${L==='bg'?'Общо с 15% резерв':'Total incl. 15% reserve'}</small><b>${vfmt(VT0+dt)}</b> <span class="${dt>0?'up':dt<0?'dn':''}">${dt?((dt>0?'+':'')+vfmt(dt)):(L==='bg'?'сегашният план':'current plan')}</span></div>${Object.keys(vsel).length?`<button class="vr">↺ ${L==='bg'?'Сегашният план':'Back to plan'}</button>`:''}</div></div>
 <h4>${L==='bg'?'Готови стилове':'Ready-made styles'}</h4><p class="vsub">${L==='bg'?'Един клик сменя цялата стая; после сменяйте отделни неща по-долу.':'One click sets the whole room; then change single items below.'}</p>${pg}
 <h4>${L==='bg'?'Моите комбинации':'My mixes'}</h4><p class="vsub">${L==='bg'?'Запазете текущия избор под име, после ги сравнете една до друга.':'Save the current choice under a name, then compare them side by side.'}</p>
 ${vmix.map((m,j)=>`<div class="mx${presetOn(m)?' on':''}"><span>${m.name}</span><b>${vfmt(presetTotal(m))}</b><button class="mxl" data-j="${j}">${L==='bg'?'Покажи':'Load'}</button><button class="mxd" data-j="${j}" title="${L==='bg'?'Изтрий':'Delete'}">×</button></div>`).join('')}
 <div class="mxs"><input placeholder="${L==='bg'?'Име, напр. Светла А':'Name, e.g. Light A'}" maxlength="30"><button class="mxsave">${L==='bg'?'Запази текущия':'Save current'}</button></div>${vmix.length>=2?`<button class="mxc vcmp">${L==='bg'?'Сравни комбинациите':'Compare mixes'} (${vmix.length}) →</button>`:''}
 <h4>${L==='bg'?'Всички неща':'All items'}</h4><p class="vsub">${L==='bg'?'Филтър по стил · ☆ на вариант го прави любим':'Filter by style · ☆ on an option makes it a favourite'}</p>${tabs}${items}`;
 P.querySelector('.x').onclick=()=>{varOpen=false;ui();varPanel();};const r=P.querySelector('.vr');if(r)r.onclick=()=>{Object.keys(vsel).forEach(k=>delete vsel[k]);vsave();};
 P.querySelectorAll('.pb').forEach(b=>b.onclick=()=>{Object.keys(vsel).forEach(k=>delete vsel[k]);Object.assign(vsel,PRESETS[+b.dataset.p].picks);vsave();});
 P.querySelectorAll('.vih').forEach(b=>b.onclick=()=>{vopen=vopen===b.dataset.o?null:b.dataset.o;const sc=P.scrollTop;varPanel();P.scrollTop=sc;});
 if(!P.dataset.w){P.dataset.w=1;['wheel','touchmove','pointerdown'].forEach(t=>P.addEventListener(t,e=>e.stopPropagation(),{passive:true}));P.addEventListener('mouseenter',()=>overVar=true);P.addEventListener('mouseleave',()=>overVar=false);}
 const fo=P.querySelector('.vfo');fo.onclick=()=>{vfonly=!vfonly;vrefresh();};
 P.querySelectorAll('.mxl').forEach(b=>b.onclick=()=>mixLoad(+b.dataset.j));P.querySelectorAll('.mxd').forEach(b=>b.onclick=()=>{vmix.splice(+b.dataset.j,1);mixSave();vrefresh();});
 const ms=P.querySelector('.mxsave');if(ms)ms.onclick=()=>{const inp=P.querySelector('.mxs input'),nm=(inp.value||'').replace(/[<>&"]/g,'').trim()||((L==='bg'?'Комбинация ':'Mix ')+(vmix.length+1));const j=vmix.findIndex(m=>m.name===nm),m={name:nm,picks:Object.assign({},vsel)};if(j<0)vmix.push(m);else vmix[j]=m;mixSave();vrefresh();};
 const mc=P.querySelector('.mxc');if(mc)mc.onclick=mixCompare;
 {const h=P.querySelector('.poth');if(h)h.onclick=()=>{pOther=!pOther;localStorage.setItem('pother3d',pOther?'1':'0');const sc=P.scrollTop;varPanel();P.scrollTop=sc;};}
 P.querySelectorAll('.vst button[data-s]').forEach(b=>b.onclick=()=>{vstyle=b.dataset.s;const sc=P.scrollTop;varPanel();P.scrollTop=sc;});
 const sc=P.scrollTop;varWire(P);const bt=[...document.querySelectorAll('button,a')].filter(b=>!P.contains(b)&&b.getBoundingClientRect().top<150&&b.offsetParent);P.style.top=(Math.max(48,...bt.map(b=>b.getBoundingClientRect().bottom))+8)+'px';P.style.display='block';P.scrollTop=sc;}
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
        v = "const kimg=new Image();kimg.onload=()=>{const c=stoneTex.image,g=c.getContext('2d');g.drawImage(kimg,0,0,915,457,0,0,c.width,c.height);stoneTex.needsUpdate=true;clearScenes();draw();};kimg.src='" + kimg.group(1) + "';\n" + v
    page = PAGE.replace('__FLIP__', 'transform:scaleX(-1)' if cfg['mirror'] else '').replace('__LINKS__', links(key))
    vd = var_data(key); vj = ''
    if vd:
        names = sorted({n for r in RULES[key].values() for n in r.get('maps', [])})
        vj = VAR_JS.replace('__VARS__', json.dumps(vd, ensure_ascii=False)).replace('__KEY__', key).replace('__T0__', str(TOTALS[key])).replace('__TEXN__', ','.join(names)).replace('__TEXIMG__', json.dumps(tex_images(key))).replace('__PRESETS__', json.dumps(presets(vd, key), ensure_ascii=False)).replace('__STN__', json.dumps(style_names(key), ensure_ascii=False)).replace('__GROUPS__', json.dumps({g[0]: [g[1], g[2]] for g in GROUPS[key]}, ensure_ascii=False)) + SHAPES_JS.get(key, '')
        v = v.replace("clearScenes();draw();};kimg.src=", "RTC.clear();clearScenes();draw();};kimg.src=")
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
 ('Bedroom', 'Placeholder: not designed yet. Size approximate (about 4.0 × 4.0 m).',
  'Спалня', 'Засега само обем, не е проектирана. Размерът е приблизителен (ок. 4,0 × 4,0 м).', [[2.2, 6.19, 0, 2.16, 4.35, HL]]),
 ('Open terrace', 'Open, roofed space at the top of the outside stair, with a railing and no outer walls; door into the second living room. Size approximate.',
  'Открита тераса', 'Открито пространство под покрива на върха на външната стълба, с парапет и без външни стени; врата към втората всекидневна. Размерът е приблизителен.', [[-.12, 2.08, U, U + 2.5, 5.9, HL + 1.1]]),
 ('Second living room', 'Behind the main room’s door, next to the kitchen. L-shaped, reaching back to the west wall, where it has a window. About 21 m²: its outer wall is 1 m in from the main room’s line (the strip beyond is outside). Placeholder.',
  'Втора всекидневна', 'Зад вратата на основното помещение, до кухнята. Г-образна, стига до западната стена, където има прозорец. Ок. 21 м²: външната ѝ стена е 1 м навътре от линията на основното помещение (ивицата отвъд е навън). Засега само обем.', [[2.2, 6.19, U, U + 2.4, 4.59, HL], [0, 2.08, U, U + 2.4, 2.95, 5.8]]),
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
const U=2.36,HW=7.19,HL=8.4,HG=2.16,CW=2.08,HE=6.19;   // HE: outer wall of the bedroom and the second living room, 1 m in from the main room's line   // house 7.19 x 8.4 (length a guess), corridor 2.08 wide on both floors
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
 {const gm=M(0x7d776f);box(-.12,HW+.12,-.25,0,-.12,4.35,gm,false);box(-.12,HE+.12,-.25,0,4.35,HL+.12,gm,false);}
 box(0,CW,0,.004,0,HL,flr,false);box(2.2,HW,0,.004,2.11,4.25,flr,false);box(2.2,HE,0,.004,4.25,HL,flr,false);box(4.77,HW,0,.004,0,2.11,flr,false);
 wall('x',-.12,-.005,-.12,HW+.12,0,U,[[2.85,3.67,1.30,1.90],[5.6,6.4,0,2.0]],ext);door('x',-.065,5.6,6.4);         // top: bathroom window, storage door
 wall('x',HL,HL+.12,-.12,HE+.12,0,U,[[.6,1.5,0,2.05],[4.9,6.0,.9,2.1]],ext);door('x',HL+.06,.6,1.5);win('x',HL+.06,4.9,6.0,.9,2.1);   // bottom: entrance, bedroom window
 {const ws=[[4.6,5.5],[5.9,6.8],[7.2,8.1]];wall('z',-.12,0,0,HL,0,U,ws.map(([a,b])=>[a,b,.9,2.0]),ext);ws.forEach(([a,b])=>win('z',-.06,a,b,.9,2.0));}
 wall('z',HW,HW+.12,0,4.35,0,U,[],ext);wall('x',4.25,4.35,HE,HW+.12,0,U,[],ext);wall('z',HE,HE+.12,4.25,HL+.12,0,U,[],ext);   // east: no windows; the bedroom part is 1 m in
 wall('z',CW,2.195,0,HL,0,HG,[[.10,.80,0,2.02],[2.9,3.7,0,2.02],[5.6,6.4,0,2.02]],part);       // corridor wall: bathroom, storage, bedroom doors
 box(4.675,4.77,0,HG,-.005,4.25,part);box(2.2,4.675,0,HG,2.015,2.11,part);box(2.2,2.405,0,HG,1.685,2.015,part);box(4.375,4.675,0,HG,1.835,2.015,part);
 box(2.2,HW,0,HG,4.25,4.35,part);
 {const b=BATHX.build(withCeiling,false,true),g=new THREE.Group();take(b,g);g.position.set(2.2,0,0);S.add(g);}
 if(lab&&groundOnly){[[T('Corridor','Коридор'),1.05,1.5,5.0],[T('Entrance','Вход'),1.05,1.1,8.0],[T('Stair','Стълба'),.65,2.0,.65],[T('Bathroom','Баня'),3.4,1.8,1.0],[T('Storage','Склад'),5.98,1.5,2.0],
  [T('Storage: boiler, washer, wardrobe','Склад: бойлер, пералня, гардероб'),3.45,1.5,3.2],[T('Bedroom','Спалня'),4.2,1.5,6.6]].forEach(a=>S.add(lbl(...a)));}
 // ---- slab with the stair opening, the main room (mirrored model), the upstairs corridor and the second living room
 if(upper){const sh=new THREE.Shape();sh.moveTo(-.12,-.12);sh.lineTo(HW+.12,-.12);sh.lineTo(HW+.12,4.59);sh.lineTo(HE+.12,4.59);sh.lineTo(HE+.12,HL+.12);sh.lineTo(-.12,HL+.12);sh.lineTo(-.12,-.12);
  const h=new THREE.Path();h.absarc(.645,.65,.62,0,Math.PI*2,true);sh.holes.push(h);const sg=new THREE.ExtrudeGeometry(sh,{depth:U-.015-HG,bevelEnabled:false,curveSegments:40});sg.rotateX(Math.PI/2);
  const sl=new THREE.Mesh(sg,M(0xf2f1ee));sl.position.y=U-.01;sl.receiveShadow=true;S.add(sl);
  const r=ROOMX.build(withCeiling,false,false),g=new THREE.Group();take(r,g);g.scale.x=-1;g.position.set(7.19,U,0);S.add(g);
  wall('z',-.12,0,2.95,5.9,U,U+2.5,[[4.2,5.4,U+.9,U+2.1]],ext);win('z',-.06,4.2,5.4,U+.9,U+2.1);   // west window of the second living room (photo), corridor window
  wall('x',HL,HL+.12,CW,HE+.12,U,U+2.5,[[3.6,5.6,U+1.0,U+2.1]],ext);
  win('x',HL+.06,3.6,5.6,U+1.0,U+2.1);
  wall('z',HE,HE+.12,4.47,HL+.12,U,U+2.5,[],ext);wall('x',4.47,4.59,HE+.12,HW+.12,U,U+2.5,[],ext);   // east: no windows, 1 m in from the main room's wall
  wall('z',CW,2.2,5.8,HL+.12,U,U+2.5,[[6.5,7.9,U+.9,U+2.1]],ext);win('z',2.14,6.5,7.9,U+.9,U+2.1);wall('x',5.8,5.9,-.12,CW,U,U+2.5,[[.6,1.4,U,U+2.05]],ext);P('x',.6,1.4,U,U+2.0,5.925,5.975,brn);   // open roofed terrace at the top of the outside stair; door into the living room
  box(0,CW,U,U+.004,2.95,HL,flr,false);box(2.2,HE,U,U+.004,4.59,HL,flr,false);
  if(withCeiling){box(0,2.2,U+2.38,U+2.4,2.95,5.8,part);box(2.2,HE,U+2.38,U+2.4,4.59,HL,part);}
  if(lab)[[T('Main room: kitchen + living','Основно помещение: кухня + хол'),3.6,U+1.6,2.0],[T('Open terrace','Открита тераса'),1.05,U+1.3,7.4],
   [T('Second living room (~21 m²)','Втора всекидневна (~21 м²)'),4.2,U+1.4,6.4]].forEach(a=>S.add(lbl(...a)));}
 // ---- outside (photos): cream render with an ochre band upstairs, covered porch at the upstairs exit, outside stair along the front, roofs
 const con=M(0xc9c4bb),rl=M(0x6a5a3c,{roughness:.6,metalness:.3});
 if(upper){const och=M(0xd9a74a,{roughness:.9});box(CW,HE+.13,U+.5,U+.85,HL+.12,HL+.13,och,false);box(HE+.12,HE+.13,U+.5,U+.85,4.59,HL+.13,och,false);box(-.13,-.12,U+.5,U+.85,4.47,5.8,och,false);
  box(-.12,2.75,U-.15,U,HL+.12,HL+1.1,con);box(-.12,2.75,U+.9,U+.94,HL+1.06,HL+1.1,rl);box(-.12,-.08,U+.9,U+.94,5.9,HL+1.1,rl);for(let z=6.1;z<HL+1.05;z+=.3)box(-.11,-.09,U,U+.9,z,z+.02,rl);
  for(let x=0;x<2.7;x+=.3)box(x,x+.02,U,U+.9,HL+1.07,HL+1.09,rl);
  box(-.12,-.02,U,U+2.58,HL+1.0,HL+1.1,brn);box(2.65,2.75,U,U+2.58,HL+1.0,HL+1.1,brn);
}
 {const n=15,x0=5.7,run=(x0-2.75)/n,rise=U/n;for(let i=1;i<=n;i++)box(x0-i*run,x0-(i-1)*run,0,i*rise,HL+.12,HL+1.0,con);
  const r=new THREE.Mesh(new THREE.BoxGeometry(Math.hypot(x0-2.75,U),.04,.04),rl);r.position.set((x0+2.75)/2,U/2+.95,HL+.98);r.rotation.z=Math.atan2(U,-(x0-2.75));S.add(r);}
 if(outside){const rf=new THREE.MeshStandardMaterial({color:0x6b3a2c,roughness:.8,side:THREE.DoubleSide});
  const tri=(pts)=>{const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pts.flat(),3));g.computeVertexNormals();const m=new THREE.Mesh(g,rf);m.castShadow=true;m.receiveShadow=true;S.add(m);};
  // hipped roof over the old house (front part, porch included); ridge along the front
  const x0=-.6,x1=HE+.6,z0=4.45,z1=HL+1.35,y=U+2.58,d=(z1-z0)/2,zc=(z0+z1)/2,yr=y+d*.47;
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
      ('bedroom', 'Bedroom', 'Спалнята', [2.7, 1.6, 4.75], [5.8, 1.0, 8.0], 72),
      ('bath', 'Bathroom', 'Банята', [BX + .3, 1.62, .48], [BX + 2.4, 1.0, 1.25], 74)]
for k, en, bg, p, t, f in ROOMS['room']['views']:
    if k in ('door', 'kitchen'):
        hv.append(('m' + k, 'Main room' if k == 'door' else en, 'Основно помещение' if k == 'door' else bg, room_pt(p), room_pt(t), f))
hv.append(('terrace', 'Open terrace', 'Терасата', [1.6, U + 1.6, HL + .8], [.6, U + 1.1, 5.9], 70))
hv.append(('uliving', 'Second living room', 'Втората всекидневна', [5.7, U + 1.6, 8.0], [.5, U + 1.2, 4.0], 70))
hv.append(('street', 'From the street', 'От улицата', [10.5, 1.65, 17.0], [3.4, 2.6, 6.5], 58))
_, rcode = scene_code('room3d.html'); _, bcode = scene_code('bath3d.html')
rtail = open('room3d.html', encoding='utf-8').read()
kimg = re.search(r"const kimg=new Image\(\);.*?kimg\.src='(data:[^']*)';", rtail[rtail.index('function render('):], re.S)
v = VIEWER
for a, b in [('__MIRROR__', 'false'), ('__EYE__', '1.6'), ('__VIEWS__', json.dumps(hv, ensure_ascii=False)),
             ('__BOUNDS__', 'p=>{p.x=Math.min(Math.max(p.x,-8),15);p.z=Math.min(Math.max(p.z,-6),20);}'),
             ('const k=mode+(opt?1:0);', 'const k=mode+(+opt);'),
             ("if(__TOG__)add(__TOG__[L],opt,()=>{opt=!opt;ui();draw();});", "add(L==='bg'?'Само долният етаж':'Ground floor only',opt===1,()=>{opt=opt===1?0:1;mode='orbit';st.o=Object.assign({},ORBIT);ui();draw();});add(L==='bg'?'Отвън':'Outside',opt===2,()=>{opt=opt===2?0:2;mode='orbit';st.o=Object.assign({},opt===2?{t:[3.6,2.4,5.5],r:21,az:.45,el:.35}:ORBIT);ui();draw();});"),
             ('__ORBIT__', '{t:[3.6,1.3,4.5],r:17,az:.55,el:.9}'), ('setView(VIEWS[0],true);', "setView(VIEWS[0],true);mode='orbit';ui();draw();"), ('__THIRD__', 'opt'), ('__BG__', '0xdde5ea'),
             ('__TITLE__', json.dumps({'en': 'Whole house in 3D (other rooms are placeholders)', 'bg': 'Цялата къща в 3D (другите стаи са условни)'}, ensure_ascii=False)),
             ('__ITEMS__', json.dumps(house_items(), ensure_ascii=False)),
             ('st.pos.y=EYE;', 'st.pos.y=st.pos.y>2.2?U+1.6:1.6;'),
             ('intersectObjects(scene().children,false)', 'intersectObjects(scene().children,true)')]:
    assert a in v, a
    v = v.replace(a, b)
if kimg:
    v = "const kimg=new Image();kimg.onload=()=>{const t=ROOMX.stoneTex;if(t){const c=t.image,g=c.getContext('2d');g.drawImage(kimg,0,0,915,457,0,0,c.width,c.height);t.needsUpdate=true;}clearScenes();draw();};kimg.src='" + kimg.group(1) + "';\n" + v
page = PAGE.replace('__FLIP__', '').replace('__LINKS__', links('house'))
page = page.replace('__CODE__', HOUSE_JS.replace('__RCODE__', rcode).replace('__BCODE__', bcode) + v)
open(os.path.join(out_dir, 'house.html'), 'w', encoding='utf-8').write(page)
print('wrote house')
for f in os.listdir(TEX_DIR):
    if f not in TEX_USED: os.remove(os.path.join(TEX_DIR, f))
