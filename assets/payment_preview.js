(function () {
  "use strict";
  document.querySelectorAll(".review-pay").forEach(function (button) {
    button.addEventListener("click", function () {
      var details = button.closest(".pay-preview");
      var status = details.querySelector(".review-status");
      status.hidden = false;
      status.textContent = "Оплата пока недоступна.";
    });
  });
  document.querySelectorAll(".pay-preview").forEach(function (details) {
    function updateTotal() {
      var method = details.querySelector("input:checked");
      var amount = method && method.value === "stars"
        ? details.dataset.stars + " ⭐" : details.dataset.rub + " ₽";
      details.querySelector(".review-total").textContent = method.value === "stars"
        ? "Итого · " + amount : window.rdPriceHint(Number(details.dataset.rub),method.value);
      details.querySelector(".review-pay").textContent = "Оплатить " + amount;
      details.querySelector(".review-status").hidden = true;
    }
    details.addEventListener("change", updateTotal);
    updateTotal();
    details.addEventListener("toggle", function () {
      if (!details.open) return;
      document.querySelectorAll(".pay-preview[open]").forEach(function (other) {
        if (other !== details) other.open = false;
      });
    });
  });
})();
