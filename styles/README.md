# styles · 风格库

101 条可视风格，每条一张 480×320 样张。**挑方向先看图，不要读文字。**

| 文件 | 说明 |
|---|---|
| `styles-source.json` | 唯一数据源。改风格改这里。 |
| `styles.json` | 扁平化同内容，给脚本读。 |
| `data.js` | 看板数据，`build_styles.py` 生成，勿手改。 |
| `styles-catalog.md` | 101 条全表，`build_styles.py` 生成，勿手改。 |
| `previews/p-<id>.png` | 样张，文件名与 `id` 一一对应。 |
| `index.html` | 可搜索筛选看板，双击打开（图片是相对路径，必须和 `previews/` 同级）。 |

## 一条风格的字段

| 字段 | 含义 |
|---|---|
| `id` | kebab-case 唯一标识，同时也是样张文件名 |
| `sec` | 分区：`网页` / `PPT` / `信息图` / `自有` |
| `temp` | 温度：`大胆` / `中性` / `安静` |
| `cn` / `en` | 中英文名 |
| `fid` | HTML 还原度百分比；自有配色写 `在用`，手法级条目写 `手法` |
| `dna` | 配色 / 字体 / 布局 / 标志元素 |
| `impl` | 纯 HTML/CSS 怎么实现；还原度 <70% 必须写清降级点 |
| `fit` | 最适合什么内容 |
| `font` | 字体选型 |
| `ref` | 参照来源 |
| `hex` | 可直接用的色值 |
| `preview` | 看板缩略图参数：`motif` / `font` / `pal` / `mode` |

## 新增一条

```bash
# 1. 改 styles-source.json 的 styles[]（照上面字段补齐，preview 四项缺一不可）
python3 scripts/build_styles.py --check     # 校验，硬错误会列出来
python3 scripts/build_styles.py             # 重生成 data.js / styles.json / styles-catalog.md
# 2. 补一张 previews/p-<id>.png（480×320，2x 也可以）
python3 scripts/qa_geometry.py previews     # 样张几何自检，必须 0 硬错误
# 3. 浏览器打开 index.html，搜到它、图能显示、筛选对
```

看板里的图片用的是相对路径 + `loading="lazy"`：headless 截图时懒加载可能不触发，看板截图前先用真实窗口打开一次确认。
