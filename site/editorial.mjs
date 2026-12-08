import {metrics} from './discovery-engine.mjs';
import {mountDiscovery} from './interactive.mjs';
import {mountWorld} from './world.js';
import {attachWorkstationSurface} from './screen.mjs';
const $=s=>document.querySelector(s);
const reduced=matchMedia('(prefers-reduced-motion: reduce)');
const nav=$('#site-nav'), menu=$('.mobile-menu');
function closeNav(){nav.classList.remove('open');menu.setAttribute('aria-expanded','false');}
menu.onclick=()=>{const open=nav.classList.toggle('open');menu.setAttribute('aria-expanded',String(open));};
nav.addEventListener('click',closeNav);
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&nav.classList.contains('open')){closeNav();menu.focus();}});
const world=mountWorld($('#world'));
const critical=[$('.identity img').decode().catch(()=>{}),world.ready,document.fonts.ready];
Promise.allSettled(critical).then(()=>$('.loader').classList.add('ready'));
const whole=n=>Math.round(n).toLocaleString('en-US');
const share=metrics.unknownAgents/metrics.totalAgents;
$('#scenario-label').textContent=metrics.label;
$('#unknown-share').textContent=Math.round(share*100)+'% of total';
$('#total').textContent=whole(metrics.totalAgents)+' agents in this scenario';
$('#economics').textContent='The fictional monthly estimate annualizes to $'+whole(metrics.estimatedAnnualUntrackedSpendUSD)+'. Token and spend estimates represent illustrative SHI or traffic-gateway economics. Okta supplies identity evidence.';
function drawMetrics(t){
 $('#all-agents').textContent=whole(metrics.totalAgents*t);
 $('#unknown').textContent=whole(metrics.unknownAgents*t);
 $('#tokens').textContent=(metrics.monthlyUntrackedTokens*t/1e9).toFixed(1)+'B';
 $('#spend').textContent='$'+Math.round(metrics.estimatedMonthlyUntrackedSpendUSD*t/1000)+'K';
 $('.segment-bar').style.setProperty('--filled',share*t*100+'%');
}
drawMetrics(1);
const counter=new IntersectionObserver(entries=>{if(!entries.some(e=>e.isIntersecting))return;counter.disconnect();if(reduced.matches)return;const start=performance.now();
 function tick(now){const t=Math.min(1,(now-start)/850);drawMetrics(1-(1-t)**3);if(t<1)requestAnimationFrame(tick);}requestAnimationFrame(tick);
},{threshold:.18});counter.observe($('.stat-editor'));
const apps=[
 ['Salesforce','Salesforce Agentforce','A configured managed-application connector can expose Aria’s agent metadata, ownership and permissions. Review comes before registration.'],
 ['Bedrock','Amazon Bedrock AgentCore','Import a supported provider identity through the configured AWS IAM Identity Center integration. The provider-import flow below shows the separate step.'],
 ['Claude','Claude Code','Configured CrowdStrike Falcon endpoint activity can identify the local application. The process signal alone does not establish its permissions.'],
 ['Cursor','Cursor','Endpoint evidence can identify a local Cursor installation in use. A Cursor Cloud Agent is a separate provider record.'],
 ['Copilot','Microsoft Copilot Studio','A configured Entra ID and Dataverse integration can supply managed-agent metadata. GitHub Copilot on a workstation produces a different kind of evidence.']
];
const tabs=$('#tool-tabs'),card=$('#tool-card');
let physicalScreen;
function showTool(i){physicalScreen?.select(i);[...tabs.children].forEach((tab,index)=>{tab.setAttribute('aria-selected',String(index===i));tab.tabIndex=index===i?0:-1;});card.setAttribute('aria-labelledby','tool-'+i);card.replaceChildren();const h=document.createElement('h3'),p=document.createElement('p');h.textContent=apps[i][1];p.textContent=apps[i][2];card.append(h,p);}
apps.forEach(([name],i)=>{const b=document.createElement('button');b.id='tool-'+i;b.type='button';b.setAttribute('role','tab');b.setAttribute('aria-controls','tool-card');b.textContent=name;b.onclick=()=>showTool(i);b.onkeydown=e=>{let next;if(e.key==='ArrowRight')next=(i+1)%apps.length;else if(e.key==='ArrowLeft')next=(i+apps.length-1)%apps.length;else if(e.key==='Home')next=0;else if(e.key==='End')next=apps.length-1;else return;e.preventDefault();showTool(next);tabs.children[next].focus();};tabs.append(b);});showTool(0);
physicalScreen=attachWorkstationSurface($('#camera'),apps,showTool);
mountDiscovery($('#discovery-app'));
const portal=$('#solution'),portalCamera=$('#solution-camera');
let portalTarget=0,portalLoading=false;
function drawPortal(n){
 portalTarget=n;if(portalLoading||!highTier||portalCamera.dataset.frame===String(n))return;
 const dir=portal.clientWidth*devicePixelRatio>1950?highTier.uhd:highTier.hd;
 portalLoading=true;decode(dir,n,false).then(img=>{if(n===portalTarget){portalCamera.src=img.src;portalCamera.dataset.frame=n;}}).catch(()=>{}).finally(()=>{portalLoading=false;if(n!==portalTarget)drawPortal(portalTarget);});
}
const shots=[
 [1,'Enter the','campus.','Cross the courtyard and follow the open doors into Marcus Vance’s workspace.'],
 [48,'Through the','doors.','A single camera crosses the threshold as the glass entrance opens.'],
 [90,'Meet','Marcus.','Marcus moves between tools. The evidence each one leaves depends on how and where it runs.'],
 [145,'Meet','Okta Spy.','The desktop observer leads us to four distinct evidence paths. You choose which to follow.']
];
const stage=$('#enterprise'),camera=$('#camera'),copy=$('#journey-copy'),hero=$('.hero');
const clamp=n=>Math.max(0,Math.min(1,n));
let highTier=null,lastScene=-1,desired=0,displayed=0,pending=false,inFlight=0,near=false,epoch=0;
const images=new Map(),failures=new Set();
let mediaQuery=matchMedia('(min-width: 1900px)');
function tier(){if(!highTier)return 'frames';return (camera.clientWidth*devicePixelRatio>1950?highTier.uhd:camera.clientWidth*devicePixelRatio>960?highTier.hd:highTier.small)||'frames';}
function url(dir,n){return dir+'/'+String(n).padStart(4,'0')+'.webp';}
function decode(dir,n,show){
 const key=url(dir,n);let obj=images.get(key);
 if(!obj){const img=new Image();img.decoding='async';img.src=key;obj={img,ready:false,p:img.decode().then(()=>{obj.ready=true;return img;})};images.set(key,obj);obj.p.catch(()=>{images.delete(key);failures.add(key);});if(images.size>24){const [old]=images.keys();images.delete(old);}}
 if(show&&obj.ready){camera.src=obj.img.src;camera.dataset.frame=n;physicalScreen.place(n);displayed=n;}
 return obj.p;
}
function paint(){
 pending=false;if(!near||!desired)return;
 const n=desired;let dir=tier();if(failures.has(url(dir,n)))dir='frames';
 if(camera.getAttribute('src')===url(dir,n)||camera.src.endsWith('/'+url(dir,n)))return;
 if(inFlight>=2)return;
 const captured=epoch;inFlight++;
 decode(dir,n,true).then(img=>{if(desired===n&&captured===epoch){camera.src=img.src;camera.dataset.frame=n;physicalScreen.place(n);displayed=n;}}).catch(()=>{}).finally(()=>{inFlight--;if(near&&(desired!==n||dir!==tier()||!camera.src.endsWith('/'+url(dir,n)))&&!failures.has(url('frames',desired)))queuePaint();});
}
function queuePaint(){if(!pending){pending=true;requestAnimationFrame(paint);}}
function update(){
 const top=parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--nav'))||68;
 const heroRect=hero.getBoundingClientRect();if(heroRect.bottom>0)world.setProgress(clamp(-heroRect.top/heroRect.height));
 const pr=portal.getBoundingClientRect();if(pr.top<innerHeight&&pr.bottom>0){portal.dataset.visible='';if(!reduced.matches)drawPortal(1+Math.round(14*clamp((innerHeight-pr.top)/(innerHeight+pr.height))));}
 const r=stage.getBoundingClientRect();near=r.top<innerHeight*1.3&&r.bottom>0;if(!near)return;
 const progress=clamp((top-r.top)/(stage.offsetHeight-$('.journey-stick').offsetHeight));
 let n=Math.round(progress*169)+15;const i=n>=145?3:n>=90?2:n>=48?1:0;
 if(reduced.matches)n=[1,60,100,168][i];
 if(n!==desired){desired=n;epoch++;}
 if(lastScene!==i){lastScene=i;const [f,one,two,description]=shots[i];copy.replaceChildren();const h=document.createElement('h2'),em=document.createElement('em'),p=document.createElement('p');em.textContent=two;h.append(one+' ',document.createElement('br'),em);p.textContent=description;copy.append(h,p);camera.alt=one+' '+two+' '+description;}
 queuePaint();
}
let tick=0;function schedule(){if(!tick)tick=requestAnimationFrame(()=>{tick=0;update();});}
window.addEventListener('scroll',schedule,{passive:true});window.addEventListener('resize',schedule);reduced.addEventListener('change',schedule);
fetch('media/motion.json').then(r=>r.ok?r.json():null).then(data=>{highTier=data;schedule();}).catch(()=>{});
update();
