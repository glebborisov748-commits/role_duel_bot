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
  function bigPack(f,amount){
    // Both sequences use flat layers. Keep the score outside the moving artwork.
    var high=amount===35,stage=document.createElement('div');
    f.classList.add('pack-stage');
    stage.className='charge-emblem';
    f.appendChild(stage);
    var score=document.createElement('strong');
    score.textContent='+'+amount;
    f.appendChild(score);
    if(!reduced){
      var rays=document.createElementNS('http://www.w3.org/2000/svg','svg');
      rays.setAttribute('viewBox','-160 -160 320 320');
      rays.classList.add('charge-art');
      stage.appendChild(rays);
      function line(d,color,width,delay){
        var stroke=document.createElementNS(rays.namespaceURI,'path');
        stroke.setAttribute('d',d);stroke.setAttribute('stroke',color);
        stroke.setAttribute('fill','none');stroke.setAttribute('stroke-width',width);
        stroke.setAttribute('stroke-linecap','round');
        rays.appendChild(stroke);
        var len=stroke.getTotalLength();
        stroke.style.strokeDasharray=len+' '+len;
        stroke.animate([{strokeDashoffset:len,opacity:0},{opacity:1,offset:.28},{strokeDashoffset:0,opacity:.95}],
          {duration:720,delay:delay,fill:'both',easing:'ease-out'});
      }
      if(high){
        line('M-98 -85L0 -129L98 -85M-98 85L0 129L98 85','#ffdd99',2,610);
      }
      for(var i=0;i<amount;i++){
        var glint=document.createElement('span'),angle=i*137.5;
        glint.className='charge-glint';stage.appendChild(glint);
        glint.animate([{transform:'rotate('+angle+'deg) translateY(-28px) scale(.1)',opacity:0},
          {opacity:1,offset:.38},{transform:'rotate('+angle+'deg) translateY(-'+(126+i%7*9)+'px) scale(.4)',opacity:0}],
          {duration:1060,delay:(high?700:340)+i*34,fill:'both'});
      }
    }
    if(high){
      var chest=new Image();
      chest.src='/assets/charge_case.webp';chest.className='charge-case';chest.alt='';
      stage.appendChild(chest);
      if(!reduced){
        chest.animate([
          {transform:'translateY(70vh) scale(.8)',opacity:0},
          {transform:'translateY(-6%) scale(1.03)',opacity:1,offset:.6},
          {transform:'translateY(3%) scale(.99)',offset:.82},
          {transform:'none'}
        ],{duration:840,easing:'ease-out',fill:'both'});
        var light=document.createElement('span');
        light.className='case-glint';stage.appendChild(light);
        light.animate([{opacity:0},{opacity:1,offset:.28},{opacity:0}],
          {duration:950,delay:760,fill:'both'});
      }
    }else{
      // Land in five successive tiers, with the two contacts below supporting each can.
      var index=0;
      for(var row=0;row<5;row++){
        var count=5-row;
        for(var col=0;col<count;col++){
          var can=new Image();
          can.src='/assets/charge_nova.webp';can.alt='';can.className='charge-stack-can';
          can.style.left=(50+(col-(count-1)/2)*17.4)+'%';
          can.style.bottom=(8+row*12.5)+'%';
          can.style.zIndex=5-row;
          var angle=(col-(count-1)/2)*4+(index%3-1)*3;
          var rest='translateX(-50%) rotate('+angle+'deg)';
          can.style.transform=rest;
          stage.appendChild(can);
          if(!reduced)can.animate([
            {transform:'translate(-50%,-76vh) rotate('+(index%2?-90:90)+'deg)',easing:'cubic-bezier(.39,0,.75,.44)'},
            {transform:rest,offset:.72,easing:'ease-out'},
            {transform:rest+' translateY(-9%)',offset:.85,easing:'ease-in'},
            {transform:rest}
          ],{duration:630,delay:index*86,fill:'both'});
          index++;
        }
      }
    }
  }
  function energyPurchase(amount){
    var tier=amount>=35?3:amount>=15?2:amount>=6?1:0;
    var f=document.createElement('div');
    f.className='charge-show charge-'+tier;
    f.setAttribute('aria-hidden','true');
    var pack=[2,6,15,35][tier],duration=[1200,1550,1850,2200][tier];
    if(tier<2)f.innerHTML='<div class="charge-burst"><img alt="" src="/assets/energizer_'+pack+'.png"><strong>+'+pack+'</strong></div>';
    document.body.appendChild(f);
    if(tier>=2){
      duration=tier===3?3200:3100;
      bigPack(f,pack);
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
