(function () {
  'use strict';
  const ns = 'http://www.w3.org/2000/svg';
  const variants = ['light', 'fragments', 'angle'];

  // Each panel has its own facets and its own place in the 3-D stack.
  const pieces = [
    {outline:'160,20 201,66 216,115 201,161 160,191 119,161 104,115 119,66',faces:[
      '160,20 160,69 119,66','160,20 201,66 160,69','160,69 104,115 119,66',
      '160,69 216,115 201,66','160,69 216,115 201,161 160,191 119,161 104,115',
      '104,115 119,161 160,191','216,115 201,161 160,191'
    ],color:'#2d59ba',from:[0,-36,-52,-18],depth:34},
    {outline:'45,77 95,77 130,95 153,134 160,191 108,183 69,157',faces:[
      '45,77 95,77 79,112','45,77 69,157 79,112','79,112 95,77 130,95',
      '79,112 130,95 153,134 160,191 108,183 69,157','130,95 153,134 160,191',
      '69,157 108,183 160,191'
    ],color:'#224c9a',from:[-37,-20,-34,18],depth:-22},
    {outline:'45,77 95,77 130,95 153,134 160,191 108,183 69,157',faces:[
      '45,77 95,77 79,112','45,77 69,157 79,112','79,112 95,77 130,95',
      '79,112 130,95 153,134 160,191 108,183 69,157','130,95 153,134 160,191',
      '69,157 108,183 160,191'
    ],color:'#224c9a',mirror:true,from:[37,-18,32,-21],depth:18},
    {outline:'160,191 130,226 106,238 48,238 64,191 94,172',faces:[
      '48,238 64,191 94,172 84,220','94,172 160,191 84,220',
      '84,220 160,191 130,226 106,238','48,238 84,220 106,238'
    ],color:'#253e8a',from:[-38,29,44,-18],depth:-33},
    {outline:'160,191 130,226 106,238 48,238 64,191 94,172',faces:[
      '48,238 64,191 94,172 84,220','94,172 160,191 84,220',
      '84,220 160,191 130,226 106,238','48,238 84,220 106,238'
    ],color:'#253e8a',mirror:true,from:[38,32,-48,23],depth:26},
    {outline:'160,185 169,218 157,248 135,263 149,223',faces:[
      '160,185 169,218 149,223','149,223 169,218 157,248','149,223 157,248 135,263'
    ],color:'#3865b5',from:[-10,32,14,20],depth:-12}
  ];
  const fills = [
    ['#f0fcff','#56b7ff'], ['#62adf8','#17358c'], ['#a4eaff','#2e75d4'],
    ['#07173c','#285caa'], ['#7fccfa','#2c4b9e'], ['#9de9ff','#183d8b'],
    ['#4cacf1','#2c3889']
  ];

  function node(tag, attrs) {
    const element = document.createElementNS(ns, tag);
    for (const [name, value] of Object.entries(attrs)) element.setAttribute(name, value);
    return element;
  }

  function crystal(piece, index) {
    const plate = document.createElement('span');
    plate.className = 'prism-plate';
    const [x,y,z,angle] = piece.from;
    plate.style.setProperty('--break-x', x+'px');
    plate.style.setProperty('--break-y', y+'px');
    plate.style.setProperty('--break-z', z+'px');
    plate.style.setProperty('--break-angle', angle+'deg');
    plate.style.setProperty('--depth', piece.depth+'px');
    plate.style.setProperty('--converge', (1-piece.depth/700).toFixed(4));
    plate.style.setProperty('--part-delay', index*36+'ms');
    const art = node('svg',{viewBox:'24 8 272 268','aria-hidden':'true'});
    const defs = node('defs',{});
    const gradId = 'startup-prism-shine-'+index;
    const gradient = node('linearGradient',{id:gradId,x1:'.02',y1:'0',x2:'.86',y2:'1'});
    gradient.append(node('stop',{'stop-color':'#eeffff'}),node('stop',{offset:'.46','stop-color':'#4fc4ff'}),node('stop',{offset:'1','stop-color':'#b49aff'}));
    defs.appendChild(gradient);
    art.appendChild(defs);

    const g = node('g',piece.mirror ? {transform:'translate(320 0) scale(-1 1)'} : {});
    g.appendChild(node('polygon',{points:piece.outline,fill:piece.color,stroke:'#a4dafb','stroke-width':'1.4','stroke-linejoin':'round'}));
    for (const [face, points] of piece.faces.entries()) {
      const id = 'startup-prism-face-'+index+'-'+face;
      const glaze = node('linearGradient',{id,x1:face%2 ? '1' : '0',y1:'0',x2:face%2 ? '0' : '.7',y2:'1'});
      glaze.append(node('stop',{'stop-color':fills[face][0]}),node('stop',{offset:'1','stop-color':fills[face][1]}));
      defs.appendChild(glaze);
      g.appendChild(node('polygon',{points,fill:'url(#'+id+')',stroke:'#bde6ff','stroke-width':'.48','stroke-opacity':'.65'}));
      if (face===0 || face===2 || face===4) {
        const light = node('polygon',{points,fill:'url(#'+gradId+')',class:'prism-face-light'});
        light.style.setProperty('--face-delay',(index*78+face*64)+'ms');
        g.appendChild(light);
      }
    }
    const edge = node('polygon',{points:piece.outline,fill:'none',stroke:'#e0f6ff','stroke-opacity':'.88','stroke-width':'1','stroke-linejoin':'round'});
    g.appendChild(edge);
    if (index===3 || index===4) {
      g.appendChild(node('path',{d:'M84 220L130 226',stroke:'#b89cff','stroke-width':'1.25',opacity:'.88'}));
    }
    art.appendChild(g);
    plate.appendChild(art);
    return plate;
  }

  function start(mark) {
    if (!mark) return;
    const mode = variants[Math.floor(Math.random()*variants.length)];
    const stage = document.createElement('div');
    stage.className = 'prism-stage';
    stage.dataset.variant = mode;
    const scene = document.createElement('div');
    scene.className = 'prism-scene';
    for (const [index,piece] of pieces.entries()) scene.appendChild(crystal(piece,index));
    stage.appendChild(scene);
    mark.replaceChildren(stage);
    mark.classList.add('startup-prism');
  }

  window.RDStartupPrism = {start};
})();
