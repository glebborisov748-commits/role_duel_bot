(function () {
  'use strict';
  const ns = 'http://www.w3.org/2000/svg';
  const modes = ['light', 'fragments', 'angle'];

  // Curved masks isolate the glass petals. All converge onto the exact same artwork.
  const plates = [
    {mask:'M.50 .057C.66 .13 .74 .39 .645 .505C.611 .565 .553 .617 .5 .657C.452 .619 .394 .565 .349 .506C.276 .35 .37 .14 .50 .057Z', depth:-35,turn:-16, angle:35},
    {mask:'M.063 .305C.225 .29 .348 .324 .431 .416C.49 .477 .507 .547 .518 .647C.436 .666 .34 .655 .261 .602C.138 .53 .113 .432 .063 .305Z', depth:23,turn:-25, angle:-24},
    {mask:'M.937 .305C.775 .29 .652 .324 .569 .416C.51 .477 .493 .547 .482 .647C.564 .666 .66 .655 .739 .602C.862 .53 .887 .432 .937 .305Z', depth:-20,turn:22, angle:26},
    {mask:'M.5 .627C.412 .714 .368 .802 .105 .817C.131 .694 .2 .592 .291 .565C.368 .546 .444 .575 .5 .627Z', depth:-28,turn:18, angle:-32},
    {mask:'M.5 .627C.588 .714 .632 .802 .895 .817C.869 .694 .8 .592 .709 .565C.632 .546 .556 .575 .5 .627Z', depth:30,turn:-21, angle:29},
    {mask:'M.497 .621C.543 .658 .537 .787 .478 .832C.448 .858 .418 .851 .403 .845C.461 .799 .474 .753 .475 .657Z', depth:-13,turn:15, angle:-16}
  ];

  const reflections = [
    'polygon(9% 29%,28% 29%,34% 33%,26% 40%,22% 40%)',
    'polygon(22% 40%,34% 33%,41% 38%,41% 47%)',
    'polygon(33% 42%,41% 38%,48% 49%,50% 65%,40% 56%)',
    'polygon(50% 65%,53% 49%,65% 41%,64% 50%,58% 57%)',
    'polygon(50% 65%,66% 64%,76% 57%,76% 72%,63% 76%)'
  ];

  const looseStones = [
    [50,8,50,33,38,-30],
    [13,31,34,47,37,-61],
    [87,30,66,47,34,43],
    [18,79,37,67,31,-79],
    [83,79,63,67,32,63]
  ];

  function refraction(assembled,stage) {
    const incoming = svgNode('svg',{viewBox:'0 0 100 100','aria-hidden':'true'});
    incoming.classList.add('prism-rays','prism-rays-incoming');
    const light=svgNode('path',{d:'M -22 2 L 16 31',pathLength:100,class:'prism-ray-entry'});
    incoming.appendChild(light);
    stage.prepend(incoming);

    const optics=svgNode('svg',{viewBox:'0 0 100 100','aria-hidden':'true'});
    optics.classList.add('prism-rays','prism-rays-inside');
    optics.append(
      svgNode('path',{d:'M 16 31 L 26 35 L 37 43 L 45 53 L 50 65',pathLength:100,class:'prism-ray-bend'}),
      svgNode('path',{d:'M 50 65 L 60 59 L 70 53 L 82 48 L 90 44',pathLength:100,class:'prism-ray-blue'}),
      svgNode('path',{d:'M 50 65 L 63 72 L 77 73 L 87 78',pathLength:100,class:'prism-ray-violet'})
    );
    assembled.appendChild(optics);
  }

  function buildStones(stage) {
    const stack=document.createElement('span');
    stack.className='prism-stones';
    for (const [index,stone] of looseStones.entries()) {
      const [x,y,a,b,size,tilt]=stone;
      const gem=document.createElement('span');
      gem.className='prism-stone';
      gem.style.setProperty('--stone-x',x+'%');
      gem.style.setProperty('--stone-y',y+'%');
      gem.style.setProperty('--stone-end-x',a+'%');
      gem.style.setProperty('--stone-end-y',b+'%');
      gem.style.setProperty('--stone-size',size+'%');
      gem.style.setProperty('--stone-tilt',tilt+'deg');
      gem.style.setProperty('--part-delay',index*34+'ms');
      stack.appendChild(gem);
    }
    stage.appendChild(stack);
  }

  function svgNode(tag, attributes) {
    const node = document.createElementNS(ns,tag);
    Object.entries(attributes).forEach(([name,value])=>node.setAttribute(name,value));
    return node;
  }

  function buildLayers(stack) {
    const masks = svgNode('svg',{width:0,height:0,'aria-hidden':'true'});
    masks.classList.add('prism-masks');
    const defs = svgNode('defs',{});
    masks.appendChild(defs);

    const scene = document.createElement('span');
    scene.className = 'prism-scene';
    for (const [index,piece] of plates.entries()) {
      const id = 'prism-glass-mask-'+index;
      const clip = svgNode('clipPath',{id,clipPathUnits:'objectBoundingBox'});
      clip.appendChild(svgNode('path',{d:piece.mask}));
      defs.appendChild(clip);
      const plate = document.createElement('span');
      plate.className = 'prism-plate';
      plate.style.setProperty('--depth',piece.depth+'px');
      plate.style.setProperty('--break-rotation',piece.turn+'deg');
      plate.style.setProperty('--layer-tilt',piece.angle+'deg');
      const surface = document.createElement('span');
      surface.className = 'prism-plate-glass';
      surface.style.clipPath = 'url(#'+id+')';
      plate.appendChild(surface);
      scene.appendChild(plate);
    }
    stack.append(masks,scene);
  }

  function start(mark) {
    const original = mark?.querySelector('img');
    if (!original) return;
    const mode = modes[Math.floor(Math.random()*modes.length)];
    const stage = document.createElement('div');
    stage.className = 'prism-stage';
    stage.dataset.variant = mode;
    const assembled = document.createElement('div');
    assembled.className = 'prism-assembled';
    assembled.appendChild(original);
    for (const [index,facet] of reflections.entries()) {
      const reflection = document.createElement('span');
      reflection.className = 'prism-reflection';
      reflection.style.clipPath = facet;
      reflection.style.setProperty('--glint-delay',index*116+'ms');
      reflection.style.setProperty('--glint-angle',(39+index*27)+'deg');
      assembled.appendChild(reflection);
    }
    stage.appendChild(assembled);
    if (!matchMedia('(prefers-reduced-motion: reduce)').matches) {
      refraction(assembled,stage);
      if (mode==='fragments') buildStones(stage);
      else if (mode==='angle') {
        const stack=document.createElement('div');
        stack.className='prism-stack';
        buildLayers(stack);
        stage.appendChild(stack);
      }
    }
    mark.replaceChildren(stage);
  }

  window.RDStartupPrism = {start};
})();
