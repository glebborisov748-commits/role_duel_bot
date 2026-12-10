(function () {
  "use strict";
  var names = {
    beans: "Зёрна",
    frame: "Корпус",
    board: "Плата",
    switch: "Кнопка",
    bulb: "Лампа",
    lens: "Плафон",
    box_s: "Коробка S",
    box_m: "Коробка M",
    box_l: "Коробка L",
    tape_blue: "Синяя лента",
    tape_pink: "Розовая лента",
    tape_gold: "Золотая лента",
    tag_90: "Бирка · 90",
    tag_130: "Бирка · 130",
    tag_180: "Бирка · 180",
    coffee: "Кофе",
    milk: "Молоко",
    foam: "Пена",
    ice: "Лёд",
    syrup: "Сироп",
    rose: "Роза",
    tulip: "Тюльпан",
    daisy: "Ромашка",
    leaf: "Зелень",
    ribbon: "Лента",
    a: "A · Круг",
    b: "B · Квадрат",
    c: "C · Треугольник",
  };
  var colors = {
    beans: "#a96a46",
    frame: "#bca5a1",
    board: "#65c8a9",
    switch: "#ed91bd",
    bulb: "#f6d794",
    lens: "#a4b9e8",
    box_s: "#d4ab77",
    box_m: "#bc8a61",
    box_l: "#b97557",
    tape_blue: "#81b7e5",
    tape_pink: "#e58cb9",
    tape_gold: "#e8c572",
    tag_90: "#dfded3",
    tag_130: "#b1d0c3",
    tag_180: "#dcb6e9",
    coffee: "#a96a46",
    milk: "#f2e4cd",
    foam: "#fff5e3",
    ice: "#a6e8ed",
    syrup: "#d98ebc",
    rose: "#ed8eab",
    tulip: "#cda3f2",
    daisy: "#f9e9b5",
    leaf: "#94bb9c",
    ribbon: "#e19ab9",
    a: "#e6a3bd",
    b: "#a0cfc6",
    c: "#c4b1e6",
  };
  var art = { courier: "coffee", mine: "assembly", dig: "parcels" };
  var intro = {
    courier: [
      "Кофейня",
      "Собери три напитка по рецептам.",
      "Засыпь зёрна в кофемашину, затем добавь ингредиенты по заказу.",
    ],
    mine: [
      "Конвейер",
      "Собери три изделия по схеме.",
      "Переноси детали на рабочую площадку или выбирай их по порядку.",
    ],
    dig: [
      "Почта",
      "Упакуй три посылки по образцу.",
      "Выбери размер коробки, цвет ленты и бирку с нужной ценой.",
    ],
  };
  function node(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text !== undefined) e.textContent = text;
    return e;
  }
  function button(text, fn, cls) {
    var e = node("button", cls || "pd-button", text);
    e.type = "button";
    e.onclick = fn;
    return e;
  }
  function symbol(token) {
    var e = node("span", "craft-token token-" + token);
    e.style.setProperty("--token-color", colors[token]);
    e.setAttribute("aria-hidden", "true");
    var svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    svg.setAttribute("viewBox", "0 0 64 64");
    var shape =
      token === "beans"
        ? '<ellipse cx="22" cy="33" rx="8" ry="15" transform="rotate(32 22 33)"/><ellipse cx="43" cy="27" rx="8" ry="14" transform="rotate(32 43 27)"/>'
        : token.startsWith("box_")
          ? '<path d="M12 21l20-9 20 9v24l-20 9-20-9zM12 21l20 9 20-9M32 30v24"/>'
          : token.startsWith("tape_")
            ? '<circle cx="32" cy="31" r="20"/><circle cx="32" cy="31" r="9" fill="#23202c"/>'
            : token.startsWith("tag_")
              ? '<path d="M12 19h26l14 13-14 13H12z"/><circle cx="20" cy="32" r="3" fill="#23202c"/>'
              : ["frame", "board", "switch", "bulb", "lens"].includes(token)
                ? '<rect x="14" y="13" width="36" height="38" rx="8"/><path d="M22 30h20M32 22v20" fill="none"/>'
                : token === "a"
                  ? '<circle cx="32" cy="30" r="17"/>'
                  : token === "b"
                    ? '<rect x="16" y="14" width="32" height="32" rx="5"/>'
                    : token === "c"
                      ? '<path d="M32 12L53 48H11Z"/>'
                      : token === "ribbon"
                        ? '<path d="M32 30C4 0 3 48 32 30C61 0 61 48 32 30M29 32L18 55M35 32L45 55"/>'
                        : token === "leaf"
                          ? '<path d="M17 49C6 16 32 10 51 12C50 37 36 51 17 49ZM17 49L43 21"/>'
                          : ["rose", "tulip", "daisy"].indexOf(token) >= 0
                            ? '<path d="M32 32V57M32 47Q13 33 16 45Q23 54 32 49"/><circle cx="32" cy="22" r="16"/><circle cx="32" cy="22" r="6" fill="#fff7"/>'
                            : '<path d="M14 18H43L40 48Q28 58 17 48Z"/><path d="M43 23Q61 20 52 37H42" fill="none"/><path d="M22 9V3M34 10V4" fill="none"/>';
    svg.innerHTML =
      '<g fill="var(--token-color)" stroke="#fff8" stroke-width="2.5" stroke-linejoin="round">' +
      shape +
      "</g>";
    e.appendChild(svg);
    return e;
  }
  function render(panel, job, ctx) {
    panel.classList.add("craft-live");
    var root = panel.querySelector(".craft-job");
    if (!root) {
      root = node("section", "craft-job");
      panel.appendChild(root);
    }
    if (root._clock) clearInterval(root._clock);
    root.innerHTML = "";
    root.dataset.kind = job;
    var data = ctx.state.craft_jobs[job],
      run = data.run,
      copy = intro[job],
      busy = false,
      drag = null,
      ghost = null;
    root.dataset.active = String(!!run && run.status === "active");
    var title = node("header", "pd-heading");
    title.appendChild(node("span", "pd-eyebrow", "МАСТЕРСКИЕ ROLE DUEL"));
    title.appendChild(node("h2", "", copy[0]));
    root.appendChild(title);
    var hero = node("div", "craft-hero"),
      picture = node("img", "craft-object");
    picture.src = "/assets/activity_" + art[job] + ".webp";
    picture.alt = "";
    hero.appendChild(picture);
    root.appendChild(hero);
    var note = node("p", "craft-note", copy[1]);
    note.setAttribute("role", "status");
    root.appendChild(note);
    if (ctx.legacy) ctx.legacy(root);
    function act(kind, item) {
      if (busy) return;
      busy = true;
      root.setAttribute("aria-busy", "true");
      root.querySelectorAll("button").forEach(function (b) {
        b.disabled = true;
      });
      var body = { job: job, action: kind };
      if (run) {
        body.id = run.id;
        body.revision = run.revision;
      }
      if (item) body.item = item;
      ctx
        .api("/api/work/craft", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(body),
        })
        .then(function (res) {
          if (res.state) ctx.receive(res.state);
          render(panel, job, ctx);
          var target = panel.querySelector(".craft-note");
          if (!res.ok) {
            target.textContent =
              res.error || "Не получилось. Попробуй ещё раз.";
            target.setAttribute("role", "alert");
          } else if (kind === "place") {
            var tray = panel.querySelector(".craft-hero");
            tray.classList.add("craft-placed");
            if (window.RDSFX) window.RDSFX.tone(650, 0.09, "sine", 0.04);
          }
        })
        .catch(function () {
          busy = false;
          root.removeAttribute("aria-busy");
          root.querySelectorAll("button").forEach(function (b) {
            b.disabled = false;
          });
          note.textContent =
            "Связь прервалась. Заказ сохранён, повтори действие.";
          note.setAttribute("role", "alert");
        });
    }
    var reward = Math.round(data.reward * (ctx.state.multiplier || 1));
    if (!run || run.status === "paid") {
      if (run && run.status === "paid") {
        note.textContent = "Все три заказа выполнены. Отличная работа.";
        root.appendChild(node("div", "craft-receipt", "Получено · " + reward));
      }
      if (ctx.open === false) {
        note.textContent = "Новые заказы сейчас закрыты.";
        return;
      }
      var start = button("Взять три заказа · +" + reward, function () {
        act("start");
      });
      root.appendChild(start);
      var until = Date.now() + data.ready_in * 1000;
      function rest() {
        var left = Math.ceil((until - Date.now()) / 1000);
        start.disabled = left > 0;
        start.textContent =
          left > 0
            ? "Следующий заказ · " + left + " с"
            : "Взять три заказа · +" + reward;
        if (left <= 0 && root._clock) {
          clearInterval(root._clock);
          root._clock = null;
        }
      }
      rest();
      if (data.ready_in) root._clock = setInterval(rest, 250);
      return;
    }
    var progress = node("div", "craft-progress");
    progress.setAttribute("role", "progressbar");
    progress.setAttribute("aria-valuemin", "0");
    progress.setAttribute("aria-valuemax", String(run.total));
    progress.setAttribute("aria-valuenow", String(run.cursor));
    var fill = node("i");
    fill.style.width = (100 * run.cursor) / run.total + "%";
    progress.appendChild(fill);
    root.appendChild(progress);
    if (run.status === "ready") {
      note.textContent = "Три заказа готовы. Осталось забрать оплату.";
      var claim = button("Получить · " + reward, function () {
        act("claim");
      });
      root.appendChild(claim);
      var ready = Date.now() + run.claim_in * 1000;
      function tick() {
        var left = Math.ceil((ready - Date.now()) / 1000);
        claim.disabled = left > 0;
        claim.textContent =
          left > 0
            ? "Последние приготовления · " + left + " с"
            : "Получить · " + reward;
        if (left <= 0 && root._clock) {
          clearInterval(root._clock);
          root._clock = null;
        }
      }
      tick();
      if (run.claim_in) root._clock = setInterval(tick, 200);
      return;
    }
    var orderIndex = Math.floor(run.cursor / 3),
      step = run.cursor % 3,
      recipe = run.orders[orderIndex];
    note.textContent =
      "Заказ " +
      (orderIndex + 1) +
      " из 3 · " +
      (job === "dig"
        ? ["Размер коробки", "Цвет ленты", "Бирка с ценой"][step]
        : "Шаг " + (step + 1) + " из 3");
    var sorting = job === "dig" && run.legacy;
    var card = node("div", "craft-recipe");
    card.setAttribute("aria-label", "Заказ");
    recipe.forEach(function (token, index) {
      var slot = node(
        "div",
        "craft-recipe-item" +
          (index < step ? " complete" : index === step ? " current" : ""),
      );
      slot.appendChild(symbol(token));
      slot.appendChild(node("span", "", names[token]));
      if (index < step) slot.appendChild(node("b", "", "✓"));
      card.appendChild(slot);
    });
    root.appendChild(card);
    var stage = node("div", "craft-dropzone");
    stage.setAttribute(
      "aria-label",
      job === "mine"
        ? "Место для букета"
        : job === "dig"
          ? "Текущая посылка"
          : "Чашка",
    );
    if (sorting) {
      stage.appendChild(symbol(recipe[step]));
      stage.appendChild(node("strong", "", "Посылка " + names[recipe[step]]));
    } else {
      var vessel = node(
        "div",
        job === "courier" && step > 0 ? "craft-cup" : "craft-wrap",
      );
      if (job === "courier" && step === 0) {
        var machine = node("img", "craft-machine");
        machine.src = "/assets/activity_coffee.webp";
        machine.alt = "";
        vessel.appendChild(machine);
      }
      for (var i = 0; i < step; i++) vessel.appendChild(symbol(recipe[i]));
      stage.appendChild(vessel);
    }
    root.appendChild(stage);
    var rack = node("div", "craft-rack");
    rack.setAttribute(
      "aria-label",
      sorting ? "Адресные ячейки" : "Детали заказа",
    );
    root.appendChild(rack);
    function hit(e, element) {
      var b = element.getBoundingClientRect();
      return (
        e.clientX >= b.left &&
        e.clientX <= b.right &&
        e.clientY >= b.top &&
        e.clientY <= b.bottom
      );
    }
    function bindDrag(source, token, sorting) {
      source.addEventListener("pointerdown", function (e) {
        if (busy || e.button > 0) return;
        drag = { x: e.clientX, y: e.clientY, moved: false };
        try {
          source.setPointerCapture(e.pointerId);
        } catch (err) {}
      });
      source.addEventListener("pointermove", function (e) {
        if (!drag) return;
        if (Math.hypot(e.clientX - drag.x, e.clientY - drag.y) > 8)
          drag.moved = true;
        if (!drag.moved) return;
        e.preventDefault();
        if (!ghost) {
          ghost = symbol(token);
          ghost.classList.add("craft-dragging");
          document.body.appendChild(ghost);
        }
        ghost.style.left = e.clientX + "px";
        ghost.style.top = e.clientY + "px";
        stage.classList.toggle("drop-ready", !sorting && hit(e, stage));
      });
      function clear() {
        drag = null;
        if (ghost) ghost.remove();
        ghost = null;
        stage.classList.remove("drop-ready");
      }
      source.addEventListener("pointerup", function (e) {
        if (!drag) return;
        var moved = drag.moved;
        clear();
        if (moved) {
          source._dragClick = true;
          if (sorting) {
            var bin = Array.from(rack.children).find(function (b) {
              return hit(e, b);
            });
            if (bin) act("place", bin.dataset.item);
          } else if (hit(e, stage)) act("place", token);
        }
      });
      source.addEventListener("pointercancel", clear);
    }
    var choices = data.items;
    if (job === "dig" && !sorting)
      choices = choices.filter(function (token) {
        return token.startsWith(["box_", "tape_", "tag_"][step]);
      });
    choices.forEach(function (token) {
      var b = button(
        "",
        function () {
          if (b._dragClick) {
            b._dragClick = false;
            return;
          }
          act("place", token);
        },
        "craft-ingredient",
      );
      b.dataset.item = token;
      b.setAttribute("aria-label", names[token]);
      b.appendChild(symbol(token));
      b.appendChild(node("span", "", names[token]));
      rack.appendChild(b);
      if (!sorting) bindDrag(b, token, false);
    });
    if (sorting) bindDrag(stage, recipe[step], true);
    root.appendChild(node("p", "pd-caption", copy[2]));
  }
  window.RDCraft = { render: render };
})();
