(function () {
  "use strict";
  var form = document.getElementById("website-pay");
  var status = document.getElementById("pay-status");
  var submit = form.querySelector("button");
  var login = null;
  if (new URLSearchParams(location.search).has("returned")) {
    status.textContent =
      "Когда банк подтвердит оплату, покупка появится в Role Duel. Статус можно проверить в приложении.";
  }
  var config = document.getElementById("website-pay-script").dataset;
  var loginArea = document.getElementById("pay-login");
  loginArea.querySelector("button").onclick = function () {
    if (!window.Telegram || !Telegram.Login) {
      status.textContent =
        "Не удалось загрузить вход Telegram. Обнови страницу.";
      return;
    }
    Telegram.Login.auth(
      { client_id: Number(config.clientId), lang: "ru", nonce: config.nonce },
      function (data) {
        if (!data || !data.id_token) {
          status.textContent = "Вход не завершён. Попробуй ещё раз.";
          return;
        }
        login = data.id_token;
        var account = data.user || {};
        loginArea.textContent =
          "Ты вошёл через Telegram" +
          (account.name ? " · " + account.name : "");
        form.querySelectorAll("fieldset").forEach(function (fieldset) {
          fieldset.disabled = false;
        });
        submit.disabled = false;
      },
    );
  };
  form.addEventListener("submit", async function (event) {
    event.preventDefault();
    var product = form.querySelector('[name="product"]:checked');
    var method = form.querySelector('[name="method"]:checked');
    if (!login || !product || !method) return;
    submit.disabled = true;
    try {
      var response = await fetch("/api/pay", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          login: login,
          product: product.value,
          method: method.value,
          amount: Number(product.dataset.price),
        }),
      });
      var result = await response.json();
      if (result.ok) {
        location.assign(result.url);
        return;
      }
      status.textContent = result.error;
      if (response.status === 401) {
        status.textContent += " Обнови страницу.";
        login = null;
        return;
      }
    } catch (error) {
      status.textContent =
        "Не удалось связаться с платёжной страницей. Попробуй ещё раз.";
    } finally {
      submit.disabled = !login;
    }
  });
})();
