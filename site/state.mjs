import {records} from './discovery-engine.mjs';
export function createStore(){
 let s;const listeners=new Set();
 const initial=()=>({sources:[],findings:[],created:[],discoveryPrinted:false,identity:null,ownerReviewed:false,credentialConfigured:false,connections:[],gateway:true,revoked:false,humanActive:true,registrationPrinted:false,audit:[],outcome:null});
 s=initial();const copy=()=>structuredClone(s);const emit=()=>{for(const f of listeners)f(copy());return copy();};
 function event(key,action,outcome,scope=''){if(!s.audit.some(e=>e.key===key))s.audit.push({key,sequence:s.audit.length+1,agent:s.identity?.id||'unregistered:aria',human:'Marcus Vance',resource:'Salesforce opportunities',action,scope,outcome});}
 return {snapshot:copy,subscribe(f){listeners.add(f);f(copy());return()=>listeners.delete(f);},dispatch(type,value){
 switch(type){
 case 'create':if(!s.created.includes(value))s.created.push(value);break;
 case 'discover':if(!['browser','endpoint','managed','import'].includes(value))throw Error('Unknown evidence source');if(!s.sources.includes(value))s.sources.push(value);for(const r of records.filter(r=>r.source===value))if(!s.findings.some(x=>x.id===r.id))s.findings.push({...r});break;
 case 'printDiscovery':if(!s.findings.length)throw Error('Choose an evidence source first.');s.discoveryPrinted=true;break;
 case 'register':if(!s.findings.some(r=>r.id==='aria'&&r.kind==='agent'))throw Error('Discover and review Aria through managed apps first.');if(!s.identity){s.identity={id:'demo_agt_aria_001',name:'Aria',provider:'Salesforce Agentforce',owner:'Marcus Vance',status:'STAGED'};event('register','Register','STAGED');}break;
 case 'reviewOwner':if(!s.identity)throw Error('Register Aria first.');s.ownerReviewed=true;break;
 case 'credential':if(!s.identity)throw Error('Register Aria first.');s.credentialConfigured=true;break;
 case 'connect':if(!s.identity)throw Error('Register Aria first.');s.connections=['opportunities.read','forecast.read'];break;
 case 'activate':if(!s.identity||!s.ownerReviewed||!s.credentialConfigured||!s.connections.length)throw Error('Review owner, configure agent authentication and approve read-only resources first.');if(s.identity.status==='STAGED'){s.identity.status='ACTIVE';event('activate','Activate','ACTIVE');}break;
 case 'printRegistration':if(!s.identity)throw Error('Register Aria first.');s.registrationPrinted=true;break;
 case 'gateway':s.gateway=!!value;break;
 case 'request':{const allowed=!!s.identity&&s.identity.status==='ACTIVE'&&!s.revoked&&s.connections.includes(value);s.outcome={scope:value,allowed,reason:s.revoked?'Agent deactivated':s.identity?.status!=='ACTIVE'?'Agent is not active':allowed?'Approved role-to-scope policy':'Scope is not approved'};event('request:'+value+':'+s.revoked+':'+s.identity?.status,'Request',allowed?'ALLOW':'DENY',value);break;}
 case 'revoke':if(!s.identity)throw Error('Register Aria first.');s.revoked=true;s.identity.status='DEACTIVATED';event('revoke','Deactivate agent','Gateway-mediated access blocked');break;
 case 'reset':s=initial();break;
 default:throw Error('Unknown action');
 }return emit();}}
}
export function receipt(s,registration=false){
 if(registration)return ['REGISTRATION RECEIPT','Illustrative narrative artifact',s.identity?.name||'Not registered',s.identity?.id||'No identity',`Status: ${s.identity?.status||'UNREGISTERED'}`,`Owner: ${s.identity?.owner||'Not reviewed'}`,`Owner reviewed: ${s.ownerReviewed?'Yes':'No'}`,`Agent authentication: ${s.credentialConfigured?'Configured in simulation':'Not configured'}`,'Observed: Opportunity read',`Approved connections: ${s.connections.join(', ')||'None'}`].join('\n');
 return ['DISCOVERY RECEIPT','Illustrative narrative artifact',`${s.findings.length} evidence records`,...s.findings.flatMap(r=>[`${r.name} | ${r.kind}`,`Source: ${r.source} | Owner: ${r.owner}`,r.status]),'Observed evidence does not grant access.'].join('\n');
}
