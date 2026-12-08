import {createDiscovery, routes} from './discovery-engine.mjs';

const help = 'https://help.okta.com/';
const ispm = help + 'ispm/en-us/content/topics/ispm/';
const ai = help + 'oie/en-us/content/topics/ai-agents/';
const groups = [
  ['agent','Agent identities'], ['oauth_grant','OAuth grants'],
  ['endpoint_app','Endpoint AI apps'], ['remote_mcp','Remote MCP connections']
];
const methods = {
  browser: {
    name:'Browser', instruction:'Follow an OAuth grant', title:'An employee grants access.',
    detail:'Secure Access Monitor (SAM) collects OAuth grant signals from managed browsers configured for the Okta org connected to ISPM. ISPM identifies AI-related grants. A reviewer can inspect the client, the resource, the authorizing user and the granted scopes. The signed-in browser user can differ from the person who authorized access. Initial data can take up to two days to appear and then syncs daily.',
    links:[['Review browser OAuth grants',ispm+'review-browser-oauth-grants.htm']],
    visual: '<div class="di-window"><div class="di-chrome">Managed browser</div><div class="di-grant"><small>OAuth consent</small><strong>AI research client</strong><dl><div><dt>User</dt><dd>Marcus Vance</dd></div><div><dt>Resource</dt><dd>Enterprise files</dd></div><div><dt>Scope</dt><dd>files.read</dd></div></dl></div><footer>ISPM classification <b>AI-related grant</b></footer></div>'
  },
  endpoint: {
    name:'Endpoint', instruction:'Trace device activity', title:'A workstation leaves a trace.',
    detail:'An active CrowdStrike Falcon sensor sends endpoint activity into Falcon. With the integration configured and searchable Falcon data, ISPM identifies supported AI apps and correlates remote MCP activity with the device and observed user. Local MCP servers are outside this flow. An observed process or connection alone does not establish permissions.',
    links:[['Endpoint discovery release',ispm+'releasenotes/ispm/versions/release-ispm-2026-11-4.htm'],['Supported endpoint AI applications',ispm+'supported-endpoint-ai-agent-platforms.htm'],['Remote MCP visibility',ispm+'troubleshoot-missing-mcp-server.htm']],
    visual:'<div class="di-trace"><small>Falcon endpoint activity</small><strong>Marcus’s workstation</strong><ol><li><i></i><b>Claude Code</b><span>AI application</span></li><li><i></i><b>Cursor</b><span>AI application</span></li><li><i></i><b>Remote tools server</b><span>MCP connection</span></li></ol></div>'
  },
  managed: {
    name:'Managed apps', instruction:'Query connected apps', title:'Two builders surface their agents.',
    detail:'ISPM reads agent metadata from configured Salesforce Agentforce and Microsoft Copilot Studio sources. For Copilot Studio, configure the Entra ID integration, grant the required Dataverse access and supply a qualifying Microsoft Agent 365 license. Review agent ownership, permissions and affected resources. Registration is explicit; a Salesforce agent registered through ISPM enters Staged status before activation.',
    links:[['Managed agent review and registration',ai+'ai-agents-identify-managed-apps.htm'],['Copilot Studio discovery release',ispm+'releasenotes/ispm/versions/release-ispm-2026-09-01.htm'],['Entra ID prerequisites',ispm+'microsoft-entra-id-azure-ad.htm']],
    visual:'<div class="di-catalog"><small>Configured ISPM sources</small><div><span>Salesforce Agentforce</span><strong>Aria</strong><small>Opportunity read</small></div><div><span>Microsoft Copilot Studio</span><strong>Case assistant</strong><small>Case read</small></div><footer>Owner <b>Marcus Vance</b></footer></div>'
  },
  import: {
    name:'Provider import', instruction:'Import a known agent', title:'A provider supplies an agent record.',
    detail:'An admin configures the provider and initiates an import in Okta. This example imports a known Amazon Bedrock AgentCore agent via AWS IAM Identity Center. Okta also lists Bedrock Classic, Agentforce, Copilot Studio, Claude Managed Agents and Cursor Cloud Agents. Prerequisites and support for resource connections vary by provider. Review the imported agent before configuring governance.',
    links:[['Supported platforms and resource connections',ai+'ai-agent-import-supported-apps.htm']],
    visual:'<div class="di-import"><small>Configured provider</small><strong>AWS IAM Identity Center</strong><div class="di-manifest"><span>Provider record · AgentCore</span><b>Forecast assistant</b><small>Owner · Marcus Vance</small></div><footer>Destination <b>Okta agent inventory</b></footer></div>'
  }
};
function sourceLinks(links) {
  return links.map(([label,url])=>'<a href="'+url+'" target="_blank" rel="noopener noreferrer">'+label+'</a>').join('');
}
function makeReceipt(snapshot) {
  const n=snapshot.counts.records;
  return ['OKTA FOR AI / ABSOLUTE TRUST','DISCOVERY INVENTORY','Illustrative simulation',
    'Sources: '+snapshot.completed.map(key=>methods[key].name).join(', '),'Evidence records: '+n,'',
    ...groups.flatMap(([kind,label])=>{
      const subset=snapshot.records.filter(record=>record.kind===kind);
      return [label+' ('+subset.length+')',...subset.flatMap(record=>[record.name+' · '+record.platform,'  '+record.owner,'  '+record.scope,'  '+record.status]),''];
    }), 'End of inventory'].join('\n');
}
function printSlip(snapshot) {
  const rows=groups.map(([kind,label])=>{
    const records=snapshot.records.filter(r=>r.kind===kind);
    return '<section><h4>'+label+' <b>'+records.length+'</b></h4>'+records.map(r=>'<p data-receipt-id="'+r.id+'"><strong>'+r.name+'</strong><span>'+r.platform+'</span><span>'+r.owner+'</span><span>'+r.scope+'</span><span>'+r.status+'</span></p>').join('')+'</section>';
  }).join('');
  return '<header><strong>Absolute Trust</strong><span>Discovery inventory</span></header><p class="di-ticket-note">Illustrative simulation<br>'+snapshot.completed.map(k=>methods[k].name).join(' · ')+'</p>'+rows+'<footer><b>'+snapshot.counts.records+' evidence records</b><span>End of inventory</span></footer>';
}

export function mountDiscovery(container) {
  const engine=createDiscovery();
  let current='browser',printed=null,printGeneration=0;
  container.classList.add('di');
  container.innerHTML=`<div class="di-shell">
    <div class="di-workbench"><div class="di-menu"><h3>Choose an evidence source</h3>${Object.entries(methods).map(([key,m])=>'<button type="button" data-route="'+key+'" aria-pressed="false" aria-controls="di-evidence"><span>'+m.name+'</span><small>'+m.instruction+'</small></button>').join('')}</div>
    <div id="di-evidence" class="di-evidence"></div></div>
    <details class="di-ecosystem"><summary>Wider ecosystem</summary><p>Network and SASE signals can complement endpoint and app evidence through configured partners. A gateway can observe requests routed through it. Validate partner coverage and integration prerequisites for each deployment. Risk assessment then evaluates the collected evidence.</p><p>${sourceLinks([['Okta agentic enterprise blueprint','https://www.okta.com/en-ca/solutions/secure-ai/agentic-enterprise-blueprint/']])}</p></details>
    <section class="di-inventory" aria-labelledby="di-inventory-heading"><header><div><p class="di-kicker">Simulation results</p><h3 id="di-inventory-heading">Discovered inventory</h3></div><span class="di-total">0</span></header>
    <div class="di-records"></div><div class="di-tools"><button type="button" data-act="print" disabled>Print discovery inventory</button><button type="button" data-act="reset" disabled>Reset discovery</button></div>
    <p role="status" aria-live="polite" class="di-status">Select a source to collect its evidence.</p></section>
    <section class="di-receipt" hidden aria-label="Printed discovery inventory"><div class="di-print-layout"><div class="di-camera"><canvas class="di-printer-canvas" width="960" height="540" aria-label="The original 3D printer feeds a curling sheet printed with the selected simulation evidence."></canvas><span class="di-camera-status" role="status"></span></div><div class="di-readable"><div class="di-printer" aria-hidden="true"><div class="di-printer-mouth"></div></div><div class="di-feed"><article class="di-ticket" aria-label="Inventory receipt"></article></div></div></div>
    <div class="di-receipt-actions"><button type="button" data-act="copy">Copy receipt</button><button type="button" data-act="export">Download receipt</button><button type="button" data-act="review">Review and register</button></div><p class="di-print-note">This receipt captures your selected simulation results. It is a storytelling artifact.</p><p class="di-copy-status" role="status"></p>
    <div class="di-review" hidden tabindex="-1"></div></section></div>`;
  const q=sel=>container.querySelector(sel);
  const action=key=>q('[data-act="'+key+'"]');
  function showEvidence(animate) {
    const m=methods[current], e=q('.di-evidence');
    e.className='di-evidence di-'+current+(animate?' di-run':'');
    e.innerHTML='<header><small>'+(animate?'':'Source preview · ')+routes[current].integration+'</small><h3>'+m.title+'</h3></header>'+m.visual+
      '<details class="di-tech"><summary>How this method works</summary><p>'+m.detail+'</p><nav aria-label="Official documentation">'+sourceLinks(m.links)+'</nav></details>';
  }
  function displayInventory(s) {
    q('.di-total').textContent=s.counts.records;
    q('.di-total').setAttribute('aria-label',s.counts.records+' evidence records');
    const wrapper=q('.di-records');
    wrapper.innerHTML=s.counts.records?groups.map(([key,label])=>{
      const subset=s.records.filter(r=>r.kind===key);
      return '<section class="di-group"><h4>'+label+' <span>'+subset.length+'</span></h4>'+subset.map(r=>'<details data-record-id="'+r.id+'"><summary>'+r.name+'</summary><dl>'+[['Platform',r.platform],['Owner / user',r.owner],['Evidence',r.signal],['Scope',r.scope],['Status',r.status]].map(([k,v])=>'<div><dt>'+k+'</dt><dd>'+v+'</dd></div>').join('')+'</dl></details>').join('')+'</section>';
    }).join(''):'<p class="di-empty">Your evidence records will appear here.</p>';
    action('print').disabled=action('reset').disabled=s.counts.records===0;
  }
  function dispatch(type,s) {container.dispatchEvent(new CustomEvent(type,{bubbles:true,detail:s}));}
  function clearPrint() {
    printGeneration++;
    printed=null;
    q('.di-camera-status').textContent='';
    q('.di-receipt').hidden=true;
    q('.di-ticket').replaceChildren();
    q('.di-review').hidden=true;
    q('.di-review').replaceChildren();
    q('.di-copy-status').textContent='';
  }
  function scan(key) {
    current=key;
    const s=engine.run(key);
    if(s.newRecords.length)clearPrint();
    container.querySelectorAll('[data-route]').forEach(b=>{
      b.setAttribute('aria-pressed',String(b.dataset.route===key));b.dataset.done=String(s.completed.includes(b.dataset.route));
    });
    showEvidence(true);displayInventory(s);
    q('.di-status').textContent=s.newRecords.length?methods[key].name+' added '+s.newRecords.length+' evidence record'+(s.newRecords.length===1?'':'s')+'.':methods[key].name+' completed again. Every matching record is already in your inventory.';
    dispatch('discoverychange',s);
  }
  async function projectPrint(snapshot, generation, onFeed) {
    const status=q('.di-camera-status'), canvas=q('.di-printer-canvas');
    const ctx=canvas.getContext('2d');
    ctx.clearRect(0,0,canvas.width,canvas.height);
    status.textContent='Preparing printer…';
    try{
      const {renderPrintedInventory}=await import('./media/paper.js');
      const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
      const first=reduced?240:185;
      const images=new Map();
      function load(frame) {
        if(!images.has(frame)){
          const file=String(frame).padStart(4,'0')+'.webp';
          const pixels=canvas.clientWidth*devicePixelRatio;
          const tier=pixels>1920?'2160':pixels>960?'1080':'540';
          async function decode(path,blankPlate) {
            const image=new Image();
            image.src=new URL(path,document.baseURI);
            await image.decode();
            return {image,blankPlate};
          }
          images.set(frame,decode('media/motion/'+tier+'/'+file,true).catch(()=>decode('frames/'+file,false)));
        }
        return images.get(frame);
      }
      for(let frame=first;frame<=240;frame++){
        if(generation!==printGeneration)return;
        const upcoming=Math.min(240,frame+4);
        for(let f=frame;f<=upcoming;f++)load(f).catch(()=>{});
        const {image,blankPlate}=await load(frame);
        if(generation!==printGeneration)return;
        if(frame===first){
          const pixelRatio=Math.min(2,devicePixelRatio||1);
          canvas.width=Math.max(image.naturalWidth,Math.min(3840,Math.round(canvas.clientWidth*pixelRatio)));
          canvas.height=Math.round(canvas.width*9/16);
          status.textContent='';
        }
        ctx.drawImage(image,0,0,canvas.width,canvas.height);
        renderPrintedInventory(ctx,frame,snapshot.records,{blankPlate});
        canvas.dataset.frame=String(frame);
        canvas.dataset.sourceResolution=image.naturalWidth+'×'+image.naturalHeight;
        images.delete(frame);
        if(frame===198||reduced)onFeed();
        if(frame!==240)await new Promise(resolve=>setTimeout(resolve,1000/12));
      }
    }catch{
      if(generation!==printGeneration)return;
      status.textContent='The printer view could not load. The full receipt is shown alongside it.';
      onFeed();
    }
  }
  function printInventory() {
    printed=engine.snapshot();
    if(!printed.counts.records)return;
    const section=q('.di-receipt'), sheet=q('.di-ticket');
    section.hidden=false;
    q('.di-review').hidden=true;
    q('.di-copy-status').textContent='';
    sheet.innerHTML=printSlip(printed);
    const feed=q('.di-feed');
    feed.getAnimations().forEach(a=>a.cancel());
    const snapshot=printed;
    const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
    feed.style.height=reduced?'auto':'0px';
    function feedPaper(){
      const fullHeight=sheet.offsetHeight;
      feed.style.height='auto';
      if(!reduced)feed.animate([{height:'0px'},{height:fullHeight+'px'}],{duration:3200,easing:'linear'});
    }
    projectPrint(snapshot,++printGeneration,feedPaper);
    section.scrollIntoView({block:'start',behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'instant':'smooth'});
    q('.di-status').textContent='Printed '+printed.counts.records+' evidence records.';
    dispatch('discoveryprint',printed);
  }
  function reviewSnapshot() {
    const agents=printed.records.filter(r=>r.kind==='agent');
    const out=q('.di-review');
    out.innerHTML='<h3>Registration review</h3><p>'+ (agents.length?'Verify each agent’s owner, permissions and resources before choosing to register it in Okta.':'This receipt contains evidence to investigate. Discover a managed agent or import a provider record to review an agent identity.')+'</p>'+agents.map(a=>'<p><strong>'+a.name+'</strong> · '+a.platform+'<br>'+a.owner+' · '+a.scope+'</p>').join('')+'<p>Registering a discovered Salesforce agent through ISPM places it in Staged status. Activation is a separate action.</p>'+sourceLinks([['Read the registration procedure',methods.managed.links[0][1]]]);out.hidden=false;out.focus();
    dispatch('discoveryreview',printed);
  }
  async function copySlip() {
    const data=makeReceipt(printed);let copied=false;
    try{await navigator.clipboard.writeText(data);copied=true;}catch{
      const field=document.createElement('textarea');field.value=data;container.append(field);field.select();
      try{copied=document.execCommand('copy');}catch{}field.remove();action('copy').focus();
    }
    q('.di-copy-status').textContent=copied?'Receipt copied.':'Clipboard unavailable. Download the receipt as a text file.';
  }
  container.addEventListener('click',event=>{
    const b=event.target.closest('button');
    if(!b||!container.contains(b))return;
    if(b.dataset.route){scan(b.dataset.route);return;}
    switch(b.dataset.act){
      case 'reset':{
        const s=engine.reset();clearPrint();current='browser';
        container.querySelectorAll('[data-route]').forEach(btn=>{btn.setAttribute('aria-pressed','false');delete btn.dataset.done;});
        showEvidence(false);displayInventory(s);q('.di-status').textContent='Discovery reset. Select a source to collect new evidence.';dispatch('discoveryreset',s);break;
      }
      case 'print':printInventory();break;
      case 'copy':if(printed)copySlip();break;
      case 'export':if(printed){const url=URL.createObjectURL(new Blob([makeReceipt(printed)],{type:'text/plain;charset=utf-8'}));const a=document.createElement('a');a.href=url;a.download='absolute-trust-discovery-inventory.txt';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);q('.di-copy-status').textContent='Receipt exported.';}break;
      case 'review':if(printed)reviewSnapshot();break;
    }
  });
  showEvidence(false);displayInventory(engine.snapshot());
  return {snapshot:engine.snapshot};
}
