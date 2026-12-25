# 出处与许可（ATTRIBUTION）

## 本仓库原创部分

令牌基线（`recipes/tokens.css` 前 8 套）、视觉检查方法论、坑清单、`recipes/starter.html`、`scripts/`（`qa_geometry.py`、`layout_check.js`、`preview_gen.py`、`build_styles.py`）来自作者自己的项目返工记录，以 **MIT License** 发布（见 [LICENSE](./LICENSE)）。

---

## 第三方开源项目署名与许可声明

本仓库 v2.0 整合了以下优秀开源项目的风格分类、品牌设计规范、流行配色与微动效灵感，均严格保留并遵守其原始开源许可：

### 1. Huashu-Design（网页 / PPT / 信息图 60 套风格与设计原则）
- **项目地址**：https://github.com/alchaincyf/huashu-design
- **使用范围**：`styles/styles-source.json` 中「网页 / PPT / 信息图」三区共 60 条风格的分类、DNA 与实现要点（已改写、补充还原度与降级点并生成样张）；`SKILL.md` 与 `docs/handbook.md` 中「反 AI slop」「三方向初稿」「先选风格」等原则。
- **许可协议**：**MIT License**（Copyright © 2026 alchaincyf 花叔·花生）

```text
MIT License

Copyright (c) 2026 alchaincyf (花叔 · 花生)

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

### 2. ui-ux-pro-max-skill（2026 前沿材质与趋势风格）
- **项目地址**：https://github.com/nextlevelbuilder/ui-ux-pro-max-skill
- **使用范围**：`styles/styles-source.json`「潮流趋势」分区中 8 条前沿设计风格（`liquid-glass`、`claymorphism`、`spatial-vision-ui`、`kinetic-typography`、`y2k-chrome-pop`、`e-ink-paper`、`organic-biophilic`、`academia-scholarly`）的分类、视觉特征与实现要点。
- **许可协议**：**MIT License**

### 3. awesome-design-md（顶级品牌 DESIGN.md 视觉语言）
- **项目地址**：https://github.com/VoltAgent/awesome-design-md
- **使用范围**：`styles/styles-source.json`「品牌标杆」分区中 6 条品牌风格参考（`brand-posthog`、`brand-arc`、`brand-linear`、`brand-raycast`、`brand-stripe`、`brand-ysl-editorial`）的色值体系、字体排版与版面规范摘编。
- **许可协议**：**MIT License**

### 4. tweakcn（流行主题配色 Token）
- **项目地址**：https://github.com/jnsahaj/tweakcn
- **使用范围**：`styles/styles-source.json`「潮流趋势」与 `recipes/tokens.css` / `docs/token-sets.md` 中的 4 套时尚主题配色（`mocha-mousse`、`catppuccin-mocha`、`bubblegum-pop`、`retro-arcade`）的色板映射与深浅色语义变量。
- **许可协议**：**Apache License 2.0**

### 5. Magic UI（纯 CSS 微动效配方灵感）
- **项目地址**：https://github.com/magicuidesign/magicui
- **使用范围**：`docs/handbook.md` 第 5.3 节中 3 个纯 CSS 微动效配方（流光描边卡 Border Beam、扫光 CTA 按钮 Shimmer Button、Bento 悬浮微抬）的交互设计思路（本仓库提供零依赖纯 CSS 最小实现）。
- **许可协议**：**MIT License**

### 6. VibeCoding 6 站公开设计模式抽象（2026-12 新增 8 条风格与 3 套主题令牌）
- **参考来源**：
  - **Codrops Demos Hub**（https://github.com/codrops，MIT）：`SeamTransitions` / `LookbookHoverEffects` / `InlineHoverReveals` 动效与接缝交互思路；
  - **Variant / Made with Readymag / Framer Gallery / 21st.dev / Mobbin**：公开页面视觉风格、交互锚点、Agent 工作流与生产界面密度模式的文字抽象总结（注：Variant 已公告 2027-01-01 下线并转向 Gestalt）。
- **使用范围**：`styles/styles-source.json` 新增的 8 条风格（`retro-hardware-industrial`、`editorial-collage-zine`、`quiet-luxury-b2b-serif`、`japanese-archival-journal`、`diegetic-tactile-world`、`dark-shader-editorial`、`ai-agent-workspace`、`production-saas-clarity`）及 `recipes/tokens.css` 20–22 号主题令牌；不含任何第三方截图、商标或复制源码。

---

## 风格参照与样张说明

每条风格的 `ref` 与 `src` 字段均已标注参照来源；所有 `styles/previews/p-*.png` 样张均为本仓库 `scripts/preview_gen.py` 程序自动生成的抽象排版样张，不包含第三方品牌商标或商业截图素材。
