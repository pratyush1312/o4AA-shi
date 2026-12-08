import assert from 'node:assert/strict';
import {createStore,receipt} from '../../site/state.mjs';
const s=createStore();assert.throws(()=>s.dispatch('activate'));assert.throws(()=>s.dispatch('register'));assert.throws(()=>s.dispatch('printDiscovery'));
for(const source of ['browser','endpoint','managed','import']){s.dispatch('discover',source);s.dispatch('discover',source);}
assert.equal(s.snapshot().findings.length,7);assert.equal(s.snapshot().findings.filter(r=>r.kind==='agent').length,3);
s.dispatch('printDiscovery');assert.match(receipt(s.snapshot()),/7 evidence records/);
s.dispatch('register');s.dispatch('register');assert.equal(s.snapshot().identity.status,'STAGED');assert.equal(s.snapshot().audit.length,1);assert.deepEqual(s.snapshot().connections,[]);
s.dispatch('printRegistration');assert.match(receipt(s.snapshot(),true),/Status: STAGED/);assert.throws(()=>s.dispatch('activate'));
for(const a of ['reviewOwner','credential','connect','activate'])s.dispatch(a);
assert.equal(s.snapshot().identity.status,'ACTIVE');
s.dispatch('request','opportunities.read');assert.equal(s.snapshot().outcome.allowed,true);
s.dispatch('request','bulk.export');assert.equal(s.snapshot().outcome.allowed,false);
const n=s.snapshot().audit.length;s.dispatch('request','bulk.export');assert.equal(s.snapshot().audit.length,n);
s.dispatch('revoke');s.dispatch('request','opportunities.read');assert.equal(s.snapshot().outcome.allowed,false);assert.equal(s.snapshot().humanActive,true);
s.dispatch('reset');assert.equal(s.snapshot().findings.length,0);assert.equal(s.snapshot().audit.length,0);assert.equal(s.snapshot().identity,null);
console.log('PASS: typed evidence, deduplication, guarded lifecycle, no permission inheritance, policy, scoped revocation, audit idempotency, reset');
