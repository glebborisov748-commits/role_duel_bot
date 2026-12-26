(function () {
  "use strict";

  function element(tag, className, text) {
    const child = document.createElement(tag);
    if (className) child.className = className;
    if (text !== undefined) child.textContent = text;
    return child;
  }

  function button(className, text) {
    const control = element("button", className, text);
    control.type = "button";
    return control;
  }

  function orbs() {
    const scene = element("div", "rd-recap-orbs");
    scene.setAttribute("aria-hidden", "true");
    for (const kind of ["distant", "near", "far", "focus"]) {
      const orb = element("span", "rd-recap-orb rd-recap-orb-" + kind);
      orb.appendChild(element("i"));
      scene.appendChild(orb);
    }
    return scene;
  }

  function show(years, locale, tr, opener) {
    const dialog = element("dialog", "rd-recap-dialog");
    const shell = element("section", "rd-recap-shell");
    const header = element("header", "rd-recap-header");
    const body = element("div", "rd-recap-page");
    const footer = element("footer", "rd-recap-footer");
    const headingId = "rd-recap-title";
    let selectedYear = 0;
    let page = 0;
    let month = 0;
    const pageCount = () => years[selectedYear].messages ? 4 : 1;
    const title = tr("Итоги года", "Year in review", "Jahresrückblick");
    const labels = [
      tr("Начало", "Overview", "Übersicht"),
      tr("Сообщения", "Messages", "Nachrichten"),
      tr("Дни в чате", "Chat days", "Chattage"),
      tr("Первая дата", "First date", "Erster Tag"),
    ];
    dialog.setAttribute("aria-labelledby", headingId);

    const yearChoice = element("select", "rd-recap-year");
    yearChoice.setAttribute("aria-label", tr("Год", "Year", "Jahr"));
    years.forEach(function (year, index) {
      const option = element("option", "", year.year);
      option.value = index;
      yearChoice.appendChild(option);
    });
    yearChoice.hidden = years.length === 1;
    yearChoice.onchange = function () {
      selectedYear = Number(yearChoice.value);
      page = 0;
      render();
    };
    const close = button("rd-recap-control", "×");
    close.setAttribute("aria-label", tr("Закрыть", "Close", "Schließen"));
    close.onclick = function () { dialog.close(); };
    header.append(element("span", "", "RoleDuel"), yearChoice, close);

    const back = button("rd-recap-control", "←");
    back.setAttribute("aria-label", tr("Назад", "Back", "Zurück"));
    const forward = button("rd-recap-control rd-recap-forward", "→");
    const progress = element("div", "rd-recap-progress");
    progress.setAttribute("role", "group");
    progress.setAttribute("aria-label", title);
    const steps = labels.map(function (label, index) {
      const step = button("rd-recap-step", "");
      step.setAttribute("aria-label", label);
      step.onclick = function () { go(index); };
      progress.appendChild(step);
      return step;
    });
    function go(index) {
      if (index < 0 || index >= pageCount()) return;
      page = index;
      render();
    }
    back.onclick = function () { go(page - 1); };
    forward.onclick = function () {
      if (page === pageCount() - 1) dialog.close();
      else go(page + 1);
    };
    const counter = element("span", "rd-recap-counter", "");
    footer.append(back, counter, forward);
    const atmosphere = element("div", "rd-recap-atmosphere");
    atmosphere.setAttribute("aria-hidden", "true");
    for (let index = 0; index < 36; index++) {
      const spark = element("i");
      spark.style.setProperty("--x", Math.random() * 100 + "%");
      spark.style.setProperty("--y", Math.random() * 100 + "%");
      spark.style.setProperty("--phase", -Math.random() * 8 + "s");
      spark.style.setProperty("--size", index % 8 === 0 ? "4px" : "2px");
      atmosphere.appendChild(spark);
    }

    function renderChart(year) {
      const format = new Intl.DateTimeFormat(locale, { month: "long", timeZone: "UTC" });
      const graph = element("div", "rd-recap-chart");
      const detail = element("p", "rd-recap-month");
      detail.setAttribute("aria-live", "polite");
      const peak = Math.max(1, ...year.months);
      const monthButtons = year.months.map(function (count, index) {
        const name = format.format(new Date(Date.UTC(year.year, index, 1)));
        const column = button("rd-recap-column", "");
        const bar = element("i", "rd-recap-bar");
        bar.style.setProperty("--bar-height", (count / peak * 100) + "%");
        column.append(bar, element("span", "", name.slice(0, 1)));
        column.setAttribute("aria-label", name + " · " + count);
        column.onclick = function () { pick(index); };
        graph.appendChild(column);
        return { column, count, name };
      });
      function pick(index) {
        month = index;
        monthButtons.forEach(function (entry, pos) {
          entry.column.setAttribute("aria-pressed", String(pos === index));
        });
        detail.textContent = monthButtons[index].name + " · " + monthButtons[index].count;
      }
      pick(month);
      body.append(detail, graph);
    }

    function render() {
      const year = years[selectedYear];
      body.replaceChildren();
      shell.dataset.chapter = page;
      counter.textContent = (page + 1) + " / " + pageCount();
      progress.hidden = pageCount() === 1;
      counter.hidden = pageCount() === 1;
      body.classList.remove("rd-recap-enter");
      void body.offsetWidth;
      body.classList.add("rd-recap-enter");
      back.disabled = page === 0;
      forward.textContent = page === pageCount() - 1 ? "✓" : "→";
      forward.setAttribute("aria-label", page === pageCount() - 1
        ? tr("Готово", "Done", "Fertig") : tr("Дальше", "Next", "Weiter"));
      steps.forEach(function (step, index) {
        step.hidden = index >= pageCount();
        if (index === page) step.setAttribute("aria-current", "step");
        else step.removeAttribute("aria-current");
      });
      const heading = element("h2", "", page === 0 ? title : labels[page]);
      heading.id = headingId;
      const localNumber = new Intl.NumberFormat(locale);
      if (page === 0) {
        const cover = element("div", "rd-recap-cover");
        cover.setAttribute("aria-hidden", "true");
        body.append(cover, heading, element("strong", "rd-recap-number", year.year));
        if (pageCount() === 1) {
          body.append(element("p", "", tr(
            "Как только появятся новые сообщения, здесь будет твоя история года.",
            "Your year in review will appear here after you send new messages.",
            "Nach neuen Nachrichten erscheint hier dein Jahresrückblick."
          )));
        } else {
          const start = button("rd-recap-start", tr("Смотреть итоги", "See my year", "Rückblick ansehen") + " →");
          start.onclick = function () { go(1); };
          body.append(start);
        }
      } else if (page === 1) {
        body.append(element("strong", "rd-recap-number", localNumber.format(year.messages)), heading);
        month = year.months.indexOf(Math.max(...year.months));
        renderChart(year);
      } else if (page === 2) {
        const daysArt = element("div", "rd-recap-days-art", "✦");
        daysArt.setAttribute("aria-hidden", "true");
        body.append(daysArt, element("strong", "rd-recap-number", localNumber.format(year.days)), heading);
      } else {
        const first = new Date(year.first_day);
        const firstDay = new Intl.DateTimeFormat(locale, { day: "numeric", timeZone: "UTC" }).format(first);
        const monthName = new Intl.DateTimeFormat(locale, { month: "long", timeZone: "UTC" }).format(first);
        const dateCard = element("div", "rd-recap-date");
        dateCard.append(element("span", "", monthName), element("strong", "", firstDay));
        body.append(heading, dateCard, element("p", "", tr(
          "Твоё первое учтённое сообщение в этом году.",
          "Your first recorded message this year.",
          "Deine erste erfasste Nachricht in diesem Jahr."
        )));
      }
    }

    dialog.addEventListener("keydown", function (event) {
      if (event.target === yearChoice || event.target.closest(".rd-recap-chart")) return;
      if (event.key === "ArrowLeft" || event.key === "ArrowRight") {
        event.preventDefault();
        go(page + (event.key === "ArrowLeft" ? -1 : 1));
      }
    });
    dialog.addEventListener("close", function () {
      dialog.remove();
      opener.focus();
    }, { once: true });
    shell.append(atmosphere, progress, header, body, footer);
    dialog.appendChild(shell);
    document.body.appendChild(dialog);
    render();
    dialog.showModal();
    close.focus();
  }

  function entry(years, locale, tr) {
    const opener = button("rd-recap-entry", "");
    const copy = element("span", "rd-recap-entry-copy");
    copy.append(
      element("strong", "", tr("Итоги года", "Year in review", "Jahresrückblick")),
      element("small", "", years[0].year)
    );
    opener.append(orbs(), copy);
    opener.onclick = function () { show(years, locale, tr, opener); };
    return opener;
  }

  window.RDRecap = { entry };
})();
