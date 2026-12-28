(function () {
  "use strict";
  function el(tag, cls, text) {
    var node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text) node.textContent = text;
    return node;
  }
  function art(name) {
    var image = el("img");
    image.src = "/assets/" + name + ".webp";
    image.alt = "";
    return image;
  }
  function title(tr) {
    return tr("Зимний календарь", "Winter calendar", "Winterkalender");
  }
  function available(event, tr) {
    var count = event.rewards.filter(function (gift) {
      return gift.status === "ready";
    }).length;
    if (!event.opened)
      return (
        tr("Первый подарок ", "First gift on ", "Erstes Geschenk am ") +
        eventDate(event.start)
      );
    return count
      ? tr(
          "Подарков к получению: ",
          "Gifts to claim: ",
          "Geschenke zum Abholen: ",
        ) + count
      : tr(
          "Подарки Деда Мороза",
          "Santa’s gifts",
          "Geschenke vom Weihnachtsmann",
        );
  }
  function eventDate(date) {
    return new Date(date + "T12:00:00Z").toLocaleDateString(
      document.documentElement.lang,
      { day: "numeric", month: "long", timeZone: "Europe/Moscow" },
    );
  }
  function rewardInfo(kind, amount, tr) {
    var options = {
      bucks: ["icon_bucks", tr("Баксы", "Bucks", "Bucks")],
      intim_scenes: ["icon_hot",tr("Сцена","Scene","Szene")],
      story_winter_credits: ["icon_hot",tr("Сцена","Scene","Szene")],
      energizers: [
        "energy_can",
        tr("Энергетики", "Energizers", "Energydrinks"),
      ],
      photos: [
        "photo_credit_pack_pair",
        tr("Фотожетоны", "Photo tokens", "Fotojetons"),
      ],
      elite: ["icon_star", "ELITE · " + amount + tr(" дн.", " day", " Tag")],
      pro: [
        "icon_star",
        tr("PRO на 2 дня", "PRO for 2 days", "PRO für 2 Tage"),
      ],
      museum: [
        "outing_pass_museum",
        tr("Билет в музей", "Museum ticket", "Museumsticket"),
      ],
      cinema: [
        "outing_pass_cinema",
        tr("Билет в кино", "Cinema ticket", "Kinoticket"),
      ],
      concert: [
        "outing_pass_concert",
        tr("Билет на концерт", "Concert ticket", "Konzertticket"),
      ],
      circus: [
        "outing_pass_circus",
        tr("Билет в цирк", "Circus ticket", "Zirkusticket"),
      ],
      gift: ["icon_gift", tr("Подарок в рюкзаке", "Gift in backpack", "Geschenk im Rucksack")],
      surprise: ["icon_star", tr("Сюрприз: подарок или билет", "Surprise: a gift or outing ticket", "Überraschung: Geschenk oder Ausflugsticket")],
      badge: [
        "winter_sleigh",
        tr(
          "Рамка «Зимнее сияние»",
          "Winter Glow frame",
          "Rahmen „Winterglanz“",
        ),
      ],
    };
    var option = options[kind] || ["icon_star", kind];
    if (kind === "gift") {
      var giftNames = {
        flowers: tr("Цветы", "Flowers", "Blumen"),
        sweets: tr("Шоколадки", "Chocolates", "Pralinen"),
        perfume: tr("Духи", "Perfume", "Parfüm"),
      };
      option = ["icon_gift", giftNames[amount] || tr("Подарок в рюкзаке", "Gift in backpack", "Geschenk im Rucksack")];
    }
    var counted = ["bucks", "energizers", "photos", "intim_scenes", "story_winter_credits"].indexOf(kind) !== -1;
    return {
      art: option[0],
      text: option[1] + (counted ? " · " + (kind === "photos" ? amount * 2 : amount).toLocaleString() : ""),
    };
  }
  function banner(button, event, tr, open) {
    button.type = "button";
    var content = available(event, tr);
    if (button.dataset.content === content) return button;
    button.dataset.content = content;
    button.replaceChildren(el("span", "winter-mark", "❄"));
    var copy = el("span", "winter-entry-copy");
    copy.append(el("strong", null, title(tr)), el("small", null, content));
    button.append(copy, el("span", "winter-arrow", "›"));
    button.onclick = open;
    return button;
  }
  function snow(count) {
    var layer = el("div", "winter-snow");
    layer.setAttribute("aria-hidden", "true");
    for (var i = 0; i < count; i++) {
      var flake = el("i");
      flake.style.left = 7 + ((i * 19) % 93) + "%";
      flake.style.animationDuration = 14 + (i % 5) * 2 + "s";
      flake.style.animationDelay = -i * 1.53 + "s";
      flake.style.setProperty("--flake-size", 2 + (i % 4) + "px");
      flake.style.setProperty("--flake-y", ((i * 37) % 97) + "%");
      layer.appendChild(flake);
    }
    return layer;
  }
  function render(host, ctx) {
    var tr = ctx.tr,
      event = ctx.event;
    var back = el(
      "button",
      "winter-back",
      tr("‹  Назад", "‹  Back", "‹  Zurück"),
    );
    back.type = "button";
    back.onclick = ctx.back;
    var head = el("header", "winter-hero");
    var sleigh = art("winter_sleigh");
    if (host.classList.contains("winter-visited")) sleigh.style.animation = "none";
    host.classList.add("winter-visited");
    head.append(snow(10), sleigh);
    var copy = el("div", "winter-hero-copy");
    copy.appendChild(el("h1", null, title(tr)));
    copy.appendChild(
      el(
        "p",
        null,
        !event.opened
          ? tr(
              "Дед Мороз уже собирает сани",
              "Santa is packing the sleigh",
              "Der Weihnachtsmann packt den Schlitten",
            )
          : event.delivery_day
            ? tr(
                "Дед Мороз привёз подарок",
                "Santa brought a gift",
                "Der Weihnachtsmann hat ein Geschenk gebracht",
              )
            : tr(
                "Сани уже уехали. Подарки ждут тебя.",
                "The sleigh has left. Your gifts are still here.",
                "Der Schlitten ist weg. Deine Geschenke warten noch.",
              ),
      ),
    );
    head.appendChild(copy);
    var note = el(
      "p",
      "winter-deadline",
      !event.opened
        ? tr(
            "Первая коробка откроется ",
            "The first box opens on ",
            "Die erste Box öffnet am ",
          ) + eventDate(event.start)
        : tr(
            "Пропущенные подарки можно забрать по ",
            "Claim missed gifts through ",
            "Verpasste Geschenke abholen bis ",
          ) +
            eventDate(event.last_day) +
            tr(" включительно · МСК", " · Moscow time", " · Moskauer Zeit"),
    );
    var grid = el("div", "winter-grid");
    var ready =
      event.rewards.find(function (gift) {
        return gift.day === event.delivery_day && gift.status === "ready";
      }) ||
      event.rewards.find(function (gift) {
        return gift.status === "ready";
      });
    var selected =
      Number(host.dataset.selected) || (ready ? ready.day : event.opened);
    var details = el("section", "winter-details");
    var tiles = [];
    function choose(gift) {
      host.dataset.selected = gift.day;
      tiles.forEach(function (tile) {
        tile.setAttribute(
          "aria-pressed",
          String(Number(tile.dataset.day) === gift.day),
        );
      });
      details.replaceChildren(
        el("h2", null, tr("День ", "Day ", "Tag ") + gift.day),
      );
      if (!gift.items) {
        details.appendChild(
          el(
            "p",
            null,
            gift.final
              ? tr(
                  "В финальной коробке — эксклюзивная награда",
                  "The last box holds an exclusive reward",
                  "Die letzte Box enthält eine exklusive Belohnung",
                )
              : tr(
                  "Эта коробка ещё в пути",
                  "This box is still on its way",
                  "Diese Box ist noch unterwegs",
                ),
          ),
        );
        return;
      }
      var list = el("ul");
      gift.items.forEach(function (item) {
        var info = rewardInfo(item[0], item[1], tr);
        var row = el("li");
        row.append(art(info.art), el("span", null, info.text));
        list.appendChild(row);
      });
      details.appendChild(list);
      if (gift.status === "claimed") {
        var received = el(
          "p",
          "winter-received",
          tr("Подарок получен", "Gift claimed", "Geschenk abgeholt"),
        );
        received.setAttribute("role", "status");
        details.appendChild(received);
        return;
      }
      var claim = el(
        "button",
        "winter-claim",
        tr("Забрать подарок", "Claim gift", "Geschenk abholen"),
      );
      claim.type = "button";
      claim.onclick = function () {
        claim.disabled = true;
        details.classList.add("winter-unwrapping");
        host.dataset.selected = gift.day;
        ctx.claim(gift.day);
      };
      details.appendChild(claim);
    }
    event.rewards.forEach(function (gift) {
      var tile = el("button", "winter-day winter-" + gift.status);
      tile.type = "button";
      tile.dataset.day = gift.day;
      if (gift.final) tile.classList.add("winter-finale");
      if (gift.day === event.delivery_day) tile.classList.add("winter-today");
      tile.setAttribute(
        "aria-label",
        tr("День ", "Day ", "Tag ") +
          gift.day +
          " · " +
          {
            ready: tr("Можно забрать", "Ready to claim", "Abholbereit"),
            waiting: tr("Ещё в пути", "On its way", "Unterwegs"),
            claimed: tr("Получено", "Claimed", "Abgeholt"),
          }[gift.status],
      );
      tile.append(
        el("span", null, String(gift.day)),
        el(
          "small",
          null,
          gift.status === "claimed"
            ? "✓"
            : gift.final
              ? "✦"
              : gift.status === "ready"
                ? "•"
                : "",
        ),
      );
      tile.onclick = function () {
        choose(gift);
      };
      tiles.push(tile);
      grid.appendChild(tile);
    });
    host.replaceChildren(back, head, note, grid, details);
    choose(event.rewards[selected - 1] || event.rewards[0]);
  }
  function receipt(day, rewards, tr) {
    var panel = el("dialog", "winter-receipt");
    panel.setAttribute("aria-label", title(tr));
    var card = el("div", "winter-receipt-card");
    card.append(
      el("small", null, title(tr) + " · " + tr("День ", "Day ", "Tag ") + day),
      el("h2", null, tr("Получено", "Received", "Erhalten"))
    );
    var heading = card.querySelector("h2");
    heading.tabIndex = -1;
    heading.autofocus = true;
    rewards.forEach(function (item) {
      var kind = item[0], amount = item[1];
      var info = rewardInfo(kind, amount, tr);
      if (["pro", "super_pro", "elite"].includes(kind)) {
        info = {art:"icon_star", text:kind.replace("_"," ").toUpperCase() + " · +" + amount + tr(" дн.", " days", " Tage")};
      }
      var reward = el("div", "winter-receipt-item");
      var image = art(kind === "gift" ? "gift_" + amount : info.art);
      if (kind === "energizers") {
        reward.classList.add("energy-reward");
        image.src = "/assets/energy_can_neon.webp";
      }
      reward.append(image, el("strong", null, info.text));
      card.appendChild(reward);
    });
    var done = el("button", "btn", tr("Продолжить", "Continue", "Weiter"));
    done.onclick = function () { panel.close(); };
    panel.onclose = function () { panel.remove(); };
    card.appendChild(done);
    panel.appendChild(card);
    document.body.appendChild(panel);
    panel.showModal();
    heading.focus({preventScroll:true});
    if (window.RDSFX) window.RDSFX.reward();
  }
  window.RDWinter = {
    receipt: receipt,
    season: function (active) {
      document.body.classList.toggle("winter-season", active);
      var ambient = document.getElementById("chat-snow");
      if (active && !ambient) {
        ambient = snow(32);
        ambient.id = "chat-snow";
        document.getElementById("view-chat").prepend(ambient);
      } else if (!active && ambient) ambient.remove();
    },
    chat: banner,
    entry: function (event, tr, open) {
      return banner(el("button", "winter-entry"), event, tr, open);
    },
    render: render,
  };
})();
