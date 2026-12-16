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
    var size=Math.min(innerWidth*.86,innerHeight*.54,388)/width;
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
    var art=new Image();
    art.src=high?'/assets/charge_case.webp':'/assets/energizer_15.png';
    art.alt='';art.className='pack-trophy';
    stage.append(art);
    var landing=high?920:1050;
    if(!reduced){
      glitter(stage,high?32:22,landing-100,high?'#ffde97':'#a2edff');
      art.animate([
        {transform:high?'translateY(55vh) scale(.6)':'translateY(14%) scale(.6)',opacity:0},
        {transform:'translateY(-5%) scale(1.04)',opacity:1,offset:.73},
        {transform:'translateY(2%) scale(.98)',offset:.9},
        {transform:'none',opacity:1}
      ],{duration:high?800:610,delay:high?0:580,fill:'both',easing:'ease-out'});
    }
    // Three rays rise from the case. The smaller pack lands in a single pile.
    if(high||!reduced){
      (high?[-1,1,0]:[-1,1,-.5,.5,0]).forEach(function(x,i){
        var can=new Image();
        can.src='/assets/charge_nova.webp';can.alt='';can.className='pack-solo';
        var rest='translate('+(x*118)+'%,'+(Math.abs(x)*20)+'%) rotate('+(x*22)+'deg)';
        if(high)can.style.transform=rest;
        stage.append(can);
        if(reduced)return;
        if(high){
          can.animate([
            {transform:'translateY(82%) scale(.27)',opacity:0},
            {opacity:1,offset:.3},
            {transform:rest+' translateY(-9%)',offset:.78},
            {transform:rest}
          ],{duration:660,delay:710+i*65,fill:'both',easing:'ease-out'});
        }else{
          can.animate([
            {transform:'translate('+(x*144)+'%,-75vh) rotate('+(x*102)+'deg)',easing:'ease-in'},
            {transform:rest,opacity:1,offset:.68},
            {transform:rest+' translateY(-12%)',opacity:1,offset:.79},
            {transform:'translate('+(x*74)+'%,51%) scale(.6)',opacity:0}
          ],{duration:780,delay:i*104,fill:'both'});
        }
      });
    }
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
