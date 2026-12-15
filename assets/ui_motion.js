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
  function energyPurchase(amount){
    var tier=amount>=35?3:amount>=15?2:amount>=6?1:0;
    var f=document.createElement('div');
    f.className='charge-show charge-'+tier;
    f.setAttribute('aria-hidden','true');
    var pack=[2,6,15,35][tier],duration=[1200,1550,1850,2200][tier];
    f.innerHTML='<div class="charge-burst"><img alt="" src="/assets/energizer_'+pack+'.png"><strong>+'+pack+'</strong></div>';
    document.body.appendChild(f);
    if(!reduced){
      var burst=f.firstChild;
      if(tier===2){
        for(var n=0;n<15;n++){
          var can=document.createElement('img');
          can.src='/assets/energy_can.webp';
          can.alt='';
          can.style.cssText='position:absolute;top:0;left:'+((n*7)%15*6.6)+'%;width:clamp(32px,10vw,66px)';
          f.appendChild(can);
          can.animate([{transform:'translateY(-120%) rotate(-25deg)'},{transform:'translateY(110vh) rotate('+(n%2?160:-150)+'deg)'}],
            {delay:n*44,duration:1120,fill:'both',easing:'cubic-bezier(.4,0,.85,.6)'});
        }
      }
      if(tier===3){
        var lid=document.createElement('div');
        lid.className='charge-lid';
        burst.appendChild(lid);
        lid.animate([{transform:'perspective(440px) rotateX(0deg)'},{transform:'perspective(440px) rotateX(105deg)',opacity:1,offset:.8},{transform:'perspective(440px) rotateX(130deg)',opacity:0}],
          {delay:520,duration:490,easing:'ease-in-out',fill:'both'});
      }
      var entry=[
        'translateY(30px) scale(.64)',
        'translateY(24px) scale(.68)',
        'scale(1.7) rotate(10deg)',
        'perspective(500px) rotateX(65deg) translateY(85px) scale(.34)'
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
      if(tier===3){
        for(var side of [-1,1]){
          var beam=document.createElement('span');
          beam.className='charge-column';
          beam.style[side<0?'left':'right']='0';
          f.appendChild(beam);
          beam.animate([{transform:'scaleY(0)',opacity:.1},{transform:'scaleY(1)',opacity:.85,offset:.35},{opacity:0}],
            {duration:1550,delay:250,fill:'both'});
        }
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
