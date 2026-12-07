/* Scale the cloud's interior, not its scallops. No message content is copied. */
(function () {
  'use strict';
  var messages = document.getElementById('msgs');
  if (!messages) return;
  var observed = new Set();
  var dimensions = new WeakMap();

  function draw(bubble) {
    var width = Math.ceil(bubble.offsetWidth + 10);
    var height = Math.ceil(bubble.offsetHeight + 10);
    if (width <= 10 || height <= 10) return;
    var key = width + 'x' + height;
    if (dimensions.get(bubble) === key) return;
    dimensions.set(bubble, key);
    var shapes = ['<rect x="14" y="14" width="' + (width - 28) + '" height="' + (height - 28) + '" rx="22"/>'];
    function circle(x, y, radius) {
      shapes.push('<circle cx="' + x + '" cy="' + y + '" r="' + radius + '"/>');
    }
    var topLobes = [22, 27, 24, 28, 22, 25];
    var bottomLobes = [20, 24, 22, 23, 21];
    var columns = Math.max(1, Math.ceil((width - 52) / 42));
    for (var x = 0; x <= columns; x++) {
      var left = 26 + (width - 52) * x / columns;
      circle(left, 28, topLobes[x % topLobes.length]);
      circle(left, height - 26, bottomLobes[x % bottomLobes.length]);
    }
    var rows = Math.max(1, Math.ceil((height - 48) / 32));
    for (var y = 0; y <= rows; y++) {
      var top = 24 + (height - 48) * y / rows;
      circle(24, top, 21 + ((y + 1) % 3));
      circle(width - 24, top, 21 + (y % 3));
    }
    var svg = '<svg xmlns="http://www.w3.org/2000/svg" width="' + width + '" height="' + height + '" viewBox="0 0 ' + width + ' ' + height + '"><g fill="white">' + shapes.join('') + '</g></svg>';
    bubble.style.setProperty('--cloud-shape', 'url("data:image/svg+xml,' + encodeURIComponent(svg) + '")');
  }

  var resize = window.ResizeObserver && new ResizeObserver(function (entries) {
    entries.forEach(function (entry) { draw(entry.target); });
  });
  function reconcile() {
    observed.forEach(function (bubble) {
      if (!messages.contains(bubble)) {
        if (resize) resize.unobserve(bubble);
        observed.delete(bubble);
      }
    });
    messages.querySelectorAll('.bub').forEach(function (bubble) {
      if (!observed.has(bubble)) {
        observed.add(bubble);
        if (resize) resize.observe(bubble);
      }
      draw(bubble);
    });
  }
  new MutationObserver(reconcile).observe(messages, {childList: true, subtree: true});
  if (!resize) window.addEventListener('resize', reconcile);
  reconcile();
})();
