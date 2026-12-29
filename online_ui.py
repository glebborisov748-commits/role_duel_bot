PAGE_HTML = r'''<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1"><script src="/tg-sdk.js"></script><title>RoleDuel · Games</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#10121f;color:#f0f1fa;font:15px system-ui;padding:16px 14px 32px}main{max-width:540px;margin:auto}h2{margin:12px 0}p{line-height:1.5;color:#b9bfd2}button,input,select{font:inherit}button{cursor:pointer;border:0;border-radius:14px;padding:13px 16px;font-weight:750;color:white;background:#6655bb;min-height:46px;transition:transform .12s,filter .12s}button:active{transform:scale(.96);filter:brightness(1.35)}button:disabled{opacity:.45;cursor:default}.secondary{background:#292d43}.danger{background:#773d52}.row{display:flex;gap:8px;flex-wrap:wrap;margin:10px 0}.row>*{flex:1}.card{background:#1b2033;border:1px solid #353d5d;border-radius:22px;padding:18px;margin:12px 0;box-shadow:0 12px 30px #0002}label{display:block;margin:12px 0 6px}input,select{width:100%;border:1px solid #505779;border-radius:12px;padding:12px;background:#13172a;color:white}.hint{font-size:13px;color:#aeb4cc}.status{font-weight:750;color:#b6f7d2}.board{display:grid;width:100%;margin:14px 0;touch-action:manipulation}.c4{grid-template-columns:repeat(7,1fr);gap:5px;background:#253776;border-radius:16px;padding:9px}.cell{aspect-ratio:1;padding:0;min-height:0;border-radius:50%;background:#101a3b}.cell.red{background:#fb7185;box-shadow:inset 0 3px 8px #fff5}.cell.yellow{background:#fbbf24;box-shadow:inset 0 3px 8px #fff5}.chess{grid-template-columns:repeat(8,1fr);border-radius:5px;overflow:hidden}.square{aspect-ratio:1;padding:0;min-height:0;border-radius:0;font-family:'DejaVu Sans',serif;font-size:clamp(23px,7vw,43px);line-height:1;background:#d0c3ad;color:#111827;text-shadow:0 1px #fff9;position:relative}.square.dark{background:#728775}.square.white-piece{color:#fff;text-shadow:0 1px 2px #000,1px 0 #000,-1px 0 #000}.square.selected{box-shadow:inset 0 0 0 4px #edcf63}.square.legal:after{content:'';position:absolute;width:22%;height:22%;border-radius:50%;background:#3632a994;left:39%;top:39%;pointer-events:none}.dice{font-size:36px;letter-spacing:5px;color:#fff}.code{font:800 28px monospace;letter-spacing:3px;user-select:all}.error{color:#fda4af;min-height:24px}.badge{display:inline-block;border-radius:20px;background:#2e3654;padding:6px 11px;font-size:13px}.wardrobe{font-size:30px;letter-spacing:8px}.progress{color:#e7c780}.rules{white-space:pre-line}#clock{font-variant-numeric:tabular-nums}button.move{font-size:29px}.reveal{animation:reveal .3s ease} @keyframes reveal{from{opacity:.3;transform:translateY(7px)}to{opacity:1;transform:none}}@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}[hidden]{display:none!important}
.online-top{display:grid;grid-template-columns:1fr auto 1fr;align-items:center;gap:8px;position:sticky;top:0;z-index:8;background:#10121ff2;padding:8px 0}.online-top #back{justify-self:start}.online-top #sound{justify-self:end}#balance{justify-self:center;white-space:nowrap;text-align:center;min-width:85px;font-variant-numeric:tabular-nums}.invite-link{display:block;width:100%;font-size:12px;margin:10px 0;padding:12px;border-radius:10px;background:#22283d;color:#d9d0ec;border:1px solid #5c536e;user-select:all}.skin-preview{display:block;width:110px;height:140px;object-fit:cover;object-position:top;border-radius:18px;margin:12px auto;border:1px solid #ad82c6}.online-portraits{display:flex;gap:16px;justify-content:center}.online-portraits figure{margin:8px 0;flex:1;max-width:150px;min-width:0}.online-portraits img{width:100%;height:150px;object-fit:cover;object-position:top;border-radius:18px;border:1px solid #9776b5}.online-portraits figcaption{font-size:11px;color:#b8a9c9;text-align:center;margin-top:5px}header,#top{align-items:center;justify-content:center;gap:12px} .card{border:1px solid #86709755;background:linear-gradient(145deg,#292338,#191827);box-shadow:inset 0 1px 0 #ffffff0a,0 10px 24px #0003}.card h2,.card h3{text-align:center}button,select,input{border-radius:14px}button:not(.cell){background:linear-gradient(120deg,#9560bd,#b9589e)}.rules{padding:12px;border-radius:12px;background:#ffffff05;line-height:1.5}.badge{display:block;text-align:center;margin:10px auto;width:max-content;max-width:100%;padding:8px 16px;background:#b389c322;border:1px solid #9c73b766}
.adult-consent{display:flex;gap:14px;align-items:flex-start;font-size:16px;line-height:1.5;padding:16px;border:1px solid #ba82cf;border-radius:16px;background:#8e5db426}.adult-consent input{flex:0 0 26px;width:26px;height:26px;margin:2px 0;accent-color:#b776da}.error:empty{display:none}.error{position:sticky;top:72px;z-index:10;background:#2e2034;border-radius:12px;padding:12px}.card input#invite{text-transform:uppercase}#join-confirm{width:100%;margin-top:12px}.board.chess .square{background:#eeeae2!important;border:0!important;box-shadow:none;color:inherit!important;padding:0!important;opacity:1!important;transition:box-shadow .16s}.board.chess .square.dark{background:#40434b!important}.board.chess .square.selected{box-shadow:inset 0 0 0 3px #d5b568!important}.board.chess .square>img{display:block;width:90%;height:90%;margin:auto;pointer-events:none;filter:drop-shadow(0 1px 1px #0003)}.board.chess .square.legal:after{background:#be9b4c88}.board.chess{border:6px solid #252834;border-radius:12px;box-shadow:0 12px 30px #0004}.card{background:linear-gradient(145deg,#222637,#171b29);border-color:#42495d}.card .row{align-items:center}button{transition:transform .18s ease,filter .18s ease}button:not(.square):hover{filter:brightness(1.08)}button.square:disabled{opacity:1!important}
.exit-game{border:1px solid #85709e;border-radius:22px;background:#211d31;color:white;width:min(90vw,340px);text-align:center}
.exit-game::backdrop{background:#070511ab}
body .exit-game button{
 margin:5px;padding:10px 15px;border-radius:13px;border:1px solid #81748d;
 background:linear-gradient(#34303c,#1e1b26)!important;color:#f5eef9;
 box-shadow:0 3px 0 #0c0a11,inset 0 1px 0 #ffffff24;
}
body .exit-game button.danger{background:linear-gradient(#4b3449,#2c212f)!important;border-color:#916e88}
body .exit-game button:active{transform:translateY(2px);box-shadow:0 1px 0 #0c0a11}
.board.chess .square{overflow:visible;opacity:1;transition:none}
.board.chess .square img.captured{position:absolute;inset:0;margin:auto;pointer-events:none;z-index:3}
#arena .card>.turn-comment{min-height:3em;margin:4px 0}
 .rd-disc-board{position:relative}
.c4-winning-line{position:absolute;height:4px;z-index:3;pointer-events:none;transform-origin:left center;
 border-radius:10px;background:#fff2c1;box-shadow:0 0 5px #151222,0 0 11px 2px #ffb963;
 transform:translateY(-50%) rotate(var(--win-angle));}
.rd-disc-board .cell.c4-winning-cell{opacity:1;outline:1px solid #fff1c77e}
@media (prefers-reduced-motion:no-preference){
 .c4-winning-line{animation:c4-line-reveal .29s .35s ease-out both}
 @keyframes c4-line-reveal{
  from{opacity:0;transform:translateY(-50%) rotate(var(--win-angle)) scaleX(0)}
  to{opacity:1;transform:translateY(-50%) rotate(var(--win-angle)) scaleX(1)}
 }
}
</style></head><body><main><div class="row online-top"><button id="back" class="secondary"></button><span id="balance" class="badge"></span><button id="sound" class="secondary" aria-label="Sound"></button></div><div id="error" class="error" role="status"></div><section id="lobby"></section><section id="arena" hidden></section></main>
<script>
(function(){
var tg=window.Telegram&&Telegram.WebApp, state=null, pending=false, selected=null,lastSignature='',timer=null,closed=false,roomPreview=null,adultConsent=false;
if(tg){tg.ready();tg.expand();}var oldRoom=null,newDiscs=null,newChessMove=null,botDifficulty="normal";var params=new URLSearchParams(location.search),game=['chess','connect4'].includes(params.get('game'))?params.get('game'):'chess',invite=params.get('invite')||'';
var TEXT={ru:{back:'← Игры',title:'Играть',random:'Найти соперника',friend:'Позвать друга',bot:'С персонажем · легко · бесплатно',join:'Войти по коду',code:'Код комнаты',stake:'Ставка с каждого игрока',free:'Без ставки',rules:'Правила',cancel:'Отменить поиск',leave:'Сдаться и выйти',again:'В меню',waiting:'Ждём второго игрока',your:'Твой ход',other:'Ход соперника',win:'Победа!',lose:'Поражение',draw:'Ничья · ставки возвращены',reserved:'Ставка зарезервирована',pot:'Банк',time:'Осталось',share:'Отправить приглашение',copy:'Код скопирован',bid:'Повысить ставку',challenge:'Не верю!',count:'Количество',face:'Грань',submit:'Выбор принят. Ждём соперника.',choose:'Сделай тайный выбор',round:'Раунд',pieces:'Твои кубики',reveal:'Вскрытие предыдущего раунда',consent:'Мне 18+, я согласен на игру с виртуальным гардеробом. Реальные фото и раздевание не требуются.',need18:'Онлайн 18+ доступен с SUPER PRO / ELITE',promotion:'Превращение пешки',drawclaim:'Заявить ничью',check:'Шах!',preview:'Посмотреть комнату',joinconfirm:'Войти и поставить',timeout:'Время вышло',player:'Другой игрок',computer:'Персонаж',score:'Счёт',layers:'Виртуальный гардероб'},en:{back:'← Games',title:'Play',random:'Find an opponent',friend:'Invite a friend',bot:'With companion · easy · free',join:'Join by code',code:'Room code',stake:'Stake per player',free:'No stake',rules:'Rules',cancel:'Cancel search',leave:'Resign and leave',again:'Back to lobby',waiting:'Waiting for another player',your:'Your turn',other:'Opponent’s turn',win:'You win!',lose:'You lose',draw:'Draw · stakes refunded',reserved:'Stake reserved',pot:'Pot',time:'Time left',share:'Share invite',copy:'Code copied',bid:'Raise bid',challenge:'Liar!',count:'Count',face:'Face',submit:'Choice locked. Waiting for opponent.',choose:'Make a secret choice',round:'Round',pieces:'Your dice',reveal:'Previous round reveal',consent:'I am 18+ and agree to a virtual wardrobe game. No real photos or undressing are required.',need18:'Online 18+ requires SUPER PRO / ELITE',promotion:'Pawn promotion',drawclaim:'Claim a draw',check:'Check!',preview:'Preview room',joinconfirm:'Join and stake',timeout:'Time expired',player:'Another player',computer:'Companion',score:'Score',layers:'Virtual wardrobe'},de:{back:'← Spiele',title:'Spielen',random:'Gegner finden',friend:'Freund einladen',bot:'Mit Charakter · leicht · kostenlos',join:'Mit Code beitreten',code:'Raumcode',stake:'Einsatz pro Spieler',free:'Ohne Einsatz',rules:'Regeln',cancel:'Suche abbrechen',leave:'Aufgeben und verlassen',again:'Zur Lobby',waiting:'Warte auf einen Mitspieler',your:'Du bist dran',other:'Gegner ist dran',win:'Gewonnen!',lose:'Verloren',draw:'Remis · Einsätze erstattet',reserved:'Einsatz reserviert',pot:'Pot',time:'Verbleibend',share:'Einladung teilen',copy:'Code kopiert',bid:'Gebot erhöhen',challenge:'Gelogen!',count:'Anzahl',face:'Augenzahl',submit:'Auswahl bestätigt. Warte auf Gegner.',choose:'Wähle geheim',round:'Runde',pieces:'Deine Würfel',reveal:'Aufdeckung der letzten Runde',consent:'Ich bin 18+ und stimme einem virtuellen Garderobenspiel zu. Keine echten Fotos oder Ausziehen erforderlich.',need18:'Online 18+ erfordert SUPER PRO / ELITE',promotion:'Bauernumwandlung',drawclaim:'Remis reklamieren',check:'Schach!',preview:'Raum ansehen',joinconfirm:'Beitreten mit Einsatz',timeout:'Zeit abgelaufen',player:'Anderer Spieler',computer:'Charakter',score:'Punktestand',layers:'Virtuelle Garderobe'}};
var ERR={ru:{chat_closed:'Чат сейчас закрыт',chat_invalid_text:'До 150 символов. Ссылки, имена аккаунтов и телефоны запрещены.',chat_rate:'Подожди секунду перед отправкой.',invalid_request:'Некорректный запрос',invalid_move:'Такой ход невозможен',stale_move:'Состояние изменилось. Повтори ход.',not_your_turn:'Сейчас ход соперника',invalid_bid:'Назови больше кубиков или ту же численность с большей гранью.',room_unavailable:'Комната уже закрыта или заполнена',already_playing:'Сначала заверши текущую игру',insufficient_bucks:'Недостаточно баксов',not_member:'Нет доступа к этой комнате',adult_required:'Подтверди режим 18+; нужна SUPER PRO / ELITE',bot_free_only:'С персонажем можно играть бесплатно',save_failed:'Не удалось сохранить игру. Попробуй ещё раз.'},en:{chat_closed:'Chat is closed',chat_invalid_text:'Up to 150 characters, without links, handles or phone numbers.',chat_rate:'Wait a second before sending again.',invalid_request:'Invalid request',invalid_move:'Illegal move',stale_move:'Game changed. Try again.',not_your_turn:'Wait for your turn',invalid_bid:'Increase quantity, or keep quantity and increase the face.',room_unavailable:'Room closed or full',already_playing:'Finish your current game first',insufficient_bucks:'Not enough bucks',not_member:'Room access denied',adult_required:'Confirm 18+ mode; SUPER PRO / ELITE required',bot_free_only:'Companion games are free',save_failed:'Could not save. Try again.'}};
function t(k){return (TEXT[state&&state.lang]||TEXT.en)[k]||k;}function e(tag,cls,text){var n=document.createElement(tag);if(cls)n.className=cls;if(text!==undefined)n.textContent=text;return n;}function btn(text,fn,cls){var n=e('button',cls||'',text);n.onclick=fn;return n;}function error(k){var box=document.getElementById('error');box.classList.remove('online-notice');box.textContent=(ERR[state&&state.lang]||ERR.en)[k]||k||'';if(k){void box.offsetWidth;box.classList.add('online-notice');clearTimeout(box._noticeTimer);box._noticeTimer=setTimeout(function(){box.textContent='';},4400);}}
function shareInvite(link,text){
 var url='https://t.me/share/url?url='+encodeURIComponent(link)+'&text='+encodeURIComponent(text);
 function fallback(){try{if(tg&&tg.openTelegramLink){tg.openTelegramLink(url);return;}}catch(e){}if(navigator.share){navigator.share({url:link,text:text}).catch(function(e){if(e.name!=='AbortError')location.href=url;});}else location.href=url;}
 if(tg&&tg.shareMessage&&(!tg.isVersionAtLeast||tg.isVersionAtLeast('8.0'))){fetch('/api/app/share',{method:'POST',headers:{'Content-Type':'application/json','X-Telegram-Init-Data':tg.initData},body:JSON.stringify({kind:'game'})}).then(function(r){return r.json();}).then(function(r){if(r.ok&&r.id){try{tg.shareMessage(r.id);}catch(e){fallback();}}else fallback();}).catch(fallback);}else fallback();
}
function sound(k){if(window.RDSFX)RDSFX.game(k);}function send(action,data){if(pending){if(action==='state')return Promise.resolve();return new Promise(function(resolve){setTimeout(function(){resolve(send(action,data));},80);});}pending=true;var controller=new AbortController(),abort=setTimeout(function(){controller.abort();},15000);return fetch('/api/online',{method:'POST',signal:controller.signal,headers:{'Content-Type':'application/json','X-Telegram-Init-Data':tg?tg.initData:''},body:JSON.stringify(Object.assign({action:action},data||{}))}).then(function(r){return r.json();}).then(function(res){clearTimeout(abort);pending=false;if(res.state){state=res.state;
  if(action==='join'&&res.ok&&state.room)game=state.room.game;
  if(state.room&&state.room.game!==game&&params.has('game')){
    if(['playing','waiting'].includes(state.room.status))state.otherRoom=state.room;
    state.room=null;
  }state.offset=state.server_time-Date.now()/1000;}if(!res.ok)error(res.error==='server_error'&&res.message?res.message:res.error);else if(action!=='state')error('');render();
  if(res.ok&&['start','move'].includes(action)&&state.room?.opponent==='bot'&&state.room.turn!==state.room.seat&&!closed){
    clearTimeout(timer);timer=setTimeout(poll,1350);
  }
  return res;}).catch(function(){clearTimeout(abort);pending=false;error('Network error');});}
function bucksUnit(){return state.lang==='ru'?' баксов':state.lang==='de'?' Bucks':' bucks';}
function title(g){return {dice:state.lang==='ru'?'Кости':'Liar’s Dice',connect4:(state.lang==='ru'?'4 в ряд':state.lang==='de'?'Vier gewinnt':'Connect Four'),chess:(state.lang==='ru'?'Шахматы':state.lang==='de'?'Schach':'Chess'),rps:(state.lang==='ru'?'Камень, ножницы, бумага':state.lang==='de'?'Schere, Stein, Papier':'Rock, paper, scissors'),rps18:'✊ 18+ · '+t('layers')}[g];}
function rules(g){var ru=state.lang==='ru',de=state.lang==='de';return {dice:ru?'У каждого 5 тайных кубиков. По очереди называйте, сколько кубиков одной грани есть у вас обоих. Новая ставка: большее количество или столько же с большей гранью. Единицы не джокеры. «Не верю» вскрывает кубики: ошибившийся теряет один. Без кубиков — проигрыш. На ход 90 секунд.':de?'Je 5 geheime Würfel. Biete die gemeinsame Anzahl einer Augenzahl. Erhöhe Anzahl oder bei gleicher Anzahl die Augenzahl. Einsen sind keine Joker. „Gelogen!“ deckt auf; der Verlierer verliert einen Würfel. Ohne Würfel verloren. 90 Sekunden pro Zug.':'Each player has 5 hidden dice. Bid the total number of one face across both hands. Raise count, or keep count and raise face. Ones are not wild. Challenge to reveal; the mistaken player loses a die. No dice means defeat. 90 seconds per turn.',connect4:ru?'Опускай фишки в столбцы. Собери 4 подряд по горизонтали, вертикали или диагонали. Полное поле — ничья. На ход 90 секунд.':de?'Lass Steine in Spalten fallen. Vier waagerecht, senkrecht oder diagonal gewinnen. Volles Brett: Remis. 90 Sekunden pro Zug.':'Drop counters into columns. Connect four horizontally, vertically or diagonally. Full board: draw. 90 seconds per turn.',chess:ru?'Обычные шахматы: рокировка, взятие на проходе и превращение пешки. Мат — победа. Пат и ничейные позиции возвращают ставки. На каждый ход 5 минут.':de?'Normales Schach mit Rochade, en passant und Umwandlung. Matt gewinnt; Remis erstattet Einsätze. Fünf Minuten pro Zug.':'Standard chess with castling, en passant and promotion. Checkmate wins; draws refund stakes. Five minutes per move.',rps:ru?'Тайный одновременный выбор. До 3 побед. Соперник не увидит выбор до вскрытия. На раунд 45 секунд.':de?'Geheime gleichzeitige Auswahl. Drei Siege gewinnen. 45 Sekunden pro Runde.':'Secret simultaneous choices, first to three wins. Your opponent cannot see your choice before reveal. 45 seconds per round.',rps18:ru?'Тайный выбор. Проигрыш раунда убирает один из пяти виртуальных предметов одежды. Реальные действия и фото не нужны. Выход всегда доступен; при ставке выход из начатой партии означает поражение.':de?'Geheime Auswahl. Bei Rundenverlust verschwindet eines von fünf virtuellen Kleidungsstücken. Keine echten Aktionen oder Fotos. Verlassen ist jederzeit möglich; im laufenden Spiel gilt es als Aufgabe.':'Secret choices. A round loss removes one of five virtual clothing items. No real actions or photos. You can leave anytime; leaving a live staked game forfeits the stake.'}[g];}
function confirmed(){return adultConsent;}
function lobby(){
  var box=document.getElementById('lobby');
  box.replaceChildren();box.hidden=false;document.getElementById('arena').hidden=true;
  var card=e('div','card online-entry'),summary=e('header','online-entry-title');
  var cover=e('img');cover.src='/assets/game_menu_'+(game==='rps18'?'rps':game)+'.webp';cover.alt='';
  summary.append(cover,e('h2',null,title(game).replace(/^[^\p{L}\p{N}]+/u,'')));
  card.appendChild(summary);
  if(state.otherRoom){
    const ru=state.lang==='ru',de=state.lang==='de';
    card.append(e('p','hint',(ru?'Уже идёт партия · ':de?'Laufende Partie · ':'Active match · ')+title(state.otherRoom.game)),
      btn(ru?'Завершить текущую партию':de?'Partie beenden':'End current match',()=>confirmExit(state.otherRoom),'secondary'));
    box.append(card);return;
  }
  var how=e('details','online-rules');
  how.append(e('summary',null,t('rules')),e('p','rules',rules(game)));
  card.appendChild(how);
  var adult;
  if(game==='rps18'){
    adult=e('input');adult.type='checkbox';adult.id='adult';adult.checked=adultConsent;
    adult.onchange=function(){adultConsent=adult.checked;};
    var label=e('label','adult-consent');label.append(adult,document.createTextNode(' '+t('consent')));
    card.appendChild(label);
  }
  var difficulty=e('select');
  difficulty.setAttribute('aria-label',state.lang==='ru'?'Сложность соперника':state.lang==='de'?'Schwierigkeit':'Opponent difficulty');
  [['easy','Легко','Easy','Einfach'],['normal','Обычно','Normal','Normal']].forEach(function(option){
    var item=e('option',null,option[state.lang==='ru'?1:state.lang==='de'?3:2]);
    item.value=option[0];difficulty.appendChild(item);
  });
  difficulty.value=botDifficulty;
  difficulty.onchange=function(){botDifficulty=difficulty.value;};
  var difficultyLabel=e('label','hint',difficulty.getAttribute('aria-label')+' ');
  difficultyLabel.appendChild(difficulty);card.appendChild(difficultyLabel);
  var row=e('div','online-start-options');
  [['bot', t('bot').split(' · ')[0]],['friend',t('friend')],['random',t('random')]].forEach(function(data){
    var start=btn(data[1],function(){
      if(game==='rps18'&&!confirmed()){error('adult_required');return;}
      sound('match');send('start',{kind:data[0],game:game,bet:0,adult:confirmed(),difficulty:botDifficulty});
    },data[0]==='bot'?'online-primary':'secondary');
    start.disabled=game==='rps18'&&!state.adult_allowed;
    row.appendChild(start);
  });
  card.appendChild(row);box.appendChild(card);
var join=e('div','card');join.appendChild(e('h3',null,t('join')));var input=e('input');input.id='invite';input.placeholder=t('code');input.maxLength=200;input.autocomplete='off';input.autocapitalize='characters';input.spellcheck=false;input.value=invite||state.invite||'';input.oninput=function(){invite=input.value;roomPreview=null;};join.appendChild(input);
var inspect=btn(t('preview'),function(){var value=input.value.trim().toUpperCase(),match=value.match(/(?:MATCH_|INVITE=)([0-9A-F]{8})(?:[^0-9A-F]|$)/);invite=match?match[1]:value.replace(/[\s-]/g,'');if(!/^[0-9A-F]{8}$/.test(invite)){error(state.lang==='ru'?'Введи код из 8 символов или вставь ссылку приглашения':'Enter the 8-character code or invitation link');return;}inspect.disabled=true;send('preview',{code:invite}).then(function(res){inspect.disabled=false;if(!res||!res.ok)return;roomPreview=res.preview;if(roomPreview.game==='rps18')game='rps18';lastSignature='';render();});},'secondary');join.appendChild(inspect);
if(roomPreview){var p=roomPreview;join.appendChild(e('h3',null,title(p.game)));join.appendChild(e('p',null,t('stake')+': '+p.bet+bucksUnit()));if(p.game==='rps18')join.appendChild(e('p','hint',t('consent')));var enter=btn(state.lang==='ru'?'Подтвердить и войти':state.lang==='de'?'Bestätigen und beitreten':'Confirm and join',function(){if(p.game==='rps18'&&!confirmed()){error('adult_required');document.getElementById('adult').scrollIntoView({block:'center',behavior:'smooth'});return;}enter.disabled=true;send('join',{code:p.id,bet:p.bet,adult:p.game==='rps18'&&confirmed()}).then(function(){enter.disabled=false;});});enter.id='join-confirm';enter.disabled=p.game==='rps18'&&!state.adult_allowed;join.appendChild(enter);}
box.appendChild(join);}

function move(data){if(!state.room||pending)return;sound('key');send('move',{room:state.room.id,seq:state.room.seq,move:data});}
function rpsName(choice){
  var names={ru:{rock:'Камень',paper:'Бумага',scissors:'Ножницы'},de:{rock:'Stein',paper:'Papier',scissors:'Schere'},en:{rock:'Rock',paper:'Paper',scissors:'Scissors'}};
  return (names[state.lang]||names.en)[choice];
}
function diceHand(values){
  var hand=e('div','rd-dice-hand');
  var pips=[[],[4],[0,8],[0,4,8],[0,2,6,8],[0,2,4,6,8],[0,2,3,5,6,8]];
  values.forEach(function(value){
    var die=e('span','rd-die');die.setAttribute('role','img');die.setAttribute('aria-label',String(value));
    for(var i=0;i<9;i++)die.appendChild(e('i',pips[value].includes(i)?'pip':''));
    hand.appendChild(die);
  });
  return hand;
}
function arena(){
  var g=state.room,box=document.getElementById('arena');
  var live=box.querySelector('.board.chess');
  if(live&&live.dataset.room===g.id&&g.status!=='waiting'){
    updateChess(live,g,newChessMove);
    const comment=box.querySelector('.turn-comment');
    if(comment)comment.textContent=turnComment(g);
    const clock=box.querySelector('#clock');
    if(clock)clock.hidden=g.status==='done';
    const leave=box.querySelector('button.danger');
    if(leave&&g.status==='done'){
      leave.textContent=t('again');leave.className='secondary';
      leave.onclick=()=>send('leave',{room:g.id});
    }
    tickClock();return;
  }
  box.innerHTML='';box.hidden=false;document.getElementById('lobby').hidden=true;var card=e('div','card');card.appendChild(e('h2',null,title(g.game)));card.appendChild(e('p','hint',g.opponent==='bot'?(state.companion||t('computer')):t('player')));
if(g.opponent==='bot'&&g.bet===0&&['chess','connect4'].includes(g.game)){
  var free=e('p','hint',state.lang==='ru'?'Энергия за партию · 0':state.lang==='de'?'Energie pro Partie · 0':'Energy per game · 0');
  card.appendChild(free);
  var comment=e('p','hint turn-comment',turnComment(g));
  comment.setAttribute('role','status');card.appendChild(comment);
}if(g.bet)card.appendChild(e('span','badge',t('pot')+': '+g.bet*g.players+bucksUnit()));
if(g.status==='waiting'){
  var isPrivate=g.kind==='friend',ru=state.lang==='ru',de=state.lang==='de';
  card.dataset.waitingMode=isPrivate?'friend':'random';
  card.appendChild(e('h3','status',isPrivate
    ? (ru?'Частная комната':de?'Privater Raum':'Private room')
    : (ru?'Ищем соперника онлайн':de?'Online-Gegner wird gesucht':'Searching online')));
  card.appendChild(e('p','hint',isPrivate
    ? (ru?'Друг может войти по ссылке или по коду.':de?'Dein Freund kann per Link oder Code beitreten.':'Your friend can join by link or code.')
    : (ru?'Партия начнётся, когда найдётся игрок в очереди на эту игру.':de?'Die Partie startet, sobald jemand dasselbe Spiel sucht.':'The match starts when someone queues for this game.')));
  if(isPrivate){
    var inviteLink=state.bot_username?'https://t.me/'+state.bot_username+'?start=match_'+g.id:'';
    if(inviteLink){
      var address=e('input','invite-link');
      address.readOnly=true;
      address.value=inviteLink;
      address.setAttribute('aria-label',t('share'));
      card.appendChild(address);
      card.appendChild(btn(ru?'Скопировать ссылку':de?'Link kopieren':'Copy link',function(){
        if(navigator.clipboard)navigator.clipboard.writeText(inviteLink).then(function(){error(t('copy'));}).catch(function(){address.select();});
        else address.select();
      },'secondary'));
      card.appendChild(btn(t('share'),function(){shareInvite(inviteLink,title(g.game)+' · '+g.id);}));
    }
    card.appendChild(e('p','code',g.id));
  }else{
    var indicator=e('div','online-search-pulse','● ● ●');
    indicator.setAttribute('aria-hidden','true');
    card.appendChild(indicator);
  }
}
else{var done=g.status==='done',my=g.turn===g.seat;if(done){card.appendChild(e('h2','status',g.winner===null?t('draw'):g.winner===g.seat?t('win'):t('lose')));if(g.reason==='timeout')card.appendChild(e('p',null,t('timeout')));}else if(!g.game.startsWith('rps'))card.appendChild(e('p','status',my?t('your'):t('other')));
if(g.game==='connect4'){var grid=e('div','board c4 rd-disc-board');g.board.forEach(function(row,r){row.forEach(function(piece,c){var cell=btn('',function(){move({column:c});},'cell '+(piece===1?'red':piece===2?'yellow':''));if(piece&&newDiscs&&newDiscs[r][c]===0){cell.classList.add('disc-falling');cell.style.setProperty('--fall-distance',(r+1)*-100+'%');}cell.setAttribute('aria-label',(r+1)+','+(c+1));cell.disabled=done||!my||!!g.board[0][c];grid.appendChild(cell);});});card.appendChild(grid);
  if(done&&g.winner!==null&&g.winner!==g.seat&&g.winning_line?.length===4)drawConnectFourLine(grid,g.winning_line);
}
else if(g.game==='chess'){
  var grid=e('div','board chess');
  grid.dataset.room=g.id;
  card.append(grid,e('div','chess-options'));
  updateChess(grid,g,newChessMove);
}
else if(g.game==='dice'){card.appendChild(e('p',null,t('round')+' '+g.round+' · '+g.counts[g.seat]+' / '+g.counts[1-g.seat]));card.appendChild(e('p','hint',t('pieces')));card.appendChild(diceHand(g.dice||[]));if(g.bid)card.appendChild(e('p','status',g.bid.count+' × '+['⚀','⚁','⚂','⚃','⚄','⚅'][g.bid.face-1]));if(!done&&my){var row=e('div','row'),count=e('select'),face=e('select');count.setAttribute('aria-label',t('count'));face.setAttribute('aria-label',t('face'));for(var i=1;i<=g.counts[0]+g.counts[1];i++){var o=e('option',null,i);o.value=i;count.appendChild(o);}for(var f=1;f<=6;f++){var o=e('option',null,['⚀','⚁','⚂','⚃','⚄','⚅'][f-1]);o.value=f;face.appendChild(o);}count.value=g.bid?g.bid.count:1;face.value=g.bid&&g.bid.face<6?g.bid.face+1:1;if(g.bid&&g.bid.face===6)count.value=Math.min(g.counts[0]+g.counts[1],g.bid.count+1);row.appendChild(count);row.appendChild(face);card.appendChild(row);card.appendChild(btn(t('bid'),function(){move({type:'bid',count:Number(count.value),face:Number(face.value)});}));if(g.bid)card.appendChild(btn(t('challenge'),function(){sound('reveal');move({type:'challenge'});},'secondary'));}if(g.reveal){var reveal=e('div','card reveal');reveal.appendChild(e('b',null,t('reveal')));g.reveal.dice.forEach(function(hand,i){reveal.append(e('p','hint',i===g.seat?t('pieces'):g.opponent==='bot'?t('computer'):t('player')),diceHand(hand));});reveal.appendChild(e('p','hint',g.reveal.actual+' × '+g.reveal.bid.face));card.appendChild(reveal);}}
else{card.appendChild(e('p','status',t('score')+' '+g.scores[g.seat]+' : '+g.scores[1-g.seat]));if(g.game==='rps18'){var clothes=['🧥','👟','🧦','👕','👖'];card.appendChild(e('p','wardrobe',clothes.slice(Math.min(5,g.scores[1-g.seat])).join(' ')));card.appendChild(e('p','wardrobe',clothes.slice(Math.min(5,g.scores[g.seat])).join(' ')));card.appendChild(e('p','hint',t('layers')));}if(g.last){card.appendChild(e('h3','reveal',g.last.choices.map(function(_,index){return rpsName(g.last.choices[(index+g.seat)%2]);}).join(' / ')));}if(!done){card.appendChild(e('p',null,g.submitted?t('submit'):t('choose')));var row=e('div','rd-rps-actions');['rock','paper','scissors'].forEach(function(choice){var b=btn(rpsName(choice),function(){move({choice:choice});},'rd-rps-choice '+choice);var token=e('i','rps-token');token.setAttribute('aria-hidden','true');b.prepend(token);b.disabled=g.submitted;row.appendChild(b);});card.appendChild(row);}}}
if(g.status!=='done'){var clock=e('p','hint');clock.id='clock';card.appendChild(clock);}card.appendChild(btn(g.status==='waiting'?(g.kind==='friend'?(state.lang==='ru'?'Закрыть комнату':state.lang==='de'?'Raum schließen':'Close room'):t('cancel')):g.status==='done'?t('again'):t('leave'),function(){var go=function(ok){if(ok){selected=null;send('leave',{room:g.id});}};if(g.status==='playing'&&['chess','connect4'].includes(g.game)){confirmExit(g);return;}if(g.status==='playing'){if(tg&&tg.showConfirm)tg.showConfirm(t('leave')+'? '+g.bet+bucksUnit(),go);else go(confirm(t('leave')+'? '+g.bet+bucksUnit()));}else go(true);},g.status==='playing'?'danger':'secondary'));box.appendChild(card);tickClock();}
function drawConnectFourLine(grid,points){
  const cells=points.map(([row,col])=>grid.children[row*7+col]);
  if(cells.some(cell=>!cell))return;
  cells.forEach(cell=>cell.classList.add('c4-winning-cell'));
  const line=e('span','c4-winning-line');
  line.setAttribute('aria-hidden','true');
  grid.append(line);
  requestAnimationFrame(()=>{
    if(!grid.isConnected)return;
    const board=grid.getBoundingClientRect();
    const first=cells[0].getBoundingClientRect(), last=cells[3].getBoundingClientRect();
    const scale=board.width/grid.offsetWidth;
    if(!scale||!grid.clientWidth||!grid.clientHeight)return;
    const x=(first.left+first.width/2-board.left)/scale-grid.clientLeft;
    const y=(first.top+first.height/2-board.top)/scale-grid.clientTop;
    const dx=(last.left+last.width/2-first.left-first.width/2)/scale;
    const dy=(last.top+last.height/2-first.top-first.height/2)/scale;
    line.style.left=100*x/grid.clientWidth+'%';
    line.style.top=100*y/grid.clientHeight+'%';
    line.style.width=100*Math.hypot(dx,dy)/grid.clientWidth+'%';
    line.style.setProperty('--win-angle',Math.atan2(dy,dx)+'rad');
  });
}
function tickClock(){var n=document.getElementById('clock');if(!n||!state||!state.room)return;if(state.room.paused){n.textContent=state.lang==='ru'?'Партия на паузе · техработы':'Match paused · maintenance';return;}var seconds=Math.max(0,Math.ceil(state.room.deadline-(Date.now()/1000+(state.offset||0))));n.textContent=t('time')+': '+Math.floor(seconds/60)+':'+String(seconds%60).padStart(2,'0');}
var roomPanel=null;
var roomPanelId=null;
var roomChatView=null;
var socialLabels={
 ru:{title:'Общение в партии',mute:'Скрыть общение',unmute:'Показать общение',allow:'Включить чат',disable:'Выключить чат',waiting:'Чат откроется, когда оба игрока согласятся.',prompt:'Сообщение сопернику',send:'Отправить',me:'Ты',other:'Соперник'},
 en:{title:'Match chat',mute:'Hide chat',unmute:'Show chat',allow:'Enable chat',disable:'Disable chat',waiting:'Both players must enable chat.',prompt:'Message your opponent',send:'Send',me:'You',other:'Opponent'},
 de:{title:'Partiechat',mute:'Chat ausblenden',unmute:'Chat anzeigen',allow:'Chat aktivieren',disable:'Chat deaktivieren',waiting:'Beide müssen zustimmen.',prompt:'Nachricht',send:'Senden',me:'Du',other:'Gegner'}
};
function renderSocial(room){
  var options=room&&room.social;
  if(!options){if(roomPanel)roomPanel.remove();roomPanel=null;roomPanelId=null;return;}
  var words=socialLabels[state.lang]||socialLabels.en;
  if(roomPanelId!==room.id){
    if(roomPanel)roomPanel.remove();
    roomPanelId=room.id;
    roomPanel=e('section','card match-social');
    var title=e('h3',null,words.title);
    var mute=btn(words.mute,function(){
      var show=roomChatView.body.hidden;
      roomChatView.body.hidden=!show;
      mute.textContent=show?words.mute:words.unmute;
    },'secondary');
    var body=e('div','match-social-body'),reactionRow=e('div','match-reactions'),history=e('div','match-history');
    history.setAttribute('role','log');
    options.reactions.forEach(function(value){
      reactionRow.appendChild(btn(value,function(){send('reaction',{room:room.id,value:value});},'secondary'));
    });
    var consent=btn(words.allow,function(){send('chat_consent',{room:room.id,value:!state.room.social.accepted});},'secondary');
    var info=e('p','hint',words.waiting);
    var form=e('form','match-compose'),field=e('input'),submit=e('button',null,words.send);
    field.maxLength=150;field.placeholder=words.prompt;field.setAttribute('aria-label',words.prompt);
    submit.type='submit';
    form.append(field,submit);
    form.onsubmit=function(event){
      event.preventDefault();
      var value=field.value.trim();
      if(!value||submit.disabled)return;
      submit.disabled=true;
      send('chat',{room:room.id,value:value}).then(function(result){
        if(result&&result.ok&&field.value.trim()===value)field.value='';
      }).finally(function(){submit.disabled=false;});
    };
    body.append(history,reactionRow,consent,info,form);roomPanel.append(title,mute,body);
    document.getElementById('arena').after(roomPanel);
    roomChatView={body:body,history:history,consent:consent,info:info,form:form,signature:null};
  }
  var view=roomChatView;
  view.consent.hidden=!options.text_available;
  view.consent.textContent=options.accepted?words.disable:words.allow;
  view.info.hidden=!options.text_available||options.text_open;
  view.form.hidden=!options.text_open;
  if(!options.text_open)view.form.querySelector('input').value='';
  var signature=JSON.stringify(options.events);
  if(signature!==view.signature){
    view.signature=signature;
    view.history.replaceChildren();
    options.events.forEach(function(event){
      var line=e('p',event.mine?'from-me':'from-rival');
      line.append(e('small',null,event.mine?words.me:words.other),e('span',null,event.text));
      view.history.appendChild(line);
    });
    view.history.scrollTop=view.history.scrollHeight;
  }
}
function turnComment(g){
    if(!g.seq)return '';
    var reply=g.status==='done'
      ? (state.lang==='ru'?'Спасибо за партию!':state.lang==='de'?'Danke für das Spiel!':'Thanks for the game!')
      : g.turn===g.seat
        ? (state.lang==='ru'?'Мой ход готов. Теперь ты.':state.lang==='de'?'Mein Zug ist fertig. Du bist dran.':'I’ve played my move. Your turn.')
        : (state.lang==='ru'?'Секунду, думаю над ходом…':state.lang==='de'?'Moment, ich überlege …':'One moment, I’m thinking…');
    return (state.companion||t('computer'))+' · '+reply;
}
function updateChess(grid,g,movePlayed){
  const card=grid.parentElement, done=g.status==='done', my=g.turn===g.seat;
  const pieces={};
  g.fen.split(' ')[0].split('/').forEach((row,r)=>{
    let c=0;
    for(const piece of row){
      if(/[1-8]/.test(piece))c+=Number(piece);
      else pieces['abcdefgh'[c++]+(8-r)]=piece;
    }
  });
  const legal=g.legal||[];
  const from=movePlayed?.slice(0,2),to=movePlayed?.slice(2,4);
  if(movePlayed||done)selected=null;
  const captured=new Set();
  if(movePlayed){
    captured.add(to);
    if(from[0]!==to[0]&&pieces[to]?.toLowerCase()==='p')captured.add(to[0]+from[1]);
  }
  if(!grid.children.length){
    for(let n=0;n<64;n++){
      const k=g.seat===0?n:63-n, r=Math.floor(k/8),c=k%8;
      const cell=e('button','square'+((r+c)%2?' dark':''));
      cell.dataset.square='abcdefgh'[c]+(8-r);
      grid.append(cell);
    }
  }
  const extra=card.querySelector('.chess-options');
  extra.replaceChildren();
  for(const cell of grid.children){
    const sq=cell.dataset.square, piece=pieces[sq];
    let art=cell.querySelector('img:not(.captured)');
    if(art&&art.alt!==piece){
      if(captured.has(sq)&&art.animate&&!matchMedia('(prefers-reduced-motion: reduce)').matches){
        const ghost=art;
        ghost.classList.add('captured');
        ghost.setAttribute('aria-hidden','true');
        ghost.animate([{opacity:1},{transform:'translateY(-24%) scale(1.12)',opacity:.85,offset:.52},
          {opacity:0,filter:'blur(5px)',transform:'translateY(-60%) scale(.7)'}],
          {delay:130,duration:400,fill:'both'}).onfinish=()=>ghost.remove();
      }else art.remove();
      art=null;
    }
    if(piece&&!art){
      art=e('img');
      art.src='/assets/chess_'+(piece===piece.toUpperCase()?'white':'black')+'_'+piece.toLowerCase()+'.svg';
      art.alt=piece;cell.append(art);
    }
    const targets=legal.filter(m=>m.slice(0,2)===selected&&m.slice(2,4)===sq);
    cell.classList.toggle('selected',selected===sq);
    cell.classList.toggle('legal',!!targets.length);
    cell.disabled=done||!my||g.paused;
    cell.setAttribute('aria-label',sq+(piece?' '+piece:''));
    cell.onclick=()=>{
      if(targets.length>1){
        extra.replaceChildren(e('p',null,t('promotion')));
        const row=e('div','row');
        for(const choice of targets)row.append(btn(({q:'♛',r:'♜',b:'♝',n:'♞'})[choice[4]],()=>move({move:choice})));
        extra.append(row);
      }else if(targets.length)move({move:targets[0]});
      else {
        selected=selected!==sq&&legal.some(m=>m.startsWith(sq))?sq:null;
        updateChess(grid,g,null);
      }
    };
  }
  if(g.check)extra.append(e('p','progress',t('check')));
  if(!done&&my&&g.claim_draw)extra.append(btn(t('drawclaim'),()=>move({type:'claim_draw'}),'secondary'));
  card.querySelector('.status').textContent=done?t(g.winner===null?'draw':g.winner===g.seat?'win':'lose')+(g.reason==='timeout'?' · '+t('timeout'):''):t(my?'your':'other');
  if(movePlayed)animateChess(grid,movePlayed);
}
function confirmExit(room,after){
  if(document.querySelector('.exit-game'))return;
  const dialog=e('dialog','exit-game');
  const ru=state.lang==='ru',de=state.lang==='de';
  dialog.append(e('h3',null,ru?'При выходе партия завершится':de?'Beim Verlassen endet die Partie':'Leaving ends this match'),
    e('p',null,title(room.game)),btn(ru?'Отмена':de?'Abbrechen':'Cancel',()=>dialog.close(),'secondary'),
    btn(ru?'Завершить':de?'Beenden':'End match',async()=>{
      dialog.close();
      const res=await send('leave',{room:room.id});
      if(res?.ok){selected=null;if(after)after();}
    },'danger'));
  dialog.onclose=()=>dialog.remove();
  document.body.append(dialog);dialog.showModal();
}
function backToGames(){
  if(window.__rdNav)window.__rdNav('activities');else location.href='/play';
}
function animateChess(grid,move){
  if(!move||matchMedia('(prefers-reduced-motion: reduce)').matches)return;
  // The grid is attached at the end of arena().
  requestAnimationFrame(function(){
    if(!grid.isConnected)return;
    var from=move.slice(0,2),to=move.slice(2,4);
    function slide(start,end){
      var source=grid.querySelector('[data-square="'+start+'"]');
      var target=grid.querySelector('[data-square="'+end+'"]');
      var piece=target&&target.querySelector('img:not(.captured)');
      if(!source||!piece||!piece.animate)return;
      var a=source.getBoundingClientRect(),b=target.getBoundingClientRect();
      target.style.zIndex='1';
      var animation=piece.animate([{transform:'translate('+(a.left-b.left)+'px,'+(a.top-b.top)+'px)'},{transform:'none'}],{duration:360,easing:'cubic-bezier(.25,.75,.25,1)'});
      animation.onfinish=function(){target.style.zIndex='';};
    }
    slide(from,to);
    if((from==='e1'||from==='e8')&&/[cg]/.test(to[0])&&from[1]===to[1]&&grid.querySelector('[data-square="'+to+'"] img[alt="k" i]')){
      slide((to[0]==='g'?'h':'a')+to[1],(to[0]==='g'?'f':'d')+to[1]);
    }
  });
}
function render(){if(!state)return;var next=state.room;if(next&&oldRoom&&next.id===oldRoom.id){if(next.status==='done'&&oldRoom.status!=='done')sound(next.winner===next.seat?'win':next.winner===null?'reveal':'loss');else if(next.seq!==oldRoom.seq)sound(next.game==='dice'?'dice':next.game==='chess'?'chess':next.game.startsWith('rps')?'reveal':'counter');}newDiscs=next&&oldRoom&&next.id===oldRoom.id&&next.seq!==oldRoom.seq?oldRoom.board:null;newChessMove=next&&oldRoom&&oldRoom.id===next.id&&next.moves&&next.moves.length===oldRoom.moveCount+1?next.moves[next.moves.length-1]:null;oldRoom=next?{id:next.id,seq:next.seq,status:next.status,board:next.board,moveCount:(next.moves||[]).length}:null;document.documentElement.lang=state.lang;document.getElementById('back').textContent=t('back');var wallet=document.getElementById('balance');wallet.textContent=Number(state.bucks).toLocaleString(state.lang||'ru');wallet.setAttribute('aria-label',wallet.textContent+bucksUnit());renderSocial(state.room);var boardState=state.room?{...state.room,social:undefined}:null;var sig=JSON.stringify([boardState,state.otherRoom?.id,state.lang,state.bucks,roomPreview]);if(sig===lastSignature)return;lastSignature=sig;if(state.room)arena();else lobby();}
var soundButton=document.getElementById('sound');function soundLabel(){var on=true;try{on=localStorage.getItem('rd_sound')!=='off';}catch(e){}soundButton.classList.add('rd-sound-icon');soundButton.setAttribute('aria-pressed',String(on));soundButton.setAttribute('aria-label',state&&state.lang==='ru'?'Звук':'Sound');}soundLabel();soundButton.onclick=function(){try{localStorage.setItem('rd_sound',localStorage.getItem('rd_sound')==='off'?'on':'off');}catch(e){}soundLabel();sound('key');};
window.rdConfirmGameExit=function(after){
  const room=state?.room;
  if(!room||!['playing','waiting'].includes(room.status))return false;
  confirmExit(room,after);return true;
};
document.getElementById('back').onclick=function(){
  if(!window.rdConfirmGameExit(backToGames))backToGames();
};
function poll(){if(closed)return;if(pending){timer=setTimeout(poll,1000);return;}send('state').then(function(){if(!closed)timer=setTimeout(poll,state&&state.room?1000:4000);});}window.addEventListener('pagehide',function(){closed=true;clearTimeout(timer);});window.addEventListener('pageshow',function(e){if(e.persisted){closed=false;poll();}});window.__rdPause=function(){closed=true;clearTimeout(timer);};window.__rdResume=function(){if(closed){closed=false;poll();}};document.addEventListener('visibilitychange',function(){if(!document.hidden&&!closed){clearTimeout(timer);poll();}});setInterval(tickClock,1000);poll();
})();
</script></body></html>'''
