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
    details.addEventListener("toggle", function () {
      if (!details.open) return;
      document.querySelectorAll(".pay-preview[open]").forEach(function (other) {
        if (other !== details) other.open = false;
      });
    });
  });
})();
