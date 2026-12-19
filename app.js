'use strict';
const $ = selector => document.querySelector(selector);
const $$ = selector => [...document.querySelectorAll(selector)];

// Navigation and motion
const nav = $('nav');
const menu = $('.menu');
function showMenu(open) {
  nav.classList.toggle('open', open);
  menu.setAttribute('aria-expanded', open);
}
menu.addEventListener('click', () => showMenu(!nav.classList.contains('open')));
document.addEventListener('click', event => {
  if (!menu.contains(event.target)) showMenu(false);
});
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && nav.classList.contains('open')) {
    showMenu(false);
    menu.focus();
  }
});
const links = $$('nav a[href^="#"]');
function scrollState() {
  const limit = document.documentElement.scrollHeight - innerHeight;
  $('.progress').style.width = (100 * scrollY / Math.max(1, limit)) + '%';
  const current = scrollY >= limit - 2 ? links.at(-1) :
    links.filter(link => $(link.hash).getBoundingClientRect().top <= 115).at(-1);
  for (const link of links) {
    if (link === current) link.setAttribute('aria-current', 'location');
    else link.removeAttribute('aria-current');
  }
}
window.addEventListener('scroll', scrollState, {passive: true});
window.addEventListener('resize', scrollState);
window.addEventListener('load', scrollState);
document.addEventListener('toggle', scrollState, true);

const motion = $('#motion');
function pauseMotion(pause) {
  document.body.classList.toggle('paused', pause);
  motion.textContent = pause ? 'Play animations' : 'Pause animations';
  motion.setAttribute('aria-pressed', pause);
}
const reduced = matchMedia('(prefers-reduced-motion: reduce)');
pauseMotion(reduced.matches);
reduced.addEventListener('change', e => pauseMotion(e.matches));
motion.addEventListener('click', () => pauseMotion(!document.body.classList.contains('paused')));
for (let n = 0; n < 30; n++) {
  const dot = document.createElement('i');
  const size = 5 + n * 7 % 14 + n % 3;
  Object.assign(dot.style, {
    width: size + 'px', height: size + 'px', left: ((n * 47) % 100) + '%',
    animationDuration: (13 + n % 9) + 's', animationDelay: -(n * 5.64 % 21) + 's'
  });
  $('.bubbles').append(dot);
}

// Mutually exclusive controls share the same button behavior.
function switchButtons(selector, action) {
  const buttons = $$(selector + ' button');
  buttons.forEach((button, i) => button.addEventListener('click', () => {
    buttons.forEach(b => b.setAttribute('aria-pressed', b === button));
    action(i, button);
  }));
}

// Original frames stay aligned when the divider moves or the scene is enlarged.
// Each entry sets the width, height, initial divider position and 2x zoom focus.
const scenes = {
  truck: [2048, 1080, 41, '31% 49%'],
  gull:  [1280, 720, 29, '1% 28%'],
  sail:  [2048, 1080, 44, '36% 49%'],
  crowd: [2048, 1080, 50, '49% 72%'],
  ramp:  [1280, 720, 46, '42% 42%'],
  rope:  [1280, 720, 31, '8% 18%']
};
const viewer = $('.viewer');
const wipe = $('#wipe');
const baseline = $('#baseline');
const zoom = $('.zoom');
let scene = 'truck';
let lastRequest = 0;
function split() {
  viewer.style.setProperty('--split', wipe.value + '%');
  wipe.setAttribute('aria-valuetext', wipe.value + '% ' + $('#left-label').textContent);
}
function magnify(on) {
  zoom.setAttribute('aria-pressed', on);
  viewer.classList.toggle('zoomed', on);
}
async function loadFrames() {
  const ticket = ++lastRequest;
  const [width, height, , focus] = scenes[scene];
  const name = $('[data-scene="' + scene + '"]').textContent;
  const label = baseline.selectedOptions[0].textContent;
  viewer.classList.add('busy');
  viewer.classList.remove('error');
  viewer.style.aspectRatio = width + ' / ' + height;
  viewer.style.setProperty('--focus', focus);
  $('#left-label').textContent = label;
  split();
  const images = [$('#ours'), $('#other')];
  const path = 'assets/scenes/' + scene + '-';
  images.forEach((image, i) => {
    const src = path + (i ? baseline.value : 'ours') + '.png';
    image.loading = 'eager';
    if (image.getAttribute('src') !== src) image.src = src;
    image.alt = name + ' — ' + (i ? label : 'Ours');
  });
  try {
    await Promise.all(images.map(im => im.decode()));
    if (ticket === lastRequest) viewer.classList.remove('busy');
  } catch {
    if (ticket === lastRequest) viewer.classList.add('error');
  }
}
switchButtons('#scenes', (_, button) => {
  scene = button.dataset.scene;
  wipe.value = scenes[scene][2];
  loadFrames();
});
baseline.addEventListener('change', loadFrames);
zoom.addEventListener('click', () => magnify(!viewer.classList.contains('zoomed')));
viewer.style.setProperty('--focus', scenes[scene][3]);
wipe.addEventListener('input', split);
split();

// Tables I and II. Rank ties equally and preserve the precision of the PDF.
const headers = [
  ['Vimeo-90K', 'UCF101', 'SNU-FILM|Easy', 'SNU-FILM|Medium', 'SNU-FILM|Hard', 'SNU-FILM|Extreme'],
  ['X-Test-L|2K', 'X-Test-L|4K', 'SNU-FILM-L|Hard', 'SNU-FILM-L|Extreme', 'Xiph-L|2K', 'Xiph-L|4K']
];
let track = 0;
let metric = 0;
let order = 1;
let descending = true;
function renderTable(focus = false) {
  const columns = ['Method', ...headers[track]];
  const rows = benchmarks[track].map(([method, ...values]) => ({
    method: method === 'RIFE Our Train' ? 'RIFE (retrained)' : method,
    marks: values.map(text => text.slice(-1)),
    scores: values.map(text => text.slice(0,-1).split('/')[metric])
  }));
  const values = headers[track].map((_, j) => rows.map(row => +row.scores[j]));
  const best = values.map(series => Math.max(...series));
  const worst = values.map(series => Math.min(...series));
  const sortedValues = values.map(series => [...series].sort((a,b) => b-a));
  rows.sort((a, b) => (descending ? -1 : 1) * (order ?
    a.scores[order - 1] - b.scores[order - 1] : a.method.localeCompare(b.method)));
  const head = $('#scores thead');
  head.innerHTML = '<tr>' + columns.map((name, j) => {
    const sort = j === order ? ' aria-sort="' + (descending ? 'descending' : 'ascending') + '"' : '';
    return `<th scope="col"${sort}><button data-order="${j}">${name.replace('|','<br>')}</button></th>`;
  }).join('') + '</tr>';
  $('#scores tbody').innerHTML = rows.map(row => {
    const rank = order ? sortedValues[order - 1].indexOf(+row.scores[order - 1]) + 1 : '';
    const cells = row.scores.map((num,j) => {
      const width = 100 * (+num - worst[j]) / (best[j] - worst[j] || 1);
      const win = +num === best[j];
      return `<td><span class="${win ? 'best' : ''}" style="--bar:${width.toFixed(1)}%">${num}<sup>${row.marks[j]}</sup></span></td>`;
    }).join('');
    return `<tr class="${row.method === 'Ours' ? 'highlight' : ''}"><th scope="row"><small>${rank}</small>${row.method}</th>${cells}</tr>`;
  }).join('');
  $('#table-title').textContent = (track ? 'Table II' : 'Table I') + ' · ' + (metric ? 'SSIM' : 'PSNR (dB)') +
    ' · ' + rows.length + ' methods · ' + columns[order].replace('|',' ') + (descending ? ' ↓' : ' ↑');
  if (focus) head.querySelectorAll('button')[order].focus({preventScroll:true});
}
$('#scores thead').addEventListener('click', event => {
  const button = event.target.closest('button');
  if (!button) return;
  const next = Number(button.dataset.order);
  descending = order === next ? !descending : next !== 0;
  order = next;
  renderTable(true);
});
switchButtons('#track', i => {
  track = i;
  order = 1;
  descending = true;
  $('#scores').parentElement.scrollLeft = 0;
  renderTable();
});
switchButtons('#metric', i => {metric = i; renderTable();});
renderTable();

// Enlarge full-resolution figures without navigating away from the section.
const modal = $('#figures');
const pan = $('.pan');
const figure = $('.pan img');
let scale = 1;
function resizeFigure(next) {
  const fractionX = (pan.scrollLeft + pan.clientWidth / 2) / pan.scrollWidth;
  const fractionY = (pan.scrollTop + pan.clientHeight / 2) / pan.scrollHeight;
  scale = Math.min(4, Math.max(1, next));
  const fit = Math.min(pan.clientWidth, (window.innerHeight * .95 - 62) * figure.naturalWidth / figure.naturalHeight);
  figure.style.width = fit * scale + 'px';
  pan.scrollLeft = fractionX * pan.scrollWidth - pan.clientWidth / 2;
  pan.scrollTop = fractionY * pan.scrollHeight - pan.clientHeight / 2;
  $('#zoom-level').value = Math.round(scale * 100) + '%';
  $('#minus').disabled = scale <= 1;
  $('#plus').disabled = scale >= 4;
}
$$('.enlarge').forEach(button => {
  const source = button.querySelector('img');
  button.setAttribute('aria-label', 'Enlarge ' + source.alt);
  button.addEventListener('click', () => {
    figure.alt = source.alt;
    figure.src = source.src;
    modal.showModal();
    resizeFigure(1);
    $('#close').focus();
  });
});
figure.addEventListener('load', () => resizeFigure(scale));
window.addEventListener('resize', () => { if (modal.open) resizeFigure(scale); });
$('#plus').addEventListener('click', () => resizeFigure(scale + .5));
$('#minus').addEventListener('click', () => resizeFigure(scale - .5));
$('#close').addEventListener('click', () => modal.close());
modal.addEventListener('click', event => {
  if (event.target === modal) modal.close();
});
let drag;
pan.addEventListener('pointerdown', event => {
  if (event.pointerType === 'touch') return;
  drag = [pan.scrollLeft + event.clientX, pan.scrollTop + event.clientY];
  pan.setPointerCapture(event.pointerId);
});
pan.addEventListener('pointermove', event => {
  if (!drag) return;
  pan.scrollLeft = drag[0] - event.clientX;
  pan.scrollTop = drag[1] - event.clientY;
});
pan.addEventListener('lostpointercapture', () => {drag = null;});

// Times match the rendered shots. Native cues also work when opened via file://.
const video = $('video');
const chapters = $$('.chapters button');
const subtitles = [
  [0, "Which errors should guide training?"],
  [2, "We use frames 384 and 400 to predict frame 392."],
  [4.8, "Subtract the true RGB values from the prediction. Color intensity shows the error magnitude."],
  [9, "Ordinary errors decrease in patch A. Extreme errors persist at the motion boundary in patch B."],
  [13.8, "How can we balance ordinary and extreme errors?"],
  [16.2, "We measure the RGB error magnitude at each pixel in the same two patches."],
  [19.8, "Each dot is one pixel. The two medians are almost equal."],
  [23.2, "Patch B’s 95th percentile is about 7.7 times that of patch A. Its distribution has a longer tail."],
  [26.4, "How do the two distributions model extreme errors?"],
  [29.1, "At the same scale, the Student’s t density falls more slowly in the tail."],
  [32.4, "The loss is the negative log density. Its slope gives the gradient magnitude."],
  [36, "The Gaussian gradient grows linearly with the error."],
  [38.9, "The Student’s t gradient falls past its peak, limiting the influence of extreme errors."],
  [42, "The teacher fits each patch. Scale θ describes the spread. A smaller ν gives a heavier tail."],
  [46.8, "Two heads learn to predict the teacher’s estimates from RIFE features."],
  [50.4, "At inference, only RIFE is needed."],
  [52.8, "Compare the skater’s raised arm in the two predictions and the ground truth."],
  [57.6, "Follow the skateboard and the edge of the ramp in the same frame."],
  [61.8, "Our method ranks first in PSNR in all 12 settings. The bars show gains over retrained RIFE on six of them."],
  [67.2, "Modeling the tail helps preserve the learning signal from ordinary errors."]
];
const english = video.addTextTrack('subtitles', 'English', 'en');
if (window.VTTCue) {
  subtitles.forEach(([start, text], i) => {
    const cue = new VTTCue(start, subtitles[i+1]?.[0] ?? 72, text);
    cue.size = 89;
    english.addCue(cue);
  });
}
english.mode = 'hidden';
function showTranslation() {
  const t = video.currentTime;
  const translation = $('#translation');
  const line = subtitles.filter(([start]) => start <= t).at(-1)[1];
  if (translation.textContent !== line) translation.textContent = line;
  translation.hidden = english.mode === 'showing';
}
video.textTracks.addEventListener('change', showTranslation);
showTranslation();
const coverButton = $('.play-film');
// Leave a single play control on the poster. Native controls return on playback.
video.controls = false;
coverButton.hidden = false;
function playFrom(time) {
  if (time !== undefined) video.currentTime = time;
  video.play().catch(() => { coverButton.hidden = false; });
}
coverButton.addEventListener('click', () => playFrom());
video.addEventListener('play', () => {video.controls = true; coverButton.hidden = true;});
video.addEventListener('ended', () => {video.controls = false; coverButton.hidden = false;});
chapters.forEach(button => button.addEventListener('click', () => playFrom(+button.dataset.time)));
video.addEventListener('timeupdate', () => {
  showTranslation();
  const current = chapters.filter(button => +button.dataset.time <= video.currentTime).at(-1);
  chapters.forEach(button => button.setAttribute('aria-pressed', button === current));
});
// Pause only after the inline player has actually been visible.
if ('IntersectionObserver' in window) {
  let wasVisible = false;
  new IntersectionObserver(([entry]) => {
    if (wasVisible && !entry.isIntersecting && !document.fullscreenElement && !document.pictureInPictureElement) {
      video.pause();
    }
    wasVisible = entry.isIntersecting;
  }).observe(video);
}

// file:// and non-secure HTTP hosts may not expose the Clipboard API.
let copyTimer;
$('#copy-bib').addEventListener('click', async () => {
  const label = $('#copy-bib span');
  try {
    await navigator.clipboard.writeText($('#bib').textContent);
    label.textContent = 'Copied!';
  } catch {
    const selection = window.getSelection();
    const range = document.createRange();
    range.selectNodeContents($('#bib'));
    selection.removeAllRanges();
    selection.addRange(range);
    if (document.execCommand('copy')) {
      selection.removeAllRanges();
      label.textContent = 'Copied!';
    } else label.textContent = 'Select & copy';
  }
  clearTimeout(copyTimer);
  copyTimer = setTimeout(() => {label.textContent = 'Copy';}, 2400);
});
