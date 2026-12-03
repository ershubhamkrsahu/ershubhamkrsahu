'use strict';
const canvas = document.querySelector('canvas');
const ctx = canvas.getContext('2d');
const button = document.querySelector('#action');
const scoreLabel = document.querySelector('#score');
const bestLabel = document.querySelector('#best');
const statusLabel = document.querySelector('#status');
const skyline = new Image();
const ground = 202;
const robotX = 47;
let state = 'ready', score = 0, best = 0, height = 0, velocity = 0;
let obstacle = 220, counted = false, distance = 0, last = 0;
let animationId = 0;

try { best = Number(localStorage.getItem('skyline-hop-best')) || 0; } catch {}
bestLabel.textContent = best;

function draw() {
  const width = canvas.width;
  ctx.imageSmoothingEnabled = false;
  ctx.fillStyle = '#171831';
  ctx.fillRect(0, 0, width, 240);
  if (skyline.naturalWidth) {
    ctx.drawImage(skyline, Math.max(0, 960 - width), 0, width, 240, 0, 0, width, 240);
  }
  const rect = (x,y,w,h,color) => {
    ctx.fillStyle = color;
    ctx.fillRect(Math.round(x), Math.round(y), w, h);
  };
  for (let x = -(distance % 21); x < width; x += 21) rect(x, 217, 8, 2, '#695876');
  const top = ground - 36 - height;
  const body = (x,y,w,h,color) => rect(robotX+x,top+y,w,h,color);
  rect(robotX-1,ground-2,29,3,'#15172a');
  body(5,0,3,7,'#cbcdd0'); body(3,-2,7,4,'#ffa980');
  body(1,6,25,14,'#abf2d3'); body(4,9,20,7,'#283149');
  body(15,10,3,4,'#fff1db'); body(21,10,3,4,'#fff1db');
  body(5,20,16,9,'#7bcbb5'); body(1,21,4,5,'#efa788');
  for (const [index,x] of [6,16].entries()) {
    const step = height === 0 ? 3*((Math.floor(distance/19)+index)%2) : 0;
    body(x,29,4,6-step,'#abf2d3'); body(x,33-step,8,3,'#fff1db');
  }
  rect(obstacle,ground-27,7,27,'#80d5aa');
  rect(obstacle-6,ground-19,4,11,'#80d5aa');
  rect(obstacle-4,ground-11,6,4,'#80d5aa');
  rect(obstacle+6,ground-16,7,4,'#80d5aa');
  rect(obstacle+10,ground-22,4,9,'#80d5aa');
}

function resize() {
  canvas.width = Math.max(260, Math.min(960, Math.round(canvas.clientWidth / canvas.clientHeight * 240)));
  if (state === 'ready') obstacle = canvas.width * .63;
  draw();
}
new ResizeObserver(resize).observe(canvas);
skyline.onload = draw;
skyline.src = './skyline.png';

function act() {
  if (state === 'paused') {
    state = 'running';
  } else if (state !== 'running') {
    state = 'running';
    distance = score = height = velocity = 0;
    obstacle = Math.min(canvas.width-24, 340);
    counted = false;
    scoreLabel.textContent = 0;
  } else {
    if (height === 0) velocity = 340;
    return;
  }
  statusLabel.textContent = 'Running';
  button.textContent = 'Jump';
  last = performance.now();
  animationId = requestAnimationFrame(frame);
}
function frame(now) {
  if (state !== 'running') return;
  const dt = Math.min(.032, Math.max(0, (now-last)/1000));
  last = now;
  const speed = Math.min(305, 170+score*7);
  obstacle -= speed*dt;
  distance += speed*dt;
  velocity -= 940*dt;
  height = Math.max(0, height+velocity*dt);
  if (!height) velocity = 0;
  draw();
  if (obstacle-4 < robotX+22 && obstacle+11 > robotX+5 && height < 24) {
    state = 'over';
    button.textContent = 'Run again';
    statusLabel.textContent = 'Game over · Score '+score;
    return;
  }
  if (!counted && obstacle+14 < robotX) {
    counted = true;
    scoreLabel.textContent = ++score;
    if (score > best) {
      bestLabel.textContent = best = score;
      try { localStorage.setItem('skyline-hop-best', best); } catch {}
    }
  }
  if (obstacle < -14) {
    obstacle = Math.max(canvas.width, robotX+speed*(1.05+Math.random()*.6));
    counted = false;
  }
  animationId = requestAnimationFrame(frame);
}
button.addEventListener('click', act);
canvas.addEventListener('pointerdown', act);
document.addEventListener('keydown', event => {
  if (!['Space','ArrowUp'].includes(event.code) || event.altKey || event.ctrlKey || event.metaKey) return;
  event.preventDefault();
  if (!event.repeat) act();
});
document.addEventListener('visibilitychange', () => {
  if (document.hidden && state === 'running') {
    state = 'paused';
    cancelAnimationFrame(animationId);
    button.textContent = 'Resume';
    statusLabel.textContent = 'Paused';
  }
});
