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
    const pages = 3;
    const title = tr("Итоги года", "Year in review", "Jahresrückblick");
    const labels = [
      tr("Начало", "Overview", "Übersicht"),
      tr("Сообщения", "Messages", "Nachrichten"),
      tr("Дни в чате", "Chat days", "Chattage"),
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
    progress.setAttribute("aria-live", "polite");
    const steps = labels.map(function (label, index) {
      const step = button("rd-recap-step", "");
      step.setAttribute("aria-label", label);
      step.onclick = function () { go(index); };
      progress.appendChild(step);
      return step;
    });
    function go(index) {
      if (index < 0 || index >= pages) return;
      page = index;
      render();
    }
    back.onclick = function () { go(page - 1); };
    forward.onclick = function () {
      if (page === pages - 1) dialog.close();
      else go(page + 1);
    };
    footer.append(back, progress, forward);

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
      back.disabled = page === 0;
      forward.textContent = page === pages - 1 ? "✓" : "→";
      forward.setAttribute("aria-label", page === pages - 1
        ? tr("Готово", "Done", "Fertig") : tr("Дальше", "Next", "Weiter"));
      steps.forEach(function (step, index) {
        if (index === page) step.setAttribute("aria-current", "step");
        else step.removeAttribute("aria-current");
      });
      const heading = element("h2", "", page === 0 ? title : labels[page]);
      heading.id = headingId;
      if (page === 0) {
        body.append(orbs(), heading, element("strong", "rd-recap-number", year.year));
        body.appendChild(element("p", "", tr(
          "Твоя статистика переписки в RoleDuel.",
          "Your RoleDuel chat activity.",
          "Deine Chat-Aktivität in RoleDuel."
        )));
      } else if (page === 1) {
        body.append(heading, element("strong", "rd-recap-number", year.messages));
        if (year.messages) {
          month = year.months.indexOf(Math.max(...year.months));
          renderChart(year);
        } else body.appendChild(element("p", "", tr(
          "Статистика начнёт собираться после первого нового сообщения.",
          "Your activity will appear after your first new message.",
          "Nach deiner ersten neuen Nachricht erscheint hier deine Aktivität."
        )));
      } else {
        body.append(heading, element("strong", "rd-recap-number", year.days));
        if (year.first_day) {
          const first = new Intl.DateTimeFormat(locale, {
            day: "numeric", month: "long", timeZone: "UTC",
          }).format(new Date(year.first_day));
          body.appendChild(element("p", "", tr("Первый учтённый день", "First recorded day", "Erster erfasster Tag") + " · " + first));
        }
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
    shell.append(header, body, footer);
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
