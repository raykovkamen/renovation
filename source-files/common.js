// shared drawing helpers (plan units: mm; u = distance from north window wall, v = distance from east wall)
window.H={
R:(x,y,w,h,f,extra='')=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${f}" stroke="var(--ink)" stroke-width="16" ${extra}/>`,
T:(s,x,y,a='middle',sz=200,c='var(--mute)',w='400')=>`<text x="${x}" y="${y}" text-anchor="${a}" font-size="${sz}" fill="${c}" font-weight="${w}">${s}</text>`,
ln:(x1,y1,x2,y2,c='var(--mute)',w=12,d='')=>`<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${c}" stroke-width="${w}" ${d?`stroke-dasharray="${d}"`:''}/>`,
};
H.dimV=(x,y1,y2,s)=>H.ln(x,y1,x,y2)+H.ln(x-60,y1,x+60,y1)+H.ln(x-60,y2,x+60,y2)+H.T(s,x+100,(y1+y2)/2+70,'start',190);
H.dimH=(y,x1,x2,s,dy=-80,c)=>H.ln(x1,y,x2,y)+H.ln(x1,y-60,x1,y+60)+H.ln(x2,y-60,x2,y+60)+H.T(s,(x1+x2)/2,y+dy,'middle',190,c);
H.room=()=>`<path d="M0 0H4470V4990H2830V7190H0Z" fill="var(--paper)"/>`;
H.walls=()=>`<path d="M0 0H4470V4990H2830V7190H0Z" fill="none" stroke="var(--ink)" stroke-width="110"/>`+
`<line x1="-70" y1="0" x2="-70" y2="7190" stroke="var(--win)" stroke-width="90"/><line x1="1415" y1="7260" x2="2830" y2="7260" stroke="var(--win)" stroke-width="90"/>`+
`<line x1="4470" y1="3700" x2="4470" y2="4500" stroke="var(--paper)" stroke-width="140"/>`+
`<line x1="4470" y1="3700" x2="3670" y2="3700" stroke="var(--acc)" stroke-width="26"/><path d="M3670 3700A800 800 0 0 0 4470 4500" fill="none" stroke="var(--acc)" stroke-width="14" stroke-dasharray="60 45"/>`;
H.stair=(c='var(--mute)')=>`<circle cx="650" cy="6545" r="560" fill="var(--paper)" stroke="${c}" stroke-width="16"/>`+Array.from({length:8},(_,i)=>{const a=i*Math.PI/4;return H.ln(650,6545,650+560*Math.cos(a),6545+560*Math.sin(a),c,10)}).join('')+`<circle cx="650" cy="6545" r="50" fill="${c}"/>`;
H.riser=()=>H.R(4040,2370,430,430,'var(--k)')+`<circle cx="4255" cy="2585" r="140" fill="none" stroke="var(--ink)" stroke-width="14"/>`+H.ln(4155,2685,4355,2485,'var(--ink)',14);
// kitchen units in plan
H.kitchen=(op=1)=>{let s=`<g opacity="${op}">`;
s+=`<path d="M2470 0H4470V1770H3835V635H2470Z" fill="var(--k)" stroke="var(--ink)" stroke-width="16"/>`;
s+=H.R(2470,0,600,600,'var(--k)')+H.R(3070,0,800,600,'var(--k)')+`<rect x="3230" y="110" width="480" height="380" rx="70" fill="none" stroke="var(--ink)" stroke-width="16"/>`+H.R(3870,0,600,600,'var(--k)')+`<path d="M3870 0L4470 600M4470 0L3870 600" stroke="var(--mute)" stroke-width="10"/>`;
s+=H.R(3870,600,600,40,'var(--k)')+H.R(3870,640,600,600,'var(--k)')+[[4030,790],[4310,790],[4030,1090],[4310,1090]].map(([x,y])=>`<circle cx="${x}" cy="${y}" r="95" fill="none" stroke="var(--ink)" stroke-width="14"/>`).join('')+H.R(3870,1240,600,400,'var(--k)')+H.R(3870,1640,600,130,'var(--k)');
s+=H.R(3870,1770,600,600,'var(--kt)')+H.riser()+H.R(3870,2800,600,600,'var(--kt)');
return s+'</g>'};
