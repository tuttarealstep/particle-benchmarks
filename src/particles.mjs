const counts = [1000, 10000, 50000, 250000, 1000000];
function init(n) {
  const p = new Float64Array(n * 4);
  for (let i = 0; i < n; i++) {
    let k = i * 4;
    p[k] = (i * 17) % 1024;
    p[k + 1] = (i * 31) % 768;
    p[k + 2] = ((i % 29) - 14) * 0.25;
    p[k + 3] = ((i % 23) - 11) * 0.25;
  }
  return p;
}
function step(p, n) {
  for (let i = 0; i < n; i++) {
    let k = i * 4,
      x = p[k],
      y = p[k + 1],
      vx = p[k + 2],
      vy = p[k + 3];
    vy += 0.125;
    x += vx;
    y += vy;
    if (x < 0) {
      x = -x;
      vx = -vx;
    } else if (x > 1024) {
      x = 2048 - x;
      vx = -vx;
    }
    if (y < 0) {
      y = -y;
      vy = -vy;
    } else if (y > 768) {
      y = 1536 - y;
      vy = -vy;
    }
    p[k] = x;
    p[k + 1] = y;
    p[k + 2] = vx;
    p[k + 3] = vy;
  }
}
function checksum(p) {
  let s = 0;
  for (let i = 0; i < p.length; i++) {
    s += p[i] * ((i % 4) + 1);
  }
  return s;
}
for (const n of counts) {
  let steps = Math.max(2, Math.floor(2000000 / n)),
    warm = init(n);
  for (let j = 0; j < steps; j++) step(warm, n);
  for (let r = 0; r < 5; r++) {
    let p = init(n);
    let t = process.hrtime.bigint();
    for (let j = 0; j < steps; j++) step(p, n);
    let ns = Number(process.hrtime.bigint() - t);
    console.log([n, steps, r, ns, checksum(p)].join(","));
  }
}
