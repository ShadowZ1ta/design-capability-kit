#!/usr/bin/env python3
"""风格库构建：styles-source.json → data.js（看板数据）+ styles.json（扁平）+ styles-catalog.md（全表）

唯一真源是 styles-source.json。改源数据后跑这个脚本，不要手改生成物。

用法：
    python3 scripts/build_styles.py            # 生成全部
    python3 scripts/build_styles.py --check    # 只校验，不写文件（CI / 提交前用）

校验项（--check 不通过则退出码 1）：
    1. id 唯一
    2. sec ∈ {网页, PPT, 信息图, 自有}
    3. temp ∈ {大胆, 中性, 安静}
    4. 还原度 fid 可解析为百分比
    5. 还原度 < 70% 必须有降级说明（impl 里含「降级」或「⚠」）
    6. preview 字段齐全（motif/font/pal/mode），否则看板缩略图会空
    7. previews/p-<id>.png 存在（缺了只警告，不阻断：可以后用 qa_geometry.py 补）
"""
import argparse
import json
import os
import re
import sys

SEC_ORDER = ["网页", "PPT", "信息图", "潮流趋势", "品牌标杆", "自有"]
SEC_TITLE = {
    "网页": "网页",
    "PPT": "PPT",
    "信息图": "信息图",
    "潮流趋势": "潮流趋势（2026 前沿与配色）",
    "品牌标杆": "品牌标杆（DESIGN.md）",
    "自有": "自有（在用配色）",
}
TEMP_OK = {"大胆", "中性", "安静"}
FID_WORDS = {"在用", "手法"}          # 自有配色的两种标记，不是百分比
DOWNGRADE_MARKS = {"降级", "⚠", "🔴", "换风格"}
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)          # kit 根目录
STY = os.path.join(ROOT, "styles")
SRC = os.path.join(STY, "styles-source.json")


def load():
    with open(SRC, encoding="utf-8") as f:
        return json.load(f)


def fid_pct(v):
    m = re.match(r"\s*(\d+(?:\.\d+)?)\s*%", str(v or ""))
    return float(m.group(1)) if m else None


def validate(doc):
    errs, warns = [], []
    styles = doc.get("styles") or []
    if not styles:
        errs.append("styles[] 为空")
    seen = set()
    for i, s in enumerate(styles):
        sid = s.get("id", "")
        tag = f"[{i}] {sid or '<无 id>'}"
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", sid or ""):
            errs.append(f"{tag}: id 必须是 kebab-case 小写")
        if sid in seen:
            errs.append(f"{tag}: id 重复")
        seen.add(sid)
        if s.get("sec") not in SEC_ORDER:
            errs.append(f"{tag}: sec={s.get('sec')!r} 不在 {SEC_ORDER}")
        if s.get("temp") not in TEMP_OK:
            errs.append(f"{tag}: temp={s.get('temp')!r} 不在 {sorted(TEMP_OK)}")
        raw_fid = s.get("fid")
        pct = fid_pct(raw_fid)
        if pct is None:
            # 「在用」= 已在真实项目里用过的自有配色；「手法」= 手法级条目，不是完整风格
            if raw_fid not in FID_WORDS:
                errs.append(f"{tag}: fid={raw_fid!r} 既不是百分比，也不在 {sorted(FID_WORDS)}")
        elif pct < 70:
            impl = (s.get("impl") or "")
            if not any(k in impl for k in DOWNGRADE_MARKS):
                errs.append(f"{tag}: 还原度 {pct:g}% < 70% 但没有写降级点（需含 {'/'.join(sorted(DOWNGRADE_MARKS))}）")
        pv = s.get("preview") or {}
        for k in ("motif", "font", "pal", "mode"):
            if k not in pv:
                errs.append(f"{tag}: preview 缺字段 {k}（看板缩略图会空）")
        if not os.path.exists(os.path.join(STY, "previews", f"p-{sid}.png")):
            warns.append(f"{tag}: 缺样张 previews/p-{sid}.png")
        for k in ("cn", "en", "dna", "fit"):
            if not s.get(k):
                warns.append(f"{tag}: 字段 {k} 为空")
    return errs, warns


def build_data_js(doc):
    """看板只需渲染字段，去掉 date/src 减小体积；键顺序固定，便于 diff。"""
    keys = ["id", "sec", "temp", "cn", "en", "fid", "dna", "impl", "fit", "font", "ref", "hex", "preview"]
    slim = [{k: s[k] for k in keys if k in s} for s in doc["styles"]]
    body = json.dumps(slim, ensure_ascii=False, separators=(",", ":"))
    return ("/* 由 scripts/build_styles.py 从 styles-source.json 生成，勿手改 */\n"
            "window.STYLES = " + body + ";\n")


def build_styles_json(doc):
    keys = ["id", "sec", "temp", "cn", "en", "fid", "dna", "impl", "fit", "font", "ref", "hex", "preview"]
    slim = [{k: s[k] for k in keys if k in s} for s in doc["styles"]]
    return json.dumps(slim, ensure_ascii=False, indent=2) + "\n"


def build_catalog(doc):
    styles = doc["styles"]
    out = [
        f"# 风格总目录（{len(styles)} 条）",
        "",
        "由 `styles-source.json` 生成，改源数据后重跑 `scripts/build_styles.py` 即可，勿手改本文件。",
        "",
        "挑风格先看 `previews/p-<id>.png`。温度：大胆 / 中性 / 安静。还原度 <70% 的必须标注降级点。",
        "",
    ]
    for sec in SEC_ORDER:
        items = [s for s in styles if s.get("sec") == sec]
        if not items:
            continue
        out += ["", f"## {SEC_TITLE.get(sec, sec)}（{len(items)}）", "",
                "| id | 温度 | 名称 | English | 还原度 | 最适合 |", "|---|---|---|---|---|---|"]
        for s in items:
            fit = (s.get("fit") or "").replace("|", "\\|")
            out.append(f"| `{s['id']}` | {s.get('temp','')} | {s.get('cn','')} | "
                       f"{s.get('en','')} | {s.get('fid','')} | {fit} |")
    out.append("")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="只校验不写文件")
    a = ap.parse_args()

    doc = load()
    errs, warns = validate(doc)
    for w in warns:
        print("WARN ", w)
    if errs:
        for e in errs:
            print("ERROR", e)
        print(f"\n校验失败：{len(errs)} 个硬错误")
        return 1
    print(f"校验通过：{len(doc['styles'])} 条风格，{len(warns)} 个警告")
    if a.check:
        return 0

    files = {
        os.path.join(STY, "data.js"): build_data_js(doc),
        os.path.join(STY, "styles.json"): build_styles_json(doc),
        os.path.join(STY, "styles-catalog.md"): build_catalog(doc),
    }
    for path, text in files.items():
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        print(f"写出 {os.path.relpath(path, ROOT)}  {len(text.encode()):,} B")

    doc["total"] = len(doc["styles"])
    with open(SRC, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"回写 styles-source.json 的 total={doc['total']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
