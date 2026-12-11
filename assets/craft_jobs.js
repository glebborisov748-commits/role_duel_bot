(function () {
  "use strict";
  var names = {
    beans: "Зёрна",
    serve: "Выдать клиенту",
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
    serve: "#a5ded1",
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
      "Прими три изделия, считай накладные и отправь их по нужным линиям.",
      "После сканирования откроется номер линии.",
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
  var parts = {
    frame: '<path d="M15 13h34v39H15zM22 20v25h20V20z" fill-rule="evenodd"/>',
    board:
      '<rect x="11" y="13" width="42" height="38" rx="6"/><path d="M19 23h10l10 10h8M19 40h8v6" fill="none"/><circle cx="40" cy="22" r="3"/>',
    switch:
      '<rect x="14" y="20" width="36" height="25" rx="7"/><path d="m25 33 12-17 7 6-16 17z"/>',
    bulb: '<path d="M24 44v-5c-19-14-2-34 14-24 9 5 10 17 2 24v5zM25 51h14M28 56h9"/>',
    lens: '<ellipse cx="32" cy="32" rx="22" ry="17"/><path d="M19 34q0-12 15-12" fill="none"/>',
  };
  function symbol(token) {
    var e = node("span", "craft-token token-" + token);
    e.style.setProperty("--token-color", colors[token]);
    e.setAttribute("aria-hidden", "true");
    var packageArt = token.startsWith("box_")
      ? "box"
      : token.startsWith("tape_")
        ? "ribbon"
        : token.startsWith("tag_")
          ? "tag"
          : null;
    if (packageArt) {
      e.appendChild(photo(packageArt, "package-token-photo"));
      if (packageArt === "tag")
        e.appendChild(node("b", "package-tag-value", token.slice(4)));
      return e;
    }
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
                ? parts[token]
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
  var drinks = {
    espresso: "Эспрессо",
    latte: "Латте",
    iced_latte: "Айс-латте",
    caramel_latte: "Карамельный латте",
  };
  var coffeeSteps = {
    beans: "Засыпь зёрна в кофемолку",
    brew: "Запусти пролив. Чашка уже под носиком.",
    steam: "Вспень молоко паром в питчере",
    milk: "Добавь молоко",
    syrup: "Добавь карамельный сироп",
    ice: "Положи лёд в стакан",
    serve: "Напиток готов к выдаче",
  };
  var machines = {
    lamp: "Настольная лампа",
    fan: "Вентилятор",
    radio: "Радиоприёмник",
  };
  var shipping = {
    retail: { id: "01", name: "Розница", address: "Магазины" },
    wholesale: { id: "02", name: "Опт", address: "Распределительный склад" },
    service: { id: "03", name: "Сервис", address: "Мастерская" },
  };

  function photo(key, cls) {
    var image = node("img", cls);
    image.src = "/assets/shift_" + key + ".webp";
    image.alt = "";
    image.draggable = false;
    return image;
  }

  function coffeeStation(root, run, index, step, act) {
    var recipe = run.orders[index];
    var drink = run.menu[index];
    var action = recipe[step];
    var before = recipe.slice(0, step);
    var cup = before.includes("milk")
      ? drink === "iced_latte"
        ? "iced"
        : "latte"
      : before.includes("ice")
        ? "glass"
        : before.includes("brew")
          ? "espresso"
          : "cup";
    var order = node("div", "coffee-order");
    order.append(
      node("strong", null, drinks[drink]),
      node("span", null, "Заказ " + (index + 1) + " / " + run.menu.length),
    );
    root.appendChild(order);

    var receipt = node("p", "coffee-recipe-line");
    var ingredientLabels = {
      brew: "эспрессо",
      steam: "пар",
      milk: "молоко",
      syrup: "сироп",
      ice: "лёд",
    };
    receipt.textContent = recipe
      .filter(function (part) {
        return ingredientLabels[part];
      })
      .map(function (part) {
        return ingredientLabels[part];
      })
      .join(" · ");
    root.appendChild(receipt);

    var station = node("div", "coffee-worktop");
    station.dataset.step = action;
    var machine = node("div", "coffee-brewer");
    machine.appendChild(photo("brewer", "coffee-machine-photo"));
    machine.appendChild(node("div", "coffee-pour-stream"));
    machine.appendChild(photo(cup, "coffee-drink-photo"));
    if (action === "steam") {
      machine.appendChild(photo("milk", "coffee-pitcher"));
      machine.appendChild(node("div", "coffee-steam"));
    }
    station.appendChild(machine);
    var counter = node(
      "div",
      "coffee-worktop-label",
      action === "serve" ? "Стойка выдачи" : "Кофемашина",
    );
    station.appendChild(counter);
    root.appendChild(station);
    root.appendChild(node("p", "station-instruction", coffeeSteps[action]));

    if (["beans", "brew", "steam", "serve"].includes(action)) {
      var label = {
        beans: "Засыпать зёрна",
        brew: "Запустить пролив",
        steam: "Вспенить молоко",
        serve: "Выдать клиенту",
      }[action];
      var main = button(
        label,
        function () {
          act("place", action);
        },
        "pd-button station-primary",
      );
      main.dataset.item = action;
      if (action === "beans")
        main.prepend(photo("beans", "station-button-photo"));
      root.appendChild(main);
      return;
    }
    var rack = node("div", "coffee-ingredients");
    ["milk", "syrup", "ice"].forEach(function (token) {
      var b = button(
        "",
        function () {
          act("place", token);
        },
        "coffee-ingredient",
      );
      b.dataset.item = token;
      var label = { milk: "Молоко", syrup: "Сироп", ice: "Лёд" }[token];
      b.append(
        photo(token, "coffee-ingredient-photo"),
        node("span", null, label),
      );
      rack.appendChild(b);
    });
    root.appendChild(rack);
  }

  function conveyorStation(root, run, index, step, act) {
    var item = run.menu[index];
    var identity = node("div", "sorting-identity");
    identity.append(
      node("strong", null, machines[item]),
      node("span", null, "Изделие " + (index + 1) + " / " + run.menu.length),
    );
    root.appendChild(identity);

    var section = node("div", "sorting-line");
    section.dataset.phase = step ? "dispatch" : "scan";
    var belt = node("div", "sorting-belt");
    belt.appendChild(node("div", "sorting-treads"));
    var inspection = photo("scanner", "sorting-scanner");
    var product = photo(item, "sorting-product");
    belt.append(inspection, node("div", "sorting-scan-light"), product);
    section.appendChild(belt);
    var label = node("div", "sorting-label");
    if (step) {
      var route = shipping[run.route];
      label.append(
        node("span", "sorting-barcode"),
        node("strong", null, "Накладная · " + route.name),
        node("small", null, "Линия " + route.id + " · " + route.address),
      );
    } else {
      label.append(
        node("strong", null, "Накладная закрыта"),
        node("small", null, "Отсканируй изделие у контрольной рамки"),
      );
    }
    section.appendChild(label);
    root.appendChild(section);
    if (!step) {
      var scan = button(
        "Сканировать",
        function () {
          act("place", "scan");
        },
        "pd-button station-primary",
      );
      scan.dataset.item = "scan";
      root.appendChild(scan);
      return;
    }
    var exits = node("div", "sorting-exits");
    exits.setAttribute("aria-label", "Выбери линию по накладной");
    Object.keys(shipping).forEach(function (key) {
      var route = shipping[key];
      var dispatch = button(
        "",
        function () {
          act("place", key);
        },
        "sorting-exit",
      );
      dispatch.dataset.item = key;
      dispatch.append(
        node("span", "sorting-exit-id", route.id),
        node("strong", null, route.name),
      );
      exits.appendChild(dispatch);
    });
    root.appendChild(exits);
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
    picture.src = "/assets/station_" + art[job] + ".webp";
    picture.alt = "";
    hero.appendChild(picture);
    if (!run || run.status !== "active" || !run.station) root.appendChild(hero);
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
      if (item === "serve") {
        var cup = root.querySelector(".craft-counter-cup");
        if (cup) cup.classList.add("craft-cup-handoff");
      }
      var body = { job: job, action: kind };
      if (run) {
        body.id = run.id;
        body.revision = run.revision;
      }
      if (item) body.item = item;
      var effect = root.querySelector(".coffee-worktop, .sorting-line");
      var motion = 0;
      if (effect && item) {
        motion =
          item === "brew"
            ? 1140
            : item === "steam"
              ? 780
              : item === "scan" || item === "serve"
                ? 490
                : 360;
      }
      var request = ctx.api("/api/work/craft", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      });
      request
        .then(function (res) {
          if (!res.ok || !motion) return res;
          effect.dataset.motion = item;
          if (window.RDSFX && (item === "brew" || item === "steam"))
            RDSFX.care("drink", "coffee");
          if (matchMedia("(prefers-reduced-motion: reduce)").matches)
            return res;
          return new Promise(function (resolve) {
            setTimeout(function () {
              resolve(res);
            }, motion);
          });
        })
        .then(function (res) {
          if (res.state) ctx.receive(res.state);
          render(panel, job, ctx);
          var target = panel.querySelector(".craft-note");
          if (!res.ok) {
            target.textContent =
              res.error || "Не получилось. Попробуй ещё раз.";
            target.setAttribute("role", "alert");
            window.dispatchEvent(
              new CustomEvent("rd-work-error", { detail: target.textContent }),
            );
            if (window.RDSFX) RDSFX.feedback("warning");
          } else {
            var stage =
              panel.querySelector(".craft-dropzone") ||
              panel.querySelector(".craft-hero");
            if (stage)
              stage.classList.add(
                item === "serve" ? "craft-served" : "craft-placed",
              );
            if (window.RDSFX) {
              var cue =
                item === "serve"
                  ? "deliver"
                  : kind === "claim"
                    ? "win"
                    : kind === "start"
                      ? "start"
                      : job === "mine"
                        ? "counter"
                        : job === "dig"
                          ? "key"
                          : "wire";
              RDSFX.game(cue);
              RDSFX.feedback(
                cue === "deliver" || cue === "win" ? "success" : "light",
              );
            }
          }
        })
        .catch(function () {
          busy = false;
          if (effect) delete effect.dataset.motion;
          root.removeAttribute("aria-busy");
          root.querySelectorAll("button").forEach(function (b) {
            b.disabled = false;
          });
          note.textContent =
            "Связь прервалась. Заказ сохранён, повтори действие.";
          note.setAttribute("role", "alert");
          window.dispatchEvent(
            new CustomEvent("rd-work-error", { detail: note.textContent }),
          );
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
    var orderIndex = 0,
      step = run.cursor;
    while (step >= run.orders[orderIndex].length) {
      step -= run.orders[orderIndex].length;
      orderIndex++;
    }
    if (run.station) {
      note.textContent =
        "Смена · " + orderIndex + " из " + run.menu.length + " завершено";
      if (run.station === "coffee")
        coffeeStation(root, run, orderIndex, step, act);
      else conveyorStation(root, run, orderIndex, step, act);
      return;
    }
    var recipe = run.orders[orderIndex],
      serving = recipe[step] === "serve";
    note.textContent =
      "Заказ " +
      (orderIndex + 1) +
      " из " +
      run.orders.length +
      " · " +
      (job === "dig"
        ? ["Размер коробки", "Цвет ленты", "Бирка с ценой"][step]
        : serving
          ? "Напиток готов"
          : "Шаг " + (step + 1) + " из " + recipe.length);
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
    stage.dataset.step = String(step);
    stage.setAttribute(
      "aria-label",
      job === "mine"
        ? "Сборочная площадка"
        : job === "dig"
          ? "Текущая посылка"
          : "Стойка выдачи",
    );
    if (sorting) {
      stage.appendChild(symbol(recipe[step]));
      stage.appendChild(node("strong", "", "Посылка " + names[recipe[step]]));
    } else {
      var vessel = node("div", "craft-wrap");
      var station = node("img", "craft-machine");
      station.src = "/assets/station_" + art[job] + ".webp";
      station.alt = "";
      vessel.appendChild(station);
      if (job === "courier") {
        if (step > 0) {
          var cup = node("div", "craft-counter-cup");
          cup.dataset.serving = String(serving);
          cup.appendChild(node("i", "craft-stream"));
          cup.appendChild(symbol("coffee"));
          vessel.appendChild(cup);
        }
        vessel.appendChild(
          node("small", "craft-customer", "Клиент · " + (orderIndex + 1)),
        );
      } else if (job === "mine") {
        var belt = node("div", "craft-moving-belt");
        belt.appendChild(node("i"));
        belt.appendChild(node("i"));
        for (var part = 0; part < step; part++)
          belt.appendChild(symbol(recipe[part]));
        vessel.appendChild(belt);
      } else {
        var parcel = node("div", "craft-parcel");
        for (var i = 0; i < step; i++) parcel.appendChild(symbol(recipe[i]));
        vessel.appendChild(parcel);
      }
      stage.appendChild(vessel);
    }
    root.appendChild(stage);
    if (serving) {
      root.appendChild(
        button(
          "Выдать чашку клиенту",
          function () {
            act("place", "serve");
          },
          "pd-button craft-serve",
        ),
      );
      return;
    }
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
