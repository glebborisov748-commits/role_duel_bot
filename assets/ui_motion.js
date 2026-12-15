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
  function cans(stage,crate){
    for(var i=0;i<15;i++){
      var can=new Image();
      can.alt='';
      can.src='/assets/charge_can.svg';
      var row=Math.floor(i/5),col=i%5;
      stage.appendChild(can);
      if(crate){
        can.style.left=(5+col*18)+'%';
        can.style.transform='translateZ('+(-2+row*2)+'em)';
        var rise=119-row*15+4*Math.sin(col*2);
        can.animate([{translate:'0 0'},{translate:'0 -'+(rise+9)+'%',offset:.68},{translate:'0 -'+rise+'%'}],
          {delay:1180+col*42+row*66,duration:520,fill:'both'});
      }else{
        // Five columns per wave, with each successive wave offset.
        can.style.left=((i*3%5)*20+row*3-3)+'%';
        can.animate([{transform:'translateY(-125%) rotate('+(i%2?40:-55)+'deg)'},
          {transform:'translateY(112vh) rotate('+(i%2?-170:205)+'deg)'}],
          {delay:i*93,duration:1150,fill:'both',easing:'cubic-bezier(.39,.05,.75,.49)'});
      }
    }
  }
  function bigPack(f,crate){
    f.classList.add('pack-stage');
    var stage=document.createElement('div');
    stage.className=crate?'volt-crate':'can-fall';
    if(crate){
      stage.innerHTML='<div class="volt-back"></div><div class="volt-side"></div><div class="volt-side right"></div>'+
        '<div class="volt-hinge"><div class="volt-cover"></div><div class="volt-lip"></div></div>'+
        '<div class="volt-light"></div><div class="volt-front"><div class="volt-mark"></div></div>';
    }
    var score=document.createElement('strong');
    score.textContent=crate?'+35':'+15';
    f.append(stage,score);
    cans(stage,crate);
  }
  function energyPurchase(amount){
    var tier=amount>=35?3:amount>=15?2:amount>=6?1:0;
    var f=document.createElement('div');
    f.className='charge-show charge-'+tier;
    f.setAttribute('aria-hidden','true');
    var pack=[2,6,15,35][tier],duration=[1200,1550,1850,2200][tier];
    f.innerHTML='<div class="charge-burst"><img alt="" src="/assets/energizer_'+pack+'.png"><strong>+'+pack+'</strong></div>';
    document.body.appendChild(f);
    if(!reduced && tier>=2){
      f.replaceChildren();
      duration=tier===3?3200:2650;
      bigPack(f,tier===3);
    }else if(!reduced){
      var burst=f.firstChild;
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
  window.RDUI={number:number,purchase:purchase,energyPurchase:energyPurchase};
})();
