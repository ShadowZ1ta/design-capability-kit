# Design Capability Kit

给 AI agent 用的前端设计能力包：**101 条可视风格（6 大分区） + 22 套可直接抄的配色令牌 + 3 个纯 CSS 微动效配方 + 一套「看像素」的视觉检查方法 + 能跑的脚本**。

不是一个组件库。它解决的是三个更常见的问题：

1. **每次做出来的页面都长得一样**（米白 + 留白 + 一点点缀）—— 用风格库强制换方向；
2. **看起来能用但很像 AI 做的** —— 用反 slop 清单守住下限；
3. **改完了不知道到底好不好** —— 用截图 + 几何探测检查，而不是「DOM 没溢出」。

## 长什么样

风格库看板（101 条样张，可搜可筛）：

![风格库看板](docs/screenshots/style-board.png)

`recipes/starter.html` 起步页，桌面 1440 与手机 390（真截图，脚本生成）：

| 桌面 1440 | 手机 390 |
|---|---|
| ![桌面](docs/screenshots/starter-desktop.png) | ![手机](docs/screenshots/starter-mobile.png) |

## 里面有什么

| 路径 | 内容 |
|---|---|
| `SKILL.md` | **给 agent 的执行清单**，一句话一步，直接照做 |
| `docs/handbook.md` | 完整手册：铁律、令牌基线、页面分型、动效（含 3 个纯 CSS 微动效配方）、视觉检查方法论、坑清单 |
| `docs/token-sets.md` | 22 套可直接抄的配色配方（15 套实战 + 4 套流行主题 + 3 套 VibeCoding 专题令牌） |
| `styles/styles-catalog.md` | 101 条风格全表（id / 温度 / 名称 / 还原度 / 适用场景） |
| `styles/previews/` | 101 张 480×320 样张，**挑方向先看图，不要读文字** |
| `styles/index.html` | 可筛选看板，浏览器直接打开 |
| `recipes/tokens.css` | 令牌基线 + 22 套配色，直接引入 |
| `recipes/starter.html` | 数据看板起步页（含筛选、宽表横滑、空态、深色） |
| `scripts/qa_geometry.py` | 几何自检：越界 / 重叠 / 真实背景对比度 |
| `scripts/layout_check.js` | SVG 图的 chip 位移与重叠检测 |
| `scripts/preview_shots.sh` | 批量截图：1440 + 390 + 深色，自动量真实页高 |
| `scripts/build_styles.py` | 风格库构建与校验：源数据 → 看板数据 + 全表 |

## 怎么用

**给 agent 的最低要求是三步：**

```
1. 挑方向   → 翻 styles/styles-catalog.md，拿 3 个候选 + 对应样张图给用户选
2. 定三个数 → 圆角 / 间距基数 / 强调色（从 docs/token-sets.md 里挑一套，别临场发明）
3. 交之前   → 1440 / 390 / 深色三张截图自己看完，跑 qa_geometry.py，再交
```

跳开第 1 步，产出必然平庸；跳开第 3 步，前两步白搭。

## 风格库的两个用法

**给用户选方向**：永远带图。`previews/p-<id>.png` 就是为这一步准备的——文字描述「暖色出版物」用户没感觉，看到样张三秒就定了。

**给自己定调**：`styles-source.json` 里每条都有 `dna`（配色 / 字体 / 布局 / 标志元素）、`impl`（纯 HTML 怎么实现）、`font`（字体选型）、`hex`（可直接用的色值）、`fid`（HTML 还原度）。还原度 <70% 的条目已标注降级点——照做，不要假装做出了原版质感。

## 视觉检查方法论（本项目最值钱的部分）

> 页面完成 ≠ HTML 解析通过 ≠ DOM 没溢出 ≠ 控制台干净。
> 完成 = 在真实浏览器里逐屏看着渲染结果，把看到的问题改掉，再截图复验。

- **三遍截图**：桌面 1440 / 手机 390 / 深色模式。手机必须用 390 宽 iframe 包一层再截（headless Chrome 的 `--window-size=390` 不是 390 视口）。
- **几何优先于肉眼**：越界、重叠、对比度用脚本量，`getBoundingClientRect()` 比模型描述可靠。
- **视觉模型只信结构判断**：它能判断「这里挤了 / 断了 / 被裁了」，但它读出的具体文字和数字会错认，不要回填。
- **报「元素看不见」先量 DOM 再改颜色**：多半是 CSS 没解析（常见原因：一个带 `<style>` 的片段被嵌进了外层 `<style>`，整块规则静默失效）。

## 已知边界

- 只管**静态前端视觉产出**：页面、看板、deck、信息图、图表。生产级 Web App、需要后端的系统不在范围内。
- 风格还原度是 HTML/CSS 视角的估计，不是学术测量。
- `qa_geometry.py` 依赖 Pillow；截图脚本依赖本机 Chrome，非 macOS 设环境变量 `CHROME=/path/to/chrome`。

## 出处与授权

令牌基线、前 8 套自有配色、视觉检查方法论与脚手架来自作者自己的项目返工记录，以 MIT 发布（见 `LICENSE`）。本仓库 v2.0 吸收整合了以下开源项目并完整保留原许可与署名（详情见 `ATTRIBUTION.md`）：

- **[Huashu-Design](https://github.com/alchaincyf/huashu-design)**（MIT，© 2026 alchaincyf 花叔·花生）：网页 / PPT / 信息图三区 60 条风格分类与「反 AI slop」「三方向初稿」原则
- **[ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill)**（MIT）：`liquid-glass`、`claymorphism`、`spatial-vision-ui`、`kinetic-typography`、`y2k-chrome-pop`、`e-ink-paper` 等前沿趋势风格
- **[awesome-design-md](https://github.com/VoltAgent/awesome-design-md)**（MIT）：PostHog / Arc / Linear / Raycast / Stripe / YSL 6 套品牌 `DESIGN.md` 设计语言
- **[tweakcn](https://github.com/jnsahaj/tweakcn)**（Apache-2.0）：`mocha-mousse`、`catppuccin-mocha`、`bubblegum-pop`、`retro-arcade` 4 套流行主题配色 Token
- **[Magic UI](https://github.com/magicuidesign/magicui)**（MIT）：`docs/handbook.md` 中 3 个纯 CSS 微动效配方设计灵感
- **[Codrops](https://github.com/codrops)**（MIT）与 VibeCoding 6 站公开设计模式抽象（2026-12）：新增 8 条风格与 3 套配套主题令牌（不含任何第三方截图或商标）
