'use strict';
const $=id=>document.getElementById(id), canvas=$('map'), ctx=canvas.getContext('2d');
const client=crypto.randomUUID?crypto.randomUUID():Math.random().toString(36).slice(2);
let ws=null, linked=false, mode='MANUAL', state=null, stateAt=0, mapData=null, target=null, zoom=1, center=[0,0], held=null, toastTimer=null, manualStopPending=false;
const endpoint='ws://127.0.0.1:9090';$('endpoint').textContent=endpoint;
const terrain=new Image();terrain.src='terrain.png';terrain.onload=draw;
const overlay=document.createElement('canvas');overlay.width=overlay.height=201;const ox=overlay.getContext('2d');
function toast(msg){$('toast').textContent=msg;$('toast').hidden=false;clearTimeout(toastTimer);toastTimer=setTimeout(()=>$('toast').hidden=true,3800)}
function sendRaw(msg){if(ws?.readyState===WebSocket.OPEN){ws.send(JSON.stringify(msg));return true}return false}
function command(action,fields={}){if(!sendRaw({op:'publish',topic:'/luna/ui/command',msg:{data:JSON.stringify({client,action,...fields})}})){if(action!=='heartbeat')toast('ROS bridge disconnected');return false}return true}
function subscribe(topic){sendRaw({op:'subscribe',topic,type:'std_msgs/msg/String',queue_length:1,throttle_rate:100})}
function connect(){
 if(ws&&[0,1].includes(ws.readyState))return;
 $('connection').textContent='CONNECTING ROS BRIDGE…';
 ws=new WebSocket(endpoint);
 ws.onopen=()=>{linked=true;sendRaw({op:'advertise',topic:'/luna/ui/command',type:'std_msgs/msg/String'});subscribe('/luna/ui/state');subscribe('/luna/ui/map');command('heartbeat');render()};
 ws.onmessage=e=>{try{const msg=JSON.parse(e.data);if(msg.op!=='publish')return;const d=JSON.parse(msg.msg.data);
 if(msg.topic==='/luna/ui/state'){state=d;stateAt=Date.now();if(mode!==d.mode)setMode(d.mode,false);render();draw()}
 if(msg.topic==='/luna/ui/map'){mapData=d;buildOverlay(d);draw()}
 }catch(err){console.warn(err)}};
 ws.onerror=()=>{linked=false;render()};
 ws.onclose=()=>{linked=false;stateAt=0;held=null;manualStopPending=false;render();draw();setTimeout(connect,2500)};
}
function fresh(){return linked&&state&&Date.now()-stateAt<2000}
function buildOverlay(d){
 const a=Uint8Array.from(atob(d.data),c=>c.charCodeAt(0));overlay.width=d.width;overlay.height=d.height;const im=ox.createImageData(d.width,d.height);
 const colors=[[0,0,0,0],[105,170,142,47],[255,111,91,220],[208,98,77,109],[220,184,100,180]];
 for(let y=0;y<d.height;y++)for(let x=0;x<d.width;x++){const i=((d.height-1-y)*d.width+x)*4;im.data.set(colors[a[y*d.width+x]]||colors[0],i)}
 ox.putImageData(im,0,0);
}
function view(){const w=canvas.clientWidth,h=canvas.clientHeight,s=Math.min(w,h)*.94/100*zoom;return{w,h,s,cx:w/2-center[0]*s,cy:h/2+center[1]*s}}
function pixel(p,v){return[v.cx+p[0]*v.s,v.cy-p[1]*v.s]}
function world(x,y){const v=view();return[(x-v.cx)/v.s,(v.cy-y)/v.s]}
function circle(x,y,r,color,stroke='#0d151b'){ctx.beginPath();ctx.arc(x,y,r,0,Math.PI*2);ctx.fillStyle=color;ctx.fill();ctx.lineWidth=1.5;ctx.strokeStyle=stroke;ctx.stroke()}
function line(a,b,color,width=1){ctx.beginPath();ctx.moveTo(...a);ctx.lineTo(...b);ctx.strokeStyle=color;ctx.lineWidth=width;ctx.stroke()}
function draw(){
 if($("mapWrap").hidden)return;
 const v=view(),dpr=window.devicePixelRatio||1;if(canvas.width!==Math.round(v.w*dpr)||canvas.height!==Math.round(v.h*dpr)){canvas.width=Math.round(v.w*dpr);canvas.height=Math.round(v.h*dpr)}
 ctx.setTransform(dpr,0,0,dpr,0,0);ctx.clearRect(0,0,v.w,v.h);ctx.fillStyle='#0b1219';ctx.fillRect(0,0,v.w,v.h);
 const [l,t]=pixel([-50,50],v), size=100*v.s;ctx.save();ctx.beginPath();ctx.rect(l,t,size,size);ctx.clip();
 if(terrain.complete&&terrain.naturalWidth){ctx.drawImage(terrain,l,t,size,size)}else{ctx.fillStyle='#303d49';ctx.fillRect(l,t,size,size)}
 if(mapData){ctx.imageSmoothingEnabled=false;ctx.drawImage(overlay,l,t,size,size);ctx.imageSmoothingEnabled=true}
 for(let i=-50;i<=50;i+=10){line(pixel([i,-50],v),pixel([i,50],v),'#c1d2db24');line(pixel([-50,i],v),pixel([50,i],v),'#c1d2db24')}
 const regions=state?.regions;const showRegions=mode==='SAMPLE'||!!regions?.sampled?.length||!!regions?.target;
 function regionBox(id,fill,stroke){if(!id)return;const m=/^R(\d{2})-(\d{2})$/.exec(id);if(!m)return;const x=-50+(Number(m[2])-1)*5,y=-50+(Number(m[1])-1)*5;const [px,py]=pixel([x,y+5],v);const size=5*v.s;ctx.fillStyle=fill;ctx.fillRect(px,py,size,size);ctx.strokeStyle=stroke;ctx.lineWidth=1.5;ctx.strokeRect(px,py,size,size);if(size>=25){ctx.fillStyle=stroke;ctx.font='bold 9px monospace';ctx.fillText(id,px+3,py+11)}}
 if(showRegions){for(let i=-50;i<=50;i+=5){line(pixel([i,-50],v),pixel([i,50],v),'#a9bfca3b');line(pixel([-50,i],v),pixel([50,i],v),'#a9bfca3b')}
 for(const rid of regions?.sampled||[])regionBox(rid,'#8bd16d45','#b1ec8b');
 for(const rid of regions?.excluded||[])regionBox(rid,'#d7795725','#ca846d');
 regionBox(regions?.target,'#ecc57542','#f4d484');}

 ctx.font='10px monospace';ctx.fillStyle='#b7c6d3';for(let i=-40;i<=40;i+=20){let [x,y]=pixel([i,-48],v);ctx.fillText(i,x+3,y-2);[x,y]=pixel([-48,i],v);ctx.fillText(i,x+2,y-2)}
 const [crx,cry]=pixel([10,8],v);ctx.fillStyle='#d3dbe180';ctx.font='11px system-ui';ctx.textAlign='center';ctx.fillText('MAIN CRATER',crx,cry+4);ctx.textAlign='left';
 if(state?.route?.length){ctx.beginPath();state.route.forEach((p,i)=>i?ctx.lineTo(...pixel(p,v)):ctx.moveTo(...pixel(p,v)));ctx.strokeStyle='#6293a67a';ctx.lineWidth=1.2;ctx.stroke()}
 if(state?.path?.length&&state.pose){const pts=[state.pose,...state.path];ctx.beginPath();pts.forEach((p,i)=>i?ctx.lineTo(...pixel(p,v)):ctx.moveTo(...pixel(p,v)));ctx.lineWidth=2.4;ctx.strokeStyle='#7bd1ff';ctx.stroke()}
 for(const s of state?.samples||[]){let [x,y]=pixel([s.x,s.y],v);circle(x,y,4,'#dfb4ff');ctx.fillStyle='#eee';ctx.fillText('S'+s.id,x+7,y-5)}
 const goal=target||state?.goal;if(goal){const [x,y]=pixel(goal,v);ctx.beginPath();ctx.arc(x,y,9,0,Math.PI*2);ctx.strokeStyle='#ebc577';ctx.lineWidth=2;ctx.stroke();circle(x,y,3,'#ebc577');line([x-13,y],[x-5,y],'#ebc577');line([x+5,y],[x+13,y],'#ebc577')}
 if(state?.pose&&fresh()){const [x,y]=pixel(state.pose,v),yaw=state.pose[2];ctx.save();ctx.translate(x,y);ctx.rotate(-yaw);ctx.beginPath();ctx.moveTo(11,0);ctx.lineTo(-6,-6);ctx.lineTo(-3,0);ctx.lineTo(-6,6);ctx.closePath();ctx.fillStyle='#c7f59e';ctx.strokeStyle='#101b12';ctx.lineWidth=1.5;ctx.fill();ctx.stroke();ctx.restore();ctx.fillStyle='#d7f4cb';ctx.font='bold 11px system-ui';ctx.fillText('LUNA',x+12,y-10)}
 else{let [x,y]=pixel([-38,-28],v);circle(x,y,4,'#afbdc6');ctx.fillStyle='#aab7c2';ctx.font='10px system-ui';ctx.fillText('SPAWN PAD',x+7,y-6)}
 ctx.restore();ctx.strokeStyle='#60727e';ctx.lineWidth=1;ctx.strokeRect(l,t,size,size);$('mapScale').textContent=String(Math.round(100/zoom))+' m · view';
}
function render(){
 const active=fresh();$('connection').classList.toggle('online',active);$('connection').innerHTML=active?'<i></i> ROS BRIDGE ONLINE':linked?'<i></i> AWAITING ROS DATA':'<i></i> ROS BRIDGE OFFLINE';
 $('mapStatus').textContent=active&&mapData?'LIVE LIDAR + REFERENCE':'REFERENCE TERRAIN';
 const d=active?state:null;
 $('speedRead').textContent=d?Math.abs(d.velocity[0]).toFixed(2):'—';$('heading').textContent=d?.pose?((d.pose[2]*180/Math.PI+360)%360).toFixed(0)+'°':'—';$('tilt').textContent=d?d.tilt.map(x=>x.toFixed(1)+'°').join(' / '):'—';$('clearance').textContent=d?.front!=null?d.front.toFixed(1):'—';
 $('missionState').textContent=d?d.estop?'STOPPED':d.paused?'PAUSED':d.graph_conflict?'CONFLICT':d.sampling?'Sampling':d.goal?'Navigating':d.ready?'Ready':'Waiting':'Standby';$('stateSub').textContent=d?.status||'Connect to ROS to begin';$('stateSub').title=$('stateSub').textContent;
 $('estop').classList.toggle('latched',!!d?.estop);$('estop').textContent=d?.estop?'↻ RESET EMERGENCY STOP':'■  EMERGENCY STOP';
 for(const s of ['lidar','imu','odom']){$(s+'Dot').classList.toggle('live',!!d?.sensors?.[s]);$(s+'Health').textContent=d?.sensors?.[s]?'Live':'Waiting'}
 const samples=d?.samples||[];$('sampleCount').textContent=samples.length+' SAMPLES';const sl=$('sampleList');
const signature=JSON.stringify(samples);if(sl.dataset.signature!==signature){sl.dataset.signature=signature;sl.replaceChildren();if(!samples.length)sl.textContent='No samples collected yet.';else for(const s of [...samples].reverse()){const row=document.createElement('article');row.className='sample-report';const head=document.createElement('div');head.className='report-head';const a=document.createElement('strong');a.textContent='SAMPLE '+String(s.id).padStart(2,'0')+(s.region?' · '+s.region:'');const b=document.createElement('small');b.textContent=s.time+' · ('+s.x+', '+s.y+') m';head.append(a,b);row.append(head);const material=document.createElement('p');material.className='sample-material';material.textContent=s.kind;row.append(material);const grid=document.createElement('div');grid.className='report-grid';for(const [label,value,unit] of [['Water ice (synthetic)',s.ice_wt_pct,'% wt'],['Temperature (synthetic)',s.temperature_k,'K'],['Sample mass (synthetic)',s.mass_g,'g'],['Estimated penetration',s.estimated_depth_cm,'cm'],['Feed stroke',s.feed_mm,'mm'],['Terrain slope',s.slope_deg,'°'],['Site elevation',s.elevation_m,'m'],['Cycle duration',s.duration_s,'sim s']]){const cell=document.createElement('div');const l=document.createElement('small');l.textContent=label;const v=document.createElement('strong');v.textContent=(value??'—')+' '+unit;cell.append(l,v);grid.append(cell)}row.append(grid);const note=document.createElement('p');note.className='sample-note';note.textContent=s.source||'Synthetic values, not measured assay';row.append(note);sl.append(row)}}
const dr=d?.drill;$('drillStage').textContent=dr?.stage||'IDLE';$('feedValue').textContent=dr?.feedback?dr.feed_mm:'—';$('spinValue').textContent=dr?.feedback?dr.rpm:'—';const pct=Math.max(0,Math.min(100,(dr?.feed_mm||0)/(dr?.target_mm||400)*100));$('drillProgress').style.width=pct+'%';$('drillBit').style.transform='translateY('+(pct*.60)+'px)';$('drillBit').classList.toggle('spinning',!!dr?.rpm&&dr.rpm>1);document.querySelectorAll('[data-step]').forEach(el=>el.classList.toggle('step-active',el.dataset.step===dr?.stage));
const drillLocation = dr?.site;
$('drillLocation').textContent = Array.isArray(drillLocation) && drillLocation.length === 2
  ? 'Drill axis · X ' + drillLocation[0].toFixed(2) + ' m · Y ' + drillLocation[1].toFixed(2) + ' m'
  : 'Waiting for rover position';
$('drillHere').disabled = !d?.ready || !dr?.feedback || d.estop
  || mode !== 'SAMPLE' || d.sampling || !!d.regions?.target;
const susp=dr?.suspension||{};const suspIds=['front_left','front_right','rear_left','rear_right'];$('suspValues').querySelectorAll('span').forEach((el,i)=>{let val=susp[suspIds[i]+'_suspension_joint'];el.textContent=['FL','FR','RL','RR'][i]+' '+(val==null?'—':val.toFixed(0))});
const rg=d?.regions;const num=rg?.sampled?.length||0;const total=rg?.total||400;$('regionProgress').textContent=num+' / '+total;$('regionBar').style.width=(num/total*100)+'%';$('activeRegion').textContent=rg?.target||'—';$('regionPhase').textContent=({IDLE:'Ready',NAVIGATING:'Driving',SETTLING:'Settling',DRILLING:'Drilling'})[rg?.phase]||'Ready';
 $('routeStatus').textContent=d?.revisions?'Route revision '+d.revisions+' · held until persistent obstruction':'Route held until persistent obstruction';
$('actualRtf').textContent=d?'Actual '+d.actual_rtf.toFixed(2)+'×':'Actual —';$('actualRtf').title=d?.speed_status||'';document.querySelectorAll('[data-factor]').forEach(el=>{el.classList.toggle('active',Number(el.dataset.factor)===(d?.factor||1));el.disabled=!active});
 const ready=!!d?.ready&&!d.estop;document.querySelectorAll('.drive').forEach(b=>b.disabled=!ready||mode!=='MANUAL');$('navigate').disabled=!ready||mode!=='AUTO';$('sampleNow').disabled=!ready||mode!=='SAMPLE'||!!d?.sampling||!!d?.regions?.target;$('cancelSample').disabled=!active||(!d?.sampling&&!d?.regions?.target);$('cancel').disabled=!active;$('estop').disabled=!linked;
}
function setMode(m,notify=true){if(notify){release();if(!command('mode',{mode:m}))return;return}mode=m;if(m==='SAMPLE')target=null;$('modeTag').textContent=m;$('manualMode').classList.toggle('active',m==='MANUAL');$('autoMode').classList.toggle('active',m==='AUTO');$('sampleMode').classList.toggle('active',m==='SAMPLE');$('manualPane').hidden=m!=='MANUAL';$('autoPane').hidden=m!=='AUTO';$('samplePane').hidden=m!=='SAMPLE';$('speedArea').hidden=m==='SAMPLE';render();draw()}
function speed(){return Number($('speedSlider').value)}
function manualTick(){if(held&&(!fresh()||!state.ready||state.estop||mode!=='MANUAL'))return release();if(held){command('manual',{linear:held.v*speed(),angular:held.w*Math.min(.65,speed()*2.2)})}}
function press(v,w,button){if(!fresh()||!state.ready||state.estop||mode!=='MANUAL')return;release(false);held={v,w,button};button?.classList.add('pressed');manualTick()}
function release(notify=true){if(held){held.button?.classList.remove('pressed');held=null;if(notify)command('manual',{linear:0,angular:0})}}
$('manualMode').onclick=()=>setMode('MANUAL');$('autoMode').onclick=()=>setMode('AUTO');$('sampleMode').onclick=()=>setMode('SAMPLE');$('cancelSample').onclick=()=>command('cancel');document.querySelectorAll('[data-factor]').forEach(b=>b.onclick=()=>{if(command('factor',{factor:Number(b.dataset.factor)}))toast('Requested '+b.dataset.factor+'× simulation speed')});$('speedSlider').oninput=()=>{$('speedVal').textContent=speed().toFixed(2)+' m/s'};
document.querySelectorAll('.drive').forEach(b=>{b.onpointerdown=e=>{e.preventDefault();b.setPointerCapture(e.pointerId);press(+b.dataset.v,+b.dataset.w,b)};b.onpointerup=()=>release();b.onpointercancel=()=>release();b.onlostpointercapture=()=>release()});
$('brake').onclick=()=>{release();command('cancel')};$('estop').onclick=()=>{release(false);command(state?.estop?'reset':'stop')};
const keys={w:[1,0],a:[0,1],s:[-1,0],d:[0,-1],ArrowUp:[1,0],ArrowLeft:[0,1],ArrowDown:[-1,0],ArrowRight:[0,-1]};
window.addEventListener('keydown',e=>{if(['INPUT','TEXTAREA','BUTTON'].includes(document.activeElement?.tagName))return;const k=e.key.length===1?e.key.toLowerCase():e.key;if(keys[k]){e.preventDefault();if(!e.repeat){const [v,w]=keys[k];press(v,w,document.querySelector('.drive[data-v="'+v+'"][data-w="'+w+'"]'))}}else if(e.code==='Space'){e.preventDefault();release();command('cancel')}});
window.addEventListener('keyup',e=>{if(keys[e.key.length===1?e.key.toLowerCase():e.key])release()});
window.addEventListener('blur',()=>release());document.addEventListener('visibilitychange',()=>{if(document.hidden){release();command('cancel')}});
canvas.addEventListener('pointermove',e=>{const r=canvas.getBoundingClientRect(),p=world(e.clientX-r.left,e.clientY-r.top);$('cursor').textContent='X '+p[0].toFixed(1)+' / Y '+p[1].toFixed(1)});
canvas.addEventListener('click',e=>{if(mode!=='AUTO'){toast('Select Autonomous mode to choose a waypoint');return}const r=canvas.getBoundingClientRect(),p=world(e.clientX-r.left,e.clientY-r.top).map(n=>Math.round(n*2)/2);if(p.some(n=>Math.abs(n)>50))return;target=p;$('targetX').value=p[0];$('targetY').value=p[1];draw()});
function zoomBy(f){zoom=Math.max(1,Math.min(5,zoom*f));center=zoom===1?[0,0]:(state?.pose?.slice(0,2)||target||[0,0]);draw()}
$('zoomIn').onclick=()=>zoomBy(1.35);$('zoomOut').onclick=()=>zoomBy(1/1.35);$('fitMap').onclick=()=>{zoom=1;center=[0,0];draw()};
$('navigate').onclick=()=>{const x=Number($('targetX').value),y=Number($('targetY').value);if($('targetX').value===''||$('targetY').value===''||!Number.isFinite(x)||!Number.isFinite(y)||Math.abs(x)>50||Math.abs(y)>50){toast('Choose a valid waypoint within the map');return}target=[x,y];command('goal',{x,y,speed:Math.min(speed(),.35)});draw()};
$('cancel').onclick=()=>{target=null;command('cancel');draw()};$('drillHere').onclick=()=>command('sample_here');$('sampleNow').onclick=()=>{target=null;command('sample_next')};$('reconnect').onclick=()=>{if(ws?.readyState===WebSocket.OPEN){ws.close()}else connect()};
setInterval(()=>{if(linked)command('heartbeat');render()},400);setInterval(manualTick,120);new ResizeObserver(draw).observe(canvas);render();connect();draw();
