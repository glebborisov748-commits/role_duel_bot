(function () {
  'use strict';

  const key = 'rd_chat_atmosphere_v1';
  const defaults = { locationArt: true, winterDecor: true, weather: 'auto' };
  const supportedWeather = new Set(['auto', 'off', 'snow', 'rain']);
  let preferences = { ...defaults };
  try {
    const saved = JSON.parse(localStorage.getItem(key) || '{}') || {};
    preferences = {
      locationArt: typeof saved.locationArt === 'boolean' ? saved.locationArt : defaults.locationArt,
      winterDecor: typeof saved.winterDecor === 'boolean' ? saved.winterDecor : defaults.winterDecor,
      weather: supportedWeather.has(saved.weather) ? saved.weather : defaults.weather,
    };
  } catch (error) {
    // Default settings also work in webviews with storage disabled.
  }

  function get() {
    return { ...preferences };
  }

  function update(patch) {
    preferences = { ...preferences, ...patch };
    try { localStorage.setItem(key, JSON.stringify(preferences)); } catch (error) {}
  }

  function apply(state) {
    document.body.classList.toggle('rd-winter-decor', Boolean(state.winter && preferences.winterDecor));
    prepareComposer(state);
  }

  function locationImage(state) {
    const conversation = state.conversation;
    if (!preferences.locationArt || state.journey?.active || conversation?.mode !== 'meeting') return null;
    if (state.winter && preferences.winterDecor && conversation.location === 'cafe') {
      return '/assets/meeting_cafe_winter.webp';
    }
    const weather = sceneWeather(state);
    if (conversation.location === 'park') {
      if (weather === 'rain' || weather === 'storm') return '/assets/meeting_park_rain.webp';
      if (weather === 'snow') return '/assets/meeting_park_snow.webp';
    }
    const source = conversation.background;
    return /^\/assets\/location_[a-z]+\.webp$/.test(source || '') ? source : null;
  }

  function weatherFor(state) {
    const conversation = state.conversation || {};
    if (preferences.weather === 'off' || (conversation.mode === 'meeting' && !conversation.outdoors)) return 'clear';
    if (preferences.weather !== 'auto') return preferences.weather;
    if (state.journey?.active) return 'clear';
    if (conversation.mode === 'meeting') return conversation.weather || 'clear';
    return state.winter ? 'snow' : 'clear';
  }

  function sceneWeather(state) {
    if (!state.conversation?.outdoors || state.conversation.mode !== 'meeting' || state.journey?.active) return 'clear';
    return weatherFor(state);
  }

  function prepareComposer(state) {
    const composer = document.getElementById('composer');
    const input = document.getElementById('input');
    if (!composer || !input) return;
    const winter = Boolean(state.winter && preferences.winterDecor && preferences.weather !== 'off' && preferences.weather !== 'rain');
    let cap = composer.querySelector('.rd-composer-snow');
    if (winter && !cap) {
      cap = document.createElement('span');
      cap.className = 'rd-composer-snow';
      cap.setAttribute('aria-hidden','true');
      composer.append(cap);
    } else if (!winter) {
      cap?.remove();
    }
    if (input.dataset.rdSnowBound) return;
    input.dataset.rdSnowBound = 'true';
    function shed() {
      if (!composer.querySelector('.rd-composer-snow') || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
      composer.classList.add('snow-spent');
      composer.querySelectorAll('.rd-snow-flake').forEach(flake => flake.remove());
      const particles = document.createDocumentFragment();
      for (let index = 0; index < 26; index++) {
        const flake = document.createElement('i');
        flake.className = 'rd-snow-flake';
        flake.setAttribute('aria-hidden','true');
        flake.style.setProperty('--flake-x', (2 + (index + Math.random()) * 96 / 26) + '%');
        flake.style.setProperty('--flake-fall', (30 + Math.random() * 47) + 'px');
        flake.style.setProperty('--flake-size', (2 + Math.random() * 3) + 'px');
        flake.style.setProperty('--flake-delay', (320 + Math.random() * 220) + 'ms');
        flake.style.setProperty('--flake-drift', (Math.random() * 38 - 19) + 'px');
        flake.addEventListener('animationend', () => flake.remove(), { once:true });
        particles.append(flake);
      }
      composer.append(particles);
    }
    input.addEventListener('focus',shed);
    input.addEventListener('input',()=>{
      if(input.value && !composer.classList.contains('snow-spent')) shed();
    });
    input.addEventListener('blur',refill);
  }

  function refill() {
    document.getElementById('composer')?.classList.remove('snow-spent');
  }

  window.RDChatAtmosphere = { refill, get, update, apply, locationImage, weatherFor, sceneWeather };
})();
