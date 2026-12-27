(function () {
  'use strict';
  var current = null, activeSound = '', unlocked = false;
  var tracks = {}, last = null, stormTimer = null, thunderTimer = null, flashTimer = null;
  var messages = new Map(), tickAt = null, observed = null;
  var motion = window.matchMedia('(prefers-reduced-motion: reduce)');
  function backgroundEnabled() {
    try { return localStorage.getItem('rd_ambience') === 'on'; } catch(e) { return false; }
  }
  function visible() { return last && last.active && !last.state.onboarding && !document.hidden; }
  function stop() {
    Object.keys(tracks).forEach(function (key) { tracks[key].pause(); });
    activeSound = '';
  }
  function track(key, loop, volume) {
    try { if(navigator.audioSession)navigator.audioSession.type='ambient'; } catch(e) {}
    if (!tracks[key]) {
      var audio = new Audio('/assets/audio/' + key + '.wav');
      audio.loop = loop; audio.preload = 'none'; audio.volume = volume;
      tracks[key] = audio;
    }
    return tracks[key];
  }
  function sound(mode) {
    var key = mode === 'storm' ? 'stormsoft' : mode === 'rain' ? 'rainsoft' : mode === 'snow' ? 'snowambient' : mode === 'wind' ? 'windambient' : '';
    if (!visible() || !backgroundEnabled() || !unlocked || !key) { stop(); return; }
    if (activeSound === key && !tracks[key].paused) return;
    stop(); activeSound = key;
    track(key,true,{rainsoft:.63,stormsoft:.56,windambient:.62,snowambient:.55}[key]).play().catch(function () { activeSound = ''; });
  }
  function haltStorm() {
    clearTimeout(stormTimer);clearTimeout(thunderTimer);clearTimeout(flashTimer);
    stormTimer = thunderTimer = flashTimer = null;
    var layer=document.getElementById('weather-layer');if(layer)layer.classList.remove('lightning-flash');
    if(tracks.thunder)tracks.thunder.pause();
  }
  function scheduleStorm() {
    if(current !== 'storm' || !visible() || motion.matches){haltStorm();return;}
    if(stormTimer!==null)return;
    stormTimer=setTimeout(function(){
      stormTimer=null;
      if(current !== 'storm' || !visible() || motion.matches)return;
      var layer=document.getElementById('weather-layer');
      if(layer){
        layer.style.setProperty('--bolt-x',(12+Math.random()*65)+'%');
        layer.classList.remove('lightning-flash');void layer.offsetWidth;layer.classList.add('lightning-flash');
        flashTimer=setTimeout(function(){layer.classList.remove('lightning-flash');flashTimer=null;},1100);
      }
      thunderTimer=setTimeout(function(){
        thunderTimer=null;
        if(current==='storm' && visible() && unlocked && backgroundEnabled()){
          var audio=track('thunder',false,.24);audio.currentTime=.85;audio.play().catch(function(){});
        }
      },200+Math.random()*250);
      scheduleStorm();
    },18000+Math.random()*26000);
  }
  // Each message starts dry/empty. Re-rendering a cached message preserves its layer.
  // Layers grow only while the chat is visible, without model or server calls.
  function messageEffects(dt) {
    var box=document.getElementById('msgs');if(!box)return;
    if(observed!==box){
      observed=box;
      new MutationObserver(function(){messageEffects(0);}).observe(box,{childList:true,subtree:true});
    }
    var outdoors=last?.state.conversation?.outdoors && last.state.conversation.mode==='meeting';
    var snowy=outdoors && current==='snow', rainy=outdoors && (current==='rain'||current==='storm');
    if(!snowy)messages.forEach(function(value){value.snow=0;});
    box.querySelectorAll('.row .bw').forEach(function(wrap){
      var bubble=wrap.querySelector(':scope > .bub:not(.typing-bub)');
      if(!bubble || bubble.querySelector('img'))return;
      var row=wrap.closest('.row'),key=row.dataset.renderKey||row;
      try { var m=JSON.parse(row.dataset.renderKey)[0];if(m.id)key=m.role+':'+m.id; } catch(e) {}
      var value=messages.get(key),fresh=!value;
      if(fresh){value={snow:0,wet:0};messages.set(key,value);}
      var elapsed=fresh?0:dt;
      value.snow=snowy?Math.min(1,value.snow+elapsed/90000):0;
      value.wet=Math.max(0,Math.min(1,value.wet+(rainy?elapsed/18000:-elapsed/24000)));
      wrap.style.setProperty('--snow-level',value.snow.toFixed(4));
      wrap.style.setProperty('--wet-level',value.wet.toFixed(4));
    });
    while(messages.size>256)messages.delete(messages.keys().next().value);
  }
  function tick() {
    var now=performance.now(),dt=tickAt===null?0:Math.min(2000,Math.max(0,now-tickAt));tickAt=now;
    if(!visible()){tickAt=null;return;}
    messageEffects(dt);
  }
  function update(state, active) {
    last = {state:state, active:active};
    var host = document.getElementById('view-chat');if (!host) return;
    var root = document.getElementById('root') || host;
    var layer = document.getElementById('weather-layer');
    if (!layer) {
      layer = document.createElement('div'); layer.id = 'weather-layer';
      layer.className = 'weather-layer'; layer.setAttribute('aria-hidden','true'); (document.getElementById('msgs')?.parentElement || host).prepend(layer);
      for (var i=0;i<96;i++) {
        var drop=document.createElement('i');
        drop.style.cssText='left:'+(Math.random()*110-5)+'%;top:-36px;--drop-time:'+(0.78+Math.random()*.55)+'s;animation-delay:-'+(Math.random()*2)+'s;opacity:'+(0.2+Math.random()*.45);
        layer.appendChild(drop);
      }
      var bolt=document.createElement('span');bolt.className='weather-lightning';layer.appendChild(bolt);
    }
    var button = document.getElementById('ambience-toggle');
    if (!button) {
      button = document.createElement('button'); button.id = 'ambience-toggle'; button.type = 'button';
      button.onclick = function () {
        try { localStorage.setItem('rd_ambience', backgroundEnabled() ? 'off' : 'on'); } catch(e) {}
        update(last.state, last.active);
      };
      host.appendChild(button);
    }
    var conversation=state.conversation||{};
    var controlHost=conversation.mode==='meeting'?document.querySelector('#head .chips'):host;
    if(controlHost&&button.parentNode!==controlHost)controlHost.appendChild(button);
    current=window.RDChatAtmosphere?.weatherFor(state) || (conversation.mode==='meeting' ? conversation.weather||'clear' : 'clear');
    host.dataset.weather=current;
    root.dataset.weather=current;
    layer.hidden=!active||!!state.onboarding;
    host.dataset.seasonSnow=String(current==='snow' && !!state.winter);
    layer.classList.toggle('weather-own-snow',current==='snow' && !document.getElementById('chat-snow'));
    var lang=(state.settings||{}).lang||'ru';
    var label={ru:'Фоновые звуки',en:'Ambient audio',de:'Hintergrundgeräusche'}[lang];
    button.textContent=backgroundEnabled()?'♪':'♪̸';
    button.title=label;
    button.setAttribute('aria-label',label);
    button.setAttribute('aria-pressed',String(backgroundEnabled()));
    button.hidden=!active||!!state.onboarding||!conversation.weather;
    messageEffects(0);tickAt=performance.now();
    sound(conversation.mode==='meeting'?current:'clear');scheduleStorm();
  }
  function resumeWeather(){
    unlocked=true;
    if(last)sound(last.state.conversation?.mode==='meeting'?current:'clear');
  }
  ['pointerdown','touchend','click'].forEach(function(event){
    document.addEventListener(event,resumeWeather,{capture:true,passive:true});
  });
  document.addEventListener('visibilitychange', function () {
    tickAt=null;
    if(document.hidden){stop();haltStorm();}else if(last)update(last.state,last.active);
  });
  if(motion.addEventListener)motion.addEventListener('change',scheduleStorm);
  setInterval(tick,1000);
  setInterval(function () { if(visible()) update(last.state,last.active); },15000);
  window.RDWeather = {update:update,stop:function(){stop();haltStorm();}};
})();
