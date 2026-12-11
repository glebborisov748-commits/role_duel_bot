(function () {
  'use strict';
  var current = null, activeSound = '', unlocked = false;
  var tracks = {}, last = null, spell = null, stormTimer = null, thunderTimer = null, flashTimer = null;
  var messages = new Map(), tickAt = null, observed = null;
  var motion = window.matchMedia('(prefers-reduced-motion: reduce)');
  var choices = ['auto', 'snow', 'rain', 'storm', 'wind', 'fog', 'clear'];
  var labels = {ru:['По месту','Снег','Дождь','Гроза','Ветер','Туман','Ясно'],en:['Automatic','Snow','Rain','Thunderstorm','Wind','Fog','Clear'],de:['Automatisch','Schnee','Regen','Gewitter','Wind','Nebel','Klar']};
  try { spell = JSON.parse(sessionStorage.getItem('rd_weather_spell') || 'null'); } catch(e) {}
  function automatic(place, winter, outside) {
    if (!outside) return 'clear';
    var zone = (place || 'winter') + ':' + !!winter, now = Date.now();
    if (!spell || spell.zone !== zone || choices.indexOf(spell.mode)<1 || typeof spell.until !== 'number' || spell.until > now + 360000) {
      spell = {zone:zone, mode:winter ? 'snow' : 'clear', until:now + 120000 + Math.random()*120000};
    } else if (now >= spell.until) {
      var options = winter ? ['snow','snow','wind','clear','fog','storm','rain'] : ['clear','rain','rain','wind','fog','storm','rain'];
      options = options.filter(function(mode) { return mode !== spell.mode; });
      spell.mode = options[Math.floor(Math.random()*options.length)];
      spell.until = now + 120000 + Math.random()*180000;
    }
    try { sessionStorage.setItem('rd_weather_spell',JSON.stringify(spell)); } catch(e) {}
    return spell.mode;
  }
  function soundEnabled() {
    try { return localStorage.getItem('rd_sound') !== 'off'; } catch(e) { return true; }
  }
  function visible() { return last && last.active && !last.state.onboarding && !document.hidden; }
  function stop() {
    Object.keys(tracks).forEach(function (key) { tracks[key].pause(); });
    activeSound = '';
  }
  function track(key, loop, volume) {
    if (!tracks[key]) {
      var audio = new Audio('/assets/audio/' + key + '.wav');
      audio.loop = loop; audio.preload = 'none'; audio.volume = volume;
      tracks[key] = audio;
    }
    return tracks[key];
  }
  function sound(mode) {
    var key = mode === 'rain' || mode === 'storm' ? 'rainambient' : mode === 'wind' || mode === 'snow' ? 'windambient' : '';
    if (!visible() || !soundEnabled() || !unlocked || !key) { stop(); return; }
    if (activeSound === key) return;
    stop(); activeSound = key;
    track(key,true,key === 'rainambient' ? .12 : .08).play().catch(function () { activeSound = ''; });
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
        if(current==='storm' && visible() && unlocked && soundEnabled()){
          var audio=track('thunder',false,.14);audio.currentTime=0;audio.play().catch(function(){});
        }
      },1200+Math.random()*1600);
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
    var snowy=current==='snow', rainy=current==='rain'||current==='storm';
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
    var layer = document.getElementById('weather-layer');
    if (!layer) {
      layer = document.createElement('div'); layer.id = 'weather-layer';
      layer.className = 'weather-layer'; layer.setAttribute('aria-hidden','true'); host.prepend(layer);
      for (var i=0;i<48;i++) {
        var drop=document.createElement('i');
        drop.style.cssText='left:'+(Math.random()*110-5)+'%;top:'+(Math.random()*110-10)+'%;--drop-time:'+(0.55+Math.random()*.5)+'s;animation-delay:-'+(Math.random()*2)+'s;opacity:'+(0.2+Math.random()*.45);
        layer.appendChild(drop);
      }
      var bolt=document.createElement('span');bolt.className='weather-lightning';layer.appendChild(bolt);
    }
    var button = document.getElementById('weather-switch');
    if (!button) {
      button = document.createElement('button'); button.id = 'weather-switch'; button.type = 'button';
      button.onclick = function () {
        var selected = 'auto'; try { selected = localStorage.getItem('rd_weather') || 'auto'; } catch(e) {}
        var next = choices[(choices.indexOf(selected)+1)%choices.length];
        try { localStorage.setItem('rd_weather', next); } catch(e) {}
        update(last.state, last.active);
      };
      host.appendChild(button);
    }
    var selected = 'auto'; try { selected = localStorage.getItem('rd_weather') || 'auto'; } catch(e) {}
    if (!choices.includes(selected)) selected = 'auto';
    var place = (state.conversation || {}).location;
    var outside = ['street','park','forest','rooftop','beach','paris'].includes(place);
    current = selected==='auto'?automatic(place,!!state.winter,outside):selected;
    host.dataset.weather = current;
    host.dataset.weatherAuto = String(selected === 'auto');
    layer.classList.toggle('weather-own-snow',current === 'snow' && !document.getElementById('chat-snow'));
    layer.dataset.mode = current;
    var lang = (state.settings || {}).lang || 'ru', text = labels[lang] || labels.en;
    button.textContent = text[choices.indexOf(selected)];
    if (selected === 'auto' && outside) button.textContent = text[choices.indexOf(current)] + ' · ' + (lang === 'ru' ? 'авто' : 'auto');
    button.setAttribute('aria-label', (lang === 'ru' ? 'Погода · ' : 'Weather · ') + button.textContent);
    button.hidden = !!state.onboarding;
    messageEffects(0);tickAt=performance.now();
    sound(current);scheduleStorm();
  }
  document.addEventListener('pointerdown', function () { unlocked = true; if (last) update(last.state,last.active); }, {once:true});
  document.addEventListener('visibilitychange', function () {
    tickAt=null;
    if(document.hidden){stop();haltStorm();}else if(last)update(last.state,last.active);
  });
  if(motion.addEventListener)motion.addEventListener('change',scheduleStorm);
  setInterval(tick,1000);
  setInterval(function () { if(visible()) update(last.state,last.active); },15000);
  window.RDWeather = {update:update,stop:function(){stop();haltStorm();}};
})();
