(() => {
  const reduced = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
  function tick() {
    try { window.Telegram?.WebApp?.HapticFeedback?.impactOccurred('light'); } catch (_) {}
  }
  window.RDSheet = function (dialog, header, button, label) {
    dialog.classList.add('rd-sheet');
    const content = document.createElement('section');
    content.className = 'rd-scroll';
    for (const child of [...dialog.children]) if (child !== header) content.append(child);
    button.className = 'rd-hide';
    button.setAttribute('aria-label', label);
    button.replaceChildren(document.createTextNode(label));
    header.tabIndex = -1;
    requestAnimationFrame(() => { if (dialog.open) header.focus({preventScroll:true}); });
    dialog.append(content, button);
    let touch, closing = false;
    function move(y) {
      dialog.style.translate = '0 ' + y + 'px';
      dialog.style.setProperty('--veil', Math.max(0, 1-y/dialog.offsetHeight));
    }
    function hide() {
      if (closing) return;
      closing = true;
      tick();
      dialog.classList.remove('dragging');
      dialog.classList.add('leaving');
      move(dialog.offsetHeight + 20);
      if (reduced()) dialog.close();
      else setTimeout(() => dialog.close(), 230);
    }
    button.onclick = hide;
    dialog.oncancel = e => { e.preventDefault(); hide(); };
    header.onpointerdown = e => {
      if (!e.isPrimary || e.button || closing || e.target.closest('button')) return;
      header.setPointerCapture(e.pointerId);
      touch = {id:e.pointerId, y:e.clientY, t:e.timeStamp};
      dialog.classList.add('dragging');
    };
    header.onpointermove = e => {
      if (touch?.id === e.pointerId) move(Math.max(0,e.clientY-touch.y));
    };
    header.onpointerup = header.onpointercancel = header.onlostpointercapture = e => {
      if (touch?.id !== e.pointerId) return;
      const dy = e.clientY-touch.y, elapsed = Math.max(1,e.timeStamp-touch.t);
      touch = null;
      dialog.classList.remove('dragging');
      if (e.type==='pointerup' && (dy > Math.min(115,dialog.offsetHeight*.28) || (dy>35 && dy/elapsed>.65))) hide();
      else move(0);
    };
  };
})();

(() => {
  const endpoint = '/api/app/reply-rating';
  let replies = 0, lastPrompt = 0;
  const make = (tag, text, cls) => {
    const node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text) node.textContent = text;
    return node;
  };
  window.RDFeedback = {
    offer(host, id, api, tr) {
      if (++replies < 4 || document.hidden || document.body.dataset.section !== 'chat') return;
      try { lastPrompt = Number(localStorage.getItem('rd-rated-at')) || lastPrompt; } catch (_) {}
      if (Date.now()-lastPrompt < 86400000) return;
      lastPrompt = Date.now();
      try { localStorage.setItem('rd-rated-at', String(lastPrompt)); } catch (_) {}
      const panel = make('aside', '', 'rd-rate');
      const heading = make('strong', tr('Как тебе ответ?', 'How was the reply?', 'Wie war die Antwort?'));
      const hint = make('small', tr('Твоя оценка поможет улучшить ответы.', 'Your rating helps us improve.', 'Deine Bewertung hilft uns.'));
      const row = make('div');
      const skip = make('button',tr('Пропустить','Skip','Überspringen'));
      skip.onclick = () => panel.remove();
      panel.append(heading,hint,row,skip);
      panel.onclick = e => e.stopPropagation();
      async function send(score, note) {
        try {
          const result = await api(endpoint, {id, score, note});
          if (result.ok) return true;
        } catch (_) {}
        hint.textContent = tr('Не удалось сохранить. Попробуй ещё раз.', 'Could not save. Retry.', 'Bitte erneut versuchen.');
        return false;
      }
      for(let score=1;score<=5;score++){
        const vote = make('button',String(score));
        vote.onclick = async () => {
          row.inert = true;
          if (!await send(score,'')) { row.inert = false; return; }
          heading.textContent = tr('Спасибо за оценку!', 'Thanks for rating!', 'Vielen Dank!');
          hint.textContent = tr('Что стоит улучшить? Детали помогут нам понять причину.', 'What could be better? Details help us.', 'Was können wir verbessern?');
          const note = make('textarea');
          note.maxLength = 400;
          note.placeholder = tr('Комментарий по желанию','Optional comment','Optionaler Kommentar');
          const save = make('button',tr('Отправить','Send','Senden'));
          save.onclick = async () => {
            save.disabled = true;
            if (!note.value.trim() || await send(score,note.value.trim())) panel.remove();
            save.disabled = false;
          };
          row.replaceWith(note,save);
          panel.scrollIntoView({block:'nearest'});
        };
        row.append(vote);
      }
      host.append(panel);
    },
    async report(api, tr) {
      const dialog=make('dialog','','pd-sheet');
      const head=make('header');
      const close=make('button');
      head.append(make('h2','Оценки ответов'),close);
      const chart=make('section','Загружаем…','rd-chart');
      dialog.append(head,chart);
      document.body.append(dialog);
      window.RDSheet(dialog,head,close,tr('Скрыть','Hide','Ausblenden'));
      dialog.onclose=()=>dialog.remove();
      dialog.showModal();
      try {
        const data=await api(endpoint,{report:true});
        if (!data.ok) throw Error();
        const total=data.counts.reduce((sum,n)=>sum+n,0);
        chart.textContent=total?'Всего оценок · '+total:'Пока нет оценок';
        data.counts.forEach((n,i)=>{
          const line=make('label',(i+1)+' ★');
          const bar=make('progress');
          bar.max=total||1; bar.value=n;
          line.append(bar,make('span',String(n)));chart.append(line);
        });
        for (const item of data.comments) chart.append(make('p',item.score+' ★  '+item.note));
      } catch (_) { chart.textContent='Не удалось загрузить оценки'; }
    }
  };
})();
