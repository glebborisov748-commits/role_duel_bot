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
      sediment: 'Серый осадок остаётся на дне. Над ним можно собрать жидкость одного цвета.',
      lock: 'Замок откроется после указанного числа переливаний.',
      locked: n => `закрыта, осталось переливаний: ${n}`,
      color: ['фиолетовый','голубой','янтарный','зелёный','розовый','синий','жёлтый','бирюзовый','серый осадок']
    },
    en: {
      complete: n => `Level ${n} complete`,
      sediment: 'Gray sediment stays at the bottom. Sort one color above it.',
      lock: 'A lock opens after the indicated number of pours.',
      locked: n => `locked for ${n} more pours`,
      color: ['purple','light blue','amber','green','pink','blue','yellow','teal','gray sediment']
    },
    de: {
      complete: n => `Level ${n} geschafft`,
      sediment: 'Grauer Bodensatz bleibt unten. Darüber sammelst du eine Farbe.',
      lock: 'Das Schloss öffnet sich nach der angezeigten Zahl an Zügen.',
      locked: n => `noch ${n} Züge gesperrt`,
      color: ['violett','hellblau','bernsteinfarben','grün','rosa','blau','gelb','türkis','grauer Bodensatz']
    }
  };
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
  async function send(action, fields = {}, animation) {
    if (busy) return;
    busy = true;
    show('');
    try {
      const response = await fetch('/api/work/scientist', {
        method: 'POST',
        headers: {'Content-Type':'application/json',
                  'X-Telegram-Init-Data':window.Telegram?.WebApp?.initData || ''},
        body: JSON.stringify({action, revision:state?.revision, ...fields})
      });
      const data = await response.json();
      if (animation) await animation;
      if (!data.state) {
        show(data.message || data.error || word(11));
        return;
      }
      lang = data.lang;
      const justCompleted = action === 'pour' && data.ok && data.state.done;
      state = data.state;
      selected = null;
      render(data.bucks);
      if (!data.ok && data.error !== 'blocked') {
        show(data.message || word(11));
      } else if (justCompleted) {
        byId('result').focus({preventScroll: true});
        if (data.awarded) feedback('reward');
      } else if (action === 'pour' || action === 'undo') {
        feedback('select');
      }
    } catch (error) {
      byId('status').replaceChildren(button(word(11), () => send('state')));
    } finally {
      if (animation) await animation;
      busy = false;
    }
  }

  async function animatePour(source, target, color) {
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    const a = source.getBoundingClientRect();
    const b = target.getBoundingClientRect();
    const flask = source.cloneNode(true);
    const poursRight = b.left >= a.left;
    const originX = a.left + a.width/2;
    const mouthX = b.left + b.width/2;
    const safeTop = Math.max(18, b.top-46);
    const tilt = poursRight ? 103 : -103;
    flask.classList.add('lab-in-flight');
    flask.setAttribute('aria-hidden','true');
    flask.setAttribute('aria-pressed','false');
    flask.tabIndex = -1;
    flask.style.cssText = 'left:' + a.left + 'px;top:' + a.top + 'px;width:' + a.width + 'px;height:' + a.height + 'px';
    source.classList.add('lab-source-pouring');
    const stream = document.createElement('span');
    stream.className = 'lab-stream';
    stream.style.cssText = 'left:' + mouthX + 'px;top:' + safeTop + 'px;height:' +
      (b.top-safeTop+15) + 'px;--liquid:' + colors[color];
    stream.setAttribute('aria-hidden','true');
    document.body.append(flask,stream);
    flask.querySelectorAll('.lab-layer').forEach((layer, index) => {
      layer.animate([
        {transform:'skewY(0)'},
        {transform:'skewY(' + (poursRight ? -23 : 23) + 'deg)',offset:.38},
        {transform:'skewY(' + (poursRight ? -15 : 15) + 'deg)',offset:.68},
        {transform:'skewY(0)'}
      ], {duration:275,delay:index*10,easing:'ease-in-out'});
    });
    const x = mouthX-originX;
    const y = safeTop-a.top;
    const flight = flask.animate([
      {transform:'none'},
      {transform:'translate(' + x + 'px,' + y + 'px) rotate(' + tilt + 'deg)',offset:.36},
      {transform:'translate(' + x + 'px,' + y + 'px) rotate(' + (tilt*1.04) + 'deg)',offset:.68},
      {transform:'none'}
    ],{duration:275,easing:'ease-in-out'});
    stream.animate([{opacity:0,transform:'scaleY(.1)'},{opacity:1,transform:'scaleY(1)',offset:.32},
                    {opacity:1,offset:.73},{opacity:0}],{delay:76,duration:150,fill:'both'});
    try { await flight.finished; }
    finally {
      flask.remove();
      stream.remove();
      source.classList.remove('lab-source-pouring');
    }
  }

  function render(bucks) {
    document.documentElement.lang = lang;
    byId('back').textContent = {ru:'‹ Развлечения',en:'‹ Activities',de:'‹ Aktivitäten'}[lang] || '‹ Activities';
    byId('title').textContent = word(0);
    byId('kicker').textContent = word(1);
    byId('help').textContent = word(2);
    const text = details[lang] || details.en;
    byId('play').hidden = state.done;
    byId('finish').hidden = !state.done;
    byId('result').textContent = state.done ? text.complete(state.level + 1) : '';
    byId('next').textContent = word(9);
    byId('next').hidden = !state.done || state.level + 1 >= state.total;
    if (state.done) return;

    byId('level').textContent = word(15) + ' ' + (state.level + 1);
    byId('moves').textContent = word(3) + ' · ' + state.moves;
    byId('wallet').textContent = bucks + ' ' + word(4);
    byId('undo').textContent = word(7);
    byId('undo').disabled = !state.can_undo;
    byId('reset').textContent = word(8);
    const locks = state.locks || {};
    const sediment = state.sediment ?? 8;
    const help = [
      state.board.some(tube => tube[0] === sediment) && text.sediment,
      Object.keys(locks).length > 0 && text.lock
    ].filter(Boolean).join(' ');
    byId('mechanic').textContent = help;
    byId('mechanic').hidden = !help;

    const board = byId('board');
    board.setAttribute('aria-label', word(12));
    board.replaceChildren();
    function selectFlask(index) {
      selected = index;
      [...board.children].forEach((item, i) => item.setAttribute('aria-pressed', String(i === selected)));
    }
    state.board.forEach((tube, index) => {
      const top = tube[tube.length - 1];
      const lockedFor = locks[index] || 0;
      const node = button('', () => {
        if (busy || state.done) return;
        if (selected === null) {
          if (!lockedFor && tube.length && top !== sediment) {
            selectFlask(index);
            feedback('select');
          }
          return;
        }
        const source = selected;
        const from = state.board[source];
        const color = from[from.length - 1];
        selectFlask(null);
        if (source === index || lockedFor || tube.length === 4 ||
            (tube.length && top !== sediment && top !== color)) return;

        const animation = animatePour(board.children[source], node, color).catch(() => {});
        send('pour', {source, target: index}, animation);
      });
      node.className = 'lab-tube';
      node.setAttribute('aria-pressed', 'false');
      const pure = tube.length === 4 && tube.slice(tube[0] === sediment ? 1 : 0).every(color => color === top);
      node.classList.toggle('lab-pure', pure);
      node.classList.toggle('lab-locked', !!lockedFor);
      node.classList.toggle('lab-received', index === state.last?.[1]);
      const contents = tube.map(color => text.color[color]).join(', ') || word(13);
      node.setAttribute('aria-label', word(12) + ' ' + (index + 1) + ', ' + contents +
        (lockedFor ? ', ' + text.locked(lockedFor) : ''));
      for (const color of tube) {
        const layer = document.createElement('span');
        layer.className = color === sediment ? 'lab-layer lab-sediment' : 'lab-layer';
        layer.style.setProperty('--liquid', color === sediment ? '#768093' : colors[color]);
        layer.setAttribute('aria-hidden','true');
        node.append(layer);
      }
      if (lockedFor) {
        const lock = document.createElement('span');
        lock.className = 'lab-lock';
        lock.textContent = '🔒 ' + lockedFor;
        lock.setAttribute('aria-hidden','true');
        node.append(lock);
      }
      board.append(node);
    });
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
  }
  window.__tgTryBoot = boot;
  if (window.__tgSdkSettled) boot();
  setTimeout(boot, 3000);
})();
