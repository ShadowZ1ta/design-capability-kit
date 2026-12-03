#!/usr/bin/env python3
"""样张/页面几何自检：把「文字被裁 / 元素重叠 / 压出画布 / 白字压白底」变成可判定的错误。

用途：批量生成的视觉样张（风格预览、deck 变体）或任何固定尺寸页面，看图前先量数。
只看 vision 会漏——真实撞到的 bug（CSS 嵌套 style 失效导致整块不渲染，看上去只像「一片白」）只能靠 computed style 抓到。

用法：
    python3 qa_geometry.py <dir> [--size 480x320] [--scale 2] [--blocks .nav,.h1,.sub,.kpis,.act] [-v]

约定：<dir> 下每个 *.html 是一个样本；同名 png（如 p.png 对 p.html）用于取真实背景像素做对比度判定；
     没有 png 或没装 PIL 时退化为用 body 背景色。
退出码：0 全部通过；1 有硬错误。
"""
import argparse
import json
import os
import re
import subprocess
import sys

CH = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")  # 非 macOS 设 CHROME 环境变量

PROBE = """<!DOCTYPE html><html><body style="margin:0">
<iframe id="f" src="__SRC__" style="width:__W__px;height:__H__px;border:0"></iframe><pre id="o">pending</pre>
<script>
f.onload = () => {
  try {
    const d = f.contentDocument, w = f.contentWindow;
    const sels = __SELS__;
    const blocks = {};
    sels.forEach(s => { const e = d.querySelector(s); if (!e) { blocks[s] = null; return; }
      const r = e.getBoundingClientRect();
      blocks[s] = { x: r.x, y: r.y, w: r.width, h: r.height }; });
    const first = sels.map(s => d.querySelector(s)).find(Boolean);
    const cs = (el, p) => el ? w.getComputedStyle(el)[p] : null;
    const out = {
      blocks,
      colors: { bodyBg: w.getComputedStyle(d.body).backgroundColor },
      texts: {}
    };
    sels.forEach(s => { const e = d.querySelector(s);
      if (e) out.texts[s] = { color: cs(e, 'color'), display: cs(e, 'display') }; });
    // 伪元素可见性：content:none 往往意味着 CSS 没解析（嵌套 style 等）
    if (first) { out.fake = {};
      ['::before','::after'].forEach(ps => { const s = cs(first, ps); out.fake[ps] = s; });
      out.fake = { before: cs(first, '::before') ? 1 : 0 };
      const pb = w.getComputedStyle(first, '::before');
      out.fake = { beforeContent: pb.content, beforePosition: pb.position, beforeHeight: pb.height };
    }
    document.getElementById('o').textContent = JSON.stringify(out);
  } catch (e) { document.getElementById('o').textContent = 'ERR ' + e; }
};
</script></body></html>"""


def run_probe(html_path, w, h, sels, tmpdir):
    tmp = os.path.join(tmpdir, "_probe.html")
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(PROBE.replace("__SRC__", "file://" + html_path)
                      .replace("__W__", str(w)).replace("__H__", str(h))
                      .replace("__SELS__", json.dumps(sels)))
    r = subprocess.run([CH, "--headless=new", "--allow-file-access-from-files",
                        "--virtual-time-budget=2500", "--dump-dom", "file://" + tmp],
                       capture_output=True, text=True, timeout=60)
    os.remove(tmp)
    m = re.search(r'<pre id="o">(.*?)</pre>', r.stdout, re.S)
    if not m:
        return None
    raw = (m.group(1).replace("&quot;", '"').replace("&amp;", "&")
                    .replace("&lt;", "<").replace("&gt;", ">"))
    try:
        return json.loads(raw)
    except Exception:
        return None


def parse_rgb(s):
    m = re.match(r"rgba?\(([\d.]+),\s*([\d.]+),\s*([\d.]+)", s or "")
    return tuple(float(m.group(i)) for i in (1, 2, 3)) if m else None


def contrast(a, b):
    def L(c):
        f = lambda v: (v / 255) / 12.92 if v / 255 <= .03928 else (((v / 255) + .055) / 1.055) ** 2.4
        return .2126 * f(c[0]) + .7152 * f(c[1]) + .0722 * f(c[2])
    la, lb = L(a), L(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + .05) / (lo + .05)


def median_color_under(png, rect, scale=2):
    """取块区域像素的中位色 = 它实际压着的背景。比 body 背景色准：能正确处理渐变带/色块上的文字。"""
    try:
        from PIL import Image
    except ImportError:
        return None
    if not rect or rect["w"] < 2 or rect["h"] < 2:
        return None
    im = Image.open(png).convert("RGB")
    box = (int(rect["x"] * scale), int(rect["y"] * scale),
           int((rect["x"] + rect["w"]) * scale), int((rect["y"] + rect["h"]) * scale))
    box = (max(0, box[0]), max(0, box[1]), min(im.width, box[2]), min(im.height, box[3]))
    if box[2] <= box[0] or box[3] <= box[1]:
        return None
    crop = im.crop(box).resize((24, 12), Image.LANCZOS)
    px = sorted(crop.getdata(), key=lambda c: .2126 * c[0] + .7152 * c[1] + .0722 * c[2])
    return px[len(px) // 2]


def judge(probe, w, h, png=None):
    fails, warns = [], []
    bl = probe.get("blocks") or {}
    for name, r in bl.items():
        if not r or r["w"] == 0:
            continue
        if r["x"] < -0.5 or r["y"] < -0.5 or r["x"] + r["w"] > w + 0.5 or r["y"] + r["h"] > h + 0.5:
            fails.append(f"{name} 越出画布（x={r['x']:.0f} y={r['y']:.0f} w={r['w']:.0f} h={r['h']:.0f}）")
    keys = list(bl.keys())
    for i in range(len(keys) - 1):
        a, b = keys[i], keys[i + 1]
        ra, rb = bl.get(a), bl.get(b)
        if not ra or not rb:
            continue
        ov = min(ra["y"] + ra["h"], rb["y"] + rb["h"]) - max(ra["y"], rb["y"])
        if ov > 2:
            fails.append(f"{a} 与 {b} 竖向重叠 {ov:.0f}px")
    bg = parse_rgb((probe.get("colors") or {}).get("bodyBg"))
    for s, t in (probe.get("texts") or {}).items():
        c = parse_rgb(t.get("color"))
        under = median_color_under(png, bl.get(s)) if png else None
        under = under or bg
        if c and under:
            ratio = contrast(c, under)
            if ratio < 2.2:
                warns.append(f"{s} 文字压在 {tuple(int(v) for v in under)} 上，对比仅 {ratio:.1f}:1")
    fake = probe.get("fake") or {}
    if fake.get("beforeContent") == "none":
        warns.append("首个块的 ::before content=none（装饰可能未渲染，先查 CSS 是否被嵌套 style 吞掉）")
    return fails, warns


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dir")
    ap.add_argument("--size", default="480x320")
    ap.add_argument("--scale", type=int, default=2)
    ap.add_argument("--blocks", default=".nav,.h1,.sub,.kpis,.act")
    ap.add_argument("-v", "--verbose", action="store_true")
    a = ap.parse_args()
    w, h = (int(x) for x in a.size.split("x"))
    sels = [s for s in a.blocks.split(",") if s]
    files = sorted(f for f in os.listdir(a.dir) if f.endswith(".html") and not f.startswith("_"))
    bad = 0
    for f in files:
        path = os.path.abspath(os.path.join(a.dir, f))
        png = os.path.splitext(path)[0] + ".png"
        probe = run_probe(path, w, h, sels, a.dir)
        if probe is None:
            print(f"[FAIL] {f}: 探针无返回")
            bad += 1
            continue
        fails, warns = judge(probe, w, h, png if os.path.exists(png) else None)
        if fails:
            bad += 1
            print(f"[FAIL] {f}")
            for x in fails:
                print("        " + x)
        elif a.verbose or warns:
            print(f"[ OK ] {f}")
            for x in warns:
                print("        [warn] " + x)
    print(f"\n几何自检：{len(files)} 个样本，{bad} 个硬错误")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
