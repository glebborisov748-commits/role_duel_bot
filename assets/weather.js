(function () {
  'use strict';
  var current = null, activeSound = '', unlocked = false;
  var tracks = {}, last = null, spell = null;
  try { spell = JSON.parse(sessionStorage.getItem('rd_weather_spell') || 'null'); } catch(e) {}
  function automatic(place, winter, outside) {
    if (!outside) return 'clear';
    var zone = (place || 'winter') + ':' + !!winter, now = Date.now();
    if (!spell || spell.zone !== zone || !['clear','rain','wind','snow'].includes(spell.mode) || typeof spell.until !== 'number' || spell.until > now + 360000) {
      spell = {zone:zone, mode:winter ? 'snow' : 'clear', until:now + 120000 + Math.random()*120000};
    } else if (now >= spell.until) {
      var options = winter ? ['snow','snow','wind','clear','rain'] : ['clear','rain','rain','wind'];
      options = options.filter(function(mode) { return mode !== spell.mode; });
      spell.mode = options[Math.floor(Math.random()*options.length)];
      spell.until = now + 120000 + Math.random()*180000;
    }
    try { sessionStorage.setItem('rd_weather_spell',JSON.stringify(spell)); } catch(e) {}
    return spell.mode;
  }
  var choices = ['auto', 'snow', 'rain', 'wind', 'clear'];
  var labels = {ru:['По месту','Снег','Дождь','Ветер','Ясно'],en:['Automatic','Snow','Rain','Wind','Clear'],de:['Automatisch','Schnee','Regen','Wind','Klar']};
  function stop() {
    Object.keys(tracks).forEach(function (key) { tracks[key].pause(); });
    activeSound = '';
  }
  function sound(mode, active) {
    var enabled = true;
    try { enabled = localStorage.getItem('rd_sound') !== 'off'; } catch (e) {}
    var key = mode === 'rain' ? 'rainambient' : mode === 'wind' || mode === 'snow' ? 'windambient' : '';
    if (!active || !enabled || !unlocked || document.hidden || !key) { stop(); return; }
    if (activeSound === key) return;
    stop();
    if (!tracks[key]) {
      var audio = new Audio('/assets/audio/' + key + '.wav');
      audio.loop = true; audio.preload = 'none'; audio.volume = key === 'rainambient' ? .12 : .08;
      tracks[key] = audio;
    }
    activeSound = key;
    tracks[key].play().catch(function () { activeSound = ''; });
  }
  function update(state, active) {
    last = {state:state, active:active};
    var host = document.getElementById('view-chat');
    if (!host) return;
    var layer = document.getElementById('weather-layer');
    if (!layer) {
      layer = document.createElement('div'); layer.id = 'weather-layer';
      layer.className = 'weather-layer'; layer.setAttribute('aria-hidden','true'); host.prepend(layer);
      for (var i=0;i<48;i++) {
        var drop=document.createElement('i');
        drop.style.cssText='left:'+(Math.random()*110-5)+'%;top:'+(Math.random()*110-10)+'%;--drop-time:'+(0.55+Math.random()*.5)+'s;animation-delay:-'+(Math.random()*2)+'s;opacity:'+(0.2+Math.random()*.45);
        layer.appendChild(drop);
      }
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
    current = selected;
    if (current === 'auto') current = automatic(place, !!state.winter, outside);
    host.dataset.weather = current;
    host.dataset.weatherAuto = String(selected === 'auto');
    layer.classList.toggle('weather-own-snow',current === 'snow' && !document.getElementById('chat-snow'));
    layer.dataset.mode = current;
    var lang = (state.settings || {}).lang || 'ru', text = labels[lang] || labels.en;
    button.textContent = text[choices.indexOf(selected)];
    if (selected === 'auto' && outside) button.textContent = text[choices.indexOf(current)] + ' · ' + (lang === 'ru' ? 'авто' : 'auto');
    button.setAttribute('aria-label', (lang === 'ru' ? 'Погода · ' : 'Weather · ') + button.textContent);
    button.hidden = !!state.onboarding;
    sound(current, active && !state.onboarding);
  }
  document.addEventListener('pointerdown', function () { unlocked = true; if (last) update(last.state,last.active); }, {once:true});
  document.addEventListener('visibilitychange', function () { if(document.hidden)stop();else if(last)update(last.state,last.active); });
  setInterval(function () { if(last && last.active && !document.hidden) update(last.state,last.active); }, 15000);
  window.RDWeather = {update:update,stop:stop};
})();
