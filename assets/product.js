(function () {
  "use strict";
  // The shell already composites its same-origin game and store frames.
  // Telegram Web can itself host the shell inside a cross-origin frame.
  let insideApp = false;
  try {
    insideApp = window.parent !== window &&
      window.parent.document.documentElement.hasAttribute("data-rd-surface");
  } catch (_) {}
  document.documentElement.dataset.rdSurface = insideApp ? "embedded" : "root";

  function node(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text !== undefined) e.textContent = text;
    return e;
  }
  function button(text, fn, cls) {
    var b = node("button", cls === undefined ? "pd-button" : cls, text);
    b.type = "button";
    b.onclick = fn;
    return b;
  }
  function icon(key) {
    var paths = {
      chat: "M5 5h14v11H9l-4 4z",
      places: "M19 10c0 5-7 11-7 11S5 15 5 10a7 7 0 1114 0zM12 7v5m-2-2h4",
      activities: "M5 6h14v14H5zM8 3v6m8-6v6M5 11h14",
      wardrobe: "M7 6l5 3 5-3 5 5-4 3v7H6v-7l-4-3z",
      profile: "M16 7a4 4 0 11-8 0 4 4 0 018 0zM4 21c0-9 16-9 16 0",
      back: "M15.5 5l-7 7 7 7",
      settings: "M4 7h16M8 3v8M4 17h16m-5-4v8",
      goods: "M3 9l2-5h14l2 5v3H3zM5 12v8h14v-8M10 20v-5h4v5",
      lock: "M7 10V7a5 5 0 0110 0v3M5 10h14v11H5zM12 14v3",
      hanger: "M10 7a2 2 0 114 0c0 1-2 2-2 3l8 5a1 1 0 01-.5 2h-15A1 1 0 014 15l8-5",
      shop: "M4 8h16l-2 13H6zM9 8V5a3 3 0 016 0v3",
      channel: "M3 11l18-7-4 16-6-5-3 3v-4zm5 3l8-6",
      forward: "M9 5l7 7-7 7",
      refresh: "M19 11a7 7 0 1 0-2 6m2-11v5h-5",
      close: "M6 6l12 12M18 6L6 18",
      document: "M6 3h8l4 4v14H6zM14 3v5h4M9 12h6m-6 4h6",
    };
    var s = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    s.setAttribute("viewBox", "0 0 24 24");
    s.setAttribute("aria-hidden", "true");
    var p = document.createElementNS(s.namespaceURI, "path");
    p.setAttribute("d", paths[key] || paths.activities);
    p.setAttribute("fill", "none");
    p.setAttribute("stroke", "currentColor");
    p.setAttribute("stroke-width", "1.65");
    p.setAttribute("stroke-linecap", "round");
    p.setAttribute("stroke-linejoin", "round");
    s.appendChild(p);
    return s;
  }
  function modal(title) {
    var d = node("dialog", "pd-sheet"),
      header = node("header", "pd-sheet-head");
    header.appendChild(node("h2", "", title));
    var close = button(
      "",
      function () {
        d.close();
      },
      "pd-icon-button",
    );
    close.setAttribute("aria-label", "Закрыть");
    close.appendChild(icon("close"));
    header.appendChild(close);
    d.appendChild(header);
    d.addEventListener("close", function () {
      d.remove();
    });
    document.body.appendChild(d);
    d.showModal();
    return d;
  }
  function documentLink(path, label, className, iconOnly) {
    var link = node("a", className);
    link.href = path;
    link.target = "_blank";
    link.rel = "noopener";
    link.appendChild(icon("document"));
    if (iconOnly) {
      link.setAttribute("aria-label", label);
      link.title = label;
    } else link.appendChild(node("span", "", label));
    return link;
  }
  function heading(host, title) {
    var h = node("header", "pd-heading");
    h.appendChild(node("h1", "", title));
    host.appendChild(h);
  }
  var jobInfo = {
    farm: ["Тихий сад", "Урожай между встречами", "garden_courtyard"],
    courier: ["Кофейня", "Три напитка по рецепту", "shift_brewer"],
    mine: ["Конвейер", "Сканируй груз и выбери линию", "shift_conveyor"],
    dig: ["Почта", "Посылки по адресам", "station_mail"],
    clicker: ["Взлом", "Коды, контакты и трассировка", "station_terminal"],
    workshop: ["Трубы", "Проведи поток", "station_pipes"],
    scientist: ["Учёный", "Сортируй жидкости по цветам", "work_scientist"],
    catch: ["Заказ", "Лови нужные предметы", "activity_basket"],
  };
  var localizedJobs = {
  "farm": [
    "Quiet Garden",
    "Harvest between visits",
    "Stiller Garten",
    "Ernte zwischen Treffen"
  ],
  "courier": [
    "Café",
    "Make three drinks from recipes",
    "Café",
    "Drei Getränke nach Rezept"
  ],
  "mine": [
    "Conveyor",
    "Scan cargo and choose a lane",
    "Förderband",
    "Fracht scannen und Spur wählen"
  ],
  "dig": [
    "Post office",
    "Sort parcels by address",
    "Post",
    "Pakete nach Adresse sortieren"
  ],
  "clicker": [
    "Hacking",
    "Codes, terminals and circuits",
    "Hacken",
    "Codes, Kontakte und Leitungen"
  ],
  "workshop": [
    "Pipes",
    "Route the flow",
    "Rohre",
    "Leite den Strom"
  ],
  "scientist": [
    "Scientist",
    "Sort liquids by color",
    "Labor",
    "Flüssigkeiten nach Farben sortieren"
  ],
  "catch": [
    "Orders",
    "Catch the right items",
    "Aufträge",
    "Fange die richtigen Gegenstände"
  ]
};
  function serviceBlocked(state, key) {
    var service = state.service || {},
      staff = state.staff || {};
    return (
      (service.sections || []).indexOf(key) >= 0 &&
      (staff.permissions || []).indexOf("preview") < 0
    );
  }
  function activityCard(key, ctx) {
    var info = jobInfo[key],
      b = button(
        "",
        function () {
          ctx.navigate("work", "/work?game=" + key);
        },
        "pd-activity-card",
      );
    b.dataset.job = key;
    var art = node("img", "pd-object");
    art.src = "/assets/" + info[2] + ".webp";
    art.alt = "";
    b.appendChild(art);
    var text = node("span", "pd-card-copy");
    const [titleEn, descriptionEn, titleDe, descriptionDe] = localizedJobs[key];
    text.appendChild(node("strong", "", ctx.tr(info[0],titleEn,titleDe)));
    text.appendChild(node("small", "", ctx.tr(info[1],descriptionEn,descriptionDe)));
    b.appendChild(text);
    b.appendChild(node("span", "pd-card-arrow", "↗"));
    return b;
  }
  function activities(host, ctx) {
    host.innerHTML = "";
    host.classList.add("pd-screen");
    heading(host, ctx.tr("Развлечения","Activities","Unterhaltung"));
    var tabs = node("div", "pd-segment");
    tabs.style.setProperty("--pool-index", host.dataset.pool === "games" ? 1 : 0);
    [
      ["work", ctx.tr("Работа","Work","Arbeit")],
      ["games", ctx.tr("Игры","Games","Spiele")],
    ].forEach(function (pair) {
      var b = button(
        pair[1],
        function () {
          var previous=host.querySelector('.pd-segment');
          if(previous)previous.style.setProperty('--pool-index',pair[0]==='games'?1:0);
          host.dataset.pool=pair[0];
          clearTimeout(host._poolTimer);host._poolTimer=setTimeout(function(){activities(host,ctx);},window.matchMedia('(prefers-reduced-motion: reduce)').matches?0:330);
        },
        host.dataset.pool === pair[0] ||
          (!host.dataset.pool && pair[0] === "work")
          ? "on"
          : "",
      );
      b.dataset.pool = pair[0];
      b.setAttribute("aria-pressed", String(b.classList.contains("on")));
      tabs.appendChild(b);
    });
    host.appendChild(tabs);
    var selected = host.dataset.pool || "work",
      data = (ctx.state.activity_pools || {})[selected] || {},
      blocked = serviceBlocked(ctx.state, selected);
    if (data.mode === "hidden" || blocked) {
      var empty = node("section", "pd-empty");
      empty.appendChild(icon("settings"));
      empty.appendChild(
        node("h2", "", blocked ? ctx.tr("Готовим обновление","Preparing an update","Update in Vorbereitung") : ctx.tr("Сейчас здесь тихо","Quiet for now","Gerade ist es ruhig")),
      );
      empty.appendChild(
        node(
          "p",
          "pd-caption",
          blocked
            ? ctx.state.service.reason ||
                ctx.tr("Раздел скоро вернётся. Чат и профиль работают.","This section will return soon. Chat and profile are available.","Dieser Bereich kommt bald zurück. Chat und Profil sind verfügbar.")
            : ctx.tr("Этот пул временно скрыт. Прогресс сохранён.","These activities are temporarily hidden. Your progress is saved.","Diese Aktivitäten sind vorübergehend ausgeblendet. Dein Fortschritt bleibt gespeichert."),
        ),
      );
      host.appendChild(empty);
      return;
    }
    host.appendChild(
      node(
        "div",
        "pd-section-label",
        data.mode === "all" ? ctx.tr("Все занятия доступны","All activities","Alle Aktivitäten") : ctx.tr("Сегодня для тебя","For you today","Heute für dich"),
      ),
    );
    var grid = node("div", "pd-activity-grid");
    host.appendChild(grid);
    if (selected === "work") {
      grid.appendChild(activityCard("farm", ctx));
      (data.active || []).forEach(function (key) {
        if (jobInfo[key]) grid.appendChild(activityCard(key, ctx));
      });
      host.appendChild(
        node(
          "p",
          "pd-caption",
          ctx.tr("Заработок без платы за вход. Взятый заказ можно закончить после смены дня.","Jobs are free to start. Finish a job any time after accepting it.","Die Arbeit hat keine Startgebühr. Begonnene Aufträge bleiben verfügbar."),
        ),
      );
    } else {
      grid.classList.add("games-activity-grid");
      Array.from(new Set(["dots"].concat(data.active || []))).forEach(function (key) {
        var names = {
            chess: ctx.tr("Шахматы","Chess","Schach"),
            connect4: ctx.tr("Четыре в ряд","Connect Four","Vier gewinnt"),
            cities: ctx.tr("Города","Cities","Städte"),
            fleet: ctx.tr("Морской бой","Battleship","Schiffe versenken"),
            dots: ctx.tr("Точки и квадраты","Dots and Boxes","Käsekästchen"),
          },
          b = button(
            "",
            function () {
              ctx.navigate(
                "games",
                ["cities", "fleet", "dots"].includes(key)
                  ? "/play?game=" + key
                  : "/online?game=" + key,
              );
            },
            "pd-activity-card",
          );
        var art = node("img","pd-object");
        b.dataset.game=key;
        art.src="/assets/game_menu_"+key+".webp";
        art.alt="";
        if(key==="cities")art.classList.add("pd-city-cover");
        b.appendChild(art);
        var copy = node("span", "pd-card-copy");
        copy.appendChild(node("strong", "", names[key]));
        copy.appendChild(node("small", "", ["cities","fleet"].includes(key) ? ctx.tr("С персонажем","With your companion","Mit deinem Charakter") : key==="dots" ? ctx.tr("На одном экране","On one screen","Auf einem Bildschirm") : ctx.tr("С персонажем, другом или онлайн","With your companion, a friend or online","Mit Charakter, Freunden oder online")));
        b.appendChild(copy);
        b.appendChild(node("span", "pd-card-arrow", "↗"));
        grid.appendChild(b);
      });

    }
    const key="rd-favorites-"+selected;
    let pins=[];
    try {
      const saved=JSON.parse(localStorage.getItem(key));
      if(Array.isArray(saved))pins=saved;
    }catch(_){}
    const cards=Array.from(grid.children);
    cards.forEach(card=>{
      const id=card.dataset.job||card.dataset.game;
      const label=card.querySelector("strong").textContent;
      const pin=button("",()=>{
        pins=pins.includes(id)?pins.filter(p=>p!==id):pins.concat(id);
        try{localStorage.setItem(key,JSON.stringify(pins));}catch(_){}
        mark();arrange();
      },"activity-pin");
      function mark(){
        const on=pins.includes(id);
        card.classList.toggle("favorite",on);
        pin.setAttribute("aria-pressed",String(on));
        pin.setAttribute("aria-label",(on?ctx.tr("Убрать из избранного · ","Remove favorite · ","Favorit entfernen · "):ctx.tr("В избранное · ","Add favorite · ","Als Favorit markieren · "))+label);
        pin.textContent=on?"★":"☆";
      }
      const holder=node("div","activity-tile");
      if(id==="farm")holder.classList.add("wide");
      grid.append(holder);
      holder.append(card,pin);
      mark();
    });
    const allTiles=Array.from(grid.children);
    function arrange(){
      const tiles=allTiles.slice();
      tiles.sort((a,b)=>Number(b.firstChild.classList.contains("favorite"))-Number(a.firstChild.classList.contains("favorite")))
        .forEach(tile=>grid.append(tile));
    }
    arrange();
  }
  function duration(seconds, lang) {
    return (
      (Math.floor(seconds / 60) ? Math.floor(seconds / 60) + (lang === "ru" ? " мин " : " min ") : "") +
      (seconds % 60 ? (seconds % 60) + (lang === "ru" ? " с" : " s") : "")
    );
  }
  var placePrivacy = "all";
  function placePrivacyIcon(privacy, title) {
    if (privacy !== "private" && privacy !== "semi_private") return null;
    const indicator = node("span", "place-privacy");
    indicator.setAttribute("role", "img");
    indicator.setAttribute("aria-label", title);
    indicator.append(icon("lock"));
    if (privacy === "private") indicator.append(icon("lock"));
    return indicator;
  }
  function places(host, ctx) {
    host.innerHTML = "";
    host.classList.add("pd-screen");
    var lang = ctx.state.lang || (ctx.state.settings || {}).lang || document.documentElement.lang || "ru";
    function label(ru, en, de) { return lang === "en" ? en : lang === "de" ? de : ru; }
    heading(host, label("Куда пойдём?", "Where to?", "Wohin geht’s?"));
    if (ctx.state.illness) {
      host.appendChild(node("p", "pd-caption", label(
        "Персонаж болеет дома. Встречи снова будут доступны после выздоровления.",
        "Your character is resting at home. You can meet again after recovery.",
        "Dein Charakter ruht sich zu Hause aus. Nach der Genesung könnt ihr euch wieder treffen."
      )));
      host.appendChild(button(label("Перейти в переписку", "Open chat", "Nachrichten öffnen"), function () { ctx.navigate("chat"); }));
      host.appendChild(button(label("Аптека", "Pharmacy", "Apotheke"), function () { ctx.navigate("shop", "/shop?category=medicine"); }, "pd-button secondary"));
      return;
    }
    var filters = node("div", "pd-place-filters");
    var privacyLabels = {
      all: label("Все", "All", "Alle"),
      public: label("Публичные", "Public", "Öffentlich"),
      semi_private: label("Полуприватные", "Semi-private", "Halbprivat"),
      private: label("Приватные", "Private", "Privat")
    };
    const account = window.Telegram?.WebApp?.initDataUnsafe?.user?.id || 'local';
    const storageKey = "rd-place-pins:" + account;
    let pins = new Set();
    try {
      const saved = JSON.parse(localStorage.getItem(storageKey));
      if (Array.isArray(saved)) pins = new Set(saved);
    } catch (_) {}
    var grid = node("div", "pd-place-grid");
    host.append(filters, grid);
    function draw() {
      filters.replaceChildren();
      grid.replaceChildren();
      Object.keys(privacyLabels).forEach(function (key) {
        var filter = button(privacyLabels[key], function () {
          placePrivacy = key;
          draw();
          filters.querySelector('[aria-pressed="true"]').focus({preventScroll:true});
        });
        filter.setAttribute("aria-pressed", String(key === placePrivacy));
        filters.appendChild(filter);
      });
      (ctx.state.destinations || []).filter(function (place) {
        return placePrivacy === "all" || place.privacy === placePrivacy;
      }).sort((a, b) =>
        Number(pins.has(b.key)) - Number(pins.has(a.key)) ||
        Number(!!b.featured) - Number(!!a.featured)
      ).forEach(function (place) {
      var current = ctx.state.conversation && ctx.state.conversation.location === place.key &&
        !(ctx.state.journey && ctx.state.journey.active);
      var b = button(
        "",
        function () {
          if (current) { ctx.navigate("chat"); return; }
          var d = modal(place.label),
            img = node("img", "pd-place-preview");
          img.src = place.background;
          img.alt = "";
          d.appendChild(img);
          if (place.description) d.appendChild(node("p", "pd-caption", place.description));
          d.appendChild(
            node(
              "p",
              "pd-caption",
              label("Дорога в игре · ", "Travel time · ", "Fahrzeit · ") + duration(place.seconds, lang),
            ),
          );
          var needsTicket = place.ticket_price > 0 && !place.has_ticket;
          d.appendChild(
            node(
              "p",
              "pd-caption",
              needsTicket
                ? label("Билет · ", "Ticket · ", "Ticket · ") + place.ticket_price + label(" баксов", " bucks", " Bucks")
                : place.has_ticket
                  ? label("Билет в запасе", "Ticket ready", "Ticket vorhanden")
                  : label("Свободный вход", "Free entry", "Freier Eintritt"),
            ),
          );
          var departure = button(
            needsTicket ? label("Купить билет", "Buy ticket", "Ticket kaufen") : label("Поехать сейчас", "Go now", "Jetzt losfahren"),
            async function () {
              if (!needsTicket) { d.close(); ctx.go(place.key); return; }
              departure.disabled = true;
              feedback.textContent = "";
              try {
                var result = await ctx.buyTicket(place.key);
                if (!result.ok) { feedback.textContent = result.error; return; }
                needsTicket = false;
                departure.textContent = label("Поехать сейчас", "Go now", "Jetzt losfahren");
                feedback.textContent = label("Билет в запасе", "Ticket ready", "Ticket vorhanden");
              } catch (error) {
                feedback.textContent = label("Не удалось проверить покупку", "Could not verify the purchase", "Kauf konnte nicht bestätigt werden");
              } finally { departure.disabled = false; }
            }
          );
          var feedback = node("p","pd-caption");
          feedback.setAttribute("role","status");
          d.append(departure,feedback);
        },
        "pd-place-card",
      );
      var img = node("img");
      img.src = place.background;
      img.alt = "";
      img.loading = "lazy";
      b.appendChild(img);
      var caption = node("span");
      caption.append(node("strong", "", place.label));
      const meta = node("span", "place-meta");
      meta.append(node("small", "", current
        ? label("Вернуться в чат", "Return to chat", "Zurück zum Chat")
        : duration(place.seconds, lang)));
      const privacy = placePrivacyIcon(place.privacy, privacyLabels[place.privacy]);
      if (privacy) meta.append(privacy);
      caption.append(meta);
      var status = current ? label("Вы здесь", "You’re here", "Ihr seid hier")
        : place.has_ticket ? label("Билет есть", "Ticket ready", "Ticket vorhanden")
        : place.ticket_price ? place.ticket_price + label(" баксов", " bucks", " Bucks")
        : label("Свободный вход", "Free entry", "Freier Eintritt");
      var badge = node("small", "place-admission", status);
      if (current) b.setAttribute("aria-current", "location");
      b.append(badge, caption);
      if (place.featured) {
        caption.append(node("small", "place-mood", label("Настроение ×2", "Mood ×2", "Stimmung ×2")));
      }
      const tile = node("div", "pd-place-tile" + (place.featured ? " featured" : ""));
      const pinned = pins.has(place.key);
      const pin = button(pinned ? "★" : "☆", function () {
        if (pinned) pins.delete(place.key);
        else pins.add(place.key);
        try { localStorage.setItem(storageKey, JSON.stringify(Array.from(pins))); } catch (_) {}
        draw();
        Array.from(grid.querySelectorAll(".place-pin")).find(control => control.dataset.place === place.key)
          ?.focus({preventScroll:true});
      }, "place-pin");
      pin.dataset.place = place.key;
      pin.setAttribute("aria-pressed", String(pinned));
      pin.setAttribute("aria-label", label("Закрепить ", "Pin ", "Anheften: ") + place.label);
      tile.append(b, pin);
      grid.appendChild(tile);
      });
    }
    draw();
  }
  function guard(state, key) {
    if (!serviceBlocked(state, key)) return true;
    var d = modal("Раздел обновляется");
    d.appendChild(
      node(
        "p",
        "",
        state.service.reason ||
          "Готовим обновление. Чат и профиль остаются доступны.",
      ),
    );
    d.appendChild(
      button("Понятно", function () {
        d.close();
      }),
    );
    return false;
  }
  function shortcut(host, tab, ctx) {
    var lang = (ctx.state.settings && ctx.state.settings.lang) || document.documentElement.lang;
    var key = tab + "|" + lang;
    if (host.dataset.shortcutKey === key) return;
    host.dataset.shortcutKey = key;
    host.innerHTML = "";
    var group = {
      games: "activities",
      shop: "wardrobe",
      wardrobe: "wardrobe",
    }[tab];
    host.hidden = !group;
    host.dataset.group = group || "";
    if (!group) return;
    host
      .appendChild(
        button(
          "",
          function () {
            ctx.navigate(group === "activities" ? "activities" : tab === "shop" ? "chat" : "shop");
          },
          "pd-icon-button",
        ),
      )
      .appendChild(icon("back"));
    host
      .querySelector(".pd-icon-button")
      .setAttribute(
        "aria-label",
        group === "activities" ? "Назад к занятиям" : tab === "shop" ? "Назад в чат" : "Назад в магазин",
      );
    var labels = {
      work: "Мастерские",
      games: "Игровая",
      shop: "Магазин",
      wardrobe: "Примерочная",
      profile: "Профиль",
    };
    host.appendChild(node("strong", "", labels[tab] || ""));
    if (group === "wardrobe") {
      [
        ["shop", {ru:"Товары",de:"Shop"}[lang] || "Shop"],
        ["wardrobe", {ru:"Гардероб",de:"Garderobe"}[lang] || "Wardrobe"],
        ["premium", {ru:"Премиум"}[lang] || "Premium"],
      ].forEach(function (pair) {
        var control = button(
          pair[1],
          function () {
            if (pair[0] === "premium") ctx.premium();
            else ctx.navigate(pair[0]);
          },
          tab === pair[0] ? "on" : "",
        );
        control.dataset.destination = pair[0];
        if (tab === pair[0]) control.setAttribute("aria-current", "page");
        if(pair[0]!=="premium")control.prepend(icon(pair[0]==="wardrobe"?"hanger":"goods"));
        host.appendChild(control);
      });
      var label = {ru: "Условия возврата", de: "Rückgabebedingungen"}[lang] || "Refund policy";
      host.appendChild(documentLink("/refund", label, "pd-icon-button shop-refund-link", true));
    }
  }
  function developmentChat(ctx, tr) {
    var dialog = modal(tr('Чат разработки', 'Development chat', 'Entwicklerchat'));
    dialog.classList.add('dev-chat');
    var log = node('div', 'dev-chat-log');
    log.setAttribute('role', 'log');
    var status = node('p', 'dev-chat-status');
    status.setAttribute('role', 'status');
    var form = node('form', 'dev-chat-form');
    var field = node('textarea', 'ob-in');
    field.maxLength = 500;
    field.rows = 2;
    field.placeholder = tr('Сообщение команде…', 'Message the team…', 'Nachricht ans Team…');
    field.setAttribute('aria-label', field.placeholder);
    var submit = node('button', 'pd-button', tr('Отправить', 'Send', 'Senden'));
    submit.type = 'submit';
    form.append(field, submit);
    dialog.append(log, status, form);
    var roles = {
      chief: tr('Владелец · Главный админ · Создатель', 'Owner · Lead admin · Creator', 'Inhaber · Hauptadmin · Ersteller'),
      tester: tr('Тестер', 'Tester', 'Tester'),
      developer: tr('Разработчик', 'Developer', 'Entwickler')
    };
    var timer, loading = false, posting = false, nonce = '', draft = '', last = null;
    function render(messages, sending) {
      var signature = messages.map(function (entry) { return entry.id; }).join('|');
      if (last === signature) return;
      var follow = last === null || sending || log.scrollHeight-log.scrollTop-log.clientHeight < 48;
      last = signature;
      log.replaceChildren();
      if (!messages.length) log.appendChild(node('p', 'dev-chat-empty', tr('Сообщений пока нет', 'No messages yet', 'Noch keine Nachrichten')));
      messages.forEach(function (entry) {
        var card = node('article', 'dev-chat-message' + (entry.own ? ' is-own' : ''));
        var name = node('header', 'dev-chat-author');
        var time = new Date(entry.at * 1000);
        var stamp = node('time', 'dev-chat-time', time.toLocaleTimeString([], {hour:'2-digit', minute:'2-digit'}));
        stamp.dateTime = time.toISOString();
        stamp.title = time.toLocaleString();
        name.append(node('b', '', entry.name), node('span', 'dev-chat-role', roles[entry.role]), stamp);
        card.append(name, node('p', '', entry.text));
        log.appendChild(card);
      });
      if (follow) log.scrollTop = log.scrollHeight;
    }
    async function sync(body) {
      if (!dialog.open || loading) return;
      loading = true;
      submit.disabled = true;
      clearTimeout(timer);
      try {
        var result = await ctx.api('/api/staff/chat', body || {});
        if (!dialog.open) return;
        if (!result.ok) {
          status.textContent = result.error || tr('Чат недоступен', 'Chat unavailable', 'Chat nicht verfügbar');
          if (result.code === 'staff_access' || ['auth','staging','maintenance','not_ready','dead'].includes(result.error)) {
            form.hidden = true;log.replaceChildren();return;
          }
        } else {
          status.textContent = '';
          render(result.messages, !!body);
          if (body && field.value.trim() === draft) field.value = '';
          if (body) nonce = '';
        }
      } catch (error) {
        status.textContent = tr('Нет связи. Попробуй ещё раз.', 'Connection lost. Try again.', 'Keine Verbindung. Versuch es erneut.');
      } finally {
        loading = posting = false;
        submit.disabled = false;
        if (dialog.open && !form.hidden) timer = setTimeout(function () { sync(); }, 3500);
      }
    }
    form.onsubmit = function (event) {
      event.preventDefault();
      var text = field.value.trim();
      if (!text || posting || loading) return;
      if (text !== draft || !nonce) nonce = Array.from(crypto.getRandomValues(new Uint8Array(12)), function (byte) {
        return byte.toString(16).padStart(2, '0');
      }).join('');
      draft = text;
      posting = submit.disabled = true;
      sync({text:text, nonce:nonce});
    };
    dialog.addEventListener('close', function () { clearTimeout(timer); });
    sync();
  }
  var supportTopics = {
    account: ["Профиль и доступ", "Profile and access", "Profil und Zugang"],
    chat: ["Чат и персонаж", "Chat and character", "Chat und Charakter"],
    shop: ["Магазин и покупки", "Shop and purchases", "Shop und Käufe"],
    bug: ["Ошибка приложения", "App issue", "App-Problem"],
    payment: ["Оплата", "Payment", "Zahlung"],
    general: ["Другое", "Other", "Sonstiges"],
  };
  var supportStatuses = {
    waiting: ["В очереди", "In the queue", "In der Warteschlange"],
    in_progress: ["В работе", "In progress", "In Bearbeitung"],
    resolved: ["Закрыто", "Closed", "Geschlossen"],
    pending: ["Ждём подтверждения платежа", "Awaiting payment confirmation", "Zahlung wird geprüft"],
    confirmed: ["Платёж подтверждён · покупка проверяется", "Payment confirmed · purchase under review", "Zahlung bestätigt · Kauf wird geprüft"],
    credited: ["Покупка начислена", "Purchase credited", "Kauf gutgeschrieben"],
    canceled: ["Счёт отменён", "Invoice canceled", "Rechnung storniert"],
    refunded: ["Возврат подтверждён", "Refund confirmed", "Rückerstattung bestätigt"],
  };
  function supportOrderCard(order, tr) {
    var info = node("section", "rd-support-order");
    info.appendChild(node("strong", "", order.title));
    info.appendChild(node("span", "", tr.apply(null, supportStatuses[order.status]) +
      (order.amount != null ? " · " + order.amount + " ₽" : "")));
    info.appendChild(node("code", "", order.id));
    return info;
  }
  function supportTranscript(conversation, tr) {
    var thread = node("div", "rd-support-thread");
    (conversation || []).forEach(function (entry) {
      var response = entry.by === "support";
      var note = node("article", "rd-support-message" + (response ? " is-reply" : ""));
      var author = response ? tr("Поддержка", "Support", "Support") : tr("Пользователь", "Customer", "Nutzer");
      note.appendChild(node("strong", "", author));
      note.appendChild(node("p", "", entry.text));
      thread.appendChild(note);
    });
    return thread;
  }
  function supportCenter(ctx, initialOrder, initialTopic) {
    var tr = ctx.tr;
    var d = modal(tr("Поддержка", "Support", "Support"));
    d.classList.add("rd-support-dialog");
    var body = node("div", "rd-support-body");
    var alert = node("p", "rd-support-alert");
    alert.setAttribute("role", "status");
    alert.hidden = true;
    d.append(alert, body);
    window.RDSheet?.(d, d.querySelector(".pd-sheet-head"), d.querySelector(".pd-icon-button"), tr("Скрыть","Hide","Ausblenden"));
    var current, screen, selectedTicket, activeRequests = 0;
    function notice(text) {
      alert.textContent = text;
      alert.hidden = !text;
    }
    async function request(values, control, accepted) {
      if (control) control.disabled = true;
      activeRequests++;
      notice("");
      try {
        var result = await ctx.api("/api/app/support", values);
        if (!d.open) return;
        if (!result.ok) throw Error(result.error);
        current = result;
        accepted(result);
      } catch (error) {
        if (d.open) notice(error.message || tr("Не удалось загрузить. Попробуй ещё раз.", "Could not load. Try again.", "Laden fehlgeschlagen. Versuche es erneut."));
      } finally {
        activeRequests--;
        if (control) control.disabled = false;
      }
    }
    function titleRow(name, reload) {
      var row = node("header", "rd-support-subhead");
      row.append(button("←", showList, "pd-icon-button rd-support-back"), node("h3", "", name));
      row.firstChild.setAttribute("aria-label", tr("Назад", "Back", "Zurück"));
      if (reload) row.appendChild(button(tr("Обновить", "Refresh", "Aktualisieren"), reload, "pd-button rd-support-refresh"));
      return row;
    }
    function showList() {
      screen = "list";
      body.replaceChildren();
      var create = button(tr("Новое обращение", "New request", "Neue Anfrage"), function () { showForm(); }, "pd-button rd-support-new");
      var refresh = button(tr("Обновить", "Refresh", "Aktualisieren"), function () { request({action: "state"}, refresh, showList); }, "pd-button rd-support-refresh");
      var actions = node("div", "rd-support-actions");
      actions.append(create, refresh);
      body.appendChild(actions);
      body.appendChild(node("h3", "", tr("Мои обращения", "My requests", "Meine Anfragen")));
      if (!current.tickets.length) body.appendChild(node("p", "pd-caption", tr("Обращений пока нет", "No requests yet", "Noch keine Anfragen")));
      current.tickets.forEach(function (ticket) {
        var open = button("", function () { showTicket(ticket.id); }, "rd-support-list-item");
        open.append(node("strong", "", (ticket.order ? ticket.order.title : tr.apply(null, supportTopics[ticket.topic])) + " · #" + ticket.id),
          node("span", "", tr.apply(null, supportStatuses[ticket.status]) + (ticket.position && ticket.status === "waiting" ? " · № " + ticket.position : "")));
        body.appendChild(open);
      });
      var orders = current.orders.filter(function (order) {
        return order && !current.tickets.some(function (ticket) { return ticket.order_id === order.id; });
      });
      if (orders.length) {
        body.appendChild(node("h3", "", tr("Недавние покупки", "Recent purchases", "Letzte Käufe")));
        orders.slice(0, 5).forEach(function (order) {
          var payment = supportOrderCard(order, tr);
          var link = button(tr("Покупка не начислилась", "Purchase missing", "Kauf nicht gutgeschrieben"), function () { showForm(order); }, "pd-button");
          payment.appendChild(link);
          body.appendChild(payment);
        });
      }
    }
    function showForm(order, ticket) {
      if (!ticket) screen = "compose";
      if (!ticket) body.replaceChildren(titleRow(order ? tr("Покупка не начислилась", "Purchase missing", "Kauf nicht gutgeschrieben") : tr("Новое обращение", "New request", "Neue Anfrage")));
      if (order && !ticket) body.appendChild(supportOrderCard(order, tr));
      var form = node("form", "rd-support-form");
      var topics;
      if (!order && !ticket) {
        var topicLabel = node("label", "", tr("Тема", "Topic", "Thema"));
        topics = node("select");
        Object.keys(supportTopics).forEach(function (key) {
          var option = node("option", "", tr.apply(null, supportTopics[key]));
          option.value = key;
          topics.appendChild(option);
        });
        topics.value = initialTopic || "general";
        topicLabel.appendChild(topics);
        form.appendChild(topicLabel);
      }
      var detail = node("label", "", ticket ? tr("Сообщение", "Message", "Nachricht") : tr("Что произошло", "What happened", "Was ist passiert"));
      var text = node("textarea");
      text.id = "sup-text";
      text.rows = 3;
      text.maxLength = 3000;
      text.required = !order || !!ticket;
      text.minLength = 3;
      if (order && !ticket) text.placeholder = tr("Можно добавить детали", "Add details if needed", "Details hinzufügen");
      detail.appendChild(text);
      var send = node("button", "pd-button rd-support-new", ticket ? tr("Отправить сообщение", "Send message", "Nachricht senden") : tr("Отправить обращение", "Submit request", "Anfrage senden"));
      send.type = "submit";
      form.append(detail, send);
      form.onsubmit = function (event) {
        event.preventDefault();
        var data = {action: "submit", text: text.value.trim()};
        if (ticket) data.ticket_id = ticket.id;
        else if (order) data.order_id = order.id;
        else data.topic = topics.value;
        request(data, send, function (result) {
          notice(ticket ? tr("Сообщение отправлено", "Message sent", "Nachricht gesendet") : tr("Обращение принято", "Request received", "Anfrage erhalten"));
          showTicket(result.ticket_id);
        });
      };
      body.appendChild(form);
    }
    function ticketStatus(ticket) {
      var meta = tr.apply(null, supportStatuses[ticket.status]);
      if (ticket.status === "waiting" && ticket.position) meta += " · № " + ticket.position;
      if (ticket.elite_payment) meta += tr(" · Приоритет ELITE", " · ELITE priority", " · ELITE-Priorität");
      else if (ticket.priority) meta += tr(" · Приоритет подписки", " · Subscriber priority", " · Abo-Priorität");
      return meta;
    }
    function showTicket(ident) {
      var ticket = current.tickets.find(function (item) { return item.id === ident; });
      if (!ticket) { showList(); return; }
      screen = "ticket";
      selectedTicket = ident;
      ctx.readTicket?.(ticket);
      body.replaceChildren(titleRow(tr("Обращение №", "Request #", "Anfrage #") + ident, function (event) {
        request({action: "state", ticket_id: ident}, event.currentTarget, function () { showTicket(ident); });
      }));
      var status = node("p", "pd-caption support-status", ticketStatus(ticket));
      status.setAttribute("aria-live", "polite");
      body.appendChild(status);
      if (ticket.order) body.appendChild(supportOrderCard(ticket.order, tr));
      else body.appendChild(node("p", "pd-caption", tr.apply(null, supportTopics[ticket.topic])));
      body.appendChild(supportTranscript(ticket.conversation, tr));
      if (ticket.status !== "resolved") showForm(ticket.order, ticket);
      else if (ticket.can_reopen) {
        var reopen = button(tr("Проблема не решена", "Issue still unresolved", "Problem ungelöst"), function () {
          request({action: "reopen", ticket_id: ident}, reopen, function (result) { showTicket(result.ticket_id); });
        });
        body.appendChild(reopen);
      }
    }
    function initialize() {
      body.replaceChildren(node("p", "pd-caption", tr("Загружаем обращения…", "Loading requests…", "Anfragen werden geladen…")));
      var refresh = button(tr("Повторить", "Retry", "Erneut versuchen"), initialize, "pd-button");
      body.appendChild(refresh);
      request({action: "state", order_id: initialOrder}, refresh, function (result) {
        if (result.ticket_id) showTicket(result.ticket_id);
        else if (result.order) showForm(result.order);
        else if (initialTopic) showForm();
        else showList();
      });
    }
    var poll = setInterval(async function () {
      if (!d.open || document.hidden || activeRequests || !["list", "ticket"].includes(screen)) return;
      var mode = screen;
      var ident = selectedTicket;
      activeRequests++;
      try {
        var result = await ctx.api("/api/app/support", {action: "state"});
        if (!d.open || !result.ok || screen !== mode || selectedTicket !== ident || activeRequests > 1) return;
        var old = current;
        current = result;
        if (mode === "list") {
          if (JSON.stringify(old.tickets) !== JSON.stringify(result.tickets) || JSON.stringify(old.orders) !== JSON.stringify(result.orders)) showList();
          return;
        }
        var previous = old.tickets.find(function (item) { return item.id === ident; });
        var ticket = result.tickets.find(function (item) { return item.id === ident; });
        if (!ticket || !previous) return;
        var status = body.querySelector(".support-status");
        if (status.textContent !== ticketStatus(ticket)) status.textContent = ticketStatus(ticket);
        var oldOrder = body.querySelector(":scope > .rd-support-order");
        if (oldOrder && ticket.order && JSON.stringify(previous.order) !== JSON.stringify(ticket.order)) {
          oldOrder.replaceWith(supportOrderCard(ticket.order, tr));
        }
        if (JSON.stringify(previous.conversation) !== JSON.stringify(ticket.conversation)) {
          body.querySelector(".rd-support-thread").replaceWith(supportTranscript(ticket.conversation, tr));
          ctx.readTicket?.(ticket);
        }
        if (previous.status !== ticket.status && ticket.status === "resolved" && !body.querySelector("textarea")?.value) showTicket(ident);
      } catch (e) {
        // Keep the open conversation and any draft if a background poll fails.
      } finally {
        activeRequests--;
      }
    }, 8000);
    d.addEventListener("close", function () { clearInterval(poll); }, {once: true});
    initialize();
  }
  function staff(ctx) {
    var d = modal("Команда и разработка"),
      body = node("div", "pd-staff");
    d.appendChild(body);
    var activeSection = ctx.section || "";
    var supportFilter = "all";
    var sections, toolNav;
    var message = node("p", "pd-caption", "Загружаем состояние…");
    body.appendChild(message);
    function request(data) {
      return ctx.api("/api/staff", data || {}).then(function (res) {
        if (!res.ok) throw Error(res.error || "Не удалось выполнить действие");
        if (res.state) ctx.receive(res.state);
        return res.staff;
      });
    }
    function showTool(title) {
      activeSection = title;
      sections.forEach(function (entry) {
        var selected = entry.title === title;
        entry.panel.hidden = !selected;
        entry.control.setAttribute("aria-pressed", String(selected));
      });
    }
    function group(title) {
      var panel = node("section", "staff-tool");
      panel.appendChild(node("h3", "", title));
      var control = button(title, function () { showTool(title); }, "staff-tool-tab");
      toolNav.appendChild(control);
      body.appendChild(panel);
      sections.push({title:title,panel:panel,control:control});
      return panel;
    }
    function input(parent, label, value, kind) {
      var l = node("label", "pd-field", label),
        field = node(kind === "textarea" ? "textarea" : "input");
      if (kind !== "textarea") field.type = kind || "text";
      field.value = value || "";
      field.setAttribute("aria-label", label);
      l.appendChild(field);
      parent.appendChild(l);
      return field;
    }
    function select(parent, label, options, value) {
      var l = node("label", "pd-field", label),
        field = node("select");
      options.forEach(function (pair) {
        var option = node("option", "", pair[1]);
        option.value = pair[0];
        field.appendChild(option);
      });
      field.value = value;
      field.setAttribute("aria-label", label);
      l.appendChild(field);
      parent.appendChild(l);
      return field;
    }
    function submit(parent, label, build) {
      var b = button(label, function () {
        b.disabled = true;
        message.textContent = "Сохраняем…";
        message.setAttribute("role", "status");
        request(build())
          .then(function (data) {
            draw(data);
            message.textContent = "Сохранено";
          })
          .catch(function (e) {
            b.disabled = false;
            message.textContent = e.message;
            message.setAttribute("role", "alert");
          });
      });
      parent.appendChild(b);
    }
    function draw(data) {
      body.innerHTML = "";
      message = node(
        "p",
        "pd-caption",
        "Роль · " +
          ({
            chief: "Главный админ",
            tester: "Тестер",
            developer: "Разработчик",
            moderator: "Модератор",
            support: "Поддержка",
          }[data.role] || "Поддержка") +
          " · " +
          data.release,
      );
      message.setAttribute("role", "status");
      message.setAttribute("aria-live", "polite");
      var hero = node("header", "staff-console-hero");
      var environment = data.environment === "staging" ? "Тестовая версия" : "Рабочий бот";
      hero.append(node("span", "staff-environment", environment),
        node("strong", "staff-console-title", "Управление Role Duel"), message);
      body.appendChild(hero);
      body.dataset.role = data.role || '';
      var permissions = new Set(data.permissions || []);
      if (data.role) {
        var access = node("details", "staff-access-details");
        var roleNames = {tester:"тестер", developer:"разработчик", moderator:"модератор", support:"сотрудник поддержки", chief:"главный администратор"};
        var assignmentKey = "rd_staff_role_" + data.role + "_" + data.assigned_at;
        var newRole = false;
        if (data.assigned_at) {
          try {
            newRole = localStorage.getItem(assignmentKey) !== "seen";
            localStorage.setItem(assignmentKey,"seen");
          } catch (error) {}
        }
        access.open = newRole;
        access.append(node("summary", "", newRole ? "Теперь вы " + roleNames[data.role] : "Ваши права"));
        var help = node("ul");
        var descriptions = {
          preview:"Проверять интерфейс, эффекты и тестовые экраны",
          reports:"Отправлять отчёты об ошибках",
          dev_chat:"Участвовать в чате разработки",
          test_grants:"Использовать разрешённые тестовые инструменты",
          moderation:"Обрабатывать жалобы",
          support:"Отвечать на обращения",
          manage:"Управлять командой"
        };
        Object.keys(descriptions).forEach(function (permission) {
          if (permissions.has(permission)) help.append(node("li","",descriptions[permission]));
        });
        access.append(help);
        body.append(access);
      }
      var service = node(
        "div",
        "pd-service-state",
        data.service.mode === "off"
          ? "Все системы доступны"
          : data.service.mode === "full"
            ? "Полные техработы"
            : "Частичные техработы",
      );
      body.appendChild(service);
      sections=[];toolNav=node("nav","staff-tool-nav");toolNav.setAttribute("aria-label","Инструменты");body.appendChild(toolNav);
      if (permissions.has("preview") && ctx.previewEffect) {
        var animationPanel = group("Анимации");
        animationPanel.append(node("p","pd-caption","Предпросмотр не списывает средства и не меняет подписку."));
        [["standard","STANDARD"],["pro","PRO"],["super_pro","SUPER PRO"],["elite","ELITE"],
          ["energy","Энергетики"],["purchase","Покупка"]].forEach(function(item){
          animationPanel.append(button(item[1],function(){d.close();ctx.previewEffect(item[0]);}));
        });
      }
      if (data.role === "chief" && data.environment === "staging") {
        var release = group("Публикация");
        release.appendChild(node("p", "pd-caption",
          "Проверь чат, магазин и игры в тестовом боте. Публикация отправит в main сборку " + data.release + "."));
        var notesLabel = node("label", "staff-release-notes", "Что нового в RoleDuel");
        var notes = node("textarea", "staff-release-draft");
        notes.maxLength = 1500;
        notes.rows = 5;
        notes.placeholder = "Заголовок обновления\nЧто изменилось и где это найти";
        var storageKey = "rd-release-draft:" + data.release;
        try { notes.value = localStorage.getItem(storageKey) ?? data.publish?.notes ?? ""; } catch (_) {}
        notes.addEventListener("input", function () {
          try { localStorage.setItem(storageKey, notes.value); } catch (_) {}
        });
        notesLabel.appendChild(notes);
        release.appendChild(notesLabel);
        release.appendChild(button("Скопировать текст обновления", async function () {
          if (!notes.value.trim()) { notes.focus(); return; }
          try {
            await navigator.clipboard.writeText(notes.value.trim());
            message.textContent = "Текст обновления скопирован.";
          } catch (_) { notes.focus(); notes.select(); }
        }, "pd-button secondary"));
        var publish = button("Опубликовать проверенную сборку", async function () {
          publish.disabled = true;
          try {
            await request({action: "publish", revision: data.publish.revision, notes: notes.value.trim()});
            message.textContent = "Запрос принят GitHub. Результат смотри в журнале публикаций.";
          } catch (error) {
            message.textContent = error.message;
            publish.disabled = false;
          }
        }, "pd-button staff-publish");
        publish.disabled = !data.publish?.ready;
        release.appendChild(publish);
        if (publish.disabled) {
          if (!data.publish?.revision) release.appendChild(node("p", "pd-caption", "Не определена сборка. Передай в RD_BUILD_SHA полный SHA коммита, из которого собран тестовый бот."));
          if (!data.publish?.token_configured) release.appendChild(node("p", "pd-caption", "На тестовом хостинге нужен RD_RELEASE_TOKEN с правом Actions: write для этого репозитория."));
        }
        if (data.publish?.log_url) {
          var logs = node("a", "pd-button secondary", "Журнал публикаций");
          logs.href = data.publish.log_url;
          logs.target = "_blank";
          logs.rel = "noopener noreferrer";
          release.appendChild(logs);
        }
      }
      if (["chief","developer"].includes(data.role)) {
        var sandbox=group("Проверка");
        sandbox.appendChild(button("Показать экран восстановления",function(){
          d.close();ctx.previewRecovery();
        },"pd-button secondary"));
        var sleep=button("Усыпить своего персонажа",async function(){
          sleep.disabled=true;
          try{
            await request({action:"account",operation:"sleep",target:"self"});
            d.close();ctx.navigate("chat");
          }catch(e){message.textContent=e.message;sleep.disabled=false;}
        },"pd-button secondary");
        sandbox.appendChild(sleep);
        if(data.role==="chief"){
          submit(sandbox, data.work_sandbox ? "Вернуться к основному профилю работы" : "Включить отдельный профиль работы", function () {
            return {action:"work_sandbox", enabled:!data.work_sandbox};
          });
          var days=input(sandbox,"Дней в серии","7","number");
          sandbox.appendChild(button("Посмотреть огонёк",function(){
            d.close();ctx.streak(Math.max(1,Math.min(9999,parseInt(days.value,10)||1)));
          },"pd-button secondary"));
          submit(sandbox,"Установить серию себе",function(){
            return {action:"account",operation:"streak",target:"self",amount:Number(days.value)};
          });
          var accounts=group("Прогресс");
          var targetId=input(accounts,"Telegram ID",String(data.self_id));
          var operation=select(accounts,"Действие",[
            ["level","Установить уровень"],["subscription","Снять подписку"],
            ["character","Сбросить персонажа и переписку"],["account","Сбросить весь аккаунт"]
          ],"level");
          var level=input(accounts,"Уровень 1–10","1","number");
          var confirmId=input(accounts,"Для подтверждения повтори Telegram ID","");
          function fields(){
            level.parentNode.hidden=operation.value!=="level";
            confirmId.parentNode.hidden=operation.value==="level";
            confirmId.value="";
          }
          operation.onchange=targetId.oninput=fields;fields();
          var applyAction=button("Применить",async function(){
            var target=targetId.value.trim(),op=operation.value;
            if(!/^\d+$/.test(target)||op!=="level"&&target!==confirmId.value.trim()){
              message.textContent="Проверь Telegram ID и подтверждение";return;
            }
            applyAction.disabled=true;
            try{
              var result=await request({action:"account",operation:op,target:target,
                confirmation:op+":"+confirmId.value.trim(),amount:Number(level.value)});
              if(target===String(data.self_id)){location.reload();return;}
              draw(result);message.textContent="Готово · "+target;
            }catch(e){message.textContent=e.message;applyAction.disabled=false;}
          },"pd-button");
          accounts.appendChild(applyAction);
          var danger=node("details","staff-bulk");
          danger.appendChild(node("summary","","Сброс персонажей всех пользователей"));
          danger.appendChild(node("p","pd-caption","Будут удалены персонажи, переписки и прогресс отношений у всех пользователей. Балансы и подписки сохранятся."));
          var phrase="СБРОСИТЬ ВСЕХ ПЕРСОНАЖЕЙ";
          var confirmation=input(danger,"Введи «"+phrase+"»","");
          var clearAll=button("Сбросить всех персонажей",async function(){
            if(confirmation.value!==phrase)return;
            clearAll.disabled=true;
            try{
              await request({action:"account",operation:"all_characters",confirmation:confirmation.value});
              location.reload();
            }catch(e){message.textContent=e.message;clearAll.disabled=false;}
          },"pd-button secondary");
          clearAll.disabled=true;
          confirmation.oninput=function(){clearAll.disabled=confirmation.value!==phrase;};
          danger.appendChild(clearAll);
          accounts.appendChild(danger);
        }
      }
      if (data.role === "chief") {
        var maint = group("Доступность разделов"),
          mode = select(
            maint,
            "Режим",
            [
              ["off", "Всё работает"],
              ["partial", "Частичные техработы"],
              ["full", "Закрыть всё, кроме главного админа"],
            ],
            data.service.mode,
          ),
          checks = [];
        [
          ["work", ctx.tr("Работа","Work","Arbeit")],
          ["games", ctx.tr("Игры","Games","Spiele")],
          ["wardrobe", "Гардероб"],
          ["shop", "Магазин"],
        ].forEach(function (pair) {
          var label = node("label", "pd-check"),
            check = node("input");
          check.type = "checkbox";
          check.value = pair[0];
          check.checked = data.service.sections.indexOf(pair[0]) >= 0;
          label.appendChild(check);
          label.appendChild(node("span", "", pair[1]));
          maint.appendChild(label);
          checks.push(check);
        });
        var reason = input(
          maint,
          "Сообщение для пользователей",
          data.service.reason,
          "textarea",
        );
        reason.maxLength = 500;
        maint.appendChild(
          node(
            "p",
            "pd-caption",
            "Чат и профиль доступны при частичных техработах. Главный админ сохраняет доступ при полном закрытии. Тестеры видят закрытые разделы только при частичных техработах.",
          ),
        );
        submit(maint, "Применить режим", function () {
          return {
            action: "maintenance",
            mode: mode.value,
            sections: checks
              .filter(function (c) {
                return c.checked;
              })
              .map(function (c) {
                return c.value;
              }),
            reason: reason.value,
          };
        });
        var quick = group("Быстро выдать себе");
        quick.open = true;
        var quickButtons = node("div", "pd-quick-grants");
        quick.appendChild(quickButtons);
        [
          ["Баксы +1 000", "bucks", 1000],
          ["Энергетики +3", "energizers", 3],
          ["Фото +1", "photos", 1],
          ["Сцена +1", "intim_scenes", 1],
          ["Энергия +150", "energy", 150],
        ].forEach(function (item) {
          var requestId = newReceipt();
          submit(quickButtons, item[0], function () {
            return {
              action: "grant",
              target: "self",
              resource: item[1],
              amount: item[2],
              request_id: requestId,
            };
          });
        });
        var reset = group("Сброс персонажа");
        reset.appendChild(node("p", "pd-caption", "Удалит переписку и настройки персонажа. Покупки, подписка и ресурсы сохранятся."));
        reset.appendChild(button("Сбросить себя", async function () {
          if (!window.confirm("Сбросить своего персонажа и удалить переписку? Покупки и подписка сохранятся.")) return;
          try {
            var res = await ctx.api("/api/app/reset", {});
            if (!res.ok) throw Error(res.error || "Не удалось сбросить персонажа");
            if (res.state) ctx.receive(res.state);
            d.remove(); ctx.navigate("chat");
          } catch (error) { window.alert(error.message); }
        }, "pd-button secondary"));
        var grants = group("Выдать ресурсы и подарки");
        var recipient = input(grants, "Telegram ID или @username получателя", "", "text");
        grants.appendChild(button("Выдать себе", function () {
          recipient.value = String(data.self_id);
          recipient.dispatchEvent(new Event("input"));
        }, "pd-button secondary"));
        var resource = select(grants, "Что выдать", [
          ["bucks","Баксы"], ["photos","Фото"], ["intim_scenes","Сцены"],
          ["energizers","Энергетики"], ["energy","Энергия"], ["gift","Подарок"],
          ...(data.promotions_enabled ? [["welcome_pro","Промокод PRO на 48 часов"]] : []),
          ["standard","STANDARD · дни"], ["pro","PRO · дни"],
          ["super_pro","SUPER PRO · дни"], ["elite","ELITE · дни"]
        ], "bucks");
        var amount = input(grants, "Количество или дни подписки", "1", "number");
        amount.min = "1";amount.max = "1000000";
        var giftItem = select(grants, "Подарок", (data.gifts || []).map(function(g){return [g.key,g.name];}), "flowers");
        function newReceipt(){return typeof crypto.randomUUID === "function" ? crypto.randomUUID() : Date.now().toString(36)+Math.random().toString(36).slice(2);}
        var receipt = newReceipt();
        [recipient,resource,amount,giftItem].forEach(function(field){field.addEventListener("input",function(){receipt=newReceipt();});});
        resource.onchange=function(){giftItem.parentNode.hidden=resource.value!=="gift";if(["gift","welcome_pro"].includes(resource.value))amount.value="1";};resource.onchange();
        submit(grants, "Выдать на основной аккаунт", function(){return {
          action:"grant", target:recipient.value.trim(),resource:resource.value,
          amount:Number(amount.value),item:giftItem.value,request_id:receipt
        };});
        var roles = group("Команда и роли"),
          uid = input(roles, "Telegram ID участника", "", "text");
        uid.inputMode = "numeric";
        var role = select(
          roles,
          "Роль",
          [
            ["tester", "Тестер"],
            ["developer", "Разработчик"],
            ["moderator", "Модератор"],
            ["support", "Поддержка"],
            ["none", "Снять роль"],
          ],
          "tester",
        );
        roles.appendChild(
          node(
            "p",
            "pd-caption",
            "Тестеры проверяют закрытые разделы, модераторы разбирают отчёты, поддержка отвечает на обращения. Только главный админ меняет доступность и назначает роли.",
          ),
        );
        submit(roles, "Сохранить роль", function () {
          return {
            action: "role",
            user_id: Number(uid.value),
            role: role.value,
          };
        });
        (data.members || []).forEach(function (m) {
          roles.appendChild(node("p", "pd-member", m.id + " · " + m.role));
        });
        var audit = group("Последние изменения");
        (data.audit || []).forEach(function (item) {
          audit.appendChild(
            node(
              "p",
              "pd-caption",
              item.actor + " · " + item.kind + " · " + item.detail,
            ),
          );
        });
      }
      if ((data.permissions || []).includes("pools")) {
        var pools = group("Пулы работ и игр");
        [
          ["work", ctx.tr("Работа","Work","Arbeit")],
          ["games", ctx.tr("Игры","Games","Spiele")],
        ].forEach(function (pair) {
          var mode = select(
            pools,
            pair[1],
            [
              ...(pair[0] === "work" ? [["daily", "Ротация дня"]] : []),
              ["all", "Открыть все"],
              ["hidden", "Скрыть весь пул"],
            ],
            data.pools[pair[0]],
          );
          submit(pools, "Сохранить · " + pair[1], function () {
            return { action: "pool", pool: pair[0], mode: mode.value };
          });
        });
      }
      if ((data.permissions || []).includes("test_grants")) {
        var grants = group("Выдача в песочницу");
        var target = input(
          grants,
          "Telegram ID тестера или разработчика",
          "",
          "text",
        );
        target.inputMode = "numeric";
        submit(grants, "Пополнить тестовый баланс до 10 000", function () {
          return { action: "test_grant", user_id: Number(target.value) };
        });
      }
      if ((data.permissions || []).indexOf("reports") >= 0) {
        var reports = group("Отправить отчёт о проблеме"),
          text = input(
            reports,
            "Что произошло и как повторить",
            "",
            "textarea",
          );
        text.maxLength = 1500;
        submit(reports, "Отправить отчёт", function () {
          return { action: "report", text: text.value };
        });
      }
      if (data.reports) {
        var review = group("Разбор отчётов");
        data.reports.forEach(function (r) {
          var card = node("article", "pd-ticket");
          card.appendChild(node("strong", "", r.user_id + " · " + r.status));
          card.appendChild(node("p", "", r.text));
          if (r.status === "open")
            submit(card, "Отметить исправленным", function () {
              return { action: "resolve_report", id: r.id };
            });
          review.appendChild(card);
        });
      }
      if (data.tickets) {
        var tickets = group("Очередь поддержки");
        var filters = node("div", "rd-support-actions");
        var cards = node("div", "rd-support-body");
        var reloadQueue = button("Обновить очередь", async function () {
          reloadQueue.disabled = true;
          try { draw(await request()); }
          catch (error) { message.textContent = error.message; }
          finally { reloadQueue.disabled = false; }
        });
        tickets.append(reloadQueue, filters, cards);
        var filterList = [["all", "Все"], ["mine", "Мои"], ["waiting", "В очереди"], ["payment", "Оплата"]];
        var controls = filterList.map(function (entry) {
          var control = button(entry[1], function () {
            supportFilter = entry[0];
            drawTickets();
          }, "staff-tool-tab");
          filters.appendChild(control);
          return control;
        });
        function drawTickets() {
          controls.forEach(function (control, index) {
            control.setAttribute("aria-pressed", String(filterList[index][0] === supportFilter));
          });
          cards.replaceChildren();
          var visible = data.tickets.filter(function (ticket) {
            return supportFilter === "all" || (supportFilter === "mine" && ticket.assigned_to_me) ||
              (supportFilter === "waiting" && ticket.status === "waiting") ||
              (supportFilter === "payment" && ticket.topic === "payment");
          });
          if (!visible.length) cards.appendChild(node("p", "pd-caption", "Обращений нет"));
          visible.forEach(function (t) {
            var card = node("article", "pd-ticket rd-staff-ticket");
            var who = [t.player_name, t.username && "@" + t.username].filter(Boolean).join(" · ") || "Пользователь";
            var state = supportStatuses[t.status][0];
            var topic = supportTopics[t.topic] ? supportTopics[t.topic][0] : "Другое";
            var heading = node("header", "rd-support-subhead");
            heading.append(node("strong", "", "#" + t.id + " · " + topic), node("span", "rd-support-chip", state));
            card.append(heading, node("p", "pd-caption", who + " · ID " + t.user_id + " · Подписка " + (t.plan ? t.plan.replace("_", " ").toUpperCase() : "—")));
            if (t.elite_payment || t.priority) card.appendChild(node("span", "rd-support-chip", t.elite_payment ? "Приоритет ELITE" : "Приоритет подписки"));
            if (t.admin) card.appendChild(node("p", "pd-caption", "Взял: " + (t.assigned_to_me ? "вы" : (t.admin_username ? "@" + t.admin_username : "ID " + t.admin))));
            if (t.order) card.appendChild(supportOrderCard(t.order, function (ru) { return ru; }));
            var notes = t.conversation || [];
            var recent = notes[notes.length - 1];
            if (recent) card.appendChild(node("p", "rd-staff-latest", recent.text));
            if (notes.length > 1) {
              var transcript = node("details", "rd-staff-transcript");
              transcript.append(node("summary", "", "Вся переписка · " + notes.length), supportTranscript(notes, function (ru) { return ru; }));
              card.appendChild(transcript);
            }
            if (t.claimable) submit(card, "Взять обращение", function () { return { action: "claim_ticket", id: t.id }; });
            if (t.status === "in_progress" && t.assigned_to_me) {
              var answer = input(card, "Ответ пользователю", "", "textarea");
              answer.maxLength = 3000;
              submit(card, "Отправить ответ", function () { return { action: "reply_ticket", id: t.id, text: answer.value, close: false }; });
              submit(card, "Отправить ответ и закрыть", function () { return { action: "reply_ticket", id: t.id, text: answer.value }; });
            }
            cards.appendChild(card);
          });
        }
        drawTickets();
      }
      if(sections.length)showTool(sections.some(function(entry){return entry.title===activeSection;})?activeSection:sections[0].title);
    }
    request()
      .then(draw)
      .catch(function (e) {
        message.textContent = e.message;
        message.setAttribute("role", "alert");
      });
  }
  function init() {
    document.body.classList.add("pd-product");
    document.body.dataset.section =
      document.body.dataset.section ||
      (location.pathname === "/work"
        ? "work"
        : location.pathname === "/shop"
          ? "wardrobe"
          : location.pathname === "/play" || location.pathname === "/online"
              ? "games"
              : "chat");
  }
  if (document.body) init();
  else document.addEventListener("DOMContentLoaded", init, { once: true });
  function notice(text) {
    if (typeof text !== "string" || !text.trim()) return;
    if (window.parent !== window) {
      window.parent.postMessage(
        { type: "rd-surface-notice", text: text.slice(0, 320) },
        location.origin,
      );
      return;
    }
    var banner = document.getElementById("rd-surface-notice");
    if (!banner) {
      banner = node("div", "online-notice rd-surface-notice");
      banner.id = "rd-surface-notice";
      banner.setAttribute("role", "alert");
      document.body.appendChild(banner);
    }
    banner.hidden = false;
    banner.textContent = text;
    banner.classList.remove("online-notice");
    void banner.offsetWidth;
    banner.classList.add("online-notice");
    clearTimeout(banner._timer);
    banner._timer = setTimeout(function () {
      banner.hidden = true;
    }, 4200);
  }
  window.RDProduct = {
    notice: notice,
    guard: guard,
    isBlocked: serviceBlocked,
    icon: icon,
    documentLink: documentLink,
    activities: activities,
    places: places,
    shortcut: shortcut,
    staff: staff,
    supportCenter: supportCenter,
    developmentChat: developmentChat,
  };
})();
