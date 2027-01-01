(function () {
  'use strict';
  const modes = ['line', 'lift', 'wheel'];
  const preferenceKey = 'rd-mobile-navigation';
  const wideLayout = matchMedia('(min-width: 680px), (hover: hover) and (pointer: fine)');

  function preference() {
    try {
      const saved = localStorage.getItem(preferenceKey);
      if (modes.includes(saved)) return saved;
    } catch (_) {}
    return 'lift';
  }

  function bind(nav, tabs, activate) {
    let current = 0;
    let preferred = preference();
    let tutorial = false;
    let start = null;
    let suppressClickUntil = 0;
    const wrap = index => (index + tabs.length) % tabs.length;
    const buttonAt = index => nav.querySelector('[data-tab="' + tabs[index] + '"]');

    function layout() {
      const desktop = wideLayout.matches;
      const mode = desktop ? 'desktop' : tutorial ? 'line' : preferred;
      nav.dataset.presentation = mode;
      nav.style.setProperty('--tab-index', current);
      tabs.forEach((_, index) => {
        const button = buttonAt(index);
        if (!button) return;
        const half = Math.floor(tabs.length / 2);
        const slot = wrap(index - current + half) - half;
        const concealed = mode === 'wheel' && Math.abs(slot) > 1;
        button.style.setProperty('--wheel-position', slot);
        button.classList.toggle('outside-wheel', concealed);
        if (concealed) {
          button.tabIndex = -1;
          button.setAttribute('aria-hidden', 'true');
        } else {
          button.removeAttribute('tabindex');
          button.removeAttribute('aria-hidden');
        }
      });
    }

    function move(offset, focus) {
      activate(tabs[wrap(current + offset)]);
      if (focus) buttonAt(current)?.focus({preventScroll: true});
    }

    nav.addEventListener('pointerdown', event => {
      suppressClickUntil = 0;
      if (nav.dataset.presentation !== 'wheel' || !event.isPrimary || event.pointerType === 'mouse') return;
      start = {id: event.pointerId, x: event.clientX, y: event.clientY};
    });
    nav.addEventListener('pointerup', event => {
      if (start?.id !== event.pointerId) return;
      const dx = event.clientX - start.x;
      const dy = event.clientY - start.y;
      start = null;
      if (nav.dataset.presentation !== 'wheel' || Math.abs(dx) < 32 || Math.abs(dx) < 1.3 * Math.abs(dy)) return;
      suppressClickUntil = performance.now() + 350;
      move(dx < 0 ? 1 : -1, false);
    });
    nav.addEventListener('pointercancel', () => { start = null; });
    nav.addEventListener('click', event => {
      if (event.detail && performance.now() < suppressClickUntil) {
        event.preventDefault();
        event.stopImmediatePropagation();
        suppressClickUntil = 0;
      }
    }, true);
    nav.addEventListener('keydown', event => {
      const target = event.target.closest('button[data-tab]');
      if (!target || !['ArrowLeft','ArrowRight','Home','End'].includes(event.key)) return;
      event.preventDefault();
      const focusIndex = tabs.indexOf(target.dataset.tab);
      if (nav.dataset.presentation === 'wheel') {
        const offset = event.key === 'Home' ? -current : event.key === 'End' ? tabs.length - 1 - current :
          event.key === 'ArrowLeft' ? -1 : 1;
        move(offset, true);
      } else {
        const index = event.key === 'Home' ? 0 : event.key === 'End' ? tabs.length - 1 :
          wrap(focusIndex + (event.key === 'ArrowLeft' ? -1 : 1));
        buttonAt(index)?.focus({preventScroll: true});
      }
    });
    wideLayout.addEventListener('change', layout);

    return {
      update(key) {
        current = Math.max(0, tabs.indexOf(key));
        layout();
      },
      prefer(mode) {
        if (!modes.includes(mode)) return;
        preferred = mode;
        try { localStorage.setItem(preferenceKey, mode); } catch (_) {}
        layout();
      },
      preference() { return preferred; },
      tutorial(open) {
        tutorial = open;
        layout();
      }
    };
  }

  window.RDBottomNavigation = {bind};
})();
