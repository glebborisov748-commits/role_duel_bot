(function () {
  const byId = (id) => document.getElementById('lab-' + id);
  const labels = {
    ru: ['Учёный','Лаборатория','Выбери колбу, затем перелей верхний цвет в пустую колбу или на такой же цвет.','Ходы','баксов','Уровень готов','Все уровни пройдены','Отменить ход','Сначала','Следующий уровень','Нельзя перелить сюда','Не удалось загрузить. Повторить','Колба','пусто','Награда','Уровень'],
    en: ['Scientist','Laboratory','Choose a flask, then pour its top color into an empty flask or onto the same color.','Moves','bucks','Level complete','All levels complete','Undo','Restart','Next level','Cannot pour here','Could not load. Retry','Flask','empty','Reward','Level'],
    de: ['Forscher','Labor','Wähle einen Kolben. Gieße die oberste Farbe in einen leeren Kolben oder auf dieselbe Farbe.','Züge','Bucks','Level geschafft','Alle Level geschafft','Rückgängig','Neustart','Nächstes Level','Hier passt die Farbe nicht','Laden fehlgeschlagen. Erneut versuchen','Kolben','leer','Belohnung','Level']
  };
  const colors = ['#cf86ff','#65ddff','#ffc077','#84efac','#ff89a4','#9e9bff','#f2ea7d','#65e7d0'];
  const symbols = ['◆','●','▲','✦','■','✚','▼','⬢'];
  let lang = 'ru', state, selected = null, busy = false, booted = false;
  const word = (index) => (labels[lang] || labels.en)[index];
  function button(text, callback) {
    const node = document.createElement('button');
    node.type = 'button';
    node.textContent = text;
    node.onclick = callback;
    return node;
  }
  function feedback(kind) {
    if (window.RDSFX) window.RDSFX.feedback(kind);
  }
  function show(message) { byId('status').textContent = message; }
  async function send(action, fields = {}) {
    if (busy) return;
    busy = true;
    try {
      const response = await fetch('/api/work/scientist', {
        method: 'POST',
        headers: {'Content-Type':'application/json',
                  'X-Telegram-Init-Data':window.Telegram?.WebApp?.initData || ''},
        body: JSON.stringify({action, revision:state?.revision, ...fields})
      });
      const data = await response.json();
      if (!data.state) {
        show(data.message || data.error || word(11));
        return;
      }
      lang = data.lang;
      state = data.state;
      selected = null;
      render(data.bucks);
      if (!data.ok) {
        show(data.error === 'blocked' ? word(10) : data.message || word(11));
      } else if (state.done && data.awarded) {
        show(word(5) + ' · ' + word(14) + ' +' + data.awarded + ' ' + word(4));
        feedback('reward');
      } else if (action === 'pour' || action === 'undo') {
        feedback('select');
      }
    } catch (error) {
      byId('status').replaceChildren(button(word(11), () => send('state')));
    } finally {
      busy = false;
    }
  }

  function animatePour(source, target, color) {
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    const a = source.getBoundingClientRect();
    const b = target.getBoundingClientRect();
    const stream = document.createElement('span');
    const dx = b.left + b.width / 2 - (a.left + a.width / 2);
    const dy = b.top - a.top;
    stream.className = 'lab-stream';
    stream.style.cssText = 'left:' + (a.left + a.width / 2) + 'px;top:' + a.top +
      'px;--liquid:' + colors[color];
    stream.setAttribute('aria-hidden', 'true');
    document.body.append(stream);
    stream.animate([
      {transform:'translate(0,-5px) scale(.68)',opacity:0},
      {transform:'translate(' + dx*.42 + 'px,' + (dy*.42-23) + 'px) scale(1)',opacity:1,offset:.44},
      {transform:'translate(' + dx + 'px,' + (dy+9) + 'px) scale(.55)',opacity:.1}
    ], {duration:265,easing:'ease-in-out'}).onfinish = () => stream.remove();
  }

  function render(bucks) {
    document.documentElement.lang = lang;
    byId('title').textContent = word(0);
    byId('kicker').textContent = word(1);
    byId('help').textContent = word(2);
    byId('moves').textContent = word(3) + ' · ' + state.moves;
    byId('wallet').textContent = bucks + ' ' + word(4);
    byId('undo').textContent = word(7);
    byId('undo').disabled = !state.can_undo;
    byId('reset').textContent = word(8);
    byId('next').textContent = word(9);
    byId('next').hidden = !state.done || state.level + 1 >= state.total;
    show(state.done ? word(state.completed === state.total ? 6 : 5) : '');
    const levels = byId('levels');
    levels.replaceChildren();
    for (let level = 0; level < state.total; level += 1) {
      const node = button(String(level+1), () => send('level', {level}));
      node.setAttribute('aria-label', word(15) + ' ' + (level+1));
      node.disabled = level >= state.unlocked;
      if (level === state.level) node.setAttribute('aria-current', 'step');
      if (level < state.completed) node.dataset.done = 'yes';
      levels.append(node);
    }
    const board = byId('board');
    board.setAttribute('aria-label', word(12));
    board.replaceChildren();
    state.board.forEach((tube, index) => {
      const node = button('', () => {
        if (busy || state.done) return;
        if (selected === null || selected === index) {
          selected = selected === index || !tube.length ? null : index;
          [...board.children].forEach((item, i) => item.setAttribute('aria-pressed', String(i === selected)));
          if (selected !== null) feedback('select');
          return;
        }
        const from = state.board[selected];
        const color = from[from.length-1];
        if (tube.length === 4 || (tube.length && tube[tube.length-1] !== color)) {
          show(word(10));
          return;
        }
        animatePour(board.children[selected], node, color);
        send('pour', {source:selected,target:index});
      });
      node.className = 'lab-tube' + (index === state.last?.[1] ? ' lab-received' : '');
      node.setAttribute('aria-pressed', 'false');
      node.setAttribute('aria-label', word(12) + ' ' + (index+1) + ', ' + (tube.map((color) => symbols[color]).join(' ') || word(13)));
      node.disabled = state.done;
      for (const color of tube) {
        const layer = document.createElement('span');
        layer.className = 'lab-layer';
        layer.style.setProperty('--liquid',colors[color]);
        layer.textContent = symbols[color];
        layer.setAttribute('aria-hidden','true');
        node.append(layer);
      }
      board.append(node);
    });
  }

  function boot() {
    if (booted) return;
    booted = true;
    byId('undo').onclick = () => send('undo');
    byId('reset').onclick = () => send('restart');
    byId('next').onclick = () => send('level',{level:state.level+1});
    send('state');
  }
  window.__tgTryBoot = boot;
  if (window.__tgSdkSettled) boot();
  setTimeout(boot, 3000);
})();
