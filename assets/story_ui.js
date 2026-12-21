(() => {
  let draft={}, busy=false;
  const reset = step => {draft={step,note:'',dominant:'character'};};
  window.renderStory = function(host,h,{el,icon,submit,buy,exit,plans,toast}) {
    if(!draft.step || draft.revision!==h.revision)reset(h.last?'read':'select');
    draft.revision=h.revision;
    const last=h.last;
    const story=h.types.find(s=>s.key===draft.type);
    const locations=h.locations.filter(l=>l.actions.includes(draft.type));
    const location=locations.find(l=>l.key===draft.location);
    if(!last&&['read','continue'].includes(draft.step)||!story&&draft.step==='places'||!location&&draft.step==='lead')draft.step='select';
    const back={read:null,select:last?'read':null,places:'select',lead:'places',continue:'read'};
    function go(step){
      if(busy)return;
      draft.step=step;
      window.renderStory(host,h,{el,icon,submit,buy,exit,plans,toast});
      host.scrollTop=0;
    }
    function btn(label,fn,cls='story-action'){
      const b=el('button',cls,label);
      b.type='button';b.onclick=fn;b.disabled=busy;
      return b;
    }
    const view=el('div','story-page');
    const head=el('div','story-head');
    const prev=btn('‹',()=>back[draft.step]?go(back[draft.step]):exit(),'story-back');
    prev.setAttribute('aria-label','Назад');
    const count=el('strong','story-stock');
    count.append(icon('icon_hot','🔥'),String(h.available));
    head.append(prev,el('h2',null,'Сцены'),count);
    host.replaceChildren(head,view);
    if(!h.types.length||!h.locations.length||!h.allowed){
      view.append(el('p','note',h.allowed?'Новые истории скоро появятся.':'Сейчас встречи недоступны. Сцены остаются на балансе.'));
      return;
    }
    function pick(item,fn,cls){
      const b=btn('',fn,'story-card '+cls);
      if(item.art)b.append(icon(item.art,'','story-art'));
      b.append(el('strong',null,item.title),el('small',null,item.description));
      const access=[item.min_level>1?'Ур. '+item.min_level:'',...(item.tiers||[]).map(t=>t.replace('_',' ').toUpperCase())].filter(Boolean);
      if(access.length)b.append(el('span','story-access',(item.locked?'🔒 ':'')+access.join(' · ')));
      b.disabled=busy||item.locked;
      return b;
    }
    function note(){
      const input=el('textarea','story-note');
      input.maxLength=3000;input.rows=3;input.value=draft.note;
      input.placeholder='Твоя реплика или действие (необязательно)';
      input.setAttribute('aria-label',input.placeholder);
      input.oninput=()=>draft.note=input.value;
      view.append(input);
    }
    function send(label,continuing){
      const button=btn(label+' · 1 🔥',async()=>{
        if(busy)return;
        const body={revision:h.revision,note:draft.note,continue:continuing};
        if(continuing)body.choice=draft.choice;
        else Object.assign(body,{type:draft.type,location:draft.location,dominant:draft.dominant});
        busy=true;
        button.disabled=true;
        try {await submit(body);}
        catch {toast('Не удалось обновить историю. Проверь соединение.');}
        finally {busy=false;button.disabled=false;}
      });
      button.disabled=busy||!h.available||continuing&&draft.choice==null;
      view.append(button);
    }
    if(draft.step==='select'){
      view.append(el('h3',null,'Выбери историю'));
      const grid=el('div','story-grid');
      h.types.forEach(s=>grid.append(pick(s,()=>{
        Object.assign(draft,{type:s.key,privacy:null,note:''});
        go('places');
      },'story-type')));
      view.append(grid);
    }else if(draft.step==='places'){
      view.append(el('h3',null,story.title+' · Выбери место'));
      const filters=el('div','story-filters');
      const groups=Object.keys(h.privacy).filter(p=>locations.some(l=>l.privacy===p));
      if(!groups.includes(draft.privacy))draft.privacy=groups[0];
      for(const group of groups){
        const b=btn(h.privacy[group],()=>{draft.privacy=group;go('places');},'story-filter');
        b.setAttribute('aria-pressed',String(group===draft.privacy));filters.append(b);
      }
      const grid=el('div','story-grid');
      locations.filter(l=>l.privacy===draft.privacy).forEach(l=>grid.append(pick(l,()=>{
        draft.location=l.key;go('lead');
      },'story-place')));
      view.append(filters,grid);
      if(!locations.length)view.append(el('p','note','Для этой истории пока нет мест.'));
    }else if(draft.step==='lead'){
      view.append(el('h3',null,story.title+' · '+location.title),el('p','note',location.description),el('h3',null,'Чья инициатива?'));
      const row=el('div','story-filters');
      for(const key of ['character','user']){
        const b=btn(h.initiative[key],()=>{draft.dominant=key;go('lead');},'story-filter');
        b.setAttribute('aria-pressed',String(draft.dominant===key));row.append(b);
      }
      view.append(row);note();send('Начать сцену',false);
    }else if(draft.step==='read'){
      const previous=el('details','story-previous');
      previous.append(el('summary',null,'Предыдущие части'));
      if(last.part>1)view.append(previous);
      last.entries.forEach((part,i)=>{
        const section=el('article','story-text');
        section.append(el('small',null,part.choice));
        if(part.note)section.append(el('blockquote',null,part.note));
        section.append(el('p',null,part.text),el('footer',null,last.footer));
        (i===last.part-1?view:previous).append(section);
      });
      if(last.options.length)view.append(btn('Продолжить сцену',()=>{
        draft.note='';draft.choice=null;go('continue');
      }));
      view.append(btn('Выбрать другую сцену',()=>go('select'),'story-alt'));
    }else{
      view.append(el('h3',null,'Продолжить сцену'),el('small','note',last.footer));
      last.options.forEach((label,i)=>{
        const b=btn(label,()=>{draft.choice=i;go('continue');},'story-filter');
        b.setAttribute('aria-pressed',String(draft.choice===i));view.append(b);
      });
      note();send('Продолжить',true);
    }
    const wallet=el('section','story-wallet');
    const pay=btn('Купить 1 сцену · '+h.price+' ⭐',()=>buy(pay),'story-alt');
    wallet.append(pay,el('small',null,'На сайте · '+h.rub+' ₽  /  В Telegram · '+h.price+' ⭐'));
    const free=el('details');
    free.append(el('summary',null,'Как получить бесплатно'));
    free.append(el('p',null,'В день по подписке'),...Object.entries(h.limits).map(([tier,n])=>el('div',null,tier.toUpperCase().replace('_',' ')+' · '+n+' 🔥')));
    free.append(el('p',null,'Ещё по одной сцене дают за 8-й уровень, 15-й день серии и 19-й день зимнего календаря во время фестиваля.'));
    free.append(btn('Посмотреть подписки',plans,'story-alt'));
    if(h.daily)wallet.prepend(el('small',null,'Сегодня по подписке осталось '+h.remaining+' из '+h.daily));
    wallet.append(free);view.append(wallet);
  };
})();
