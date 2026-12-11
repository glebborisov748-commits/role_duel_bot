(function () {
  "use strict";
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
      back: "M15 5l-7 7 7 7",
      settings: "M4 7h16M8 3v8M4 17h16m-5-4v8",
      store: "M4 8h16l-2 13H6zM9 8V5a3 3 0 016 0v3",
      channel: "M3 11l18-7-4 16-6-5-3 3v-4zm5 3l8-6",
      forward: "M9 5l7 7-7 7",
      refresh: "M19 11a7 7 0 1 0-2 6m2-11v5h-5",
      close: "M6 6l12 12M18 6L6 18",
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
  function heading(host, eyebrow, title, caption) {
    var h = node("header", "pd-heading");
    h.appendChild(node("span", "pd-eyebrow", eyebrow));
    h.appendChild(node("h1", "", title));
    if (caption) h.appendChild(node("p", "pd-caption", caption));
    host.appendChild(h);
  }
  var jobInfo = {
    farm: ["Тихий сад", "Урожай между встречами", "garden"],
    courier: ["Кофейня", "Три напитка по рецепту", "coffee"],
    mine: ["Конвейер", "Собери изделие по схеме", "assembly"],
    dig: ["Почта", "Посылки по адресам", "mail"],
    clicker: ["Взлом", "Коды, кабели и замки", "terminal"],
    workshop: ["Трубы", "Проведи поток", "pipes"],
    catch: ["Заказ", "Лови нужные предметы", "basket"],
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
    art.src =
      "/assets/" +
      (key === "farm"
        ? "garden_courtyard.webp"
        : (["courier", "mine", "dig", "clicker", "workshop"].includes(key)
            ? "station_"
            : "activity_") +
          info[2] +
          ".webp");
    art.alt = "";
    b.appendChild(art);
    var text = node("span", "pd-card-copy");
    text.appendChild(node("strong", "", info[0]));
    text.appendChild(node("small", "", info[1]));
    b.appendChild(text);
    b.appendChild(node("span", "pd-card-arrow", "↗"));
    return b;
  }
  function activities(host, ctx) {
    host.innerHTML = "";
    host.classList.add("pd-screen");
    heading(
      host,
      "ТВОЙ РИТМ",
      "Чем займёмся?",
      "Короткая смена, маленький сад или партия вдвоём.",
    );
    var wheel = button(
      "",
      function () {
        ctx.navigate("spin");
      },
      "pd-wheel-feature",
    );
    var wheelArt = node("img");
    wheelArt.src = "/assets/nav_wheel.webp";
    wheelArt.alt = "";
    wheel.appendChild(wheelArt);
    var wheelCopy = node("span");
    wheelCopy.appendChild(node("strong", "", "Колесо находок"));
    wheelCopy.appendChild(
      node(
        "small",
        "",
        ctx.state.free_spins
          ? "Бесплатных вращений: " + ctx.state.free_spins
          : "Призы и вращения",
      ),
    );
    wheel.appendChild(wheelCopy);
    host.appendChild(wheel);
    var tabs = node("div", "pd-segment");
    [
      ["work", "Работы"],
      ["games", "Игры"],
    ].forEach(function (pair) {
      var b = button(
        pair[1],
        function () {
          host.dataset.pool = pair[0];
          activities(host, ctx);
        },
        host.dataset.pool === pair[0] ||
          (!host.dataset.pool && pair[0] === "work")
          ? "on"
          : "",
      );
      b.dataset.pool = pair[0];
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
        node("h2", "", blocked ? "Готовим обновление" : "Сейчас здесь тихо"),
      );
      empty.appendChild(
        node(
          "p",
          "pd-caption",
          blocked
            ? ctx.state.service.reason ||
                "Раздел скоро вернётся. Чат и профиль работают."
            : "Этот пул временно скрыт. Прогресс сохранён.",
        ),
      );
      host.appendChild(empty);
      return;
    }
    host.appendChild(
      node(
        "div",
        "pd-section-label",
        data.mode === "all" ? "Все занятия доступны" : "Сегодня для тебя",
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
          "Заработок без платы за вход. Взятый заказ можно закончить после смены дня.",
        ),
      );
    } else {
      grid.classList.add("games-activity-grid");
      (data.active || []).forEach(function (key) {
        var names = {
            chess: "Шахматы",
            connect4: "Четыре в ряд",
            dice: "Кости",
            rps: "Камень, ножницы, бумага",
            cities: "Города",
            fleet: "Морской бой",
          },
          b = button(
            "",
            function () {
              ctx.navigate(
                "games",
                ["cities", "fleet"].includes(key)
                  ? "/play?game=" + key
                  : "/online?game=" + key,
              );
            },
            "pd-activity-card",
          );
        var art = node("img", "pd-object");
        art.src =
          key === "cities"
            ? "/assets/game_menu_cities.webp"
            : "/assets/game_menu_" + key + ".webp";
        if (key === "cities") art.classList.add("pd-city-cover");
        art.alt = "";
        b.appendChild(art);
        var copy = node("span", "pd-card-copy");
        copy.appendChild(node("strong", "", names[key]));
        copy.appendChild(node("small", "", "С персонажем или другом"));
        b.appendChild(copy);
        b.appendChild(node("span", "pd-card-arrow", "↗"));
        grid.appendChild(b);
      });
      host.appendChild(
        button(
          "Все игры и текущая партия",
          function () {
            ctx.navigate("games", "/play");
          },
          "pd-button secondary",
        ),
      );
    }
  }
  function duration(seconds) {
    return (
      (Math.floor(seconds / 60) ? Math.floor(seconds / 60) + " мин " : "") +
      (seconds % 60 ? (seconds % 60) + " с" : "")
    );
  }
  function places(host, ctx) {
    host.innerHTML = "";
    host.classList.add("pd-screen");
    heading(
      host,
      "ВСТРЕЧИ И МЕСТА",
      "Куда пойдём?",
      "Выбери место и посмотри время в пути.",
    );
    if (ctx.storySetting) {
      host.appendChild(
        button(
          document.documentElement.lang === "ru"
            ? "Обстановка чата"
            : document.documentElement.lang === "de"
              ? "Gesprächsort"
              : "Chat setting",
          ctx.storySetting,
          "pd-button secondary story-setting-entry",
        ),
      );
    }
    var grid = node("div", "pd-place-grid");
    host.appendChild(grid);
    (ctx.state.destinations || []).forEach(function (place, index) {
      var b = button(
        "",
        function () {
          var d = modal(place.label),
            img = node("img", "pd-place-preview");
          img.src = place.background;
          img.alt = "";
          d.appendChild(img);
          d.appendChild(
            node(
              "p",
              "pd-caption",
              "Дорога в игре · " + duration(place.seconds),
            ),
          );
          var needsTicket = place.ticket_price > 0 && !place.has_ticket;
          d.appendChild(
            node(
              "p",
              "pd-caption",
              needsTicket
                ? "Билет · " + place.ticket_price + " баксов"
                : place.has_ticket
                  ? "Билет в запасе"
                  : "Свободный вход",
            ),
          );
          d.appendChild(
            button(
              needsTicket ? "К билетам в магазине" : "Поехать сейчас",
              function () {
                d.close();
                if (needsTicket) ctx.navigate("shop", "/shop?category=event");
                else ctx.go(place.key);
              },
            ),
          );
        },
        "pd-place-card" + (index === 0 ? " featured" : ""),
      );
      var img = node("img");
      img.src = place.background;
      img.alt = "";
      img.loading = "lazy";
      b.appendChild(img);
      var label = node("span");
      label.appendChild(node("strong", "", place.label));
      label.appendChild(
        node(
          "small",
          "",
          duration(place.seconds) +
            " в пути" +
            (place.has_ticket
              ? " · билет есть"
              : place.ticket_price
                ? " · " + place.ticket_price + " баксов"
                : ""),
        ),
      );
      b.appendChild(label);
      grid.appendChild(b);
    });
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
    host.innerHTML = "";
    var group = {
      work: "activities",
      games: "activities",
      spin: "activities",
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
            ctx.navigate(group === "activities" ? "activities" : "shop");
          },
          "pd-icon-button",
        ),
      )
      .appendChild(icon("back"));
    host
      .querySelector(".pd-icon-button")
      .setAttribute(
        "aria-label",
        group === "activities" ? "Назад к занятиям" : "Назад в магазин",
      );
    var labels = {
      work: "Мастерские",
      games: "Игровая",
      spin: "Колесо находок",
      shop: "Магазин",
      wardrobe: "Примерочная",
      profile: "Профиль",
    };
    host.appendChild(node("strong", "", labels[tab] || ""));
    if (group === "wardrobe") {
      [
        ["shop", "Товары"],
        ["wardrobe", "Гардероб"],
        ["premium", "Премиум"],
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
        host.appendChild(control);
      });
    }
  }
  function staff(ctx) {
    var d = modal("Команда и разработка"),
      body = node("div", "pd-staff");
    d.appendChild(body);
    var opened = [];
    var message = node("p", "pd-caption", "Загружаем состояние…");
    body.appendChild(message);
    function request(data) {
      return ctx.api("/api/staff", data || {}).then(function (res) {
        if (!res.ok) throw Error(res.error || "Не удалось выполнить действие");
        if (res.state) ctx.receive(res.state);
        return res.staff;
      });
    }
    function group(title) {
      var details = node("details", "pd-settings-group"),
        summary = node("summary", "", title);
      details.appendChild(summary);
      details.open = opened.indexOf(title) >= 0;
      body.appendChild(details);
      return details;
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
      opened = Array.from(body.querySelectorAll("details[open]>summary")).map(
        function (s) {
          return s.textContent;
        },
      );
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
      body.appendChild(message);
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
          ["work", "Работы"],
          ["games", "Игры"],
          ["wardrobe", "Гардероб"],
          ["shop", "Магазин"],
          ["spin", "Колесо"],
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
          ["work", "Работы"],
          ["games", "Игры"],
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
        if (!data.tickets.length)
          tickets.appendChild(node("p", "pd-caption", "Очередь пуста"));
        data.tickets.forEach(function (t) {
          var card = node("article", "pd-ticket");
          card.appendChild(
            node("strong", "", "Обращение #" + t.id + " · " + t.status),
          );
          (t.messages || []).forEach(function (text) {
            card.appendChild(node("p", "", text));
          });
          if (t.status === "waiting")
            submit(card, "Взять обращение", function () {
              return { action: "claim_ticket", id: t.id };
            });
          if (t.status === "in_progress") {
            var answer = input(card, "Ответ пользователю", "", "textarea");
            submit(card, "Отправить ответ и закрыть", function () {
              return { action: "reply_ticket", id: t.id, text: answer.value };
            });
          }
          tickets.appendChild(card);
        });
      }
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
          : location.pathname === "/spin"
            ? "spin"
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
    activities: activities,
    places: places,
    shortcut: shortcut,
    staff: staff,
  };
})();
