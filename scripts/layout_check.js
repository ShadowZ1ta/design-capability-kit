// 在浏览器里对已打开的 SVG 执行：browser_exec 里 js(open(path).read())
// 约定：卡片 rect fill="#fff"；卡片标题 text.ct；chip 底框 rect.chipbg + 文字 text.chiptx；徽标底框 fill="#e11d48"。
// 返回 JSON {bad:[...], svg:"重排后的 SVG"}；bad 为空才算过；把 svg 回写到文件。
(() => {
  const svg = document.querySelector('svg');
  const ts = [...svg.querySelectorAll('text.ct')];
  const bgs = [...svg.querySelectorAll('rect.chipbg')];
  const tx = [...svg.querySelectorAll('text.chiptx')];
  // 1) chip 紧跟同行最近的标题：标题右 +10，宽 = 文字 +14（左右对称 7px）
  bgs.forEach((bg, i) => {
    const by = +bg.getAttribute('y'), bx = +bg.getAttribute('x');
    let best = null;
    for (const t of ts) {
      const b = t.getBBox();
      if (Math.abs(b.y + b.height / 2 - (by + 10)) < 12 && b.x < bx && (!best || b.x > best.getBBox().x)) best = t;
    }
    if (!best) return;
    const tb = best.getBBox(), w = tx[i].getBBox().width, nx = tb.x + tb.width + 10;
    bg.setAttribute('x', nx.toFixed(1)); bg.setAttribute('width', (w + 14).toFixed(1));
    tx[i].setAttribute('x', (nx + 7).toFixed(1));
  });
  // 2) 几何检测
  const W = +svg.getAttribute('width');
  const cards = [...svg.querySelectorAll('rect[fill="#fff"]')].map(r => r.getBBox());
  const items = [...svg.querySelectorAll('text, rect.chipbg, rect[fill="#e11d48"]')]
    .map(n => ({ t: n.tagName === 'text' ? n.textContent : (n.getAttribute('class') || 'badge'), b: n.getBBox(), tag: n.tagName }));
  const bad = [];
  for (const it of items) {
    const b = it.b;
    if (b.x + b.width > W - 20) bad.push(['right', it.t]);
    for (const r of cards) {
      const inY = b.y >= r.y - 2 && b.y + b.height <= r.y + r.height + 2;
      const ovX = b.x < r.x + r.width && b.x + b.width > r.x;
      if (inY && ovX && (b.x < r.x - 1 || b.x + b.width > r.x + r.width - 10)) bad.push(['card-edge', it.t]);
    }
  }
  const solid = items.filter(i => i.tag === 'text' || i.t === 'badge');
  for (let i = 0; i < solid.length; i++) for (let j = i + 1; j < solid.length; j++) {
    const a = solid[i].b, c = solid[j].b;
    if (a.x < c.x + c.width - 1 && a.x + a.width > c.x + 1 && a.y < c.y + c.height - 1 && a.y + a.height > c.y + 1) {
      const pair = [solid[i].t, solid[j].t];
      // 徽标文字落在自身底框里是合法的
      if (!(pair.includes('badge'))) bad.push(['overlap', ...pair]);
    }
  }
  return JSON.stringify({ bad, svg: new XMLSerializer().serializeToString(svg) });
})()
