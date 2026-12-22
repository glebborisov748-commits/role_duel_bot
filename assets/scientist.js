(function () {
  const byId = (id) => document.getElementById('lab-' + id);
  const labels = {
    ru: ['Учёный','Лаборатория','Выбери колбу, затем перелей верхний цвет в пустую колбу или на такой же цвет.','Ходы','баксов','Уровень готов','Все уровни пройдены','Отменить ход','Сначала','Следующий уровень','Нельзя перелить сюда','Не удалось загрузить. Повторить','Колба','пусто','Награда','Уровень'],
    en: ['Scientist','Laboratory','Choose a flask, then pour its top color into an empty flask or onto the same color.','Moves','bucks','Level complete','All levels complete','Undo','Restart','Next level','Cannot pour here','Could not load. Retry','Flask','empty','Reward','Level'],
    de: ['Forscher','Labor','Wähle einen Kolben. Gieße die oberste Farbe in einen leeren Kolben oder auf dieselbe Farbe.','Züge','Bucks','Level geschafft','Alle Level geschafft','Rückgängig','Neustart','Nächstes Level','Hier passt die Farbe nicht','Laden fehlgeschlagen. Erneut versuchen','Kolben','leer','Belohnung','Level']
  };
  const colors = ['#cf86ff','#65ddff','#ffc077','#84efac','#ff89a4','#9e9bff','#f2ea7d','#65e7d0'];
  const details = {
    ru: {
      complete: n => `Уровень ${n} пройден`,
      sediment: 'Сними верхние слои, чтобы узнать цвет серой жидкости.',
      lock: 'Замок откроется после указанного числа переливаний.',
      locked: n => `закрыта, осталось переливаний: ${n}`,
      saving: 'Сохраняю ход…', refresh: 'Обновить поле', connection: 'Связь прервалась. Обнови поле.',
      work_scope_changed: 'Режим работы изменился. Поле обновлено.',
      work_closed: 'Лаборатория временно закрыта.',
      stale: 'Поле обновлено. Повтори ход.',
      save_failed: 'Ход не сохранён. Повтори его.',
      auth: 'Открой лабораторию снова через бота.',
      color: ['фиолетовый','голубой','янтарный','зелёный','розовый','синий','жёлтый','бирюзовый','серый осадок']
    },
    en: {
      complete: n => `Level ${n} complete`,
      sediment: 'Uncover the gray layer to reveal its color.',
      lock: 'A lock opens after the indicated number of pours.',
      locked: n => `locked for ${n} more pours`,
      saving: 'Saving your move…', refresh: 'Refresh board', connection: 'Connection lost. Refresh the board.',
      work_scope_changed: 'Work mode changed. The board was refreshed.',
      work_closed: 'The laboratory is temporarily closed.',
      stale: 'The board was refreshed. Try the move again.',
      save_failed: 'The move was not saved. Try again.',
      auth: 'Reopen the laboratory from the bot.',
      color: ['purple','light blue','amber','green','pink','blue','yellow','teal','gray sediment']
    },
    de: {
      complete: n => `Level ${n} geschafft`,
      sediment: 'Lege die graue Schicht frei, um ihre Farbe zu sehen.',
      lock: 'Das Schloss öffnet sich nach der angezeigten Zahl an Zügen.',
      locked: n => `noch ${n} Züge gesperrt`,
      saving: 'Zug wird gespeichert…', refresh: 'Spielfeld aktualisieren', connection: 'Verbindung unterbrochen. Aktualisiere das Spielfeld.',
      work_scope_changed: 'Der Arbeitsmodus hat sich geändert. Das Spielfeld wurde aktualisiert.',
      work_closed: 'Das Labor ist vorübergehend geschlossen.',
      stale: 'Spielfeld aktualisiert. Versuche den Zug erneut.',
      save_failed: 'Der Zug wurde nicht gespeichert. Versuche es erneut.',
      auth: 'Öffne das Labor erneut über den Bot.',
      color: ['violett','hellblau','bernsteinfarben','grün','rosa','blau','gelb','türkis','grauer Bodensatz']
    }
  };
  let lang = 'ru', state, bucks = 0, scope = 'live', available = true, needsRefresh = false;
  let selected = null, busy = false, booted = false, renderedBoard = '';
  let tipLevel = null, tip = '';
  const word = index => (labels[lang] || labels.en)[index];
  const localized = () => details[lang] || details.en;
  function button(text, callback) {
    const node = document.createElement('button');
    node.type = 'button';
    node.textContent = text;
    node.onclick = callback;
    return node;
  }
  function feedback(kind) {
    try { window.RDSFX?.feedback?.(kind); } catch (_) {}
  }
  function show(message) { byId('status').textContent = message; }
  function validBoard(data) {
    return Number.isInteger(data?.state?.revision) && Number.isInteger(data.state.level) &&
      Array.isArray(data.state.board) && data.state.board.every(Array.isArray);
  }
  async function request(action, fields = {}) {
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 5000);
    try {
      const response = await fetch('/api/work/scientist', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'X-Telegram-Init-Data': window.Telegram?.WebApp?.initData || '',
          'X-Work-Mode': scope
        },
        signal: controller.signal,
        body: JSON.stringify({action, revision: state?.revision, ...fields})
      });
      if (response.status >= 500) throw new Error('Lab request failed');
      return await response.json();
    } finally {
      clearTimeout(timeout);
    }
  }
  function receive(data) {
    if (!validBoard(data)) return false;
    lang = data.lang || lang;
    scope = data.scope === 'sandbox' ? 'sandbox' : 'live';
    available = data.available !== false;
    needsRefresh = false;
    if (Number.isFinite(data.bucks)) bucks = data.bucks;
    state = data.state;
    selected = null;
    render(state);
    return true;
  }
  function showRefresh(message=localized().connection) {
    needsRefresh = true;
    if (state) render(state);
    const wording = localized();
    show(message + ' ');
    byId('status').appendChild(button(wording.refresh, () => send('state')));
  }
  async function send(action, fields = {}, preview) {
    if (busy || (needsRefresh && action !== 'state')) return;
    busy = true;
    byId('board').setAttribute('aria-busy','true');
    show('');
    const previousRevision = state?.revision;
    const previousScope = scope;
    const saving = setTimeout(() => show(localized().saving), 350);
    try {
      if (preview) render(preview.view, preview);
      const delay = preview && !matchMedia('(prefers-reduced-motion: reduce)').matches ? 560 : 0;
      const [data] = await Promise.all([request(action, fields), new Promise(resolve => setTimeout(resolve, delay))]);
      clearTimeout(saving);
      show('');
      if (!receive(data)) {
        if (!data.error) throw new Error('Missing lab board');
        if (state) render(state);
        showRefresh(localized()[data.error] || data.message || word(11));
        return;
      }
      if (!data.ok) {
        if (data.error !== 'blocked') show(localized()[data.error] || data.message || word(11));
        return;
      }
      if (action === 'pour' && state.done) {
        byId('result').focus({preventScroll: true});
        if (data.awarded) feedback('reward');
      } else if (action === 'pour' || action === 'undo') {
        feedback('select');
      }
    } catch (_) {
      clearTimeout(saving);
      // A connection can drop after the server has already saved the move.
      // Reload the board without replaying that move or paying the reward again.
      if (action !== 'state') {
        show(localized().saving);
        const refreshed = await request('state').catch(() => null);
        if (receive(refreshed)) {
          if (!refreshed.ok) show(localized()[refreshed.error] || refreshed.message || word(11));
          else if (scope !== previousScope) show(localized().work_scope_changed);
          else show(state.revision === previousRevision ? localized().save_failed : '');
          return;
        }
      }
      showRefresh();
    } finally {
      busy = false;
      byId('board').removeAttribute('aria-busy');
    }
  }

  function predictPour(source, target) {
    const from = state.board[source], to = state.board[target], color = from[from.length - 1];
    let count = 0;
    while (count < 4 - to.length && count < from.length && from[from.length - count - 1] === color) count++;
    const board = state.board.slice();
    board[source] = from.slice(0, -count);
    const reveal = board[source].length === 1 && board[source][0] === state.sediment;
    if (reveal) board[source][0] = state.hidden_colors[source];
    board[target] = to.concat(from.slice(-count));
    const moves = state.moves + 1;
    const locks = Object.fromEntries(Object.entries(state.locks || {})
      .filter(([, left]) => left > 1).map(([index, left]) => [index, left - 1]));
    return {source,target,count,reveal,color,view:{...state,board,moves,locks,last:[source,target]}};
  }

  function render(view, preview) {
    document.documentElement.lang = lang;
    byId('back').textContent = {ru:'‹ Развлечения',en:'‹ Activities',de:'‹ Aktivitäten'}[lang] || '‹ Activities';
    byId('title').textContent = word(0);
    byId('kicker').textContent = word(1);
    byId('help').textContent = word(2);
    const text = details[lang] || details.en;
    byId('play').hidden = view.done;
    byId('finish').hidden = !view.done;
    byId('result').textContent = view.done ? text.complete(view.level + 1) : '';
    const reward = byId('reward');
    reward.hidden = !view.done || !(view.awarded > 0);
    reward.textContent = (lang === 'ru' ? 'Получено · ' : lang === 'de' ? 'Erhalten · ' : 'Received · ') + '+' + (view.awarded || 0) + ' ' + word(4);
    byId('next').textContent = word(9);
    byId('next').hidden = !view.done || view.level + 1 >= view.total;
    byId('next').disabled = !available || needsRefresh;
    if (view.done) return;

    byId('level').textContent = word(15) + ' ' + (view.level + 1);
    byId('moves').textContent = word(3) + ' · ' + view.moves;
    byId('wallet').textContent = bucks + ' ' + word(4);
    byId('undo').textContent = word(7);
    byId('undo').disabled = !view.can_undo || !available || needsRefresh;
    byId('reset').textContent = word(8);
    byId('reset').disabled = !available || needsRefresh;
    const locks = view.locks || {};
    const sediment = view.sediment ?? 8;
    if (tipLevel !== view.level) {
      tipLevel = view.level;
      tip = [
        view.board.some(tube => tube[0] === sediment) && text.sediment,
        Object.keys(locks).length > 0 && text.lock
      ].filter(Boolean).join(' ');
    }
    byId('mechanic').textContent = tip;
    byId('mechanic').hidden = !tip;

    const board = byId('board');
    board.setAttribute('aria-label', word(12));
    const signature = JSON.stringify([lang,view.board,locks]);
    if (signature === renderedBoard) {
      for (const node of board.children) node.setAttribute('aria-pressed', 'false');
      return;
    }
    renderedBoard = signature;
    board.replaceChildren();
    function selectFlask(index) {
      selected = index;
      [...board.children].forEach((item, i) => item.setAttribute('aria-pressed', String(i === selected)));
    }
    view.board.forEach((tube, index) => {
      const top = tube[tube.length - 1];
      const lockedFor = locks[index] || 0;
      const node = button('', () => {
        if (busy || state.done || !available || needsRefresh) return;
        if (selected === null) {
          if (!lockedFor && tube.length && top !== sediment) {
            show('');
            selectFlask(index);
            feedback('select');
          }
          return;
        }
        const source = selected;
        const from = state.board[source];
        const color = from[from.length - 1];
        selectFlask(null);
        if (source === index) return;
        if (lockedFor || tube.length === 4 || (tube.length && top !== sediment && top !== color)) {
          show(lockedFor ? text.locked(lockedFor) : word(10));
          return;
        }

        send('pour', {source, target: index}, predictPour(source, index));
      });
      node.className = 'lab-tube';
      node.setAttribute('aria-pressed', 'false');
      const pure = tube.length === 4 && tube.slice(tube[0] === sediment ? 1 : 0).every(color => color === top);
      node.classList.toggle('lab-pure', pure);
      node.classList.toggle('lab-locked', !!lockedFor);
      node.classList.toggle('lab-received', index === preview?.target);
      node.classList.toggle('lab-poured', index === preview?.source);
      const contents = tube.map(color => text.color[color]).join(', ') || word(13);
      node.setAttribute('aria-label', word(12) + ' ' + (index + 1) + ', ' + contents +
        (lockedFor ? ', ' + text.locked(lockedFor) : ''));
      const liquid = document.createElement('span');
      liquid.className = 'lab-liquid';
      liquid.setAttribute('aria-hidden','true');
      for (let bottom = 0; bottom < tube.length;) {
        const color = tube[bottom];
        let top = bottom + 1;
        while (top < tube.length && tube[top] === color) top++;
        const layer = document.createElement('span');
        layer.className = color === sediment ? 'lab-layer lab-sediment' : 'lab-layer';
        layer.style.setProperty('--liquid', color === sediment ? '#768093' : colors[color]);
        layer.style.bottom = bottom * 25 + '%';
        layer.style.height = (top - bottom) * 25 + '%';
        layer.classList.toggle('lab-bottom', bottom === 0);
        layer.classList.toggle('lab-surface', top === tube.length);
        if (index === preview?.target && top === tube.length) {
          const previousHeight = Math.max(0, top - bottom - preview.count);
          layer.style.setProperty('--start-fill', previousHeight * 25 + '%');
          layer.classList.add('lab-layer-arrival');
        }
        if (preview?.reveal && index === preview.source) layer.classList.add('lab-uncover');
        liquid.append(layer);
        bottom = top;
      }
      const scale = document.createElement('span');
      scale.className = 'lab-scale';
      scale.setAttribute('aria-hidden','true');
      for (let step = 1; step <= 4; step++) {
        const tick = document.createElement('span');
        tick.style.bottom = step * 25 + '%';
        tick.textContent = step;
        scale.append(tick);
      }
      node.append(liquid,scale);
      if (lockedFor) {
        const lock = document.createElement('span');
        lock.className = 'lab-lock';
        lock.textContent = '🔒 ' + lockedFor;
        lock.setAttribute('aria-hidden','true');
        node.append(lock);
      }
      board.append(node);
    });
    if (preview && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
      const a = board.children[preview.source].getBoundingClientRect();
      const b = board.children[preview.target].getBoundingClientRect();
      const ns = 'http://www.w3.org/2000/svg';
      const svg = document.createElementNS(ns,'svg'), path = document.createElementNS(ns,'path');
      svg.setAttribute('class','lab-stream');
      svg.setAttribute('aria-hidden','true');
      const x = a.left+a.width/2, y = b.left+b.width/2;
      const bend = Math.abs(x-y)<20 ? 50 : 0;
      path.setAttribute('d', 'M '+x+' '+a.top+' C '+(x+bend)+' '+(a.top-42)+' '+(y+bend)+' '+(b.top-42)+' '+y+' '+(b.top+5));
      path.setAttribute('stroke',colors[preview.color]);
      path.setAttribute('pathLength','1');
      svg.append(path);
      document.body.append(svg);
      setTimeout(()=>svg.remove(),560);
    }
  }

  function boot() {
    if (booted) return;
    booted = true;
    byId('back').onclick = (event) => {
      if (window.parent === window) return;
      event.preventDefault();
      window.parent.postMessage({type:'rd-work-back'}, location.origin);
    };
    byId('undo').onclick = () => send('undo');
    byId('reset').onclick = () => send('restart');
    byId('next').onclick = () => send('level',{level:state.level+1});
    send('state');
    document.addEventListener('visibilitychange',()=>{
      if(!document.hidden&&needsRefresh&&!busy)send('state');
    });
  }
  window.__tgTryBoot = boot;
  if (window.__tgSdkSettled) boot();
  setTimeout(boot, 3000);
})();
