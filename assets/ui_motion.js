(function(){
  var reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
  function number(node,key,value,prefix){
    if(!node)return;
    value=Number(value)||0;
    var old=Number(node.dataset.value);
    if(!node.dataset.value||reduced){node.textContent=(prefix||'')+Math.round(value);node.dataset.value=value;return;}
    if(Number(node.dataset.target)===value&&node._rdFrame)return;
    if(old===value){node.textContent=(prefix||'')+Math.round(value);return;}
    cancelAnimationFrame(node._rdFrame);node.dataset.target=value;
    var start=performance.now();
    function frame(now){var p=Math.min(1,(now-start)/650),v=old+(value-old)*(1-Math.pow(1-p,3));node.dataset.value=v;node.textContent=(prefix||'')+Math.round(v);if(p<1)node._rdFrame=requestAnimationFrame(frame);else{node.dataset.value=value;node._rdFrame=null;}}
    node._rdFrame=requestAnimationFrame(frame);
  }
  function purchase(){
    var f=document.createElement('div');f.className='purchase-glow';f.setAttribute('aria-hidden','true');
    f.style.cssText='position:fixed;inset:0;pointer-events:none;z-index:2147483500;opacity:0;box-shadow:inset 0 0 0 2px #74f99c88,inset 0 0 18px 3px #6aff936b,inset 0 0 72px 8px #57f7823d;background:linear-gradient(#5cff8b22,transparent 16%);';
    document.body.append(f);
    if(reduced){f.style.opacity='.82';setTimeout(function(){f.remove();},1000);}
    else{f.animate([{opacity:0},{opacity:1,offset:.24},{opacity:.86,offset:.58},{opacity:0}],{duration:1000,easing:'ease-out'});setTimeout(function(){f.remove();},1020);}
    if(window.RDSFX&&window.RDSFX.purchase)window.RDSFX.purchase();
  }
  function glitter(parent,count,delay,color,origin){
    for(var i=0;i<count;i++){
      var star=document.createElement('span'),angle=i*137.508;
      star.className='charge-glint';
      star.style.background=i%3?color:'#fff';
      if(origin){
        star.style.left=(origin.left+origin.width/2-4.5)+'px';
        star.style.top=(origin.top+origin.height/2-7)+'px';
      }
      parent.append(star);
      var radial='rotate('+angle+'deg) translateY(';
      star.animate([
        {transform:radial+'-24px) scale(.1)',opacity:0},
        {opacity:1,offset:.24},
        {transform:radial+(-114-i%7*17)+'px) scale(.38)',opacity:0}
      ],{delay:delay+i%8*54,duration:950+i%5*116,fill:'both',easing:'ease-out'}).onfinish=function(){this.effect.target.remove();};
    }
  }

  // Fly a copy outside the scrolling card so it can't be cropped by the rim.
  function medal(overlay,crest,elite){
    if(reduced)return;
    var rect=crest.getBoundingClientRect(),width=rect.width;
    var hero=document.createElement('div');
    hero.className='medal-flight';
    hero.setAttribute('aria-hidden','true');
    hero.style.width=width+'px';
    hero.style.left=rect.left+'px';
    hero.style.top=rect.top+'px';
    var copy=crest.firstChild.cloneNode();
    hero.append(copy);
    overlay.append(hero);
    var size=Math.min(innerWidth*.66,innerHeight*.43,280)/width;
    var start=innerHeight*.48-rect.top-width/2;
    var apex=Math.max(-innerHeight*.135,54-rect.top);
    var flight=hero.animate([
      {opacity:0,transform:'translateY('+start+'px) rotate('+(elite?45:-26)+'deg) scale(.3)'},
      {opacity:1,transform:'translateY('+start+'px) rotate(3deg) scale('+size+')',offset:.27},
      {transform:'translateY('+(start-12)+'px) rotate(0) scale('+(size*.94)+')',offset:.53,easing:'cubic-bezier(.44,0,.32,1)'},
      {transform:'translateY('+apex+'px) scale(.83)',offset:.79,easing:'ease-in'},
      {transform:'translateY(4px) scale(1.09)',offset:.94},
      {transform:'none',opacity:1}
    ],{duration:1650,fill:'both'});
    crest.style.visibility='hidden';
    flight.onfinish=function(){hero.remove();crest.style.visibility='';};
    glitter(overlay,elite?32:22,260,elite?'#9aefff':'#ffe19b');
    glitter(overlay,14,1640,elite?'#cbfaff':'#ffe19b',rect);
  }

  function bigPack(f,amount){
    var high=amount===35,stage=document.createElement('div');
    f.classList.add('pack-stage');
    stage.className='charge-emblem';
    f.append(stage);
    var score=document.createElement('strong'),caption=document.createElement('small');
    score.textContent='+'+amount;
    caption.textContent=({en:'Energy drinks',de:'Energydrinks'})[document.documentElement.lang]||'Энергетиков';
    score.append(caption);
    f.append(score);
    if(!reduced)glitter(stage,high?32:22,940,high?'#ffde97':'#a2edff');
    if(high){
      var box=document.createElement('div');
      box.className='compact-chest';
      // Two visible rows on the body and a recessed third row behind it.
      box.innerHTML='<div class="chest-row"></div><img alt="" src="/assets/charge_compact.webp"><div class="chest-lid"></div><div class="chest-light"></div>';
      stage.append(box);
      return;
    }
    // Keep each can on screen after impact. Row heights follow the cans below.
    [[-21,69,-84],[21,69,82],[-9,55,72],[23,47,-46],[-27,42,-19],[0,38,21],[0,24,-71]].forEach(function(pos,i){
      var can=new Image();
      can.src='/assets/charge_nova.webp';can.alt='';can.className='pile-piece';
      can.style.left=(50+pos[0])+'%';can.style.top=pos[1]+'%';
      var rest='translate(-50%,-50%) rotate('+pos[2]+'deg)';
      can.style.transform=rest;stage.append(can);
      if(!reduced)can.animate([
        {transform:'translate(-50%,-80vh) rotate('+(pos[2]+(i%2?108:-108))+'deg)',easing:'cubic-bezier(.36,0,.8,.42)'},
        {transform:rest,offset:.71,easing:'ease-out'},
        {transform:'translate(-50%,-60%) rotate('+(pos[2]+5)+'deg)',offset:.84,easing:'ease-in'},
        {transform:rest}
      ],{duration:690,delay:125*i,fill:'both'});
    });
  }
  function energyPurchase(amount){
    var tier=amount>=35?3:amount>=15?2:amount>=6?1:0;
    var f=document.createElement('div');
    f.className='charge-show charge-'+tier;
    f.setAttribute('aria-hidden','true');
    var pack=[2,6,15,35][tier],duration=[1200,2000,3200,3650][tier];
    if(tier<2)f.innerHTML='<div class="charge-burst"><img alt="" src="/assets/energizer_'+pack+'.png"><strong>+'+pack+'</strong></div>';
    document.body.appendChild(f);
    if(tier>=2){
      f.style.animationDuration=duration+'ms';
      bigPack(f,pack);
    }else if(!reduced){
      var burst=f.firstChild;
      if(tier===1){
        burst.firstChild.animate([
          {transform:'rotate(-14deg)'},
          {transform:'rotate(5deg)',offset:.28},
          {transform:'rotate(0)',offset:.52}
        ],{duration:duration,fill:'both'});
        glitter(f,12,410,'#edc3ff');
      }
      var entry=[
        'translateY(30px) scale(.64)',
        'translateY(24px) scale(.68)'
      ][tier];
      burst.animate([
        {opacity:0,transform:entry},
        {opacity:1,transform:'scale(1.1)',offset:.25},
        {opacity:1,transform:'scale(1)',offset:.39},
        {opacity:1,transform:'translateY(-9px)',offset:.78},
        {opacity:0,transform:'translateY(-44px) scale(.8)'}
      ],{duration:duration,fill:'both'});
      for(var i=0;i<=tier;i++){
        var ripple=document.createElement('i');
        f.appendChild(ripple);
        ripple.animate([{transform:'scale(.35)',opacity:0},{opacity:.9,offset:.25},{transform:'scale('+(1.55+tier*.4)+')',opacity:0}],
          {delay:110+i*225,duration:770,fill:'both'});
      }
      for(var j=0;j<6+tier*7;j++){
        var spark=document.createElement('b'),angle=Math.random()*Math.PI*2;
        f.appendChild(spark);
        var move='rotate('+angle+'rad) translateY(';
        spark.animate([{transform:move+'42px)',opacity:0},{opacity:1,offset:.22},
          {transform:move+(105+Math.random()*(80+tier*64))+'px) scale(.24)',opacity:0}],
          {delay:90+Math.random()*(100+240*tier),duration:760,fill:'both'});
      }
    }
    setTimeout(function(){f.remove();},reduced?800:duration);
    if(window.RDSFX&&window.RDSFX.energyPurchase)window.RDSFX.energyPurchase(amount);
    else if(window.RDSFX&&window.RDSFX.feedback)window.RDSFX.feedback('reward');
  }
  window.RDUI={medal:medal,number:number,purchase:purchase,energyPurchase:energyPurchase};
})();
