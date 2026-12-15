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
  function energyPurchase(){
    var f=document.createElement('div');f.className='energy-purchase-fx';f.setAttribute('aria-hidden','true');
    f.innerHTML='<svg class="energy-bolt-tree" viewBox="0 0 360 800" preserveAspectRatio="none" aria-hidden="true">'+
      '<path class="energy-bolt-violet" pathLength="1" d="M198 -20L183 102 223 176 152 290 220 379 168 488 214 590 168 703 185 802 M152 290L91 337 54 424 0 474 M214 590L284 611 318 699 360 731"/>'+
      '<path class="energy-bolt-gold" pathLength="1" d="M198 -20L183 102 223 176 152 290 220 379 168 488 214 590 168 703 185 802"/>'+
      '</svg><i class="energy-edge energy-edge-left"></i><i class="energy-edge energy-edge-right"></i><i class="energy-edge energy-edge-bottom"></i><i class="energy-impact-ring"></i>';
    document.body.appendChild(f);
    if(reduced){f.classList.add('reduced');setTimeout(function(){f.remove();},800);}
    else setTimeout(function(){f.remove();},1250);
    if(window.RDSFX&&window.RDSFX.energyPurchase)window.RDSFX.energyPurchase();
    else if(window.RDSFX&&window.RDSFX.feedback)window.RDSFX.feedback('reward');
  }
  window.RDUI={number:number,purchase:purchase,energyPurchase:energyPurchase};
})();
