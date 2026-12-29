const test=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm'),path=require('node:path');
const root=path.resolve(__dirname,'..');
const ctx=vm.createContext({window:{},location:{pathname:'/'},localStorage:{getItem:()=>null,setItem:()=>{}},console});
for(const file of ['trading-cards-base.js','trading-cards-extra.js','trading-cards-lil-guys-v336.js'])vm.runInContext(fs.readFileSync(path.join(root,file),'utf8'),ctx,{filename:file});
const T=ctx.window.DuckieTradingCards;
function rng(...values){ctx.rolls=values;vm.runInContext('Math.random=()=>{if(!rolls.length)throw Error("Unexpected RNG draw");return rolls.shift()}',ctx)}
test('ordinary third slot keeps old probabilities: only final 1% common interval becomes SR',()=>{
 for(const [r,expected] of [[0,'common'],[.684999,'common'],[.685001,'super-rare'],[.694999,'super-rare'],[.695001,'uncommon'],[.944999,'uncommon'],[.945001,'rare'],[.994999,'rare'],[.995001,'fabled']]){
  rng(0,0,r,.5);const pack=T.rollPack();assert.equal(pack[0].rarity,'common');assert.equal(pack[1].rarity,'common');assert.equal(pack[2].rarity,expected);assert.equal(ctx.rolls.length,0);
  if(expected==='super-rare'){assert.equal(pack[2].pullRarity,'super-rare');assert.notEqual(T.byId[pack[2].id].rarity,'fabled');}
 }
});
test('all non-Fabled upgrades and all original Fabled immutable; separate native SR identities',()=>{
 const d={tradingCards:{owned:{},crafting:{rarity:{}}}};
 for(const c of T.cards){d.tradingCards.crafting.rarity[c.id]='super-rare';assert.equal(T.effectiveRarity(c,d),c.rarity==='fabled'?'fabled':'super-rare');}
 for(const id of ['sr-momoko-travis','sr-shiyu-yukine','sr-pep','sr-peepers','sr-fuwa-fuwa','sr-mushi'])assert.equal(T.byId[id].rarity,'super-rare');
 assert.equal(T.byId['f-mushi'].rarity,'fabled');assert.equal(T.byId['f-shiyu-x-yukine'].rarity,'fabled');
});
test('SR grant adds exactly one existing card copy and preserves variant, holo, dust and original rarity',()=>{
 const id='c-strawbunny',d={tradingCards:{powerUpDust:321,owned:{[id]:4},variantOwned:{[id]:{default:4}},crafting:{rarity:{[id]:'rare'},holoVariants:{[id]:{default:true}},displayVariant:{[id]:'default'}}}};
 const before=T.byId[id].rarity;
 const a=T.grantSuperRare(d,id,{variantId:'default',source:'pack'});assert.ok(a);
 assert.equal(d.tradingCards.owned[id],5);assert.equal(d.tradingCards.variantOwned[id].default,5);assert.equal(d.tradingCards.powerUpDust,321);assert.equal(d.tradingCards.crafting.holoVariants[id].default,true);assert.equal(T.effectiveRarity(T.byId[id],d),'super-rare');assert.equal(T.byId[id].rarity,before);
 T.grantCard(d,id,1);assert.equal(T.effectiveRarity(T.byId[id],d),'super-rare');assert.equal(d.tradingCards.owned[id],6);
 const snapshot=JSON.stringify(d);assert.equal(T.grantSuperRare(d,'f-mushi'),null);assert.equal(JSON.stringify(d),snapshot);
});
test('scene rule one 2% check per eligible scene, then one selection from unique participating identities',()=>{
 rng(.02);assert.equal(T.rollReunionSuperRare(['u-oc-momoko','r-love-minako']),null);
 rng(.019999,.99);assert.equal(T.rollReunionSuperRare(['u-oc-momoko','u-oc-momoko','r-love-minako','f-mushi']),'r-love-minako');assert.equal(ctx.rolls.length,0);
 rng();assert.equal(T.rollReunionSuperRare(['invalid','f-mushi']),null);
});
