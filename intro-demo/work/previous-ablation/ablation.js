'use strict';

// Figure 7 and Table IV share the subset order, but report distinct quantities.
(() => {
  const {subsets, methods, window: first, steps} = ablationData;
  const figure = document.querySelector('#training-loss');
  const subset = figure.querySelector('#loss-subset');
  const slider = figure.querySelector('#loss-step');
  const button = figure.querySelector('#loss-play');
  const count = figure.querySelector('#loss-count');
  const keys = figure.querySelectorAll('.loss-key');
  const colors = ['#4b5e78', '#087ab2', '#c94923', '#087858'];
  const charts = [...figure.querySelectorAll('svg.loss-chart')];
  const table = document.querySelector('#ab-scores tbody');
  const initial = subsets.findIndex(s => s.name === 'SNU-FILM-L Hard');
  let step = steps, raf = 0, playing = false, startTime = 0, startStep = first;
  let plots = [], visited = false;
  slider.min = first;
  slider.max = steps;
  subsets.forEach(({name, scores}, index) => {
    subset.add(new Option(name, index, index === initial, index === initial));
    const row = table.insertRow();
    const header = document.createElement('th');
    header.scope = 'row';
    header.textContent = name;
    row.append(header);
    scores.forEach((pair,j) => {
      const cell = row.insertCell();
      cell.dataset.method = methods[j];
      const values = document.createElement('span');
      values.textContent = pair.join(' / ');
      if (pair.every((v,i) => +v === Math.max(...scores.map(p => +p[i])))) values.className = 'best';
      cell.append(values);
    });
  });
  const readouts = methods.map((method,i) => {
    const li = document.createElement('li');
    li.style.setProperty('--series', colors[i]);
    li.textContent = method;
    const b = document.createElement('b');
    li.append(b);
    keys[+(i === 3)].append(li);
    return b;
  });

  // Draw complete paths once on resize or dataset change. Reveal with a clip path.
  function buildChart(svg, right) {
    const series = right ? [3] : [0,1,2];
    const w = Math.max(200, Math.round(svg.getBoundingClientRect().width));
    const h = 246, left = right ? 35 : 61, end = w - 22, top = 12, bottom = h - 36;
    const ticks = right ? [-4,-5,-6,-7,-8,-9] : [0.1,0.03,0.01,0.003,0.001,0.0003];
    const transform = right ? v => v : Math.log10;
    const y = v => top + (bottom-top) * (transform(v)-transform(ticks[0])) /
      (transform(ticks.at(-1))-transform(ticks[0]));
    const x = n => left + n / steps * (end-left);
    svg.setAttribute('viewBox', '0 0 '+w+' '+h);
    const clip = svg.id+'-mask';
    svg.innerHTML = '<defs><clipPath id="'+clip+'"><rect x="0" y="0" height="'+h+'"/></clipPath></defs>';
    const add = (tag,attrs) => {
      const el = document.createElementNS('http://www.w3.org/2000/svg',tag);
      for (const [key,value] of Object.entries(attrs)) el.setAttribute(key,value);
      svg.append(el);
      return el;
    };
    for (const tick of ticks) {
      add('line',{x1:left,x2:end,y1:y(tick),y2:y(tick)});
      add('text',{x:left-9,y:y(tick)+4,'text-anchor':'end'}).textContent = String(tick).replace('-', '−');
    }
    for (let n=0; n<=steps; n+=w<395 ? 500 : 250) {
      add('line',{x1:x(n),x2:x(n),y1:top,y2:bottom});
      add('text',{x:x(n),y:bottom+24,'text-anchor':'middle'}).textContent = n.toLocaleString('en-US');
    }
    const loss = subsets[subset.selectedIndex].loss;
    for (const i of series) {
      const d = loss[i].map((v,j) => (j?'L':'M')+x(first+j).toFixed(2)+' '+y(v).toFixed(2)).join('');
      add('path',{d,stroke:colors[i],fill:'none','stroke-width':2.25,'stroke-linejoin':'round','clip-path':'url(#'+clip+')'});
    }
    const cursor = add('line',{y1:top,y2:bottom,class:'loss-cursor'});
    const dots = series.map(i=>add('circle',{r:5,fill:colors[i],stroke:'white','stroke-width':1.5}));
    const mask = svg.querySelector('rect');
    return n => {
      const px = x(n);
      mask.setAttribute('width',px);
      cursor.setAttribute('x1',px);
      cursor.setAttribute('x2',px);
      series.forEach((i,j) => {
        const value = loss[i][n-first];
        dots[j].setAttribute('cx',px);
        dots[j].setAttribute('cy',y(value));
        readouts[i].textContent = value.toFixed(i===3 ? 3 : 5).replace('-', '−');
      });
    };
  }
  function display(n) {
    step = n;
    slider.value = n;
    count.textContent = n.toLocaleString('en-US');
    plots.forEach(update => update(n));
    button.textContent = playing ? 'Pause' : n===steps ? 'Replay' : 'Play';
  }
  function refresh() {
    plots = charts.map((svg,i)=>buildChart(svg, i===1));
    display(step);
  }
  function pause() {
    cancelAnimationFrame(raf);
    playing = false;
    display(step);
  }
  function tick(time) {
    const n = Math.min(steps, startStep + Math.floor(Math.max(0,time-startTime) * (steps-first) / 8000));
    if (n===steps) playing=false;
    display(n);
    if (playing) raf=requestAnimationFrame(tick);
  }
  function play() {
    if (playing) return;
    startStep = step===steps ? first : step;
    playing = true;
    startTime = performance.now();
    tick(startTime);
  }
  button.addEventListener('click',()=>playing ? pause() : play());
  slider.addEventListener('input',()=>{
    const n = slider.valueAsNumber;
    pause();
    display(n);
  });
  subset.addEventListener('change',refresh);
  new ResizeObserver(refresh).observe(figure.querySelector('.loss-plots'));
  refresh();
  // The global animation preference controls autoplay. Manual playback remains available.
  const allowed = () => !document.body.classList.contains('paused');
  new IntersectionObserver(([entry])=>{
    if (!entry.isIntersecting) {
      if (playing) pause();
    } else if (!visited && entry.intersectionRatio>=.35) {
      visited=true;
      if (allowed()) play();
    }
  }, {threshold:[0,.35]}).observe(figure);
  new MutationObserver(()=>{if (!allowed()) pause();}).observe(document.body,{attributes:true,attributeFilter:['class']});
  document.addEventListener('visibilitychange',()=>{if(document.hidden) pause();});
})();

