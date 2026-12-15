/* 设计风格总库 · 看板逻辑（单状态数据驱动渲染） */
(function () {
  var DATA = (window.STYLES || []).slice();
  var state = { q: '', sec: 'all', temp: 'all' };
  var SEC_LABEL = {
    '网页': '网页',
    'PPT': 'PPT / deck',
    '信息图': '信息图',
    '潮流趋势': '潮流趋势',
    '品牌标杆': '品牌标杆',
    '自有': '自有在用'
  };
  var TEMP_CLS = { '大胆': 't-bold', '中性': 't-mid', '安静': 't-calm' };

  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function paint(hex) {
    if (!hex) return '—';
    return /^#[0-9A-Fa-f]{3}$/.test(hex)
      ? '#' + hex[1] + hex[1] + hex[2] + hex[2] + hex[3] + hex[3]
      : hex;
  }

  function matches(it) {
    if (state.sec !== 'all' && it.sec !== state.sec) return false;
    if (state.temp !== 'all' && it.temp !== state.temp) return false;
    if (state.q) {
      var hay = (it.cn + ' ' + it.en + ' ' + it.fit + ' ' + it.dna + ' ' + it.font).toLowerCase();
      if (hay.indexOf(state.q.toLowerCase()) < 0) return false;
    }
    return true;
  }

  function cardHtml(it) {
    var sw = it.hex.length
      ? '<div class="sw">' + it.hex.slice(0, 5).map(function (h) {
          return '<i style="background:' + esc(paint(h)) + '" title="' + esc(h) + '"></i>';
        }).join('') + '<code>' + esc(it.hex.slice(0, 3).join(' ')) + '</code></div>'
      : '<div class="sw"><code>配色随内容推导</code></div>';
    var src = (window.PREVIEWS && window.PREVIEWS[it.id]) || ('previews/p-' + it.id + '.png');
    // data URI 不能配 loading="lazy"：Chromium 不会解码它们（实测 68 张全不显示）
    var lazy = src.slice(0, 5) === 'data:' ? '' : ' loading="lazy"';
    var shot = '<a class="shot" href="' + src + '" target="_blank" rel="noopener">' +
      '<img src="' + src + '" alt="' + esc(it.cn) + ' 风格样张"' + lazy + ' width="480" height="320"></a>';
    return '<article class="card">' + shot +
      '<h3><span>' + esc(it.cn) + '<span class="en">' + esc(it.en) + '</span></span></h3>' +
      '<div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center">' +
        '<span class="badge ' + TEMP_CLS[it.temp] + '">' + esc(it.temp) + '</span>' +
        '<span class="fid">还原 ' + esc(it.fid) + '</span>' +
        '<span class="badge" style="background:var(--soft);color:var(--ink2)">' + esc(SEC_LABEL[it.sec]) + '</span>' +
      '</div>' + sw +
      '<dl><dt>适用</dt><dd>' + esc(it.fit) + '</dd>' +
      '<dt>字体替代</dt><dd>' + esc(it.font) + '</dd></dl>' +
      '<details><summary>视觉 DNA 与 HTML 实现</summary>' +
        '<p><b>DNA：</b>' + esc(it.dna) + '</p>' +
        '<p><b>纯 HTML 实现：</b>' + esc(it.impl) + '</p>' +
        '<p style="color:var(--muted)"><b>参考：</b>' + esc(it.ref) + '</p>' +
      '</details></article>';
  }

  function render() {
    var list = DATA.filter(matches);
    document.getElementById('cards').innerHTML = list.length
      ? list.map(cardHtml).join('')
      : '<div class="empty"><b>没有命中任何风格</b>换个关键词，或把「温度 / 分区」清回全部。</div>';
    document.getElementById('count').textContent = '命中 ' + list.length + ' / ' + DATA.length + ' 种';
  }

  function initChips() {
    var secBar = document.getElementById('secbar');
    var opts = [['all', '全部分区']].concat(Object.keys(SEC_LABEL).map(function (k) { return [k, SEC_LABEL[k]]; }));
    secBar.innerHTML = opts.map(function (o) {
      var n = o[0] === 'all' ? DATA.length : DATA.filter(function (i) { return i.sec === o[0]; }).length;
      return '<button class="chip" data-k="sec" data-v="' + o[0] + '" aria-pressed="' + (o[0] === state.sec) + '">' +
        esc(o[1]) + '<b>' + n + '</b></button>';
    }).join('');
    var tempBar = document.getElementById('tempbar');
    tempBar.innerHTML = [['all', '全部温度'], ['大胆', '大胆'], ['中性', '中性'], ['安静', '安静']].map(function (o) {
      var n = o[0] === 'all' ? DATA.length : DATA.filter(function (i) { return i.temp === o[0]; }).length;
      return '<button class="chip" data-k="temp" data-v="' + o[0] + '" aria-pressed="' + (o[0] === state.temp) + '">' +
        esc(o[1]) + '<b>' + n + '</b></button>';
    }).join('');
  }

  function syncChips() {
    [].forEach.call(document.querySelectorAll('.chip'), function (b) {
      b.setAttribute('aria-pressed', String(state[b.dataset.k] === b.dataset.v));
    });
  }

  document.addEventListener('click', function (e) {
    if (e.target.closest('#reset')) {
      state = { q: '', sec: 'all', temp: 'all' };
      document.getElementById('q').value = '';
      syncChips(); render();
      return;
    }
    var chip = e.target.closest('.chip[data-k]');
    if (chip) {
      state[chip.dataset.k] = chip.dataset.v;
      syncChips(); render();
    }
  });
  document.getElementById('q').addEventListener('input', function (e) {
    state.q = e.target.value.trim();
    render();
  });

  initChips(); render();
  document.getElementById('kpi-total').textContent = DATA.length;
  document.getElementById('kpi-bold').textContent = DATA.filter(function (i) { return i.temp === '大胆'; }).length;
  document.getElementById('kpi-own').textContent = DATA.filter(function (i) { return i.sec === '自有'; }).length;
  var secs = {};
  DATA.forEach(function (i) { secs[i.sec] = 1; });
  document.getElementById('kpi-sec').textContent = Object.keys(secs).length;
})();
