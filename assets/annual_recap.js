(function () {
  'use strict';

  function el(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined) node.textContent = text;
    return node;
  }

  function button(className, text, action) {
    const control = el('button', className, text);
    control.type = 'button';
    control.onclick = action;
    return control;
  }

  // Render the stars once. Only the finished layers rotate on screen.
  function galaxy(kind) {
    const sky = el('div','rd-cosmos');
    sky.setAttribute('aria-hidden','true');
    const stars = el('canvas');
    stars.width = stars.height = 700;
    const c = stars.getContext('2d');
    if (!c) return sky;
    c.translate(350,350);
    let seed = 59;
    function noise() {
      seed = seed * 16807 % 2147483647;
      return seed / 2147483647;
    }
    const sphere = kind === 'days' || kind === 'places';
    for (let i=0;i<2800;i++) {
      const t = noise();
      const angle = i*2.399963;
      const r = sphere ? 280*Math.sqrt(1-t*t) : 34+280*t;
      const a = sphere ? angle : (i%3)*Math.PI*2/3+t*5.7+(noise()-.5)*(.35+t*.85);
      const size = .6+noise()*2.2;
      c.globalAlpha = .17+noise()*.78;
      c.fillStyle = i%4 ? '#80c6ff' : '#f6ffff';
      c.beginPath();
      c.arc(Math.cos(a)*r,Math.sin(a)*r,size,0,Math.PI*2);
      c.fill();
    }
    sky.append(stars);
    return sky;
  }

  function show(years, locale, tr, opener) {
    const dialog = el('dialog', 'rd-year-dialog');
    const header = el('header', 'rd-year-header');
    const scroller = el('div', 'rd-year-scroll');
    const progress = el('output', 'rd-year-position');
    const picker = el('select');
    const reduce = matchMedia('(prefers-reduced-motion: reduce)');
    const number = new Intl.NumberFormat(locale);
    const title = tr('Итоги года','Year in review','Jahresrückblick');
    let chapters = [];
    let current = 0;
    let observer;
    dialog.setAttribute('aria-label', title);
    picker.setAttribute('aria-label', tr('Год','Year','Jahr'));
    years.forEach((year, index) => {
      const option = el('option', '', year.year);
      option.value = index;
      picker.append(option);
    });
    picker.hidden = years.length < 2;
    picker.onchange = () => render(years[Number(picker.value)]);
    const close = button('rd-year-close',tr('Скрыть','Hide','Ausblenden'),() => dialog.close());
    close.setAttribute('aria-label',tr('Закрыть','Close','Schließen'));
    header.append(el('strong','','Role Duel'),picker,progress);

    function activate(index) {
      current = index;
      progress.value = (index + 1) + ' / ' + chapters.length;
      chapters.forEach((node,i)=>node.classList.toggle('rd-year-visible',i===index));
    }

    function go(index) {
      chapters[index]?.scrollIntoView({block:'start',behavior:reduce.matches?'instant':'smooth'});
      if (!observer && chapters[index]) activate(index);
    }

    function add(kind, label) {
      const panel = el('section', 'rd-year-chapter');
      panel.dataset.chapter = kind;
      const heading = el('h2','',label);
      const inner = el('div','rd-year-inner');
      inner.append(heading);
      panel.append(galaxy(kind),inner);
      scroller.append(panel);
      chapters.push(panel);
      return inner;
    }

    function chart(year) {
      const monthFormat = new Intl.DateTimeFormat(locale,{month:'long', timeZone:'UTC'});
      const graph = el('div','rd-year-chart');
      const selected = el('p','rd-year-month');
      selected.setAttribute('aria-live','polite');
      const top = Math.max(1, ...year.months);
      function pick(index) {
        const month = monthFormat.format(new Date(Date.UTC(year.year,index,1)));
        selected.textContent = month+' · '+number.format(year.months[index]);
        [...graph.children].forEach((control, pos) => control.setAttribute('aria-pressed',String(pos===index)));
      }
      year.months.forEach((count, index) => {
        const month = monthFormat.format(new Date(Date.UTC(year.year,index,1)));
        const control = button('rd-year-column','',() => pick(index));
        control.setAttribute('aria-label',month+' · '+count);
        const bar = el('i');
        bar.style.setProperty('--height', count / top * 100 + '%');
        control.append(bar,el('span','',month[0]));
        graph.append(control);
      });
      pick(year.months.indexOf(Math.max(...year.months)));
      return [selected, graph];
    }

    function ranking(kind, heading, rows, total) {
      if (!rows?.length) return;
      const list = el('ol','rd-year-ranking');
      rows.forEach(row => {
        const li = el('li');
        li.append(el('span','',row.label),el('strong','',number.format(row.count)));
        list.append(li);
      });
      add(kind,heading).append(el('strong','rd-year-number',number.format(total)),list);
    }

    function render(year) {
      observer?.disconnect();
      scroller.replaceChildren();
      chapters = [];
      const cover = add('cover',title);
      cover.append(el('strong','rd-year-number',number.format(year.year).replace(/[\s,.]/g,'')));
      if (year.messages) {
        add('messages',tr('Сообщения','Messages','Nachrichten')).append(el('strong','rd-year-number',number.format(year.messages)),...chart(year));
        const days = add('days',tr('Дни в чате','Days in chat','Tage im Chat'));
        days.append(el('strong','rd-year-number',number.format(year.days)));
        if (year.first_day) {
          const date = new Intl.DateTimeFormat(locale,{day:'numeric',month:'long',timeZone:'UTC'}).format(new Date(year.first_day));
          days.append(el('p','',tr('Первая учтённая дата','First recorded date','Erster erfasster Tag')),el('b','rd-year-date',date));
        }
      }
      ranking('places',tr('Куда вы ходили','Places you visited','Eure besuchten Orte'),year.places,year.places_total);
      ranking('gifts',tr('Вручённые подарки','Gifts you gave','Deine überreichten Geschenke'),year.gifts,year.gifts_total);
      if (chapters.length > 1) {
        cover.append(button('rd-year-next',tr('Листай вниз ↓','Scroll down ↓','Nach unten ↓'),() => go(1)));
      } else {
        cover.append(el('p','',tr('Здесь появятся новые сообщения, поездки и подарки.','New messages, trips and gifts will appear here.','Hier erscheinen neue Nachrichten, Reisen und Geschenke.')));
      }
      scroller.scrollTop = 0;
      if (window.IntersectionObserver) {
        observer = new IntersectionObserver(entries => entries.forEach(item => {
          if (item.isIntersecting) activate(chapters.indexOf(item.target));
        }),{root:scroller,threshold:.55});
        chapters.forEach(panel => observer.observe(panel));
      } else {
        chapters.forEach(panel => panel.classList.add('rd-year-visible'));
      }
      activate(0);
    }

    dialog.addEventListener('keydown',event => {
      if (event.target.closest('select,.rd-year-chart')) return;
      if (event.key==='ArrowDown' || event.key==='ArrowUp') {
        event.preventDefault();
        go(current+(event.key==='ArrowDown'?1:-1));
      }
    });
    dialog.addEventListener('close', () => {
      observer?.disconnect();
      dialog.remove();
      if (opener.isConnected) opener.focus({preventScroll:true});
    },{once:true});
    dialog.append(header,scroller,close);
    document.body.append(dialog);
    dialog.showModal();
    render(years[0]);
    close.focus({preventScroll:true});
  }

  function entry(years, locale) {
    const lang = (locale || 'ru').split('-')[0];
    const tr = (ru,en,de) => ({ru,en,de})[lang] || en;
    const control=button('rd-year-entry','',() => show(years,locale,tr,control));
    const copy=el('span','rd-year-copy');
    copy.append(el('strong','',tr('Итоги года','Year in review','Jahresrückblick')),el('small','',years[0].year));
    control.append(galaxy("cover"),copy,el('span','rd-year-entry-arrow','↗'));
    return control;
  }

  window.RDRecap = {entry};
})();
