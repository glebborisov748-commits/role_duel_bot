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
      async function (data) {
        if (!data || !data.id_token) {
          status.textContent = "Вход не завершён. Попробуй ещё раз.";
          return;
        }
        login = data.id_token;
        var account = data.user || {};
        loginArea.textContent =
          "Ты вошёл через Telegram" +
          (account.name ? " · " + account.name : "");
        try {
          const response = await fetch('/api/pay', {
            method:'POST', headers:{'Content-Type':'application/json'},
            body:JSON.stringify({login,action:'plans'})
          });
          const plans = await response.json();
          if (!plans.ok) throw new Error(plans.error);
          form.querySelectorAll('input[name="product"]').forEach(input=>{
            const price = plans.prices?.[input.value];
            if (!Number.isFinite(price)) return;
            input.dataset.price = String(price);
            input.closest('label').querySelector('.price').textContent = price+' ₽';
          });
          if (plans.active) {
            form.querySelectorAll('[value^="subscribe_"]').forEach(input=>input.closest('label').remove());
          }
          if (plans.upgrade) {
            const {payload,target,rub} = plans.upgrade;
            const label=document.createElement('label'), input=document.createElement('input');
            label.className='card pay-item';
            input.type='radio';input.name='product';input.value=payload;input.dataset.price=rub;
            label.append(input,'До '+target.replace('_',' ').toUpperCase()+' на оставшийся срок · '+rub+' ₽');
            form.querySelector('#pay-products .grid').prepend(label);
          }
        } catch (error) {
          status.textContent=error.message+' Обнови страницу.';
          return;
        }
        form.querySelectorAll("fieldset").forEach(function (fieldset) {
          fieldset.disabled = false;
        });
        submit.disabled = false;
      },
    );
  };
  form.addEventListener("change", () => {
    const product = form.querySelector('[name="product"]:checked');
    const method = form.querySelector('[name="method"]:checked');
    if (product && method) document.getElementById("quote-hint").textContent =
      window.rdPriceHint(Number(product.dataset.price),method.value);
  });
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
