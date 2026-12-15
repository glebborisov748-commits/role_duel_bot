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
    var f=document.createElement('div');f.className='energy-purchase-fx';f.setAttribute('aria-hidden','true');
    var bolts=[
      'M212 -45 165 98 206 143 143 252 181 301 126 423 163 472 139 566 177 610 124 795',
      'M63 8 89 113 59 163 102 228 78 326 133 395 91 502 141 582 100 754',
      'M324 0 284 127 322 194 264 267 287 337 238 456 280 534 214 697 233 798',
      'M290 0 240 99 272 138 214 235 245 313 193 367 229 466 174 537 200 600 177 790'
    ];
    var paths=bolts.slice(0,tier+1).map(function(path,index){
      var delay=index*.12;
      return '<g style="--bolt-delay:'+delay+'s"><path class="energy-bolt-violet" pathLength="1" d="'+path+'"/><path class="energy-bolt-core" pathLength="1" d="'+path+'"/></g>';
    });
    paths.push('<path class="energy-bolt-violet energy-fork" pathLength="1" d="M143 252 103 274 71 339 25 370 M126 423 206 436 223 488 297 512 M177 610 219 645 277 656 307 714"/>');
    f.innerHTML='<svg class="energy-bolt-tree" viewBox="0 0 360 800" preserveAspectRatio="none" aria-hidden="true">'+paths.join('')+'</svg><i class="energy-edge energy-edge-left"></i><i class="energy-edge energy-edge-right"></i><i class="energy-edge energy-edge-bottom"></i><i class="energy-impact-ring"></i>';
    document.body.appendChild(f);
    if(reduced){f.classList.add('reduced');setTimeout(function(){f.remove();},800);}
    else setTimeout(function(){f.remove();},1250);
    if(window.RDSFX&&window.RDSFX.energyPurchase)window.RDSFX.energyPurchase(amount);
    else if(window.RDSFX&&window.RDSFX.feedback)window.RDSFX.feedback('reward');
  }
  window.RDUI={number:number,purchase:purchase,energyPurchase:energyPurchase};
})();
