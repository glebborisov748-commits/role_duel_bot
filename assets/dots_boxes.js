(function () {
  "use strict";
  function mount(host, tr, back) {
    function make(tag, cls, text) {
      const node = document.createElement(tag);
      if (cls) node.className = cls;
      if (text) node.textContent = text;
      return node;
    }
    const board = make("div", "dots-board");
    const status = make("p", "dots-status");
    status.setAttribute("role", "status");
    const exit = make("button", "pd-button secondary", tr("К играм", "Back to games", "Zu den Spielen"));
    const reset = make("button", "pd-button", tr("Начать заново", "Start again", "Neu starten"));
    const shell = make("section", "dots-game");
    shell.append(exit, make("h1", "", tr("Точки и квадраты", "Dots and Boxes", "Käsekästchen")),
      make("p", "", tr("Соединяй точки. Замкни квадрат, чтобы забрать его и сделать ещё ход.", "Connect dots. Complete a box to claim it and play again.", "Verbinde Punkte. Wer ein Kästchen schließt, darf noch einmal ziehen.")), board, status, reset);
    host.replaceChildren(shell);

    const edges = new Map();
    const boxes = new Map();
    let turn = "player", timer;
    function position(node, x, y) {
      node.style.gridArea = (y + 1) + " / " + (x + 1);
      board.appendChild(node);
      return node;
    }
    for (let y = 0; y < 5; y++) {
      for (let x = 0; x < 5; x++) {
        const key = y * 5 + x;
        if (!(x % 2) && !(y % 2)) position(make("i", "dots-pin"), x, y);
        else if ((x % 2) && (y % 2)) {
          boxes.set(key, {node: position(make("i", "dots-square"), x, y), sides: [key - 5, key + 5, key - 1, key + 1]});
        } else {
          const edge = position(make("button", "dots-edge " + (x % 2 ? "horizontal" : "vertical")), x, y);
          edge.setAttribute("aria-label", tr("Линия ", "Edge ", "Linie ") + (x + 1) + ", " + (y + 1));
          edge.onclick = () => play(key);
          edges.set(key, edge);
        }
      }
    }
    function draw() {
      const owned = [...boxes.values()].map(box => box.node.dataset.owner);
      const player = owned.filter(owner => owner === "player").length;
      const companion = owned.filter(owner => owner === "companion").length;
      const done = player + companion === boxes.size;
      status.textContent = player + " : " + companion + " · " + (done
        ? player === companion ? tr("Ничья", "Draw", "Unentschieden") : player > companion ? tr("Победа", "You win", "Gewonnen") : tr("Персонаж выиграл", "Companion wins", "Charakter gewinnt")
        : turn === "player" ? tr("Твой ход", "Your turn", "Du bist dran") : tr("Ход персонажа", "Companion’s turn", "Charakter ist dran"));
      edges.forEach(edge => { edge.disabled = !!edge.dataset.owner || turn !== "player"; });
      if (!done && turn === "companion") timer = setTimeout(companionTurn, 480);
    }
    function play(key) {
      const edge = edges.get(key);
      if (!edge || edge.dataset.owner || !shell.isConnected) return;
      edge.dataset.owner = turn;
      let scored = false;
      for (const box of boxes.values()) {
        if (!box.node.dataset.owner && box.sides.every(side => edges.get(side).dataset.owner)) {
          box.node.dataset.owner = turn;
          scored = true;
        }
      }
      if (!scored) turn = turn === "player" ? "companion" : "player";
      draw();
    }
    function companionTurn() {
      const options = [...edges].filter(([, edge]) => !edge.dataset.owner).map(([key]) => {
        let score = 0;
        for (const box of boxes.values()) {
          if (!box.sides.includes(key)) continue;
          const marked = box.sides.filter(side => edges.get(side).dataset.owner).length;
          score += marked === 3 ? 5 : marked === 2 ? -1 : 0;
        }
        return {key, score};
      });
      options.sort((a, b) => b.score - a.score);
      if (options.length) play(options[0].key);
    }
    reset.onclick = () => {
      clearTimeout(timer);
      edges.forEach(edge => { delete edge.dataset.owner; });
      boxes.forEach(box => { delete box.node.dataset.owner; });
      turn = "player";
      draw();
    };
    exit.onclick = () => { clearTimeout(timer); back(); };
    draw();
  }
  window.RDDots = {mount};
})();
