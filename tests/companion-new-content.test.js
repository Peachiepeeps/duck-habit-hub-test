'use strict';
const test=require('node:test'), assert=require('node:assert/strict');
const C=require('../companion-state.js'), A=require('../companion-abilities.js');
test('Fuwa counts only unique completed eligible requests, including surviving historical evidence',()=>{
 const finished=Array.from({length:49},(_,i)=>({id:'request-'+i,type:['sick','delivery','gift','activity'][i%4],status:'finished'}));
 const data={events:[...finished,{id:'other',type:'conversation',status:'finished'},{id:'pending',type:'gift',status:'pending'}],history:finished.slice(-20)};
 let save={}; assert.equal(C.requestIds(data).length,49); assert.deepEqual(C.unlockEarned(save,data,[]),[]);
 data.events.push({id:'last',type:'gift',status:'finished'});
 assert.deepEqual(C.unlockEarned(save,data,[],100),['fuwafuwa']); assert.equal(C.get(save,'fuwafuwa').placement,'inventory');
 assert.deepEqual(C.unlockEarned(save,data,[],200),[]);
});
test('Pep counts distinct ducks and is unlocked but not placed',()=>{
 let save={};const ducks=Array.from({length:49},(_,i)=>'duck-'+i);
 assert.deepEqual(C.unlockEarned(save,null,[...ducks,ducks[0]]),[]);
 assert.deepEqual(C.unlockEarned(save,null,[...ducks,'duck-49'],100),['pep']);
 assert.equal(C.get(save,'pep').placement,'inventory');assert.equal(C.warmFactor(save),1);
});
test('all five tiers are exact and Warm Comfort only applies while placed',()=>{
 let save={};C.unlock(save,'pep',1);C.setPlacement(save,'pep','placed',1);
 for(let i=0;i<5;i++){C.get(save,'pep').affection=i*250;assert.equal(C.warmFactor(save),[.9,.85,.8,.75,.7][i]);assert.equal(A.pick(A.TABLES.petalProtectPct,i*250),[5,10,15,20,25][i]);}
 C.setPlacement(save,'pep','inventory',2);assert.equal(C.warmFactor(save),1);
});
test('six nests preserve remaining work through placement, offline time, tier change, removal and repeated toggles',()=>{
 const types=['common','rare','shiny','common','rare','shiny']; let save={duckQuest:{eggs:{incubators:types.map(type=>({type,startAt:100,endAt: type==='common'?3700:86500}))}}};
 C.unlock(save,'pep',1);C.setPlacement(save,'pep','placed',1000);C.rescaleEggs(save,1000);
 for(const egg of save.duckQuest.eggs.incubators)assert.equal(egg.endAt,1000+((egg.type==='common'?3700:86500)-1000)*.9);
 const old=JSON.parse(JSON.stringify(save)); // offline progression represented by elapsed wall clock
 C.get(save,'pep').affection=1000;C.rescaleEggs(save,1500);
 for(let i=0;i<6;i++)assert.ok(Math.abs(save.duckQuest.eggs.incubators[i].endAt-(1500+(old.duckQuest.eggs.incubators[i].endAt-1500)*.7/.9))<1e-8);
 C.setPlacement(save,'pep','inventory',2000);C.rescaleEggs(save,2000);
 const before=save.duckQuest.eggs.incubators.map(e=>e.endAt);
 for(let i=0;i<100;i++){C.setPlacement(save,'pep','placed',2000);C.rescaleEggs(save,2000);C.setPlacement(save,'pep','inventory',2000);C.rescaleEggs(save,2000);}
 for(let i=0;i<6;i++)assert.ok(Math.abs(save.duckQuest.eggs.incubators[i].endAt-before[i])<1e-7);
 C.setPlacement(save,'pep','placed',100000);C.rescaleEggs(save,100000);
 assert.equal(save.duckQuest.eggs.incubators.filter(e=>e.endAt<=100000).length,6);
});
