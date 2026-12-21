(() => {
  let draft={}, busy=false;
  const reset = step => {draft={step,note:'',dominant:'character'};};
  window.renderStory = function(host,h,{el,icon,submit,buy,exit,plans,toast}) {
    if(!draft.step || draft.revision!==h.revision)reset(h.last?'read':'select');
    draft.revision=h.revision;
    const last=h.last;
    const story=h.types.find(s=>s.key===draft.type);
    const active=['read','continue'].includes(draft.step)?h.types.find(s=>s.key===last?.type):draft.step==='select'?null:story;
    const locations=h.locations.filter(l=>story?.locations.includes(l.key));
    const privacyLabels={public:'Публичные',semi_private:'Полуприватные',private:'Приватные',...h.privacy};
    const initiativeLabels={character:'Персонаж',user:'Я',...h.initiative};
    const location=locations.find(l=>l.key===draft.location);
    if(last&&!last.options.length&&draft.step==='continue')draft.step='read';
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
    const prev=btn('',()=>back[draft.step]?go(back[draft.step]):exit(),'story-back');
    prev.setAttribute('aria-label','Назад');
    const count=el('strong','story-stock');
    count.setAttribute('aria-label','Сцены: '+h.available);
    count.append(icon('icon_hot','🔥'),String(h.available));
    head.append(prev,el('h2',null,'Сцены'),count);
    host.replaceChildren(head,view);
    if(!h.types.length||!h.locations.length||!h.allowed){
      view.append(el('p','note',!h.types.length||!h.locations.length?'Пока нет сцен':'Сейчас встречи недоступны. Сцены остаются на балансе.'));
      return;
    }
    function pick(item,fn,cls){
      const b=btn('',fn,'story-card '+cls);
      if(item.background){
        const photo=el('img','story-art');
        photo.src=item.background;
        photo.alt='';
        photo.loading='lazy';
        b.append(photo);
      }else if(item.art)b.append(icon(item.art,'','story-art'));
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
      const cost=active.cost[continuing?'continue':'start'];
      const button=btn(label+(cost?' · '+cost+' 🎬':''),async()=>{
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
      button.disabled=busy||active.available<cost||continuing&&draft.choice==null;
      view.append(button);
    }
    if(draft.step==='select'){
      view.append(el('h3',null,'Выбери историю'));
      const grid=el('div','story-grid');
      h.types.forEach(s=>grid.append(pick(s,()=>{
        Object.assign(draft,{type:s.key,privacy:null,note:'',dominant:s.initiators[0]});
        go('places');
      },'story-type')));
      view.append(grid);
    }else if(draft.step==='places'){
      view.append(el('h3',null,story.title+' · Выбери место'));
      const filters=el('div','story-filters');
      const groups=Object.keys(privacyLabels).filter(p=>locations.some(l=>l.privacy===p));
      if(!groups.includes(draft.privacy))draft.privacy=groups[0];
      for(const group of groups){
        const b=btn(privacyLabels[group],()=>{draft.privacy=group;go('places');},'story-filter');
        b.setAttribute('aria-pressed',String(group===draft.privacy));filters.append(b);
      }
      const grid=el('div','story-grid');
      locations.filter(l=>l.privacy===draft.privacy).forEach(l=>grid.append(pick(l,()=>{
        draft.location=l.key;go('lead');
      },'story-place')));
      view.append(filters,grid);
      if(!locations.length)view.append(el('p','note','Для этой истории пока нет мест.'));
    }else if(draft.step==='lead'){
      view.append(el('h3',null,story.title+' · '+location.title),el('p','note',location.description),el('small','note','🎬 '+story.title+' / 📍 '+location.title),el('h3',null,'Чья инициатива?'));
      const row=el('div','story-filters');
      if(!story.initiators.includes(draft.dominant))draft.dominant=story.initiators[0];
      for(const key of story.initiators){
        const b=btn(initiativeLabels[key],()=>{draft.dominant=key;go('lead');},'story-filter');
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
      if(last.reward)view.append(el('p','note','Награда за сцену · +'+last.reward+' 💵'));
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
    if(h.price){
      const pay=btn('Купить 1 сцену · '+h.price+' ⭐',()=>buy(pay),'story-alt');
      wallet.append(pay,el('small',null,'На сайте · '+h.rub+' ₽  /  В Telegram · '+h.price+' ⭐'));
    }
    const free=el('details');
    free.append(el('summary',null,'Как получить бесплатно'));
    free.append(el('p',null,'В день по подписке'),...Object.entries(h.limits).map(([tier,n])=>el('div',null,tier.toUpperCase().replace('_',' ')+' · '+n+' 🎬')));
    if(h.winter.day && (active ? active.winter_enabled : h.types.some(s=>s.winter_enabled))){
      free.append(el('p',null,'Зимний календарь · день '+h.winter.day+' · '+h.winter.credits+' 🎬'));
    }
    if(h.winter_balance) free.append(el('p',null,'Сцены из зимнего календаря на балансе · '+h.winter_balance));
    if(active){
      free.append(el('p',null,'Доступных частей сцены · '+active.available));
      if(h.tier)free.append(el('p',null,'Дневной лимит по подписке для этой сцены · '+(active.subscription_limits[h.tier]||0)));
      if(active.reward.bucks)free.append(el('p',null,'За первое завершение · '+active.reward.bucks+' 💵'));
    }
    free.append(btn('Посмотреть подписки',plans,'story-alt'));
    if(h.daily)wallet.prepend(el('small',null,'Сегодня по подписке осталось '+h.remaining+' из '+h.daily));
    wallet.append(free);view.append(wallet);
  };
})();
