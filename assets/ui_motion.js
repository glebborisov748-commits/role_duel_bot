(function(){
  var reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
  var energyArt;
  function prepareEnergy(){
    if(energyArt)return;
    energyArt=['energizer_2.png','energizer_6.png','energizer_15.png','energizer_35.png'].map(function(file){
      var img=new Image();
      img.src='/assets/'+file;
      if(img.decode)img.decode().catch(function(){});
      return img;
    });
  }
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

  function prismReflection(surface, elite, mask, delay) {
    const light = document.createElement('span');
    light.className = elite ? 'prism-facets' : 'prism-sweep';
    light.setAttribute('aria-hidden', 'true');
    light.style.setProperty('--gem-mask', mask);
    light.style.setProperty('--prism-delay', delay+'ms');
    if (elite) {
      [[26,42],[42,23],[52,51],[66,67],[74,42]].forEach(([x,y], index)=>{
        const star = document.createElement('i');
        star.style.cssText = 'left:'+x+'%;top:'+y+'%;--glint-delay:'+index*125+'ms';
        light.append(star);
      });
    }
    surface.append(light);
  }

  function medalFracture(card, crest) {
    const fracture = document.createElement('div');
    fracture.className = 'medal-cracks';
    fracture.setAttribute('aria-hidden', 'true');
    const branches = [
      [[.40,.17],[.36,.14],[.33,.07],[.28,-.02]],
      [[.61,.14],[.65,.10],[.67,.04],[.72,-.03]],
      [[.34,.34],[.24,.32],[.16,.41],[-.02,.37]],
      [[.24,.32],[.19,.24],[.09,.21],[-.02,.19]],
      [[.64,.35],[.74,.34],[.85,.42],[1.02,.39]],
      [[.74,.34],[.82,.25],[.92,.24],[1.02,.14]],
      [[.42,.43],[.37,.54],[.28,.58],[.25,.68],[.14,.74],[-.02,.75]],
      [[.57,.45],[.67,.57],[.71,.69],[.84,.77],[1.02,.82]],
      [[.48,.46],[.51,.60],[.47,.72],[.53,.81],[.43,1.02]],
      [[.71,.69],[.68,.78],[.72,.87],[.70,1.02]]
    ];
    const forks = {
      3:{point:[.24,.32],delay:335},
      5:{point:[.74,.34],delay:365},
      9:{point:[.71,.69],delay:515}
    };
    const paths = branches.map((points, branch)=>points.map((to, step)=>{
      const line = document.createElement('i');
      const thickness = [3.4,2.2,3.8,1.3,2.9,1.4,3.1,2.5,1.8,1.15][branch];
      line.style.setProperty('--crack-width', Math.max(.55,thickness*Math.pow(.68,step))+'px');
      line.style.setProperty('--crack-delay', (step*126+(forks[branch]?.delay ?? 40+branch*18))+'ms');
      fracture.append(line);
      return {line,from:points[step-1]||forks[branch]?.point,to};
    })).flat();
    card.prepend(fracture);
    function layout() {
      const width = fracture.clientWidth, height = fracture.clientHeight;
      const origin = [crest.offsetLeft+crest.offsetWidth/2,crest.offsetTop+crest.offsetHeight/2];
      paths.forEach(({line,from,to})=>{
        const [x,y] = from ? [from[0]*width,from[1]*height] : origin;
        const dx = to[0]*width-x, dy = to[1]*height-y;
        Object.assign(line.style,{left:x+'px',top:y+'px',width:Math.hypot(dx,dy)+1+'px'});
        line.style.setProperty('--crack-angle', Math.atan2(dy,dx)+'rad');
      });
    }
    layout();
    const observer = new ResizeObserver(layout);
    observer.observe(card);
    observer.observe(crest);
    return ()=>observer.disconnect();
  }

  // Draw the enlarged gem above the scrollable card.
  function medal(overlay,crest,elite,onLanded){
    if(reduced){onLanded?.();return;}
    const rect=crest.getBoundingClientRect();
    const width=rect.width;
    if(!width){onLanded?.();return;}

    const hero=document.createElement('div');
    hero.className='medal-flight';
    hero.setAttribute('aria-hidden','true');
    hero.style.width=width+'px';
    hero.style.left=rect.left+'px';
    hero.style.top=rect.top+'px';
    const badge=crest.firstElementChild;
    const mask='url('+badge.src+')';
    hero.append(badge.cloneNode());
    prismReflection(hero,elite,mask,535);
    overlay.append(hero);
    crest.style.visibility='hidden';

    const size=Math.min(innerWidth*.70,innerHeight*.42,300)/width;
    const start=innerHeight*.48-rect.top-width/2;
    const apex=Math.max(-innerHeight*.135,54-rect.top);
    const flight=hero.animate([
      {opacity:0,transform:'translateY('+start+'px) rotate('+(elite?45:-26)+'deg) scale(.3)'},
      {opacity:1,transform:'translateY('+start+'px) rotate(3deg) scale('+size+')',offset:.27},
      {transform:'translateY('+(start-12)+'px) scale('+(size*.94)+')',offset:.53,easing:'cubic-bezier(.44,0,.32,1)'},
      {transform:'translateY('+apex+'px) scale(.83)',offset:.79,easing:'ease-in'},
      {transform:'translateY(4px) scale(1.09)',offset:.94},
      {transform:'none',opacity:1}
    ],{duration:1650,fill:'both'});

    function restoreCrest(){
      hero.remove();
      crest.style.visibility='';
    }
    flight.oncancel=restoreCrest;
    flight.onfinish=function(){
      restoreCrest();
      if(!overlay.isConnected||overlay.classList.contains('closing'))return;

      const landing=crest.getBoundingClientRect();
      const area=overlay.getBoundingClientRect();
      const local={left:landing.left-area.left,top:landing.top-area.top,width:landing.width,height:landing.height};
      overlay.style.setProperty('--impact-x',(local.left+local.width/2)+'px');
      overlay.style.setProperty('--impact-y',(local.top+local.height/2)+'px');
      const reach=Math.hypot(Math.max(local.left,area.width-local.left),Math.max(local.top,area.height-local.top));
      overlay.style.setProperty('--impact-diameter',Math.ceil(reach*2.16)+'px');
      const effects=document.createElement('div');
      effects.className='medal-impact-fx';
      effects.setAttribute('aria-hidden','true');
      const wave=document.createElement('i');
      wave.className='medal-impact-wave';
      effects.append(wave);
      if(elite){
        overlay.stopMedalFracture=medalFracture(crest.closest('.subscription-celebration-card'),crest);
        overlay.classList.add('medal-impact');
      }
      overlay.append(effects);
      setTimeout(()=>effects.remove(),1870);
      crest.classList.add('medal-landed');
      prismReflection(crest,elite,mask,260);
      glitter(overlay,elite?23:17,15,elite?'#aff9ff':'#ffdc8e',local);
      window.RDSFX?.feedback?.('medium');
      onLanded?.();
    };
  }

  function energyPackArt(amount){
    var art=new Image();
    art.className='energy-pack-art';
    art.alt='';
    art.src='/assets/energizer_'+amount+'.png';
    return art;
  }
  function energyPurchase(amount){
    var tier=amount>=35?3:amount>=15?2:amount>=6?1:0;
    var pack=[2,6,15,35][tier],duration=reduced?900:2050+tier*220;
    var stage=document.createElement('div'),label=document.createElement('strong'),art=energyPackArt(pack);
    stage.className='energy-delivery';
    stage.setAttribute('aria-hidden','true');
    label.textContent='+'+amount;
    const energyIcon=new Image();
    energyIcon.src='/assets/icon_energy.webp';
    energyIcon.alt='';
    label.append(energyIcon);
    stage.append(art,label);
    document.body.append(stage);
    if(!reduced){
      var entries=['translateY(22px) rotate(-13deg) scale(.72)','perspective(600px) rotateY(75deg) scale(.6)',
        'translateY(-55vh) rotate(18deg)','translateY(-55vh) scale(1.24)'];
      art.animate([
        {opacity:0,transform:entries[tier],easing:'ease-out'},
        {opacity:1,transform:'scale(1.04,.95)',offset:.24,easing:'ease-out'},
        {transform:'translateY(-6%) scale(.98,1.04)',offset:.32},
        {transform:'none',offset:.4},
        {transform:'translateY(-3%) scale(1.05)',offset:.8,easing:'ease-in'},
        {transform:'translateY(-56vh) scale(.16)',opacity:0}
      ],{duration,fill:'both'});
      label.animate([{opacity:0,transform:'translateY(14px)'},{opacity:1,transform:'none'}],{delay:duration*.28,duration:340,fill:'both'});
      stage.animate([{opacity:0},{opacity:1,offset:.12},{opacity:1,offset:.84},{opacity:0}],{duration,fill:'both'});
    }
    setTimeout(function(){stage.remove();},duration);
    if(window.RDSFX?.energyPurchase)RDSFX.energyPurchase(amount);
    else window.RDSFX?.feedback?.('reward');
  }
  var wallets = {};
  var walletArt = {bucks:'/assets/icon_bucks.webp',photos:'/assets/photo_credit_pack_pair.webp'};
  function targetRect(node){
    if(!node||document.hidden||!node.isConnected)return null;
    if(window.frameElement&&!window.frameElement.getClientRects().length)return null;
    var rect=node.getBoundingClientRect();
    return rect.width&&rect.height&&rect.bottom>0&&rect.top<innerHeight&&rect.right>0&&rect.left<innerWidth?rect:null;
  }
  function balance(node,kind,total,prefix,anchor,pack,format){
    if(!node)return;
    total=Number(total)||0;
    var entry=wallets[kind]||(wallets[kind]={total:total,shown:total});
    entry.node=node;entry.anchor=anchor;entry.prefix=prefix;entry.format=format;
    function write(value){
      entry.node.textContent=entry.prefix+value;
      if(entry.format)entry.format(value);
      if(entry.dock)entry.dock.lastChild.textContent=value;
    }
    write(entry.shown);
    if(entry.total===total&&!pack)return;
    var loss=total<entry.total;
    entry.total=total;
    if(entry.cancel)entry.cancel();
    var transient=anchor.closest('#head')&&!['shop','wardrobe','work','spin'].includes(document.body.dataset.section);
    if(loss||(!pack&&!targetRect(anchor)&&!transient)){
      entry.shown=total;write(total);return;
    }
    var amount=pack?pack.amount:total-entry.shown;
    var reduce=matchMedia('(prefers-reduced-motion: reduce)').matches||!Element.prototype.animate;
    if(amount<=0||document.hidden||(!pack&&reduce)){
      entry.shown=total;write(total);return;
    }

    var effect=document.createElement('div'),image=new Image(),label=document.createElement('strong');
    var timers=[],dock=null;
    effect.className='reward-flight'+(pack?' photo-pack-reveal':'');
    effect.dataset.currency=kind;
    effect.setAttribute('aria-hidden','true');
    image.src=pack&&pack.image||walletArt[kind];image.alt='';
    label.textContent='+'+amount;
    var packSize=amount>=48?'large':amount>=20?'medium':'small';
    if(pack)effect.dataset.packSize=packSize;
    if(pack&&pack.caption){
      var caption=document.createElement('small');caption.textContent=pack.caption;
      label.appendChild(caption);
    }
    effect.append(image,label);document.body.appendChild(effect);
    if(pack&&!reduce){
      var packStyles={
        small:{scale:.75,angle:0,hold:750},
        medium:{scale:.48,angle:-18,hold:1030},
        large:{scale:.35,angle:19,hold:1330}
      };
      var style=packStyles[packSize];
      image.animate([{transform:'rotate('+style.angle+'deg) scale('+style.scale+')',opacity:0},
        {transform:'rotate(0deg) scale(1.08)',opacity:1,offset:.72},{transform:'none',opacity:1}],
        {duration:style.hold*.64,easing:'cubic-bezier(.2,.72,.22,1)',fill:'both'});
      if(packSize!=='small')glitter(effect,packSize==='large'?24:12,140,'#b6daff',image.getBoundingClientRect());
    }
    function after(fn,ms){timers.push(setTimeout(fn,ms));}
    entry.cancel=function(){
      timers.forEach(clearTimeout);effect.remove();
      if(dock)dock.remove();
      if(entry.dock===dock)entry.dock=null;
      entry.cancel=null;
    };
    function arrive(target){
      effect.remove();entry.shown=entry.total;write(entry.shown);
      if(!reduce&&target)target.animate([
        {transform:'scale(1)',filter:'brightness(1)'},
        {transform:'scale(1.09)',filter:'brightness(1.3)',offset:.38},
        {transform:'scale(1)',filter:'brightness(1)'}
      ],{duration:285});
      if(dock)after(function(){dock.remove();if(entry.dock===dock)entry.dock=null;entry.cancel=null;},1000);
      else entry.cancel=null;
    }
    function fly(){
      var target=entry.anchor,rect=targetRect(target);
      if(pack||(!rect&&transient)){
        dock=document.createElement('div');dock.className='reward-balance-dock';dock.setAttribute('aria-hidden','true');
        var coin=new Image();dock.dataset.currency=kind;coin.src=walletArt[kind];coin.alt='';
        var count=document.createElement('span');count.textContent=entry.shown;dock.append(coin,count);
        var head=document.getElementById('head');
        if(head&&head.getClientRects().length)dock.style.top=(head.getBoundingClientRect().bottom+(kind==='photos'?45:6))+'px';
        document.body.appendChild(dock);
        target=entry.dock=dock;rect=targetRect(target);
      }
      if(!rect){arrive(null);return;}
      var start=image.getBoundingClientRect();
      var dx=rect.left+rect.width/2-(start.left+start.width/2);
      var dy=rect.top+rect.height/2-(start.top+start.height/2);
      if(pack){
        // Keep the bundle visible through the first arrivals. Last tokens travel over the shop.
        after(function(){effect.classList.add('reward-in-flight');},970);
      }else effect.classList.add('reward-in-flight');
      var particles=pack?({small:5,medium:8,large:12}[packSize]):3;
      var spacing=pack?Math.round(910/(particles-1)):42,initial=entry.shown;
      for(let i=0;i<particles;i++){
        var piece=new Image();piece.className='reward-flight-piece';piece.src=walletArt[kind];piece.alt='';
        piece.style.left=(start.left+start.width/2)+'px';piece.style.top=(start.top+start.height/2)+'px';
        effect.appendChild(piece);
        var spread=(i-(particles-1)/2)*19;
        piece.animate([
          {transform:'translate(-50%,-50%) scale(.8)',opacity:0},
          {transform:'translate(calc(-50% + '+(dx*.27+spread)+'px),calc(-50% + '+(dy*.19+12)+'px)) scale(1)',opacity:1,offset:.22},
          {transform:'translate(calc(-50% + '+dx+'px),calc(-50% + '+dy+'px)) scale(.36)',opacity:.85}
        ],{duration:630,delay:i*spacing,easing:'cubic-bezier(.33,.05,.22,1)',fill:'both'});
        if(pack)after(function(){
          entry.shown=initial+Math.round((total-initial)*(i+1)/particles);
          write(entry.shown);
          dock.animate([{scale:1.09},{scale:1}],{duration:150});
        },630+i*spacing);
      }
      after(function(){arrive(target);},640+(particles-1)*spacing);
    }
    if(pack&&window.RDSFX&&window.RDSFX.feedback)window.RDSFX.feedback('success');
    if(reduce){entry.shown=total;write(total);after(function(){arrive(null);},1000);}
    else after(fly,pack?({small:750,medium:1030,large:1330}[packSize]):370);
  }
  window.RDUI={medal:medal,number:number,balance:balance,purchase:purchase,prepareEnergy:prepareEnergy,energyPurchase:energyPurchase,energyPackArt:energyPackArt};
})();
