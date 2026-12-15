#!/usr/bin/env python3
"""设计风格总库 · 预览图生成器。

每个风格渲一张 480×320（2x）的「迷你页面」样张：导航条 + 大标题 + 一行正文 + 按钮 + 三个数字卡 + 色板。
差异化靠三件：配色（有 hex 用 hex，没有按明暗自动配）、字体（衬线/几何无衬线/等宽/圆体）、以及 motif（版式母题）。

用法：
    python3 preview_gen.py                # 只补齐缺 preview 配置的风格并出图
    python3 preview_gen.py --all          # 全部重出
    python3 preview_gen.py --only id1,id2 # 指定重出
    python3 preview_gen.py --config-only  # 只写回 preview 配置，不出图
"""
import argparse
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)                      # kit 根目录
SRC = os.environ.get("STYLES_SRC") or os.path.join(ROOT, "styles", "styles-source.json")
OUT = os.environ.get("PREVIEW_OUT") or os.path.join(ROOT, "styles", "previews")
CH = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
W, H = 480, 320

# ---------- 配色 ----------

def lum(hexstr):
    h = hexstr.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def norm(hexstr):
    h = hexstr.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return "#" + h.upper()


FALLBACK = {
    "light": ["#FBFBFB", "#111111", "#2F6BFF", "#E8EBF0"],
    "paper": ["#F5F0E8", "#1A1918", "#CC785C", "#E4DCD0"],
    "dark": ["#0D0F10", "#F0F2F4", "#C8FF4D", "#5AD1FF"],
    "color": ["#FFE01B", "#141414", "#FF4D6D", "#141414"],
}


def palette(it):
    """返回 (bg, ink, accent, accent2, mode)。"""
    hexes = [norm(h) for h in (it.get("hex") or [])]
    dna = it.get("dna", "")
    dark_words = ("纯黑", "近黑", "炭黑", "深黑", "石墨黑", "暗底", "深墨", "暗房", "深色", "#0", "#1")
    light_words = ("纯白", "白底", "近白", "奶油", "米白", "纸白", "暖白", "宣纸", "手账米白")
    if hexes:
        # 底色取最暗或最亮的那个候选中最极端的；再补齐 accent
        s = sorted(hexes, key=lum)
        bg = s[0] if any(w in dna for w in dark_words) else s[-1]
        if lum(bg) > 0.75:  # 亮底
            ink = s[0]
            mode = "light"
        else:
            ink = s[-1]
            mode = "dark"
        if lum(ink) < 0.5 and lum(bg) < 0.5:
            ink = "#F5F5F5"
        accents = [h for h in hexes if h not in (bg, ink) and abs(lum(h) - lum(bg)) > 0.12]
        a1 = accents[0] if accents else (FALLBACK[mode][2])
        a2 = accents[1] if len(accents) > 1 else a1
        return bg, ink, a1, a2, mode
    if any(w in dna for w in dark_words):
        p = FALLBACK["dark"]
        return p[0], p[1], p[2], p[3], "dark"
    if any(w in dna for w in light_words):
        p = FALLBACK["paper"]
        return p[0], p[1], p[2], p[3], "light"
    p = FALLBACK["light"]
    return p[0], p[1], p[2], p[3], "light"


# ---------- 字体 ----------

SERIF = '"Songti SC","Source Han Serif SC","Noto Serif SC",Georgia,"Times New Roman",serif'
SANS = '-apple-system,"PingFang SC","Hiragino Sans GB","Microsoft YaHei","Noto Sans SC",system-ui,sans-serif'
GEO = '"Futura","Avenir Next","Century Gothic",-apple-system,"PingFang SC","Microsoft YaHei",sans-serif'
MONO = '"SFMono-Regular",ui-monospace,Menlo,Consolas,monospace'
ROUND = '"Avenir Next Rounded","PingFang SC","Hiragino Sans GB","Microsoft YaHei",system-ui,sans-serif'


def font_stack(kind):
    return {"serif": SERIF, "sans": SANS, "geo": GEO, "mono": MONO, "round": ROUND}[kind]


# ---------- motif 判定 ----------

RULES = [
    # (motif, 字体, 关键词) —— 命中即用，顺序即优先级
    ("particle", "sans", ["粒子", "荧光青绿", "石墨黑"]),
    ("pixel", "mono", ["像素", "8-bit", "press start", "tetris"]),
    ("terminal", "mono", ["终端", "等宽字命令", "命令行", "CLI", "代码块", "termonal"]),
    ("docs", "sans", ["文档", "三栏", "左侧栏导航", "API参考", "语法高亮", "帮助中心"]),
    ("dashboard", "sans", ["数据面板", "看板", "KPI", "工具页", "库存", "排期"]),
    ("chart", "sans", ["图表", "信息图", "数据新闻", "折线", "小倍数", "研报", "sparkline", "数据页", "年报", "统计"]),
    ("diagram", "sans", ["图解", "架构", "同心圆", "箭头", "流程图", "图谱", "拓扑", "路网", "母图"]),
    ("map", "sans", ["地图", "地理", "底图", "水彩"]),
    ("bignumber", "geo", ["巨型数字", "超大数字", "数字撑满", "一页一词", "断言"]),
    ("bento", "sans", ["bento", "便当", "玻璃拟态", "磨砂"]),
    ("glow", "sans", ["发光", "微光", "暗色", "霓虹", "声波", "波形", "涂"]),
    ("gradient", "sans", ["渐变", "斜切", "流体", "angled"]),
    ("candy", "round", ["糖果", "圆润", "凸起", "游戏化", "圆角卡片", "圆泡"]),
    ("memphis", "geo", ["孟菲斯", "拼贴", "撞色块", "错位", "贴纸", "Y2K", "鼓胀", "膨胀"]),
    ("sticker", "sans", ["贴纸 bento", "潮流贴纸", "百宝箱", "sticker"]),
    ("neobrutal", "geo", ["粗野", "粗描边", "硬阴影", "粗黑描边", "撞色"]),
    ("poster", "geo", ["满版", "单色满版", "巨字", "大字报", "宣言", "海报", "type-as-hero", "出血"]),
    ("swiss", "sans", ["瑞士", "网格", "极简", "黑白", "机构", "Helvetica", "栅格", "Tufte", "小倍数"]),
    ("warm", "serif", ["衬线", "出版物", "暖", "奶油", "赤陶", "书籍", "手帐", "人文", "长文", "散文", "杂志"]),
    ("gallery", "sans", ["画廊", "留白", "裱框", "摄影", "奢侈", "策展", "白盒"]),
]
DEFAULT = ("editorial", "sans", [])


def pick(it):
    blob = (it.get("cn", "") + " " + it.get("en", "") + " " + it.get("dna", "") + " " + it.get("impl", "")).lower()
    for motif, fk, keys in RULES:
        if any(k.lower() in blob for k in keys):
            return motif, fk
    return DEFAULT[0], DEFAULT[1]


# ---------- 样张 HTML ----------

CSS_COMMON = """
*{box-sizing:border-box}
html,body{margin:0;padding:0}
body{width:480px;height:320px;overflow:hidden;background:var(--bg);color:var(--ink);
  font-family:var(--font);-webkit-font-smoothing:antialiased}
.p{position:relative;width:100%;height:100%;padding:18px 20px 22px;display:flex;flex-direction:column}
.nav{display:flex;align-items:center;gap:8px;font-size:9.5px;letter-spacing:.08em;opacity:.72}
.nav b{font-weight:700;letter-spacing:.14em}
.nav .dot{width:5px;height:5px;border-radius:50%;background:currentColor;opacity:.5}
.nav .links{margin-left:auto;display:flex;gap:10px;opacity:.8}
.h1{margin:14px 0 0;font-size:31px;line-height:1.08;letter-spacing:-.02em;font-weight:700}
.en{display:block;margin-top:5px;font:400 9.5px/1.4 var(--mono);opacity:.55;letter-spacing:.02em}.sub{margin:9px 0 0;font-size:11.5px;line-height:1.6;opacity:.72;max-width:330px;
  flex:0 0 auto;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.kpis,.act{flex:0 0 auto}
.p{height:320px;overflow:hidden}
.act{display:flex;align-items:center;gap:9px;margin-top:auto;padding-top:10px}
.btn{font-size:11px;font-weight:650;padding:8px 15px;border-radius:var(--rbtn);background:var(--a1);color:var(--on1)}
.btn.ghost{background:transparent;color:inherit;border:1px solid var(--line);font-weight:500}
.sw{display:flex;gap:4px;margin-left:auto}
.sw i{width:13px;height:13px;border-radius:3px;display:block;border:1px solid rgba(0,0,0,.12)}
.kpis{display:flex;gap:8px;margin-top:12px}
.kpi{flex:1;padding:8px 9px;border-radius:var(--rcard);background:var(--card);border:1px solid var(--line)}
.kpi b{display:block;font-size:17px;line-height:1.15;font-weight:700;font-variant-numeric:tabular-nums}
.kpi span{font-size:8.5px;opacity:.6;letter-spacing:.04em}
"""


def clean_fit(raw):
    """按分隔符取整段，不切断词：最多保留两段、总长 <= 30 字。"""
    s = (raw or "").replace("（", "（").strip()
    parts = [x.strip() for x in re.split(r"[、；;·]", s) if x.strip()]
    out = []
    for x in parts:
        if out and len("、".join(out + [x])) > 26:
            break
        out.append(x)
    return "、".join(out) if out else "通用"


def body_html(it, pal, motif, fk, cfg=None):
    bg, ink, a1, a2, mode = pal
    on1 = "#FFFFFF" if lum(a1) < 0.62 else "#101010"
    line = "rgba(0,0,0,.13)" if mode == "light" else "rgba(255,255,255,.16)"
    card = "#FFFFFF" if mode == "light" else "rgba(255,255,255,.055)"
    cn = it["cn"]
    en = it.get("en", "")
    fit = clean_fit(it.get("fit", ""))
    if motif == "sticker":
        nums = [("68", "页面"), ("4", "板块"), ("9.6k", "浏览"), ("12", "在用")]
    else:
        nums = [("128", "条目"), ("96%", "达标"), ("24", "待办")]
    kpis = "".join(f'<div class="kpi"><b>{n}</b><span>{t}</span></div>' for n, t in nums)
    rbtn = {"candy": "999px", "neobrutal": "4px", "pixel": "0px", "swiss": "0px", "poster": "0px"}.get(motif, "8px")
    rcard = {"candy": "18px", "neobrutal": "2px", "pixel": "0px", "swiss": "0px", "warm": "10px"}.get(motif, "10px")
    vars_ = (f'--bg:{bg};--ink:{ink};--a1:{a1};--a2:{a2};--on1:{on1};--line:{line};'
             f'--card:{card};--font:{font_stack(fk)};--rbtn:{rbtn};--rcard:{rcard};--mode:{mode}')
    base = {"poster": 42, "editorial": 33, "bignumber": 19, "terminal": 24, "chart": 23,
            "dashboard": 22, "docs": 25, "gallery": 22, "diagram": 23, "map": 24}.get(motif, 30)
    n = len(cn)
    scale = 1.0 if n <= 7 else (0.88 if n <= 9 else (0.78 if n <= 11 else 0.68))
    fs = round(base * scale)
    nav = (f'<div class="nav"><b>{it["cn"][:6]}</b><span class="dot"></span><span>STYLE SPECIMEN</span>'
           f'<span class="links"><span>概览</span><span>明细</span><span>数据</span></span></div>')
    inner_h1 = (f'<div class="h1" style="font-size:{fs}px">{cn}<span class="en">{en}</span></div>'
                f'<div class="sub">适用于 {fit}。样张用来看版式、配色与组件语感。</div>')
    if motif == "sticker":
        _c = (cfg or {}).get("char") or ""
        _img = f'<img class="ch" src="{_c}" alt="">' if _c else ""
        head = nav + f'<div class="hero">{inner_h1}<div class="bub">用户自己看的工作台</div>{_img}</div>'
    else:
        head = nav + inner_h1
    act = f"""<div class="act"><div class="btn">查看详情</div><div class="btn ghost">导出</div>
      <div class="sw"><i style="background:{bg}"></i><i style="background:{a1}"></i><i style="background:{a2}"></i><i style="background:{ink}"></i></div></div>"""
    return vars_, head + f'<div class="kpis">{kpis}</div>' + act


def decor(motif, pal, it=None):
    bg, ink, a1, a2, mode = pal
    if motif == "sticker":
        char = (it.get("preview") or {}).get("char")
        ch_html = f'<img class="ch" src="{char}" alt="">' if char else ""
        return f"""<style>
        .p{{padding:20px 20px 18px;background-image:radial-gradient(rgba(27,20,38,.10) 1.2px,transparent 1.2px);
          background-size:22px 22px}}
        .hero{{position:relative;background:{a1};border:3px solid #1B1426;border-radius:18px;
          box-shadow:5px 5px 0 #1B1426;padding:12px 146px 30px 18px;color:#fff;min-height:126px;
          display:flex;flex-direction:column;justify-content:center;gap:6px}}
        .h1{{margin:0;color:#fff;font-weight:700;letter-spacing:-.02em;
          text-shadow:3px 3px 0 #1B1426;font-size:26px;line-height:1.12;max-width:250px}}
        .h1 .en{{all:unset;display:block;margin-top:4px;font:500 9.5px/1.4 var(--mono);
          color:#fff;opacity:.85;text-shadow:none;letter-spacing:.02em}}
        .bub{{position:relative;align-self:flex-start;background:#fff;color:#1B1426;border:3px solid #1B1426;
          border-radius:12px;padding:5px 9px;font-size:10px;font-weight:600;box-shadow:3px 3px 0 #1B1426;max-width:200px}}
        .bub::after{{content:"";position:absolute;right:-9px;top:9px;width:11px;height:11px;background:#fff;
          border:3px solid #1B1426;border-left:0;border-bottom:0;transform:rotate(45deg)}}
        .ch{{position:absolute;right:6px;bottom:-14px;height:150px;width:auto;z-index:3;
          filter:drop-shadow(4px 0 0 #1B1426)}}
        .sub{{display:none}}
        .kpis{{display:grid;grid-template-columns:repeat(4,1fr);gap:9px;margin-top:26px}}
        .kpi{{border:3px solid #1B1426;border-radius:12px;box-shadow:3px 3px 0 #1B1426;
          background:#fff;padding:7px 9px}}
        .kpi:nth-child(1){{background:{a2}}}
        .kpi:nth-child(2){{background:#3DDC97}}
        .kpi:nth-child(3){{background:#7CC0FF}}
        .kpi:nth-child(4){{background:#CBBCFF}}
        .kpi b{{font-size:15px;font-family:var(--mono);color:#1B1426}}
        .kpi span{{color:#1B1426;opacity:.72;font-size:8px}}
        .act{{margin-top:auto;gap:8px}}
        .btn{{border:3px solid #1B1426;border-radius:999px;box-shadow:3px 3px 0 #1B1426;
          background:#fff;color:#1B1426;font-weight:700;font-size:10.5px;padding:6px 13px}}
        .btn:first-child{{background:{a1};color:#fff}}
        .sw{{display:none}}
        .nav{{opacity:.55;font-size:9px}}
        </style>"""
    if motif == "neobrutal":
        return f"""<style>
        .p{{background:var(--bg)}}
        .h1{{font-weight:800}}
        .kpi{{border:2px solid #101010;box-shadow:4px 4px 0 #101010;border-radius:2px}}
        .btn{{border:2px solid #101010;box-shadow:3px 3px 0 #101010}}
        .btn.ghost{{box-shadow:3px 3px 0 #101010;background:#fff}}
        .p::after{{content:"";position:absolute;right:-30px;top:44px;width:96px;height:96px;background:{a2};opacity:.9;border:2px solid #101010;transform:rotate(8deg)}}
        </style>"""
    if motif == "memphis":
        return f"""<style>
        .p::before{{content:"";position:absolute;right:-16px;top:58px;width:64px;height:64px;border-radius:50%;
          background:{a1};opacity:.8;mix-blend-mode:multiply}}
        .p::after{{content:"";position:absolute;right:44px;top:104px;width:40px;height:40px;background:{a2};
          transform:rotate(-14deg);opacity:.75}}
        .h1{{transform:rotate(-1.2deg);max-width:300px}}
        .kpi:nth-child(2){{transform:rotate(1.4deg)}}
        .kpi:nth-child(3){{transform:rotate(-1.6deg)}}
        .kpi{{border:2.5px solid #141414;box-shadow:5px 5px 0 #141414;position:relative;z-index:2}}
        .sub,.act,.nav{{position:relative;z-index:2}}
        </style>"""
    if motif == "candy":
        return f"""<style>
        .p::before{{content:"";position:absolute;right:24px;top:96px;width:74px;height:74px;border-radius:50%;
          background:{a1};opacity:.28}}
        .kpi{{box-shadow:0 4px 0 rgba(0,0,0,.16);border:none}}
        .btn{{box-shadow:0 4px 0 rgba(0,0,0,.28)}}
        .h1{{font-weight:800}}
        </style>"""
    if motif == "glow":
        return f"""<style>
        .p::before{{content:"";position:absolute;inset:-40% -10% auto auto;width:340px;height:340px;
          background:radial-gradient(circle at 50% 50%,{a1}55,{a2}22 45%,transparent 70%);filter:blur(6px)}}
        .h1,.sub,.nav,.act,.kpis{{position:relative}}
        .kpi{{backdrop-filter:blur(6px)}}
        .btn{{background:linear-gradient(120deg,{a1},{a2});color:#0A0A0A}}
        </style>"""
    if motif == "gradient":
        return f"""<style>
        .p::before{{content:"";position:absolute;left:0;right:0;top:0;height:150px;
          background:linear-gradient(115deg,{a1},{a2} 62%,{a1});opacity:.95;
          clip-path:polygon(0 0,100% 0,100% 58%,0 100%)}}
        .nav,.h1,.h1 .en{{position:relative;color:#FFFFFF}}
        .nav{{opacity:.92}}
        .h1{{margin-top:10px}}
        .h1 .en{{opacity:.8}}
        .sub{{position:relative;margin-top:14px;color:var(--ink)}}
        .kpis,.act{{position:relative}}
        .btn{{background:{ink};color:#FFFFFF}}
        .btn.ghost{{background:transparent;color:inherit;border:1px solid var(--line)}}
        </style>"""
    if motif == "swiss":
        return f"""<style>
        .p{{padding-left:22px}}
        .p::before{{content:"";position:absolute;inset:0;background:
          linear-gradient(to right,rgba(0,0,0,.055) 1px,transparent 1px) 0 0/40px 100%}}
        .nav,.h1,.sub,.kpis,.act{{position:relative}}
        .h1{{font-weight:600;letter-spacing:-.03em}}
        .kpi{{border-left:2px solid var(--a1);border-right:none;border-top:none;border-bottom:none;border-radius:0;background:transparent;padding-left:8px}}
        .btn{{border-radius:0;font-weight:600}}
        </style>"""
    if motif == "warm":
        return f"""<style>
        .h1{{font-family:var(--font);font-weight:600;font-size:29px;letter-spacing:-.01em}}
        .kpi{{background:linear-gradient(180deg,rgba(255,255,255,.55),rgba(255,255,255,.25));border-color:rgba(0,0,0,.1)}}
        .p::after{{content:"";position:absolute;right:22px;top:92px;width:1px;height:120px;background:{a1};opacity:.5}}
        .sub{{max-width:300px}}
        </style>"""
    if motif == "editorial":
        return f"""<style>
        .h1{{font-size:34px;line-height:1.02;font-weight:800;letter-spacing:-.035em;max-width:360px}}
        .p::before{{content:"";position:absolute;left:22px;right:22px;top:96px;height:1px;background:currentColor;opacity:.35}}
        .kpi{{border-radius:0;border:none;border-top:2px solid currentColor;background:transparent;padding:7px 0 0}}
        .btn{{border-radius:0}}
        .en{{color:{a1};opacity:1}}
        </style>"""
    if motif == "poster":
        return f"""<style>
        .h1{{font-size:44px;line-height:1;font-weight:800;letter-spacing:-.04em;max-width:400px}}
        .nav{{opacity:.9}}
        .kpis{{display:none}}
        .sub{{max-width:300px;font-size:11px;opacity:.85}}
        .act{{margin-top:auto}}
        .btn{{background:{ink};color:{bg};font-weight:800}}
        .btn.ghost{{background:transparent;color:inherit;border:1.5px solid currentColor}}
        </style>"""
    if motif == "bignumber":
        return f"""<style>
        .h1{{font-size:19px;font-weight:600;margin-top:10px;max-width:270px;line-height:1.3}}
        .sub{{display:none}}
        .kpis{{display:none}}
        .p::before{{content:"96%";position:absolute;left:18px;top:142px;color:{a1};
          font-family:var(--font);font-size:112px;font-weight:800;line-height:.84;letter-spacing:-.06em}}
        .p::after{{content:"同比 · 上季度";position:absolute;left:24px;top:296px;font-size:10px;
          letter-spacing:.12em;opacity:.55}}
        .act{{margin-top:auto;position:relative;z-index:2}}
        .sw{{display:none}}
        .btn{{background:{ink};color:{bg};font-weight:800;border-radius:2px}}
        .btn.ghost{{background:transparent;color:inherit;border:1.5px solid currentColor}}
        .nav{{opacity:.6}}
        </style>"""
    if motif == "bento":
        return f"""<style>
        .kpi{{border-radius:12px;background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.12)}}
        .kpi:nth-child(1){{flex:1.6}}
        .kpi:nth-child(3){{flex:.7}}
        .p::after{{content:"";position:absolute;inset:auto -40px -60px auto;width:220px;height:220px;border-radius:50%;
          background:radial-gradient(circle,{a1}33,transparent 68%)}}
        .btn{{background:linear-gradient(120deg,{a1},{a2});color:#0A0A0A}}
        </style>"""
    if motif == "terminal":
        return f"""<style>
        .nav b,.en{{font-family:var(--mono)}}
        .h1{{font-size:24px;font-weight:600;letter-spacing:-.01em;max-width:330px}}
        .sub{{font-family:var(--mono);font-size:10.5px;line-height:1.75;
          background:rgba(255,255,255,.05);border:1px solid var(--line);border-radius:6px;padding:8px 10px;max-width:100%}}
        .sub::before{{content:"$ ";color:{a1}}}
        .kpi{{border-radius:6px}}
        .btn{{background:transparent;border:1px solid {a1};color:{a1};border-radius:6px}}
        .btn.ghost{{border-color:var(--line);color:inherit}}
        </style>"""
    if motif == "docs":
        return f"""<style>
        .p{{padding-left:104px}}
        .p::before{{content:"";position:absolute;left:0;top:0;bottom:0;width:88px;background:rgba(0,0,0,.05);
          border-right:1px solid var(--line)}}
        .p::after{{content:"概述\\A 快速开始\\A 接口\\A 示例\\A 部署";white-space:pre;position:absolute;left:12px;top:56px;
          width:70px;font-size:9.5px;line-height:2.1;opacity:.62;overflow:hidden}}
        .h1{{font-size:25px;font-weight:650}}
        .sub{{max-width:290px}}
        .kpi{{border-radius:6px;background:rgba(255,255,255,.5)}}
        .btn{{border-radius:6px}}
        </style>"""
    if motif == "dashboard":
        return f"""<style>
        .nav{{padding-bottom:8px;border-bottom:1px solid var(--line)}}
        .h1{{font-size:22px;font-weight:650;margin-top:12px}}
        .sub{{font-size:11px;max-width:330px}}
        .kpi{{border-radius:8px}}
        .kpi b{{color:{a1}}}
        .p::after{{content:"";position:absolute;right:22px;top:64px;width:120px;height:44px;
          background:
            linear-gradient(90deg,transparent 0 8%,{a1} 8% 18%,transparent 18% 26%,{a1} 26% 42%,transparent 42% 50%,{a1} 50% 58%,transparent 58% 66%,{a1} 66% 82%,transparent 82% 90%,{a1} 90% 100%);
          -webkit-mask:linear-gradient(#000 0 0) bottom/100% 100% no-repeat;opacity:.5;height:46px}}
        .btn{{border-radius:8px}}
        </style>"""
    if motif == "chart":
        v = ((it or {}).get("preview") or {}).get("variant", "bars")
        if v == "line":
            gfx = f"""background:
            linear-gradient(to top right,transparent 49.3%,{a1} 49.3% 50.7%,transparent 50.7%) 0 0/100% 100% no-repeat,
            radial-gradient(3px 3px at 12% 78%,{a1},transparent 60%),
            radial-gradient(3px 3px at 30% 54%,{a1},transparent 60%),
            radial-gradient(3px 3px at 48% 62%,{a1},transparent 60%),
            radial-gradient(3px 3px at 66% 34%,{a1},transparent 60%),
            radial-gradient(3px 3px at 84% 22%,{a1},transparent 60%)"""
        elif v == "scatter":
            gfx = f"""background:
            radial-gradient(4px 4px at 14% 72%,{a1},transparent 60%),
            radial-gradient(4px 4px at 24% 58%,{a2},transparent 60%),
            radial-gradient(4px 4px at 36% 66%,{a1},transparent 60%),
            radial-gradient(4px 4px at 47% 40%,{a2},transparent 60%),
            radial-gradient(4px 4px at 58% 48%,{a1},transparent 60%),
            radial-gradient(4px 4px at 69% 26%,{a2},transparent 60%),
            radial-gradient(4px 4px at 80% 34%,{a1},transparent 60%),
            radial-gradient(4px 4px at 90% 16%,{a2},transparent 60%)"""
        elif v == "matrix":
            gfx = f"""background:
            linear-gradient(to right,{a1} 0 100%) 0 0/calc(20% - 6px) 34% no-repeat,
            linear-gradient(to right,{a1} 0 100%) 25% 0/calc(20% - 6px) 52% no-repeat,
            linear-gradient(to right,{a1} 0 100%) 50% 0/calc(20% - 6px) 28% no-repeat,
            linear-gradient(to right,{a1} 0 100%) 75% 0/calc(20% - 6px) 46% no-repeat,
            linear-gradient(to right,{a2} 0 100%) 0 100%/calc(20% - 6px) 22% no-repeat,
            linear-gradient(to right,{a2} 0 100%) 25% 100%/calc(20% - 6px) 38% no-repeat,
            linear-gradient(to right,{a2} 0 100%) 50% 100%/calc(20% - 6px) 60% no-repeat,
            linear-gradient(to right,{a2} 0 100%) 75% 100%/calc(20% - 6px) 30% no-repeat"""
        else:
            gfx = f"""background:
            linear-gradient(to top,{a1} 0 100%) 0 100%/12% 62% no-repeat,
            linear-gradient(to top,{a2} 0 100%) 16% 100%/12% 88% no-repeat,
            linear-gradient(to top,{a1} 0 100%) 32% 100%/12% 44% no-repeat,
            linear-gradient(to top,{a2} 0 100%) 48% 100%/12% 72% no-repeat,
            linear-gradient(to top,{a1} 0 100%) 64% 100%/12% 96% no-repeat,
            linear-gradient(to top,{a2} 0 100%) 80% 100%/12% 54% no-repeat"""
        return f"""<style>
        .h1{{font-size:23px;font-weight:700;letter-spacing:-.02em;max-width:320px}}
        .kpis{{display:none}}
        .sub{{display:none}}
        .kpis{{display:none}}
        .p::after{{content:"";position:absolute;left:22px;right:22px;bottom:70px;height:96px;
          {gfx};opacity:.9;border-bottom:1px solid currentColor}}
        .act{{margin-top:auto;position:relative;z-index:2}}
        .btn{{border-radius:5px}}
        .h1{{max-width:340px}}
        </style>"""
    if motif == "diagram":
        return f"""<style>
        .p::before{{content:"";position:absolute;right:26px;top:70px;width:110px;height:110px;border-radius:50%;
          border:1.5px solid {a1};box-shadow:0 0 0 18px {a1}22,0 0 0 36px {a1}12}}
        .p::after{{content:"";position:absolute;right:74px;top:118px;width:14px;height:14px;border-radius:50%;background:{a1}}}
        .h1{{font-size:23px;max-width:290px}}
        .kpis{{display:none}}
        .sub{{max-width:270px}}
        .btn{{border-radius:5px}}
        </style>"""
    if motif == "map":
        return f"""<style>
        .p::before{{content:"";position:absolute;inset:52px -20px 24px 210px;
          background:
            linear-gradient(45deg,transparent 47%,{a1} 47% 53%,transparent 53%) 0 0/72px 72px,
            linear-gradient(-45deg,transparent 47%,{a2} 47% 53%,transparent 53%) 22px 30px/88px 88px,
            linear-gradient(90deg,transparent 49%,{a1} 49% 51%,transparent 51%) 0 0/56px 56px;
          opacity:.55;border-radius:10px}}
        .p::after{{content:"";position:absolute;right:56px;top:110px;width:12px;height:12px;border-radius:50%;
          background:{a1};box-shadow:0 0 0 6px {a1}33}}
        .kpis{{display:none}}
        .h1{{font-size:24px;max-width:230px}}
        .sub{{max-width:230px}}
        </style>"""
    if motif == "gallery":
        return f"""<style>
        .p::before{{content:"";position:absolute;inset:0;background:
          radial-gradient(120px 120px at 78% 46%,{a1}2E,transparent 70%)}}
        .h1{{font-size:22px;font-weight:400;letter-spacing:.02em;max-width:240px}}
        .sub{{font-size:11px;max-width:240px;opacity:.6}}
        .kpis{{display:none}}
        .p::after{{content:"";position:absolute;right:34px;top:78px;width:132px;height:132px;
          border:1px solid currentColor;opacity:.22}}
        .btn{{border:1px solid currentColor;background:transparent;color:inherit;font-weight:500}}
        .sw i{{width:11px;height:11px;border-radius:50%}}
        </style>"""
    if motif == "pixel":
        return f"""<style>
        .h1{{font-family:var(--mono);font-size:20px;letter-spacing:0;line-height:1.35;font-weight:700;max-width:320px}}
        .nav,.sub,.kpi,.btn,.en{{font-family:var(--mono);letter-spacing:0}}
        .kpi{{border-radius:0;border:2px solid currentColor;background:transparent}}
        .btn{{border-radius:0;box-shadow:3px 3px 0 currentColor}}
        .p::after{{content:"";position:absolute;right:20px;top:104px;width:56px;height:56px;
          background:
            linear-gradient(90deg,{a1} 0 25%,transparent 25% 75%,{a1} 75%) 0 0/14px 14px,
            linear-gradient(180deg,{a2} 0 50%,transparent 50%) 7px 7px/14px 14px;
          opacity:.8}}
        </style>"""
    if motif == "soft":
        return f"""<style>
        .kpi{{border:none;background:var(--bg);border-radius:14px;
          box-shadow:4px 4px 9px rgba(163,144,120,.34),-4px -4px 9px rgba(255,255,255,.92)}}
        .btn{{border:none;background:var(--bg);color:var(--ink);border-radius:12px;
          box-shadow:3px 3px 7px rgba(163,144,120,.34),-3px -3px 7px rgba(255,255,255,.92);font-weight:600}}
        .btn.ghost{{box-shadow:none;background:transparent;color:var(--ink);opacity:.55}}
        .p::before{{content:"";position:absolute;right:26px;top:88px;width:64px;height:64px;border-radius:50%;
          background:var(--bg);box-shadow:4px 4px 10px rgba(163,144,120,.4),-4px -4px 10px rgba(255,255,255,.95)}}
        .p::after{{content:"";position:absolute;right:52px;top:114px;width:12px;height:12px;border-radius:50%;
          background:var(--a1)}}
        .h1{{font-weight:600;font-size:26px}}
        </style>"""
    if motif == "particle":
        return f"""<style>
        .p::before{{content:"";position:absolute;inset:0;background:
          radial-gradient(1.6px 1.6px at 12% 22%,{a1}cc,transparent),
          radial-gradient(1.4px 1.4px at 28% 62%,{a1}aa,transparent),
          radial-gradient(1.8px 1.8px at 44% 34%,{a2}cc,transparent),
          radial-gradient(1.3px 1.3px at 62% 74%,{a1}99,transparent),
          radial-gradient(1.7px 1.7px at 78% 28%,{a2}bb,transparent),
          radial-gradient(1.4px 1.4px at 88% 58%,{a1}aa,transparent),
          radial-gradient(1.2px 1.2px at 70% 12%,{a1}88,transparent),
          radial-gradient(1.5px 1.5px at 36% 86%,{a2}99,transparent)}}
        .h1{{font-size:26px;font-weight:600;letter-spacing:-.02em;max-width:320px;line-height:1.2}}
        .kpi{{border:1px solid var(--line);background:rgba(255,255,255,.04)}}
        .btn{{background:transparent;border:1px solid {a1};color:{a1};border-radius:999px}}
        .btn.ghost{{border-color:var(--line);color:inherit}}
        </style>"""
    return ""


def build_html(it, cfg):
    pal = tuple(cfg["pal"]) + (cfg["mode"],)
    vars_, inner = body_html(it, pal, cfg["motif"], cfg["font"], cfg)
    extra = decor(cfg["motif"], pal, it).replace("<style>", "").replace("</style>", "")
    return f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<title>{it['cn']}</title><style>{CSS_COMMON}{extra}</style></head>
<body style="{vars_}"><div class="p">{inner}</div></body></html>"""


def make_cfg(it):
    motif, fk = pick(it)
    bg, ink, a1, a2, mode = palette(it)
    return {"motif": motif, "font": fk, "pal": [bg, ink, a1, a2], "mode": mode}


CHAR_SRC = os.path.join(HERE, "previews", "_assets", "xh.png")


def _char_data_uri():
    import base64
    if not os.path.exists(CHAR_SRC):
        return None
    return "data:image/png;base64," + base64.b64encode(open(CHAR_SRC, "rb").read()).decode()


def shoot(it, cfg, scale=2):
    import shutil
    import tempfile
    from pathlib import Path
    os.makedirs(OUT, exist_ok=True)
    tmp = os.path.join(OUT, "_tmp.html")
    if cfg.get("motif") == "sticker" and not cfg.get("char"):
        cfg = dict(cfg, char=_char_data_uri())
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(build_html(it, cfg))
    png = os.path.join(OUT, f"p-{it['id']}.png")
    prof = tempfile.mkdtemp(prefix="preview-edge-")
    try:
        subprocess.run([CH, "--headless=new", "--no-sandbox", "--hide-scrollbars", "--disable-gpu",
                        "--no-first-run", "--no-default-browser-check",
                        f"--user-data-dir={prof}",
                        f"--force-device-scale-factor={scale}",
                        f"--window-size={W},{H}", f"--screenshot={png}",
                        "--virtual-time-budget=1200", "--default-background-color=00000000",
                        Path(tmp).as_uri()], capture_output=True, timeout=30)
    finally:
        shutil.rmtree(prof, ignore_errors=True)
        if os.path.exists(tmp):
            os.remove(tmp)
    return png


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--only", default="")
    ap.add_argument("--config-only", action="store_true")
    args = ap.parse_args()

    doc = json.load(open(SRC, encoding="utf-8"))
    only = set(x for x in args.only.split(",") if x)
    made = 0
    for it in doc["styles"]:
        cfg = it.get("preview")
        if not cfg:                      # 已有配置一律沿用；--all 只重出图，不重算配置
            cfg = make_cfg(it)
            it["preview"] = cfg
        if only and it["id"] not in only:
            continue
        if args.config_only:
            continue
        png = os.path.join(OUT, f"p-{it['id']}.png")
        if not args.all and not only and os.path.exists(png):
            continue
        shoot(it, cfg)
        made += 1
        print("·", it["id"], cfg["motif"], cfg["mode"], cfg["pal"][2], flush=True)

    with open(SRC, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"完成：配置 {len(doc['styles'])} 条，本次出图 {made} 张")


if __name__ == "__main__":
    main()
