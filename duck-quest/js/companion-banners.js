/* Duckie Days Update 1 — companion battle HUD icons and victory notes (04-Combat.md §10.5, §11, §12).
   Active placed companions appear beneath the hero HP bar.
   Peepers provides its already selected boost via a read-only accessor. Also exposes the pale pink dashed
   victory note used by Mushi and Mimori. Purely presentational; all state is read-only. */
(function(){
  "use strict";
  const A=window.DuckieCompanionAbilities;
  if(!A||typeof document==="undefined") return;

  // crop: [top,bottom] fractions of the sprite's opaque bbox height shown in the icon.
  const PALETTE={
    parapara:{bg:"#FAD6E7",border:"#D95370",text:"#A53E5C",img:"assets/companions/Para-Para.png",crop:[0,0.92]},
    nemunemu:{bg:"#D6E9FA",border:"#7885C9",text:"#4C5796",img:"assets/companions/Nemu-Nemu.png",crop:[0,1]},
    renji:{bg:"#FFF3CB",border:"#E6C461",text:"#957832",img:"assets/companions/Renji.png",crop:[0,0.8]},
    mimori:{bg:"#EDD5F2",border:"#B979B5",text:"#863B80",img:"assets/companions/Mimori.png",crop:[0,0.9]},
    peepers:{bg:"#FFFAEC",border:"#DFC5A0",text:"#9C7746",img:"assets/companions/Peeper.png",crop:"full"},
    mushi:{bg:"#FFD1C2",border:"#E6947F",text:"#A44935",img:"assets/companions/Mushi.png",crop:[0,0.84]},
    fuwafuwa:{bg:"#FCE0ED",border:"#D989AA",text:"#9F4E70",img:"../assets/companions/Fuwa-Fuwa.png",crop:[0,0.78,true,1,0.76]}
  };
  const ORDER=["parapara","renji","nemunemu","mimori"];
  const NAMES={parapara:"Para-Para",renji:"Renji",nemunemu:"Nemu-Nemu",mimori:"Mimori",mushi:"Mushi",peepers:"Peepers",fuwafuwa:"Fuwa-Fuwa"};
  const T=A.TABLES;

  function rec(id,owner){
    const r=hubSave?.companions?.items?.[id];
    return r&&r.unlocked===true&&r.placement==="placed"&&r.owner===owner?r:null;
  }
  function fx(){return currentRun?.companionFx||{};}

  // Each card: [first line, second line, dimSecond]
  function cardLines(id,aff){
    const p=A.pick;
    if(id==="parapara") return [`Dodge: +${p(T.speedBoostDodgePoints,aff)}%`,`Momentum: +${A.swiftMomentumBonus(aff)}%`,!fx().momentum];
    if(id==="nemunemu") return [`DEF Boost: +${p(T.nemuDefPct,aff)}%`,`Sleep: ${p(T.nemuSleepChance,aff)}%`,false];
    if(id==="renji") return [`ATK Boost: +${p(T.renjiAtkPct,aff)}%`,`Counterattack: ${p(T.renjiCounterChance,aff)}%`,false];
    return [`Regeneration: ${p(T.mimoriRegenPct,aff)}%`,`Emergency HP: ${p(T.mimoriEmergencyPct,aff)}%`,!!fx().emergencyUsed];
  }

  // Source art is a full-canvas sheet with the companion in a corner, so crop to opaque pixels.
  const trimCache={};
  function trimmed(src,part,cb){
    const key=src+"|"+part;
    if(trimCache[key]) return cb(trimCache[key]);
    const im=new Image();
    im.onload=()=>{
      try{
        const w=im.naturalWidth,h=im.naturalHeight,c=document.createElement("canvas");
        c.width=w;c.height=h;const x=c.getContext("2d");x.drawImage(im,0,0);
        const d=x.getImageData(0,0,w,h).data;
        let x0=w,y0=h,x1=-1,y1=-1;
        for(let y=0;y<h;y++)for(let xx=0;xx<w;xx++)if(d[(y*w+xx)*4+3]>16){if(xx<x0)x0=xx;if(xx>x1)x1=xx;if(y<y0)y0=y;if(y>y1)y1=y;}
        if(x1<0) return;
        const bw=x1-x0+1,bh=y1-y0+1;
        // Icons take a vertical band of the sprite (per companion), padded onto a square.
        const o=document.createElement("canvas");
        if(Array.isArray(part)){
          const cy0=y0+Math.round(part[0]*bh),cy1=y0+Math.round(part[1]*bh),ch=Math.max(1,cy1-cy0);
          // The optional third flag trims horizontal whitespace within this
          // band (Fuwa's lower tail otherwise leaves the face off-centre).
          let left=x0,right=x1;
          if(part[2]){
            left=w;right=-1;
            for(let y=cy0;y<cy1;y++)for(let xx=x0;xx<=x1;xx++)if(d[(y*w+xx)*4+3]>16){left=Math.min(left,xx);right=Math.max(right,xx);}
            if(right<left){left=x0;right=x1;}
          }
          // Optional right edge clips the side tail from Fuwa’s head-and-torso portrait.
          if(part[4]) right=Math.min(right,x0+Math.round(bw*part[4])-1);
          const cw=right-left+1,s=Math.max(cw,ch);o.width=s;o.height=s;
          o.getContext("2d").drawImage(im,left,cy0,cw,ch,Math.round((s-cw)/2),Math.max(0,s-ch-Math.round(s*(part[3]||0))),cw,ch);
        }else{
          o.width=bw;o.height=bh;o.getContext("2d").drawImage(im,x0,y0,bw,bh,0,0,bw,bh);
        }
        cb(trimCache[key]=o.toDataURL());
      }catch(e){}
    };
    im.src=src;
  }

  function portrait(pal){
    const im=document.createElement("img");
    im.alt="";im.className="cb-portrait";trimmed(pal.img,pal.crop,u=>{im.src=u;});
    return im;
  }
  // Never select a boost, write a save or consume a turn while reading the HUD.
  function activeCards(){
    if(!currentRun||document.getElementById("battleScreen")?.classList.contains("hidden")) return [];
    if(activeCharacterId==="momoko") return ORDER.flatMap(id=>{
      const r=rec(id,"momoko");
      if(!r) return [];
      const [first,second,dim]=cardLines(id,r.affection);
      const status=id==="parapara"?(dim?"Not ready":"Ready"):id==="mimori"?(dim?"Used this cycle":"Ready"):"";
      return [{id,lines:[first,second],status,dim}];
    });
    const f=activeCharacterId==="angel"&&rec("fuwafuwa","angel");
    if(f)return [{id:"fuwafuwa",lines:[`Petal Protect: ${A.pick(T.petalProtectPct,f.affection)}% max HP`,"Once per run on a defeating direct attack"],status:fx().petalUsed?"Used this run":"Ready",dim:!!fx().petalUsed}];
    const m=activeCharacterId==="shiyu"&&rec("mushi","shiyu");
    if(m) return [{id:"mushi",lines:[`EXP Boost! +${A.pick(T.mushiExpPct,m.affection)}% EXP`,"EXP Sharing! 50% Chance"],status:""}];
    const pep=activeCharacterId==="peep"&&window.DuckiePeepersHud?.();
    return pep?[{id:"peepers",lines:[pep],status:""}]:[];
  }

  let dialog=null,selected=null,opener=null,lastRun=null,lastSig="";
  function closeDetails(){
    if(dialog?.open)dialog.close();
  }
  function renderDetails(card){
    if(!dialog||!card)return;
    const pal=PALETTE[card.id];
    dialog.style.setProperty("--cb-accent",pal.border);
    const lines=dialog.querySelector(".cb-effect-lines"),sig=JSON.stringify(card);
    if(lines.dataset.signature===sig)return;
    lines.dataset.signature=sig;
    lines.replaceChildren(...card.lines.map((line,i)=>{
      const item=document.createElement("div");
      item.textContent=line;
      if(i===1&&card.status){
        const state=document.createElement("span");state.className="cb-effect-state";
        state.textContent=card.status;item.append(state);
        if(card.dim)item.classList.add("cb-dim");
      }
      return item;
    }));
  }
  function openDetails(id,button){
    const card=activeCards().find(c=>c.id===id);
    if(dialog||!card||actionLocked||document.querySelector("dialog[open]")||document.getElementById("battlefield")?.classList.contains("love-interest-scene-active"))return;
    dialog=document.createElement("dialog");
    dialog.id="companionEffectDialog";dialog.className="cb-effect-dialog";
    dialog.setAttribute("aria-labelledby","companionEffectTitle");
    const heading=document.createElement("div");heading.className="cb-effect-heading";
    const title=document.createElement("strong");title.id="companionEffectTitle";title.textContent=NAMES[id];
    const x=document.createElement("button");x.type="button";x.className="cb-effect-close";x.textContent="×";x.setAttribute("aria-label","Close companion effects");
    x.addEventListener("click",closeDetails);
    heading.append(portrait(PALETTE[id]),title,x);
    const lines=document.createElement("div");lines.className="cb-effect-lines";
    dialog.append(heading,lines);document.body.append(dialog);
    selected=id;opener=button;renderDetails(card);
    dialog.addEventListener("click",e=>{if(e.target===dialog){const r=dialog.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)closeDetails();}});
    dialog.addEventListener("close",()=>{dialog.remove();dialog=null;selected=null;if(opener?.isConnected)opener.focus({preventScroll:true});opener=null;},{once:true});
    dialog.showModal();
  }

  function render(){
    const anchor=document.querySelector("#battlefield .peep-status-stack");
    const hp=document.getElementById("peepHpText");
    if(!anchor||!hp)return;
    if(currentRun!==lastRun){lastRun=currentRun;clearNote();closeDetails();}
    const cards=activeCards(),sig=cards.map(c=>c.id).join(",");
    let host=document.getElementById("companionBanners");
    const scene=document.getElementById("battlefield")?.classList.contains("love-interest-scene-active");
    const detail=cards.find(c=>c.id===selected);
    if(dialog?.open){
      if(!detail||scene||actionLocked)closeDetails();
      else renderDetails(detail);
    }
    if(sig===lastSig&&(sig===""||host))return;
    lastSig=sig;
    if(host){host.before(hp);host.remove();}
    if(!sig)return;
    host=document.createElement("div");host.id="companionBanners";host.className="cb-hud-row";
    const strip=document.createElement("div");strip.className="cb-icon-strip";strip.setAttribute("role","group");strip.setAttribute("aria-label","Active companions");
    for(const card of cards){
      const pal=PALETTE[card.id],button=document.createElement("button");
      button.type="button";button.className="cb-icon";button.dataset.companion=card.id;
      button.setAttribute("aria-label",NAMES[card.id]+" effects");button.setAttribute("aria-haspopup","dialog");
      button.style.cssText=`background:${pal.bg};border-color:${pal.border};color:${pal.text}`;
      button.append(portrait(pal));button.addEventListener("click",()=>openDetails(card.id,button));strip.append(button);
    }
    hp.before(host);host.append(strip,hp);
  }
  window.DuckieRefreshCompanionHud=render;

  // --- Victory notes (Mushi / Mimori) ---------------------------------------------------
  function clearNote(){document.getElementById("companionNote")?.remove();}
  function showNote({title,lines,img,crop}){
    clearNote();
    const anchor=document.getElementById("battleMessage");
    if(!anchor) return;
    const box=document.createElement("div");
    box.id="companionNote";box.className="cb-note";box.setAttribute("role","status");
    const spriteBox=document.createElement("div");spriteBox.className="cb-note-sprite";
    const im=document.createElement("img");im.alt="";spriteBox.append(im);trimmed(img,crop,u=>{im.src=u;});
    const txt=document.createElement("div");txt.className="cb-note-text";
    if(title){const t=document.createElement("strong");t.textContent=title;txt.append(t);}
    for(const l of lines){const d=document.createElement("div");d.textContent=l;txt.append(d);}
    box.append(spriteBox,txt);
    anchor.after(box);
    // Victory notes remain beside the battle message.
  }
  window.DuckieTrimSprite=trimmed;
  window.DuckieCompanionNotes={
    mushi:lines=>showNote({title:"Mushi's Bonus Rewards",lines,img:PALETTE.mushi.img,crop:PALETTE.mushi.crop}),
    mimoriReady:()=>showNote({title:"",lines:["Mimori's Emergency Regeneration is ready again!"],img:PALETTE.mimori.img,crop:PALETTE.mimori.crop}),
    clear:clearNote
  };

  for(const id of ["continueButton","leaveEndlessButton"])
    document.getElementById(id)?.addEventListener("click",clearNote);
  // The command window stays in its own stage. The HUD is read-only.
  setInterval(render,350);
})();
