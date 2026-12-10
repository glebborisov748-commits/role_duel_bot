(function () {
  "use strict";

  const kinds = {
    '💖': { colors: ['#ff96d9', '#ec2fa1'], draw: heart, particle: heart },
    '✨': { colors: ['#fff0ae', '#f4ab3f'], draw: light, particle: diamond },
    '🔥': { colors: ['#ffd082', '#ff533c'], draw: flame, particle: ember },
    '🎉': { colors: ['#ffb1d8', '#915ef0'], draw: party, particle: ribbon },
  };
  const motion = matchMedia('(prefers-reduced-motion: reduce)');
  const palette = ['#ffc784', '#f78acb', '#a69aff', '#87eadd', '#ffefbc'];

  function paint(ctx, top, bottom, path) {
    const fill = ctx.createLinearGradient(0, -26, 0, 27);
    fill.addColorStop(0, top);
    fill.addColorStop(1, bottom);
    ctx.beginPath();
    path();
    ctx.closePath();
    ctx.fillStyle = fill;
    ctx.fill();
  }

  function heart(ctx, t, color, shade) {
    const pulse = Math.sin(Math.PI * Math.min(1, t * 1.65));
    paint(ctx, color, shade, () => {
      ctx.moveTo(0, 24);
      ctx.bezierCurveTo(-15, 14, -27 - 6 * pulse, 4, -26 - 3 * pulse, -9);
      ctx.bezierCurveTo(-25, -23 - 6 * pulse, -9, -27, 0, -15 + 4 * pulse);
      ctx.bezierCurveTo(9, -27, 25, -23 - 6 * pulse, 26 + 3 * pulse, -9);
      ctx.bezierCurveTo(27 + 6 * pulse, 4, 15, 14, 0, 24);
    });
    ctx.fillStyle = '#ffffff83';
    ctx.beginPath();
    ctx.ellipse(-14, -12 - 2 * pulse, 6, 2.7, -.63, 0, 2 * Math.PI);
    ctx.fill();
  }

  function diamond(ctx, t, color, shade, reach = 25) {
    const waist = 5 + 6 * Math.sin(Math.PI * t);
    paint(ctx, color, shade, () => {
      ctx.moveTo(0, -reach);
      ctx.quadraticCurveTo(waist, -waist, reach * .83, 0);
      ctx.quadraticCurveTo(waist, waist, 0, reach);
      ctx.quadraticCurveTo(-waist, waist, -reach * .83, 0);
      ctx.quadraticCurveTo(-waist, -waist, 0, -reach);
    });
  }

  function light(ctx, t, color, shade) {
    diamond(ctx, t, color, shade, 25 + 6 * Math.sin(Math.PI * t));
    ctx.save();
    ctx.translate(23 + 5 * Math.sin(Math.PI * t), -17);
    ctx.scale(.34, .34);
    diamond(ctx, 1 - t, '#fff5ce', '#ffd36e');
    ctx.restore();
  }

  function flame(ctx, t, color, shade) {
    const flicker = Math.sin(t * Math.PI * 8) * Math.sin(t * Math.PI);
    paint(ctx, color, shade, () => {
      ctx.moveTo(0, 27);
      ctx.bezierCurveTo(-23, 28, -29, 8, -15, -12);
      ctx.quadraticCurveTo(-16, 1, -8, 0);
      ctx.quadraticCurveTo(4 + 8 * flicker, -16, 1 + 8 * flicker, -31);
      ctx.quadraticCurveTo(15, -25, 16, -9);
      ctx.quadraticCurveTo(21, -13, 20, -18);
      ctx.bezierCurveTo(32, 1, 23, 27, 0, 27);
    });
    ctx.save();
    ctx.translate(1, 12);
    ctx.scale(.5, .5);
    paint(ctx, '#fff5c8', '#ffc042', () => {
      ctx.moveTo(0, 23);
      ctx.bezierCurveTo(-23, 21, -16, 2, -4, -10);
      ctx.quadraticCurveTo(5 + flicker * 14, 0, 8 + flicker * 7, -22);
      ctx.bezierCurveTo(23, -8, 24, 22, 0, 23);
    });
    ctx.restore();
  }

  function ember(ctx, t, color) {
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.ellipse(0, 0, 14, 21 - 8 * t, .2, 0, 2 * Math.PI);
    ctx.fill();
  }

  function ribbon(ctx, t, color) {
    ctx.strokeStyle = color;
    ctx.lineWidth = 10;
    ctx.lineCap = 'round';
    ctx.beginPath();
    ctx.moveTo(-14, -17);
    ctx.bezierCurveTo(18, -16, -22 + 15 * t, 14, 13, 17);
    ctx.stroke();
  }

  function party(ctx, t, color, shade) {
    const open = Math.sin(Math.PI * t) * 7;
    paint(ctx, color, shade, () => {
      ctx.moveTo(-24, 26);
      ctx.lineTo(-13 - open, -11);
      ctx.quadraticCurveTo(1, -7, 18 + open, 12);
      ctx.lineTo(-24, 26);
    });
    ctx.strokeStyle = '#ffe0a6';
    ctx.lineWidth = 4;
    ctx.beginPath();
    ctx.moveTo(-16, 3);
    ctx.quadraticCurveTo(-5, 6, 3, 17);
    ctx.stroke();
    for (let i = 0; i < 3; i++) {
      ctx.save();
      ctx.translate(1 + i * 10, -13 - i * 4 - open);
      ctx.rotate(i - .7);
      ctx.scale(.33, .33);
      ribbon(ctx, t, palette[i]);
      ctx.restore();
    }
  }

  function canvas(className, size) {
    const element = document.createElement('canvas');
    const ratio = Math.min(2, window.devicePixelRatio || 1);
    element.width = element.height = Math.round(size * ratio);
    element.className = className;
    element.setAttribute('aria-hidden', 'true');
    return element;
  }

  function draw(canvas, kind, t, effect) {
    const ctx = canvas.getContext('2d');
    if (!ctx) return false;
    const edge = canvas.width;
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.clearRect(0, 0, edge, edge);
    const scale = edge / (effect ? 144 : 70);
    ctx.setTransform(scale, 0, 0, scale, edge / 2, edge / 2);
    if (effect) {
      const progress = Math.max(0, Math.min(1, (t - .08) / .86));
      for (let i = 0; i < 10; i++) {
        const angle = i * 2 * Math.PI / 10 + .18;
        const distance = 15 + Math.sqrt(progress) * (31 + i % 3 * 5);
        ctx.save();
        ctx.globalAlpha = Math.sin(Math.PI * progress) * .95;
        ctx.translate(Math.cos(angle) * distance, Math.sin(angle) * distance - 8 * progress);
        ctx.rotate(angle + progress * (i % 2 ? 2 : -2));
        const size = (.17 + i % 3 * .045) * (1 - .45 * progress);
        ctx.scale(size, size);
        kind.particle(ctx, progress, palette[i % palette.length], kind.colors[1]);
        ctx.restore();
      }
      ctx.globalAlpha = Math.min(1, t * 10, (1 - t) * 4);
      const pulse = .65 + Math.sin(Math.PI * t) * .35;
      ctx.scale(pulse, pulse);
    }
    kind.draw(ctx, t, ...kind.colors);
    return true;
  }

  function play(button, kind, still) {
    if (motion.matches || document.hidden || !button.isConnected || button.querySelector('.reaction-burst')) return;
    const burst = canvas('reaction-burst', 144);
    button.appendChild(burst);
    still.style.opacity = '0';
    let start;
    function frame(now) {
      if (start === undefined) start = now;
      const t = (now - start) / 760;
      if (t >= 1 || motion.matches || document.hidden || !button.isConnected || !draw(burst, kind, t, true)) {
        burst.remove();
        still.style.opacity = '';
        return;
      }
      requestAnimationFrame(frame);
    }
    requestAnimationFrame(frame);
  }

  function mount(button, emoji, { animate = false, preview = false } = {}) {
    const kind = kinds[emoji];
    if (!kind) return;
    const still = canvas('reaction-art', 28);
    if (!draw(still, kind, 0, false)) return;
    button.replaceChildren(still);
    button.classList.add('reaction-vector');
    button.setAttribute('aria-label', emoji);
    if (animate) requestAnimationFrame(() => play(button, kind, still));
    if (preview) {
      button.addEventListener('pointerenter', (event) => {
        if (event.pointerType === 'mouse') play(button, kind, still);
      });
      button.addEventListener('focus', () => {
        if (button.matches(':focus-visible')) play(button, kind, still);
      });
    }
  }

  window.RDReactions = { mount };
})();
