# 前端设计能力交接手册

> 用途：把一个设计 agent 长期积累的前端 / UI / 视觉设计能力，整理成其他 agent 可直接学习、可直接照做的文档。
> 编写方式：逐条回读实际 skill 与风格库源文件后整理，不含凭记忆补写的内容。
> 版本：2026-12-25 ｜ 覆盖 101 条风格库 + 22 套配色配方 + 视觉检查方法论 + 4 个可跑脚本
>
> 阅读顺序建议：先看第 0–1 节（要不要用这套东西），再照第 10 节的四步落地。第 12 节是文件地图。

---

## 0. 一句话总览

这套能力的核心不是「会写 HTML」，而是四件事的组合：

1. **有风格库**：86 条外部风格 + 15 套自有在用 token，选风格不靠抽签；
2. **有硬约束**：令牌基线、十条铁律、反 AI slop 清单，保证下限；
3. **有视觉检查方法论**：截图 + 几何探测 + vision 分级使用，不靠「DOM 没问题」交差；
4. **有踩坑沉淀**：每类页面的具体坑（遮罩、缓存、移动端视口、CSS 嵌套）都记录了。

缺任何一环，产出都会退化成「AI 默认页」。

---

## 1. 能力地图（先看这张表再干活）

| 你要做的东西 | 能力模块 | 关键动作 |
|---|---|---|
| 任何 HTML 页面（看板、工作台、报表页、落地页） | `design-system` = 本包 `SKILL.md` + `docs/` | **第 −1 步先选风格**，第 0 步先分类，再动手 |
| 高保真原型 / 幻灯片 / 动画 / 信息图 / 宣传片 | `html-visual-design` | 三方向硬门（出 3 版真实初稿给用户选），选定后才执行 |
| 架构图 / 流程图 / 分层图 | `svg-diagrams` | 数据驱动脚本生成 SVG + 2x PNG，几何检测 + vision 终审 |
| 手绘风草图 / 概念图（要能拖进 excalidraw.com 编辑） | `excalidraw` | 写 element JSON，容器绑定文字 |
| 石墨黑 + 荧光绿粒子汇报 | `particle-deck` | 2 秒粒子吸附后完全静止，流程必须节点+箭头 |
| HTML deck / 动画的渲染检查 | `render-qa` | 逐屏截图检查，不看 DOM |
| 现场工单式录入页（静态页面 + 平台侧结构化存储） | `intake-form-design` | 工单建模 + 四层权限 + 附件即解析 |
| 离线查「这个交互浏览器原生怎么写」 | `web-guidance` | 210 篇规范本地检索，纯 stdlib |
| 快速比 2–3 个版式方向 | `sketch` | 一次性 HTML 变体，用完即弃 |
| 个人 / 自用页（可活泼） | `design-system` D 类 + `personal-workbench` | 潮流贴纸 Bento，角色图必须参与 |
| 生成 / 编辑位图素材、把实拍转插画 | `unified-image-generation` | 设计前先把素材做对，别用 CSS 色块糊弄 |
| 创意浏览器实验性 demo | `pretext` | 只在前端原生能力边界内做 |

**不适用**：生产级 Web App、需要后端 / 数据库动态系统的、SEO 站点 —— 这些不属于设计能力范围，别硬套。

> 上表左列是**能力模块名**（来自一套内部 skill，本包把它们的可复用部分抽了出来）。标了「本包」的直接在本仓库；其余模块只保留了结论与规则（见对应章节），原始 skill 未随包分发。
> 想直接用：只读 `SKILL.md` + `docs/token-sets.md` + `recipes/` 三样就够开工；`docs/handbook.md`（本文）是查漏用的。

---

## 2. 风格库：101 条 + 15 套自有 token

### 2.1 位置与数据源（唯一真源）

```
styles/
├── styles-source.json   ← 唯一数据源（改这个）
├── styles.json          ← 同内容（扁平化，给脚本读）
├── data.js              ← 看板数据（由源数据生成，禁手改）
├── styles-catalog.md    ← 101 条全表（由源数据生成，禁手改）
├── previews/p-<id>.png  ← 101 张 480×320 样张，挑方向先看它
├── index.html           ← 可搜索筛选看板（浏览器直接打开）
├── app.js / style.css   ← 看板脚本与样式
└── README.md            ← 分区、字段、生成方式说明
```

**看板**：`styles/index.html` 双击即可打开，支持按分区/温度筛选、看缩略图。也可以启一个本地静态服务后分享链接让用户自己挑。

### 2.2 选风格的三条纪律

1. **先选风格再写代码**。接任何新设计任务，第一动作是翻库挑候选，不是问需求也不是开 IDE。
2. **挑 3 个，不是 1 个也不是 10 个**。每个说清：`风格名 + 为什么最适合这次内容/受众 + 抄哪套 token`。
3. **三个方向不能都落在「米白 + 留白 + 一点点缀」**（这是最典型的失败模式），至少一个大胆款。

**必须带图**：给用户的候选不能只有名字和文字描述，必须配样张（库里已有的直接用 `previews/p-<id>.png`）。批量出图的架构与四条硬规矩见 `docs/handbook.md` 第 2.2 节及 `scripts/preview_shots.sh`。

### 2.3 分区与温度

| 分区 | 条数 | 用途 |
|---|---|---|
| 网页 | 20 | 可点击的站点 / 落地页 / Dashboard 原型 |
| PPT | 20 | 要翻页的 deck / 演示 |
| 信息图 | 20 | 以数据为主角、能脱离交互独立阅读的图 |
| 潮流趋势 | 19 | 2026 前沿与配色（玻璃 / 黏土 / 空间 UI / 复古 / 有机 / 学院 / VibeCoding…） |
| 品牌标杆 | 7 | 知名产品的设计系统（DESIGN.md + 大厂真品高密实用风） |
| 自有（在用） | 15 | 我们真实上线的页面 token |

温度分三档：**大胆 / 中性 / 安静**。判分区按**产出形态**判，不按题材判 —— 别再把信息图往网页区塞。

### 2.4 十五套自有在用 token（可以直接抄）

| id | 名称 | 核心色板 | 用在哪 |
|---|---|---|---|
| `deep-navy-workbench` | 深海蓝 · 数据工作台 | 页眉 `#122842`/`#16324f`，底 `#f4f7fb`，品牌蓝 `#2563eb`（soft `#eaf1fb`），状态 ok `#1b7a43` / warn `#b25e09` / bad `#b42318`，深色底 `#0b0f17` | 任务排期、资源台账、工作台 |
| `dark-data-weekly` | 深色数据周报 | 底 `#0d0f10`，卡 `#181c1f`/`#121618`，线 `#262c30`，文字 `#e8ecef`/`#a9b3bb`/`#8a94a3`，双强调 `#c8ff4d`＋`#5ad1ff`，状态 `#4dd7a0`/`#ffb547`/`#ff6b6b`，圆角 12 | 运营周报 |
| `graphite-acid-particle` | 石墨黑 + 荧光绿 · 粒子汇报 | 石墨黑 `#0c0e0d`、面板 `#151816`、暖白 `#f3f1e8`、荧光青绿 `#b9f65d`/`#74e8a4`、暖橙 `#d3a06f` 只表人工边界 | 方法论 / 汇报 deck |
| `sticker-bento` | 潮流贴纸 Bento | 米色点阵底 `#fff6ea` + 3px 黑描边 + 硬阴影 `5px 5px 0 #1b1426` + 圆角 18–20；色板 `#ff4d6d`/`#ffd23f`/`#3ddc97`/`#7cc0ff`/`#cbbcff` | 个人工作台、自用页（**用户明确说这个风格「非常棒」**） |
| `workflow-light-blue` | 流程作业浅蓝 | 底 `#f5f6f8`，墨 `#0f172a`/`#475569`/`#64748b`，品牌 `#2f6bff`（soft `#eef3ff`），实体分色：实体 A `#1d4ed8` / 实体 B `#6d28d9` | 现场作业录入 |
| `soft-ui-neumorphism` | 新拟物 Soft UI | 暖米白 `#F4EFE7` 一档，凸=左上亮+右下暗双层柔和阴影，凹=反向 inset，大圆角 | 手法级，适合「好按」的控件区 |
| `handbook-illustration` | 手帐插画入页 | 米/奶油纸底 + 手帐圆角卡 + 手写感标注，实拍**先转插画再入页** | 菜谱 / 生活类长页 |
| `glassmorphism-panel` | 玻璃拟态面板 | `rgba(255,255,255,.04–.06)` + 1px `.08` 边 + `backdrop-filter: blur`，暗色优先 | 手法级，只用于氛围层与浮层，**数据表不加模糊** |
| `blue-glass-workbench` | 蓝色玻璃工作台 | 浅冰蓝底 `#eaf1fb` + 白卡 + 唯一主色 `#1756c9`（soft `#edf4ff`），墨 `#142e4d`/`#49627e`，线 `#d6e2f1`，状态 ok `#126b4b` / warn `#875500` / bad `#b42335`；玻璃只做侧栏 `rgba(250,253,255,.92)`+blur(12px)、筛选、浮层 | B 类数据面板/看板，正文实底；只有浅色一档 |
| `light-saas-dashboard` | 浅色蓝灰 SaaS 看板 | 底 `#F4F6F9` + 白卡 1px `#E5E7EB` 描边无阴影，主色 `#2563EB`，墨 `#1F2937` / 次 `#6B7280`，ok `#15803D` / bad `#B91C1C`，圆角 10 | 数据看板 / 周报 / 取数汇报 / 验收统计 |
| `apple-three-column-light` | 三栏浅色 Apple 风 | 底 `#f2f2f7` + 面板 `#fff`，主色 `#0071e3`，墨 `#1d1d1f`，状态红橙黄绿 `#ff3b30`/`#ff9500`/`#ffcc00`/`#34c759`；54px 毛玻璃顶栏 + 272/456/1fr 三栏 | 在途盯办 / SLA 倒计时 / 选一条看详情 |
| `apple-simple-cards` | Apple 风精简卡 | 同 Apple 色系；白卡 12px 圆角 + 极淡阴影 `0 1px 2px rgba(0,0,0,.04)`；低饱和状态块 `#a05a00`/`#1a7a37`/`#c9271c` | 指标卡+表格的台账页、手风琴确认卡 |
| `unified-portal-shell` | 统一门户壳 | 白底 + `#EFF3F4` 分隔；文字 `#0F1419`/`#536471`；品牌 `#1D9BF0`（白底字 `#0E7CBF`）、`#00BA7C`/`#EAB308`/`#F4212E`；圆角 16 | 多页门户 / 文档 / 查询台 |
| `warm-infographic-poster` | 暖色信息图海报 | 米纸底 `#F7F2EA` + 点阵；墨 `#1E2A44`；橄榄 `#5D6B35` / 蓝 `#2F5BEA` / 珊瑚 `#E46F5E` / 琥珀 `#E9A825`；1920×1080 固定画布 | 固定画布海报 / 汇报封面 |
| `dark-tech-teaching-3d` | 深色科技 3D 教学页 | 近黑 `#0b0f14` + 面板 `#111823` + 线 `#1f2a37`；字 `#e6edf3`/`#8b98a9`；琥珀 `#f2b23e` + 亮蓝 `#4ea1ff` | 3D 教学页 / 大屏演示 |

**分工提醒**：Soft UI 让后台「好按」，玻璃拟态让后台「好看」，同屏别互相抢戏。

### 2.5 往库里加新风格（持续积累）

改 `styles-source.json` 的 `styles[]` → `python3 scripts/build_styles.py --check` → `python3 scripts/build_styles.py`（重生成 `data.js` 与 `styles-catalog.md`）→ 补一张 `previews/p-<id>.png` 样张 → `python3 scripts/qa_geometry.py`（必须 0 硬错误）→ 浏览器打开 `styles/index.html` 复查。

- 还原度 <70% 或靠生图的**必须写降级点**，否则构建直接报错；
- 纯 HTML 做不出的进 `excluded[]`；
- 实际用过的进 `sec:"自有"`，并补「已落地记录」。
- **别只写进会话**，会话结束等于没学。

---

## 3. 视觉硬底线（跨风格通用，任何温度都不豁免）

### 3.1 十条铁律

1. 沿用原版搭配：已有页面的底色/主色/字体/圆角不为新鲜感换；新配色只做试验皮肤，改基色先出对比截图 + 理由 + 用户拍板。
2. 点缀色全页 1–3 处。
3. 层级靠**字号和留白**，不靠加框/阴影/渐变。
4. 文字必须是真文字（HTML/CSS），不做字图。
5. 动效是反馈：交互反馈 ≤300ms（开 250 / 关 150，**关比开快**），内容进场可到 400–500ms 且只播一次；只动 `transform/opacity/filter`；**必写 `prefers-reduced-motion`**。
6. 先查自己的库，外部参考只取思路与 token，不引整个组件库。
7. 总览页克制：只放直观信息，详情进子页或折叠。
8. 一次只改一类变量（参数与结构分开）。
9. 改生成器，不手改生成物。
10. **三遍检查**：手机 390 / 桌面 1440 / 深色模式，截图亲眼看；交互页真点。

### 3.2 令牌基线（动手前先定三个数：圆角、间距基数、强调色）

```
字体  "Geist","Manrope",-apple-system,BlinkMacSystemFont,"Segoe UI",
      "PingFang SC","Hiragino Sans GB","Microsoft YaHei","Noto Sans SC",
      system-ui,sans-serif
      ⛔ 禁 Inter/Roboto/Arial 单用｜⛔ 禁斜体强调｜字重 ≤700
      中文行高 1.6–1.75｜monospace 只给代码 / ID / 计时
间距  只用 4 / 8 / 12 / 16 / 24 / 32 / 40 / 48 / 64
圆角  ≤4 档：8 / 12 / 16 / 24（胶囊 999）；内层 = 外层 − 内边距
阴影  亮底：带背景色相的 rgba(墨色,.05–.12)
      暗底：黑阴影 + inset 0 1px 0 rgba(255,255,255,.035)
颜色  三层：品牌强调色 1 个 / 状态色 3–4 个语义固定 / 中性灰阶 6–8 档（冷暖不混）
      一个颜色维度只编码一件事：状态用色，分类就用中性标签｜数据区不用渐变
```

深色皮肤必须单独给一档：次要灰字白底至少 `#667085`，深底 `#8a94a3` 起，低于此截图会被判对比度不足。

### 3.3 反 AI slop（这篇最值得别的 agent 学）

**slop = 训练语料里的「视觉最大公约数」**，不是因为丑，而是因为**不携带任何品牌信息**。用户要的是「他的东西被认出来」，AI 默认产出 = 所有品牌平均 = 谁都不像。

| 避免 | 为什么 | 唯一能合法破例的理由 |
|---|---|---|
| 激进紫渐变 | 「科技感」万能公式，每个 SaaS 落地页都有 | 品牌本身用紫渐变 |
| Emoji 当图标 | 「不够专业就用 emoji 凑」的病 | 品牌本身用（Notion 式）或受众是儿童 |
| 圆角卡 + 左彩 border | 2020–2024 烂大街组合，已成视觉噪音 | 用户明确要求或品牌 spec 保留 |
| SVG 手画人脸/场景 | 五官必错位、比例必诡异 | 几乎没有 → 用真图或诚实 placeholder |
| CSS 剪影代替真实产品图 | 任何实体产品都长一样，识别度归零 | 先找官方图 → 再生图 → 最后才 placeholder |
| **GitHub-dark 偷懒解**：均匀深蓝 `#0D1117` + 通用青紫霓虹 glow | 这一**种组合**是烂大街复制 | 开发者工具且品牌本来就走这方向 |

⚠️ **别把整片暗色大胆派一起误杀**：要禁的只是「均匀深蓝底 + 通用霓虹 glow」这一种偷懒解。电影级戏剧光影、暖色赛博（橙/青而非冷蓝）、暗场运动诗学都是**有作者意图的暗色**，恰恰是对抗「千篇一律极简」的解药。

**正向做什么**：
- `text-wrap: pretty` / CSS Grid / `oklch()` —— 排印细节是 AI 分不清的「品味税」；
- 不凭空发明新颜色，所有临场发明的色都会稀释识别度；
- 配图优先真图或 AI 生成，HTML 截图只在精确数据表格时用；
- 文案用「」不用 `""`（中文排印规范）；
- **一个细节做到 120%，其他 80%**：品味 = 在合适的地方足够精致，不是均匀用力。
- **不要填充**：没用的数字、每标题配 icon、每个背景都渐变，都是 slop。空白是设计问题，用构图解决，不是编造内容。

---

## 4. 页面分型（先分类，再定手法）

| 类型 | 典型页面 | 手法 |
|---|---|---|
| **A 营销/落地页** | 产品官网 hero、发布页 | 大字、大留白、一处点缀 |
| **B 数据面板/工具页** | 数据看板、待办中台、物资台账 | **信息密度优先**；不做浮空导航 / 滚动渐现 / 大留白 / 背景纹理；数字 `tabular-nums` |
| **C 内容长页** | 报告、攻略、菜谱 | 单列、卡片化、目录吸顶 |
| **D 个人自用页** | 角色化个人工作台 | 可活泼/时尚/像素风，**必须有角色图参与**；背景纹理、硬阴影、像素字体放开；优先「潮流贴纸 Bento」 |

**A 与 B 的美学相反，别混用。** D 类放开的只是视觉，搜索/筛选/跳转/深色/390 适配等功能与检查要求照旧。

### 4.1 B 类面板的固定做法（最常做）

- **KPI 数字卡兼作筛选器**，带参照百分比；0 条的状态按钮直接隐藏，不留死按钮。
- **判读列放第 2 列**（如「处理状态」「类型性质」）。1440 下 12 列表也会横向滚动，放末尾等于没放。
- 宽表（≥5 列）包 `.scroll{overflow-x:auto}`，页头加一行**只在窄屏显示**的提示，否则用户看到被切的表还不知道能滑。
- **筛选 + 下载**固定套路：每条列表页签顶部一条 `.filters`（`<label><span>名</span><select data-组="键">`，窄屏两列、select ≥44px 高），末尾「清空」+ 主色「下载筛选结果（n 个）」，0 命中时禁用并写空态原因。**导出作用于整个筛选结果，不是当前页**，按钮上标数量。
- 每个页签一个**独立筛选状态对象**；change 后整页重渲并把焦点还给同一个 select。
- 相关实体互跳：跳转前清空目标页筛选再只设一个键，否则带着旧条件跳过去显示 0 条。
- 数字：`tabular-nums`、统一小数位、千分位、**符号不只靠颜色**、关键数字给参照。
- **跨维度可用量不得相加**（同一批资源只能在其所属范围内使用），无法确定时显示「待定」，不要汇总出一个看起来「够」的数。

### 4.2 状态完整性（每条都要有）

正常 / 加载 / 空 / 错误 / 过期 / 无权限 / 0 命中。空态要写**原因 + 数据截止时间**，并按角色写不同文案（内部「还没有符合条件的记录」；现场「你还没有提交过，提交后会显示在这里」）。

### 4.3 工单式录入页（静态页面 + 平台侧结构化存储）

适用：多人分散填报、每单结构一致、要附件留档、要按人/时间统计、几百到几千单。
不适用：需审批流 / 多人并发编辑同一行 / 一次性收集（用在线表格更快）。

四个核心决定：
1. **一条记录 = 一张工单**，明细放 `items[]` 数组字段 —— 批次天然是幂等单位。
2. **字段分三层**：填报事实 / 后续补录 / 系统审计。三层不同角色写，页面用不同卡片呈现，**绝不混在一张表单**。
3. **权限分两层**：页面可见性（能不能打开）+ 数据角色范围 scope（打开后能看多少）。只做前者 = 把全量历史摊给外部协作方。
4. **状态软删除**：`state: active/void`，作废可逆。后端本来不给删除时，把「作废」做成一等公民比假装能删安全。

表单七个交互模式（每条都有原因）：分段器而非下拉 / 多选 chips + 独立数量步进器 / 合计实时汇总 + 手机吸底 CTA / 日期控件 + 今天·昨天·前天快捷键 / 填表人可选默认提交人（只放行账号形态，中文名直接拦）/ **附件即解析**（选完当场读出行数，显示命中了哪张表、多少行）/ 提交前对账 + 8 秒内二次确认。

附件策略要点：只收一种文件类型 + 给「下载标准模板」；浏览器内用 `DecompressionStream('deflate-raw')` + `DOMParser` 解析 xlsx（约 150 行，350 行表 <1s）；**空模板用「关键列是否有值」判断，不要用「有没有数据行」**（模板常预置几百行占位）；文件指纹 `SHA-256` 防重，**本地 hash 必须存独立字段**，不要拿它跟平台返回的 `checksum` 比（计算方式不保证一致，比了永远判不等 = 防重等于没做）。

`scope:self` 的坑：按 `create_uid` 算，A 代 B 提交的单，B 在自己页面看不到 —— 代录要么不做，要么必须本人账号提交。

### 4.4 deck / 幻灯片

- 固定 16:9 画布 + 视口缩放；每页独立 `<section>`。
- **多文件 + 概览墙是默认形态**（每页独立 HTML + `deck_index.html` 拼接器），不要默认单文件绕过概览墙（13 页 deck 实测踩过）。
- ≥5 页必须先做 **2 页 showcase 定 grammar 再批量**，跳过 = 方向错返工 N 次。
- 单页内容**绝不自带页码/进度标记**，页码由外壳统一承载（踩过「02/03」+「6/16」双页码打架）。
- 导出链：HTML deck → **自动**出 PDF（不问）→ **询问**才出可编辑 PPTX；绝不为迁就 html2pptx 约束而降级 HTML 设计。
- 数据类汇报：先分源再算总数，标注批次 / 数量 / 次·件口径；「已实现/已接入」与「预计/目标」严格区分，不发明时间节省或错误率数字。

### 4.5 个人页（D 类，贴纸 Bento）

米色点阵底 + 3px 黑描边 + 硬阴影 + 大圆角 + 四色 KPI。角色的做法是硬门槛：**头部必须越出卡片上沿，容器禁 `overflow:hidden`**（被用户纠正过「角色的头被切掉了」）；做法是 `.hello{padding-top:64px}` 留空 + 角色绝对定位 `bottom:0` + 卡片底部用 `::after` 3px 黑条盖住腰部切口。中文一律系统无衬线，像素字只给数字/编号/英文小标签。Bento 栅格按页面数分配列宽（1–4），逐行装箱、行尾吃满，不留空。

### 4.6 图谱/信息图

- 用户说「做架构图」默认出**分层架构图**（交互 → 触发 → 编排 → 执行 → 系统与数据），按职责切层不按人切，每层只回答一个问题。
- 每层 2–5 张卡，正文写**真实规则和数字**，不写空话；同层卡片等宽等高、**正文行数相同**。
- 层间只画「传什么」：左实线向下（请求/写入）、右虚线向上（回执/回读），各带一句标签；不画卡到卡乱线。
- 人工闸门用强调色胶囊挂卡片**右下角**（右上会和 chip 抢位），底部再放说明框逐条写规则。不要横穿画布的通栏胶囊 —— 必被箭头穿过。
- **流程图只交完整 SVG**，不交 Mermaid / ASCII / HTML 混排。
- 信息图要脱离交互独立可读；数据图必须能「遮住说明文字，只看节点和连线仍读出流程」。

---

## 5. 动效体系

### 5.1 通用

- 动效必须解释**结构 / 连续性 / 状态变化**，否则删掉。
- 交互反馈 ≤300ms，**关闭比打开快**（开 250 / 关 150）；内容进场 400–500ms 且只播一次。
- 只动 `transform / opacity / filter`；必写 `prefers-reduced-motion`。
- 慢速惯性 + 错峰揭示；禁装饰性弹跳与快速循环。
- 一次 well-orchestrated 的页面进入 > 散落的微交互。
- 环境粒子必须留在背景层，**不能变成第二信息层**；标题/图表/标签/控件周围建**粒子安全区**（仅降全局透明度不够）。
- 功能性图示必须静止可读，不能只靠动画传达方向。

### 5.2 粒子汇报（石墨黑 + 荧光绿）契约

每一屏定义与内容语义对应的目标形态 → 进入后启动切换 → 时长固定 2000ms → `easeOutQuart`（`1-(1-t)^4`）→ 2 秒后精确吸附、速度清零、`raf = 0` 完全静止 → 下次翻页才重启 → 后台暂停、恢复只续剩余时间（不能重新计时）。

性能红线：禁每粒子 `save/translate/rotate/restore`、禁 per-particle `shadowBlur`、禁全画布 CSS `drop-shadow`、静止后禁持续重绘。约 260 粒子（低配 190，减动 140），按 `hardwareConcurrency`/`deviceMemory` 适配。检查目标：动画期间 ≥55 FPS、p95 帧耗时 ≤20ms、停止后 `raf = 0`。

### 5.3 3 个纯 CSS 时尚微动效配方（参考 `magicuidesign/magicui`，MIT）

以下 3 个纯 CSS 动效均不依赖外部 JS 动效库，且必须与 `@media (prefers-reduced-motion: reduce)` 联动降级：

1. **流光描边卡（Border Beam）**：用双层背景 `background: linear-gradient(var(--card), var(--card)) padding-box, conic-gradient(from var(--angle), transparent 72%, var(--brand) 90%, transparent) border-box` 配合 `1px solid transparent` 与 `@property --angle` 慢速旋转（`6s linear infinite`），仅用于全页 1 张核心聚焦卡。
2. **扫光 CTA 按钮（Shimmer Button）**：按钮内 `::after` 放一条倾斜高光带 `linear-gradient(110deg, transparent 35%, rgba(255,255,255,.35) 50%, transparent 65%)`，仅在 `:hover` 时 `translateX(-120%) → translateX(120%)` 一次性扫过（`450ms ease-out`），不无限循环抢视觉焦点。
3. **Bento 悬浮微抬（Bento Lift Card）**：卡片交互态仅做 `transform: translateY(-4px)` + 描边提亮（`220ms cubic-bezier(.22,1,.36,1)`），禁用全卡缩放或重阴影重绘。

---

## 6. 技术执行层：模型权重里的前端写法大量已过时

写前端代码前先自查这几条——**它们是「为什么我的页面看起来像 2019 年的」的常见根因**：

| 别再用 | 现在这么写 |
|---|---|
| 手搓焦点陷阱做弹窗 | 原生 `<dialog>` + `showModal()`；轻关闭用 `closedby="any"`（未支持的浏览器退化为 `dialog.addEventListener('click', e => e.target === dialog && dialog.close())`） |
| JS 监听 `scroll` 做吸顶 | `position: sticky` |
| 给 `<body>` 加 `overflow:hidden` 锁背景滚动 | 遮罩外层加 `overscroll-behavior: contain`；`dialog::backdrop` 本身就是 inert |
| 手写 `z-index: 99999` 抢层级 | 先把层级压成 3–4 档常量；浮层走原生 `<dialog>` / `popover` 的顶层（top layer） |
| JS 测宽做响应式 | 容器查询 `@container` + `cqi` 单位 |
| 用 JS 判「父元素有没有子元素」调样式 | `:has()` |
| 动画前用 JS 加一次 reflow 触发 | `@starting-style` 写进场初态 |
| 给大列表挂滚动监听做懒渲染 | `content-visibility: auto` + `contain-intrinsic-size` |
| 手算换行位置 | `text-wrap: balance`（标题）/ `pretty`（正文） |
| 表单里塞一堆 hint 用 JS 校验 | `:user-invalid` / `:user-valid` + `field-sizing: content` |
| 用 `prefers-reduced-motion` 媒体查询包一大坨 | 只在 `transition/animation` 上关掉即可，别把整页动效逻辑删了 |
| 滚动条出现导致布局跳动 | `scrollbar-gutter: stable` |

规则：

- **非 Baseline widely 的特性必须写降级方案**（`closedby`、锚点定位、滚动驱动动画、`@container scroll-state`）。判断标准：真机旧浏览器上功能还在不在，而不是「我的 Chrome 支持」。
- `:root` 和 `@starting-style` 必须写在顶层，不能被作用域包住。
- 动手前想查完整规范：找一份离线 Web 规范库（本包**不捆绑**，因为它是一套独立检索工具）。查不到就按上表的写法 + MDN 降级；**不要凭记忆写已废弃的 API**。
- 规范库管「浏览器原生怎么写」，本包管「视觉与检查」；**冲突时设计令牌优先**（降级不能违反「只动 transform/opacity、必写 reduced-motion」）。

---

## 7. 视觉检查方法论（这套东西最值钱，最该被学走）

### 7.1 核心判据

> **页面完成 ≠ HTML 解析通过 ≠ DOM 没溢出 ≠ 控制台干净。**
> 完成 = 在真实浏览器里**逐屏看着渲染结果**，把看到的问题改掉，再截图复验。

### 7.2 三遍截图

```bash
# 桌面
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
  --headless=new --hide-scrollbars --window-size=1440,1400 \
  --screenshot=out.png file:///abs/path.html

# 手机 390：必须用 390 宽 iframe 包一层再截（直接 --window-size=390 不是 390 视口）
# 深色：CDP Emulation.setEmulatedMedia 覆写 prefers-color-scheme
#       （--force-dark-mode 是整个浏览器强制反色，看到的不是页面自己的暗色皮肤）
# 长页：先量真实页高（iframe 里读 contentDocument.documentElement.scrollHeight），
#       再按该高度截；高度不够会把页尾裁掉
```

移动端视口修正：headless Chrome 下 `--window-size=390,844` 设的是物理窗口，CSS 视口可能更宽，`margin:auto` 居中的内容会被截掉。媒体查询里改用显式宽度：

```css
@media (max-width: 640px) {
  .shell { width: 358px; max-width: calc(100vw - 32px);
           margin-left: 16px; margin-right: 16px; }
}
```

### 7.3 几何探测（比 vision 可靠）

固定尺寸产物（样张、deck 变体、模板卡）出图前先跑几何探测：元素越界、块间纵向重叠、文字对比度按**该块区域的中位像素色**算（不是按 body 背景）。现成实现：`scripts/qa_geometry.py`、`scripts/layout_check.js`。

量列宽 / 溢出用 `--dump-dom` 打印 `scrollWidth/clientWidth` 和每个 `th` 宽度，比 vision 描述可靠。

### 7.4 vision 的正确用法与边界

**只信它的结构判断**（溢出、列挤压、对齐、裁切、空块、重叠）；**它读出的具体文字和数字会错认**，不要把它转述的文字回填到页面或汇报里。

**vision 报「某元素缺失 / 和背景同色看不见」时，先量 DOM 再改视觉**：
1. `getBoundingClientRect()` —— 到底布局出来没有；
2. `getComputedStyle(el,'::before').content === 'none'` —— CSS 是否压根没解析。

实测案例：顶部彩色渐变带整块看不见，实际是**修饰 CSS 片段带了自己的 `<style>` 又被嵌进外层 `<style>`**，整块规则静默失效。按「颜色选错」去改会一直在错的方向返工 —— **罪魁是 DOM/CSS，不是审美**。

评审要用严格口吻：「以资深信息设计师视角严格挑错：对齐、留白、层次、字号、对比度、语义与间距、徽标位置、图例对齐、重叠/溢出；可发布请明确说『可发布』，否则列阻断项」。只问「有没有溢出」会放过设计问题。

**失败处理**：同一个检查失败 2 次就停。保留截图，用 DOM 几何 / 交互 / 溢出 / 控制台补充验证，并**明确说明是外部阻塞**，不要把截图失败当设计缺陷。

### 7.5 交互检查（免装 playwright）

iframe 包页面 + 脚本依次点筛选并把结果写进 `<pre>`，`--dump-dom` 读出。异步脚本要写入 `window.__out` 再轮询（直接 await 会超时），并用独立 browser session 避免被其他标签页抢走。

禁用文件名的规矩：回归脚本禁 `test_*` / `tmp_*`，一律 `regress_*.py`。

---

## 8. 提交与发布

- **命名**：`Landing Page.html`、`iOS Onboarding v2.html`；大改前 copy 旧版留底。
- **位置**：放项目目录，不要散落到下载目录。
- **上线必备**：`title`、`viewport`、`lang`、`favicon`、`description`、深色模式、**数据截止时间 + 来源**。
- **发布到静态托管**：同一 slug 发新版本；改版必须复用同一 ID；发完拉回线上版本做**逐字节回读**核对。
- 发布目录要 **exclude 附件 / 截图 / JSON**，否则测试文件会被一起公开；发布后确认只有入口 html。
- 发布前先拉线上版本比 `sha256`：差异不是自己改的 = 有人在并发改，**停下来问**，别把别人半成品一起上线。
- 验证发布成功看**静态资源返回 200 + 版本号**，不要只看首页是否打不开；首页 302 跳登录很可能是权限而不是失败。
- **已上线工具页加功能**（筛选、下载、新页签）：用户说「设计并优化上线」就自己定方案、做完检查直接发布，回报做了什么和怎么验的，不要再回来问方案。
- **新视觉方向 / 大改版**：先出预览（预览 = 图片，3 个差异化方向的真实 HTML + 真实数据，拼成 `preview-*.jpg` 自己过一遍），**停下等用户选**，选定前不接功能、不发布。

---

## 9. 可迁移的坑清单（换项目也会踩）

| 坑 | 现象 | 正解 |
|---|---|---|
| `hidden` 被覆盖 | 遮罩开局就盖满首屏，截图像「只剩顶栏 + 大片空白」 | 自带 `display:flex/grid/block` 的浮层一律加 `[hidden]{display:none!important}` |
| 浏览器缓存静态资源 | 改了 `data.js` / `view_*.js` 看不到变化，误判成修改未生效 | 用 `?t=<ts>` 破缓存再验证；测试页用固定占位 `?t=__TS__` 再替换，别用宽的 `sed s/t=[0-9]*/…/` |
| 嵌套 `<style>` | 某一块样式整块静默失效，vision 只说「一片白」 | 检查是不是把带 `<style>` 的 CSS 片段嵌进了外层 `<style>` |
| 中文窄屏拆行 | 人名、日期被拆成两行 | 人名/单号包 `.nw{white-space:nowrap}`，正文加 `text-wrap:pretty` |
| 窄屏 tab 半截 | 末端 tab 只露一半，看着像排版坏了 | 可横滑 tab 条加右侧 `mask-image` 渐隐 |
| 长页截图裁尾 | vision 报「底部裁切」 | 先按真实页高加高重截，**不要直接改文案** |
| 事件委托 + innerHTML | 重渲染后点击失效，用户说「点了没反应」 | 按钮事件绑在实际节点上，别靠容器委托 |
| 重置按钮被 chip 事件抢先 | 点清空后列表 0 条 | 判断前置（`#reset` 先判），或让重置独立于 chip 事件 |
| 双 CTA 抢注意力 | 桌面端出现两个主按钮 | 手机用吸底 CTA，桌面用卡内按钮，二选一 |
| 深色下徽章对比不足 | 深底深字看不见 | 色值按深色皮肤单独给一档，别复用亮底值 |
| 动效中截图判缺陷 | headless 截图抓到半透明中间帧 | 用 seek / 终态模式截图；反过来，用户说转场不自然时**密集采样录屏**（每 0.15–0.25s） |
| 滚动渐现导致截图空白 | 全页截图大片空白 | 去掉 `opacity:0` 初态，改 transform-only 入场；或加截图模式类名 |
| 深色截图全是反色 | 深色下颜色不对、图标发虚 | 用 CDP `Emulation.setEmulatedMedia` 覆写 `prefers-color-scheme`，别用 `--force-dark-mode` |
| PIL 拼图中文标题 | 字体打不开 | 用 `/System/Library/Fonts/Hiragino Sans GB.ttc`（PingFang.ttc 在私有目录打不开） |
| 回写 SVG 时被注入标签 | 文件里冒出 `<title>🐴 </title>` 之类的字符 | 回写前 `re.sub(r'<title>.*?</title>\n?','',svg)`。某些托管平台 / CDN 会往 `<title>` 前注入字符，不是你的 bug |

---

## 10. 给其他 agent 的落地建议（照这个顺序做）

### 第 0 步：开工前查两样东西

1. **查风格库**：打开 `styles/index.html` 或 `styles/styles-catalog.md`，挑 3 个候选并说理由（**必须配样张图** `styles/previews/p-<id>.png`）。
2. **查原生写法**：过一遍第 6 节那张表，确认没有在用过时 API。

### 第 1 步：定三个数

圆角、间距基数、强调色。写下来再动 CSS。

### 第 2 步：写代码

- 先数据驱动，再渲染：内容全部放数据对象，改版只改数据重跑，**禁止手写 rect 一个个挪**。
- 单文件写入 ≤8KB，超了拆成 write + patch。
- 大改先备份。

### 第 3 步：三遍截图检查

1440 / 390（iframe）/ 深色，自己看像素；复杂页面先出预览给用户。

### 第 4 步：反哺

新学到的风格进 `styles/styles-source.json`（跑 `scripts/build_styles.py` 重生成）；新踩的坑进第 9 节坑清单。**留在会话里等于没学。**

### 最小可用起步模板

```html
<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>页面标题</title><meta name="description" content="一句话说明">
<style>
:root{
  --ink:#0f172a; --ink-2:#475569; --muted:#667085; --line:#e8ebf0;
  --bg:#f5f6f8; --card:#fff; --brand:#2f6bff; --brand-soft:#eef3ff;
  --ok:#0e9f6e; --warn:#b25e09; --bad:#dc2626;
  --r:16px; --sp:8px;
  --font:"Geist","Manrope",-apple-system,BlinkMacSystemFont,"Segoe UI",
         "PingFang SC","Hiragino Sans GB","Microsoft YaHei","Noto Sans SC",
         system-ui,sans-serif;
}
*{box-sizing:border-box}
html,body{margin:0}
body{background:var(--bg);color:var(--ink);font-family:var(--font);
     line-height:1.7;-webkit-font-smoothing:antialiased;text-wrap:pretty}
.num{font-variant-numeric:tabular-nums}
.nw{white-space:nowrap}
.scroll{overflow-x:auto}
[hidden]{display:none!important}
@media (max-width:640px){ .shell{width:358px;max-width:calc(100vw - 32px);
  margin-left:16px;margin-right:16px} }
@media (prefers-reduced-motion:reduce){ *{animation:none!important;transition:none!important} }
@media (prefers-color-scheme:dark){
  :root{--ink:#e8ecef;--ink-2:#a9b3bb;--muted:#8a94a3;--line:#262c30;
        --bg:#0b0f17;--card:#151a22;--brand:#4b83fb;--brand-soft:#16233a}
}
</style></head><body><div class="shell">…</div></body></html>
```

---

## 11. 附录 A：早期 68 条风格全表（未随库更新，最新全表见 `styles/styles-catalog.md`）

### 网页（20）

| 温度 | 中文名 | 英文 | 还原度 |
|---|---|---|---|
| 大胆 | 媒体级粗野主义 | Editorial Brutalism | 98% |
| 大胆 | 新粗野主义撞色信息流 | Neo-Brutalism | 95% |
| 大胆 | 孟菲斯复古拼贴最大化 | Memphis Maximalism | 72% |
| 大胆 | 糖果色凸起立体按钮游戏化 | Friendly Geometric Candy | 85% |
| 大胆 | 纯 CSS 几何插画 + 响应式变形彩蛋 | Pure-CSS Art | 80% |
| 大胆 | 巨型字黑白高对比时装大字报 | Bold Big-Type Editorial | 88% |
| 大胆 | 复古未来太空图录 | Cosmic Retro-Futurism | 75% |
| 大胆 | 电影感声波可视化 | Cinematic Sound-Viz Dark | 72% |
| 大胆 | 像素游戏横版叙事 | Pixel-Game Side-Scroller | 70% |
| 中性 | 包豪斯几何标志 + 扁平插画系统 | Bauhaus Geometric | 90% |
| 中性 | 暗色双色侧栏开发者作品集 | Dark Editorial | 96% |
| 中性 | 暖色出版物 | Warm Editorial | 97% |
| 中性 | Linear 暗色发光 + Bento 网格 | Glassmorphism Bento | 85% |
| 中性 | 斜切流体渐变带 | Angled Fluid Gradient | 92% |
| 中性 | 实用主义彩虹分类文档 | Utility-First Colorful Docs | 98% |
| 中性 | 终端核软未来 | Terminal-Core Soft-Futurism | 80% |
| 安静 | 功能主义网格社区 | Functional Brutalism | 98% |
| 安静 | 深色画廊裱框 | Gallery Dark | 75% |
| 安静 | Swiss 极致黑白 | Swiss Monochrome | 98% |
| 安静 | 日式留白白盒画廊 | Kenya Hara White Gallery | 80% |

### PPT（20）

| 温度 | 中文名 | 英文 | 还原度 |
|---|---|---|---|
| 大胆 | 新瑞士大字报 | Neo-Swiss Billboard Editorial | 98% |
| 大胆 | 黑底巨型数字剧场 | Black Big-Number Stage | 97% |
| 大胆 | 高饱和单色品牌撞色海报 | Mono-Brand Type-as-Hero | 96% |
| 大胆 | 全幅渐变宣言版式 | Full-Bleed Gradient Manifesto | 82% |
| 大胆 | CS50 单概念糖果舞台 | Candy-Color Lecture Stage | 94% |
| 大胆 | 玩味手绘极简 | Playful Maximalist Editorial（Collins 式） | 75% |
| 大胆 | 不羁玩梗流行版 | Irreverent Pop（Reddit 式） | 80% |
| 大胆 | Y2K 膨胀大字 | Maximalist 3D-Type（Wrapped 式） | 78% |
| 中性 | Bento 便当格模块网格 | Bento Grid | 95% |
| 中性 | Neo-Swiss 暗色终端美学 | Dark Hairline Terminal | 94% |
| 中性 | 双字体咨询版 | Two-Font Consulting（Bower 式） | 90% |
| 中性 | 图谱箭头企业版 | Diagram-Driven Isotype | 88% |
| 中性 | 单图母图概念图解 | Diagrammatic Minimalism | 95% |
| 中性 | Sparkline 叙事波形 | Narrative Sparkline（Duarte 式） | 91% |
| 安静 | 断言-证据 | Tufte 信息设计 | 93% |
| 安静 | 瑞士机构极简 | Institutional Swiss Minimal | 96% |
| 安静 | 杂志编辑长文流 | Editorial Longform | 95% |
| 安静 | 人文圆角卡片 | Humanist Rounded Cards（Khan 式） | 80% |
| 安静 | 研报密集图表 | Dense Research Report（Meeker 式） | 92% |
| 安静 | 纯文字宣言备忘录 | All-Text Manifesto（Netflix/Amazon 式） | 97% |

### 信息图（20）

| 温度 | 中文名 | 英文 | 还原度 |
|---|---|---|---|
| 大胆 | 个人数据印刷年报 | Personal Annual Report | 94% |
| 大胆 | 解释性图解 | Explanation Graphics | 76% |
| 大胆 | 巨幅剖面手绘 | Cross-Section Epic | 55% |
| 大胆 | 杂志撞色数据页 | Magazine Pop Data | 90% |
| 大胆 | ISOTYPE 图形统计 | Arntz | 88% |
| 大胆 | 数据人文主义手绘图谱 | Data Humanism | 80% |
| 大胆 | 滚动叙事数据长卷 | Scrollytelling | 85% |
| 大胆 | 地图即主角 | Cartographic Lead | 65% |
| 中性 | 数据新闻图表规范 | Newsroom Chart System | 96% |
| 中性 | 计算式数据肖像 | Computational Portrait | 78% |
| 中性 | 美丽信息 | Beautiful Information | 90% |
| 中性 | 学术开放数据 | Open Research Data | 94% |
| 中性 | 东方思辨科技图 | Speculative Tech Diagram | 84% |
| 中性 | 系统图标化图解 | Pictogram System | 92% |
| 安静 | Tufte 小倍数矩阵 | Small Multiples | 95% |
| 安静 | 拓扑简化路网图 | Topological Transit Map | 86% |
| 安静 | 白之留白信息图 | Ma & Emptiness | 82% |
| 安静 | 书籍级信息排印 | Bookcraft Data | 80% |
| 安静 | 科学期刊图版 | Scientific Figure Plate | 96% |
| 安静 | 瑞士网格年报 | Swiss Grid Report | 97% |

> 还原度 <70% 的（孟菲斯做旧纹理、剖面手绘、地图即主角等）**必须标注降级点**，不许假装做出原版质感。

---

## 12. 附录 B：仓库文件地图

| 内容 | 路径 |
|---|---|
| 给 agent 的执行清单（先读这个） | `SKILL.md` |
| 本手册 | `docs/handbook.md` |
| 22 套配色配方 | `docs/token-sets.md` |
| 101 条风格全表 | `styles/styles-catalog.md` |
| 风格源数据（改这个） | `styles/styles-source.json` |
| 风格样张（101 张 480×320） | `styles/previews/p-<id>.png` |
| 可筛选看板 | `styles/index.html` |
| 令牌基线 + 22 套配色（CSS） | `recipes/tokens.css` |
| 数据看板起步页（可跑） | `recipes/starter.html` |
| 几何探测 | `scripts/qa_geometry.py` |
| SVG 图 chip 位移 / 重叠检测 | `scripts/layout_check.js` |
| 批量截图（1440 / 390 / 深色） | `scripts/preview_shots.sh` |
| 风格库构建（源数据 → 看板数据 + 全表） | `scripts/build_styles.py` |
| 出处与许可 | `ATTRIBUTION.md`、`LICENSE` |

## 13. 一句话总结给学习者

> 这套能力的差别不在「会写多少 CSS」，而在三件事：
> **开工前先去风格库里挑 3 个并带图给用户看**；
> **写的时候守住令牌基线和反 slop 清单**；
> **交之前用真实浏览器逐屏看像素、量几何，不信 DOM 和 console**。
> 做不到第三条，前两条都是白搭。
