(function () {
  "use strict";

  function element(tag, cls, text) {
    const node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text) node.textContent = text;
    return node;
  }

  function mount(host, tr, back) {
    const size = 4;

    function toggle(board, index) {
      const row = Math.floor(index / size);
      const column = index % size;
      for (const [dr, dc] of [[0, 0], [-1, 0], [1, 0], [0, -1], [0, 1]]) {
        const r = row + dr, c = column + dc;
        if (r >= 0 && r < size && c >= 0 && c < size) {
          const cell = r * size + c;
          board[cell] = !board[cell];
        }
      }
    }

    function newBoard() {
      const board = Array(size * size).fill(true);
      const switches = new Set();
      while (switches.size < 6) switches.add(Math.floor(Math.random() * board.length));
      switches.forEach(index => toggle(board, index));
      if (board.every(Boolean)) toggle(board, 0);
      return board;
    }

    const shell = element("section", "lantern-shell");
    const exit = element("button", "pd-button secondary", tr("К играм", "Back to games", "Zu den Spielen"));
    exit.onclick = back;
    const title = element("h1", null, tr("Огни на мосту", "Bridge Lights", "Brückenlichter"));
    const rules = element("p", null, tr(
      "Зажги все фонари. Нажатие переключает выбранный фонарь и соседей по вертикали и горизонтали.",
      "Light every lantern. A switch toggles itself and its horizontal and vertical neighbours.",
      "Entzünde alle Laternen. Ein Schalter schaltet die Laterne selbst und ihre direkten Nachbarn um."
    ));
    const board = element("div", "lantern-grid");
    const status = element("p", "lantern-status");
    status.setAttribute("aria-live", "polite");
    const actions = element("div", "lantern-actions");
    const undo = element("button", "pd-button secondary", tr("Отменить ход", "Undo", "Rückgängig"));
    const restart = element("button", "pd-button", tr("Новый мост", "New bridge", "Neue Brücke"));
    actions.append(undo, restart);
    shell.append(exit, title, rules, board, status, actions);
    host.replaceChildren(shell);

    let lights = newBoard(), moves = [];
    const buttons = lights.map((_, index) => {
      const button = element("button", "lantern-switch");
      button.type = "button";
      button.appendChild(element("i", "lantern-bulb"));
      button.onclick = () => {
        moves.push(index);
        toggle(lights, index);
        render();
        if (window.RDSFX) RDSFX.feedback(lights.every(Boolean) ? "success" : "light");
      };
      board.appendChild(button);
      return button;
    });

    function render() {
      const lit = lights.filter(Boolean).length;
      buttons.forEach((button, index) => {
        button.classList.toggle("lit", lights[index]);
        button.setAttribute("aria-pressed", String(lights[index]));
        const position = (Math.floor(index / size) + 1) + ", " + (index % size + 1);
        button.setAttribute("aria-label", tr("Фонарь ", "Lantern ", "Laterne ") + position);
        button.disabled = lit === lights.length;
      });
      status.textContent = lit === lights.length
        ? tr("Мост освещён", "Bridge lit", "Brücke beleuchtet")
        : tr("Горят ", "Lit ", "An ") + lit + "/" + lights.length;
      status.textContent += " · " + tr("ходов ", "moves ", "Züge ") + moves.length;
      undo.disabled = !moves.length;
    }
    undo.onclick = () => { if (moves.length) { toggle(lights, moves.pop()); render(); } };
    restart.onclick = () => { lights = newBoard(); moves = []; render(); };
    render();
  }

  function mountRoute(host, tr, back) {
    const size = 4;
    const maxLegs = 10;
    const status = element("p", "lantern-status");
    status.setAttribute("aria-live", "polite");
    const board = element("div", "lantern-grid route-grid");
    const shell = element("section", "lantern-shell route-shell");
    const exit = element("button", "pd-button secondary", tr("К играм", "Back to games", "Zu den Spielen"));
    const title = element("h1", null, tr("Ночной маршрут", "Night Route", "Nachtroute"));
    const instructions = element("p", null, tr(
      "Запомни путь по кварталам и повтори его по порядку.",
      "Memorise the route through the blocks and repeat it in order.",
      "Merke dir den Weg durch die Viertel und wiederhole ihn."
    ));
    const action = element("button", "pd-button", tr("Показать маршрут", "Show route", "Route anzeigen"));
    exit.onclick = back;
    shell.append(exit, title, instructions, board, status, action);
    host.replaceChildren(shell);

    let round = 1, progress = 0, route = [], accepting = false;
    const blocks = Array.from({length: size * size}, (_, index) => {
      const block = element("button", "route-block", String(index + 1));
      block.type = "button";
      block.disabled = true;
      block.onclick = () => choose(index);
      board.appendChild(block);
      return block;
    });

    function generate(length) {
      const start = Math.floor(Math.random() * blocks.length);
      const path = [start];
      while (path.length < length) {
        const last = path[path.length - 1];
        const row = Math.floor(last / size), col = last % size;
        const adjacent = [row > 0 ? last - size : -1, row < size - 1 ? last + size : -1,
                          col > 0 ? last - 1 : -1, col < size - 1 ? last + 1 : -1]
          .filter(index => index >= 0 && index !== path[path.length - 2]);
        path.push(adjacent[Math.floor(Math.random() * adjacent.length)]);
      }
      return path;
    }

    async function playRoute() {
      action.disabled = true;
      route = generate(2 + round);
      progress = 0;
      status.textContent = tr("Запоминай", "Watch the route", "Merke dir die Route");
      for (const index of route) {
        if (!shell.isConnected) return;
        blocks[index].classList.add("route-step");
        await new Promise(resolve => setTimeout(resolve, 600));
        blocks[index].classList.remove("route-step");
        await new Promise(resolve => setTimeout(resolve, 175));
      }
      if (!shell.isConnected) return;
      accepting = true;
      blocks.forEach(block => { block.disabled = false; });
      status.textContent = tr("Твой ход", "Your turn", "Du bist dran");
    }

    function choose(index) {
      if (!accepting) return;
      if (index === route[progress]) {
        progress++;
        if (progress < route.length) {
          status.textContent = progress + " / " + route.length;
          if (window.RDSFX) RDSFX.feedback("light");
          return;
        }
        round++;
        status.textContent = round > maxLegs
          ? tr("Маршрут пройден", "Route complete", "Route abgeschlossen")
          : tr("Верно. Следующий маршрут длиннее.", "Correct. The next route is longer.", "Richtig. Die nächste Route ist länger.");
        if (window.RDSFX) RDSFX.feedback("success");
      } else {
        status.textContent = tr("Маршрут сбился. Попробуй ещё раз.", "Wrong turn. Try again.", "Falsch abgebogen. Versuche es erneut.");
        round = 1;
        if (window.RDSFX) RDSFX.feedback("error");
      }
      accepting = false;
      blocks.forEach(block => { block.disabled = true; });
      action.disabled = false;
    }

    action.onclick = () => { if (round > maxLegs) round = 1; playRoute(); };
  }

  window.RDLantern = { mount, mountRoute };
})();
