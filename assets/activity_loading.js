(function () {
  'use strict';
  let deadline = 0;
  let completed = false;

  function ready() {
    completed = true;
    clearTimeout(deadline);
    document.body.classList.remove('activity-pending');
    document.getElementById('activity-loading').hidden = true;
  }

  function init() {
    if (completed) return;
    deadline = setTimeout(function () {
      const loader = document.getElementById('activity-loading');
      const retry = loader.querySelector('button');
      loader.classList.add('failed');
      loader.querySelector('span').textContent = 'Раздел не загрузился';
      retry.hidden = false;
      retry.onclick = function () { location.reload(); };
    }, 14000);
  }

  function initData(tg) {
    if (tg && tg.initData) return tg.initData;
    try {
      if (parent !== window) return parent.Telegram?.WebApp?.initData || '';
    } catch (error) {}
    return '';
  }

  window.RDActivity = { ready, initData };
  document.addEventListener('DOMContentLoaded', init, { once: true });
})();
