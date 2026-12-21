(function () {
  "use strict";
  function el(tag, cls, text) {
    var node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text) node.textContent = text;
    return node;
  }
  function mount(host, api, tr, back, companion) {
    var game = null,
      busy = false,
      active = true,
      tab = "enemy",
      message = "",
      last = null,
      opponentTurn = "",
      turnTimer;
    var heading = tr("Морской бой", "Fleet Duel", "Flottenduell");
    function button(label, fn, cls) {
      var b = el("button", cls || "pd-button", label);
      b.type = "button";
      b.onclick = fn;
      return b;
    }
    function exit() {
      active = false;
      clearTimeout(turnTimer);
      host.removeAttribute("aria-busy");
      back();
    }
    var manual = false, vertical = false, lengths = [];
    function place(id) {
      const size = game.size, length = lengths[game.own.length];
      const line = vertical ? Math.floor(id/size) : id%size;
      if (!length) return;
      const cells = Array.from({length}, (_,i) => id+i*(vertical ? size : 1));
      if (line+length>size || cells.some(n => game.own.flat().includes(n))) {
        message = tr("Здесь корабль не помещается.", "No room here.", "Hier ist kein Platz.");
      } else {
        message = "";
        game.own.push(cells);
      }
      render();
    }
    function submit(action, cell, request) {
      if (busy || !active) return;
      busy = true;
      host.setAttribute("aria-busy", "true");
      Array.from(host.querySelectorAll("button:not(.fleet-back)")).forEach(
        function (b) {
          b.disabled = true;
        },
      );
      var data = { action: action, revision: game && game.revision };
      if (manual && action === "start") data.ships = game.own;
      if (cell !== undefined) data.cell = cell;
      return api("/api/play/fleet", data)
        .then(function (res) {
          if (!active) return;
          busy = false;
          host.removeAttribute("aria-busy");
          if (!res.ok) {
            if (res.game) {game = res.game; manual = false;}
            message =
              res.error ||
              tr(
                "Действие недоступно",
                "Action unavailable",
                "Aktion nicht verfügbar",
              );
          } else {
            message = "";
            game = res.game;
            manual = false;
            if (action === "fire") {
              last = cell;
              var hit = game.fired[game.fired.length - 1][1];
              if (window.RDSFX) {
                RDSFX.game(hit ? "reveal" : "drop");
                RDSFX.feedback(hit ? "medium" : "light");
              }
            } else if (action === "shuffle") {
              if (window.RDSFX) {
                RDSFX.game("counter");
                RDSFX.feedback("select");
              }
            }
          }
          if (request && res.ok && !game) {
            submit("new");
            return;
          }
          if (res.ok && action === "fire" && game.last_round?.opponent_cell != null) {
            busy = true;
            opponentTurn = "miss";
            host.setAttribute("aria-busy", "true");
            render();
            turnTimer = setTimeout(function () {
              tab = "own";
              opponentTurn = "aim";
              render();
              turnTimer = setTimeout(function () {
                opponentTurn = "impact";
                if (window.RDSFX) RDSFX.game(game.last_round.opponent === "miss" ? "drop" : "reveal");
                render();
                turnTimer = setTimeout(function () {
                  busy = false;
                  opponentTurn = "";
                  tab = game.phase === "done" ? "own" : "enemy";
                  host.removeAttribute("aria-busy");
                  render();
                }, 1050);
              }, 650);
            }, 920);
            return;
          }
          render();
          if (action === "fire" && game && game.phase === "playing") {
            var next = host.querySelector(".fleet-cell:not(:disabled)");
            if (next) next.focus({ preventScroll: true });
          }
        })
        .catch(function () {
          if (!active) return;
          busy = false;
          host.removeAttribute("aria-busy");
          message = tr(
            "Связь прервалась. Можно повторить.",
            "Connection lost. You can try again.",
            "Verbindung unterbrochen. Versuche es erneut.",
          );
          render();
        });
    }
    function render() {
      var shell = el("section", "fleet-shell" + (opponentTurn ? " fleet-opponent-turn" : ""));
      shell.append(
        button(
          tr("‹ Игры", "‹ Games", "‹ Spiele"),
          exit,
          "pd-button secondary fleet-back",
        ),
      );
      var title = el("header", "fleet-heading"),
        copy = el("div"),
        image = el("img");
      image.src = "/assets/game_menu_fleet.webp";
      image.alt = "";
      copy.append(
        el("h1", null, heading),
        el(
          "p",
          null,
          companion || tr("С персонажем", "With a character", "Mit Begleitung"),
        ),
      );
      title.append(copy, image);
      shell.appendChild(title);
      if (message) {
        var notice = el("div", "online-notice fleet-notice", message);
        notice.setAttribute("role", "alert");
        shell.appendChild(notice);
      }
      host.replaceChildren(shell);
      if (!game) {
        shell.appendChild(
          button(tr("Начать", "Start", "Starten"), function () {
            submit("new");
          }),
        );
        return;
      }
      var setup = game.phase === "setup",
        done = game.phase === "done",
        own = setup || tab === "own",
        limit = game.size;
      var score = el(
        "p",
        "fleet-score",
        setup
          ? tr(
              "Расставь флот. Можно перемешать позиции.",
              "Arrange your fleet. Shuffle if you like.",
              "Stelle deine Flotte auf. Du kannst neu verteilen.",
            )
          : tr("Потоплено кораблей", "Ships sunk", "Versenkte Schiffe") +
              " · " +
              game.sunk.length +
              " : " +
              game.own_lost,
      );
      shell.appendChild(score);
      var rules=el("details","fleet-rules");
      rules.open=false;
      rules.append(el("summary",null,tr("Правила партии","Match rules","Spielregeln")),
        el("p",null,tr(
          "У каждого по четыре корабля. На поле соперника выбери одну клетку. После попадания стреляй снова. При промахе ход переходит сопернику. Точка означает промах, крест — попадание. Побеждает тот, кто первым потопит весь флот. После каждого хода можно проверить своё поле.",
          "Each side has four ships. Choose one square on the opponent’s board. A hit lets you shoot again. A miss passes the turn. A dot marks a miss and a cross marks a hit. Sink the entire fleet to win. Check your own board after any turn.",
          "Beide Seiten haben vier Schiffe. Wähle ein Feld. Nach einem Treffer schießt du weiter. Bei einem Fehlschuss wechselt der Zug. Ein Punkt bedeutet Fehlschuss, ein Kreuz bedeutet Treffer. Versenke alle Schiffe, um zu gewinnen."
        )));
      shell.appendChild(rules);
      if(game.last_round){
        var round=game.last_round;
        var resultText={
          miss:tr("Мимо. Попробуй другой участок.","Miss. Try another sector.","Daneben. Versuche ein anderes Feld."),
          hit:tr("Попадание. Твой ход продолжается.","Hit. Check the nearby squares.","Treffer. Prüfe benachbarte Felder."),
          sunk:tr("Корабль потоплен. Стреляй снова, если партия продолжается.","Ship sunk.","Schiff versenkt.")
        };
        var response=opponentTurn==="miss"?"":opponentTurn==="aim"?tr("Теперь мой ход…","My turn now…","Jetzt bin ich dran…"):round.opponent==="sunk"?tr("Мой выстрел потопил твой корабль.","My shot sank your ship.","Mein Schuss versenkte dein Schiff."):
          round.opponent==="hit"?tr("Мой выстрел попал.","My shot hit.","Mein Schuss traf."):
          round.opponent==="miss"?tr("Мой выстрел прошёл мимо.","My shot missed.","Mein Schuss ging daneben."):"";
        var report=el("aside","fleet-report");
        report.setAttribute("role","status");
        report.append(el("strong",null,companion||tr("Соперник","Opponent","Gegner")),el("p",null,resultText[round.player]+" "+response));
        shell.appendChild(report);
      }

      if (!setup) {
        var filters = el("div", "arcade-filters fleet-side");
        [
          ["enemy", tr("Поле соперника", "Opponent board", "Gegnerfeld")],
          ["own", tr("Твой флот", "Your fleet", "Deine Flotte")],
        ].forEach(function (data) {
          var b = button(
            data[1],
            function () {
              tab = data[0];
              render();
            },
            "",
          );
          b.disabled = busy;
          b.setAttribute("aria-pressed", String(tab === data[0]));
          filters.appendChild(b);
        });
        shell.appendChild(filters);
      }
      var board = el("div", "fleet-board" + (own ? " own" : ""));
      board.style.setProperty("--fleet-size", limit);
      board.setAttribute(
        "aria-label",
        own
          ? tr("Твой флот", "Your fleet", "Deine Flotte")
          : tr("Поле соперника", "Opponent board", "Gegnerfeld"),
      );
      board.appendChild(el("span"));
      var alphabet = tr("АБВГДЕЖ", "ABCDEFG", "ABCDEFG");
      for (var col = 0; col < limit; col++)
        board.appendChild(el("span", "fleet-coordinate", alphabet[col]));
      var fires = new Map(game.fired),
        ownShips = new Set(game.own.flat()),
        sunkShips = game.sunk;
      for (var row = 0; row < limit; row++) {
        var coordinate = el("span", "fleet-coordinate", String(row + 1));
        coordinate.style.gridArea = (row + 2) + " / 1";
        board.appendChild(coordinate);
        for (var x = 0; x < limit; x++) {
          var id = row * limit + x,
            hasShot = own ? game.received.includes(id) && !(opponentTurn === "aim" && (game.last_round?.opponent_shots || [game.last_round?.opponent_cell]).includes(id)) : fires.has(id);
          var hit = own ? ownShips.has(id) && hasShot : !!fires.get(id);
          var cell = el((own && !manual) || done ? "div" : "button", "fleet-cell");
          cell.classList.toggle(hit ? "fleet-hit" : "fleet-miss", hasShot);
          cell.classList.toggle("fleet-last", hasShot && (own ? id === game.last_round?.opponent_cell : id === last));
          if (cell.tagName === "BUTTON") {
            cell.type = "button";
            cell.disabled = hasShot || busy || (manual && game.own.length === lengths.length);
            cell.onclick = (function (n) {
              return function () {
                if(manual) place(n); else submit("fire", n);
              };
            })(id);
          }
          cell.style.gridArea = (row + 2) + " / " + (x + 2);
          cell.setAttribute(
            "aria-label",
            alphabet[x] +
              (row + 1) +
              (hasShot
                ? " · " +
                  (hit
                    ? tr("Попадание", "Hit", "Treffer")
                    : tr("Мимо", "Miss", "Daneben"))
                : ""),
          );
          board.appendChild(cell);
        }
      }
      (own ? game.own : sunkShips).forEach(function (ship) {
        var start = ship[0];
        var vertical = ship[1] - start === limit;
        var hull = el("div", "fleet-hull" + (vertical ? " vertical" : ""));
        hull.classList.toggle("sunk", !own || ship.every(function(cell){return game.received.includes(cell);}));
        hull.style.gridRow = (Math.floor(start / limit) + 2) + " / span " + (vertical ? ship.length : 1);
        hull.style.gridColumn = (start % limit + 2) + " / span " + (vertical ? 1 : ship.length);
        hull.setAttribute("aria-hidden", "true");
        hull.append(el("i", "fleet-deck"), el("i", "fleet-bridge"), el("i", "fleet-deck"));
        board.appendChild(hull);
      });
      shell.appendChild(board);
      var controls = el("div", "fleet-controls");
      if (setup) {
        if (!manual) {
          controls.append(button(tr("Расставить вручную","Place manually","Selbst platzieren"),function(){
            lengths = game.own.map(ship => ship.length);
            manual = true; game.own = []; render();
          },"pd-button secondary"));
        } else {
          const length = lengths[game.own.length];
          score.textContent = length ? tr("Нажми на начало корабля · ", "Tap first cell · ", "Startfeld antippen · ")+length+" "+(vertical?"↓":"→")
            : tr("Флот готов","Fleet ready","Flotte bereit");
          if(length) controls.append(button(tr("Повернуть","Rotate","Drehen")+" "+(vertical?"↓":"→"), function(){
            vertical = !vertical; message = ""; render();
          },"pd-button secondary"));
          if(game.own.length) controls.append(button(tr("Отменить ход","Undo","Zurück"),function(){
            game.own.pop();message = "";render();
          },"pd-button secondary"));
        }
        controls.append(
          button(
            tr("Перемешать", "Shuffle", "Mischen"),
            function () {
              submit("shuffle");
            },
            "pd-button secondary",
          ),
          button(
            tr("Начать партию", "Start match", "Partie starten"),
            function () {
              tab = "enemy";
              submit("start");
            },
          ),
        );
        if (manual) controls.lastElementChild.disabled = game.own.length !== lengths.length;
      } else if (done) {
        controls.append(
          el(
            "strong",
            "fleet-result",
            game.result === "win"
              ? tr(
                  "Твой флот победил",
                  "Your fleet won",
                  "Deine Flotte gewinnt",
                )
              : game.result === "lose"
                ? tr("Победил соперник", "Opponent wins", "Gegner gewinnt")
                : tr("Партия завершена", "Match finished", "Partie beendet"),
          ),
          button(tr("Новая партия", "New match", "Neue Partie"), function () {
            last = null;
            opponentTurn = "";
            submit("new");
          }),
        );
      } else {
        controls.append(
          button(
            tr("Закончить партию", "End match", "Partie beenden"),
            function () {
              if (
                window.confirm(
                  tr(
                    "Закончить эту партию?",
                    "End this match?",
                    "Partie beenden?",
                  ),
                )
              )
                submit("leave");
            },
            "pd-button secondary",
          ),
        );
      }
      shell.appendChild(controls);
    }
    host.replaceChildren(
      el(
        "p",
        "pd-caption",
        tr(
          "Готовим поле…",
          "Setting up the board…",
          "Das Feld wird vorbereitet…",
        ),
      ),
    );
    submit("state", undefined, true);
  }
  window.RDFleet = { mount: mount };
})();
