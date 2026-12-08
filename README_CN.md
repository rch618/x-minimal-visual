# 极简钩子标题图与长文全篇制版室 · X Minimal Visual

> **X 长文极简与电影感视觉引擎（`v11.0` 正式 AI 插件 & 通用 Skill 双形态版 · 36 大流派 × 27 套色盘 × 5 种高转化封面版式 × 12 大满幅无字宽银幕 × 同色盘 `4×` 矢量信息框图）** — 基于对 **30 篇英文区万级~17.8万收藏爆款 X 长文**的实证拆解与多轮跨界日常选题盲测严选打造，支持**默认全自动智能匹配 + 01~36 编号/中文名直选 + 锁定个人招牌风格池**三档交互，一键搞定**100% 满幅无安全区无字宽银幕封面（`--wordless`）**、**4× 真字库钩子封面**、**Anthropic 风左字右流程线框封面（`workflow-split`）**、**Amir 风左字右倾斜作品墙封面（`showcase-wall`）**，以及**全篇同色盘零变形的正文信息框图与插画套装（`--article-pack`）**。

<p align="left">
  <a href="./README.md">English</a> · <strong>简体中文</strong>
</p>

[![Version: 11.0.0](https://img.shields.io/badge/Version-v11.0.0-111215.svg)](https://github.com/rch618/x-minimal-visual/releases/latest)
[![License: AGPL v3](https://img.shields.io/badge/License-AGPL%20v3-1E40AF.svg)](./LICENSE)
[![Styles & Palettes: 36 × 27](https://img.shields.io/badge/Matrix-36%20%E5%A4%A7%E6%B5%81%E6%B4%BE%20%C3%97%2027%20%E5%A5%97%E8%89%B2%E7%9B%98-1D4ED8.svg)](#核心特性v110-旗舰插件版)
[![Agents: Codex · Antigravity · Claude Code · Cursor](https://img.shields.io/badge/Agents-Codex%20%7C%20Antigravity%20%7C%20Claude%20Code%20%7C%20Cursor-16201D.svg)](#快速安装)

纯 AI 生图写中文字体必变形、画流程图必成乱码；自己拉几何色块又费时费力；写长文配内页图更容易东拼西凑导致整篇画风割裂。**X Minimal Visual（`v10.0`）** 将《纽约客》《Kinfolk》、宋画「计白当黑」与 X 英文区十万收藏级爆款长文的视觉打法融为一体，把整篇 X 长文从头图到正文信息框图一次性统合：

1. **Stage 1 · 极简艺术插画师**：绘制全幅无缝肌理底纸 + **100% 纯无字极简主视觉**，并在数量、比例、物理状态与唯一焦点色上直接呼应标题矛盾——**简约而绝不简单**；
2. **Stage 2 · `4×` Retina 真字库排印师**：直接调用本地矢量字库（`Noto Serif SC` + `Bodoni` 或 `Source Han Sans` + `Inter`）做 `6000×2400` 4 倍超采样叠印，内置 `getbbox` 像素级基线对齐、中英原生字偶距（Kerning）与 4% 纸纤维油墨微咬合——**字体 0.000% 变形，电脑端与手机端 `358×143px` 窄屏 `0.00%` 安全区零遮挡**。

```bash
# 一行命令安装（支持 Antigravity / OpenAI Codex / Claude Code / Cursor）
npx skills add rch618/x-minimal-visual
```

![第一大类：24 种极简雕塑封面画风全图鉴（01-24）](./assets/v11_24_minimalist_lookbook.jpg)

![第二大类：12 种 5:2 满幅无字宽银幕与手卷画风全图鉴（25-36）](./assets/v11_12_fullbleed_wordless_lookbook.jpg)

![27 套大师高定色盘潘通级色卡总表](./assets/palettes_27_swatch_board.jpg)

---

## `v10.0` 重磅升级：4 类爆款封面范式 + 同色盘 `4×` 矢量高收藏正文框图

通过对英文区 **30 篇高收藏爆款 X 长文（最高 17.8 万收藏）** 的视觉拆解，我们发现高转化长文不仅 `96.4%` 采用标准 `5:2` 封面（涵盖无字意象、极简雕塑、左字右流程线框、左字右倾斜作品墙四大范式），而且**正文内页配图几乎全是可以让人一眼看清逻辑、顺手截图收藏的清爽信息框图**。现在只需运行 `--article-pack --md-file 长文.md --cover-type all`，即可一键产出全套同色盘封面 + 零变形中文矢量信息框图 + 分镜总览板 + 自动插好配图的 Markdown 成稿：

![v10.0 全篇统一画风四大封面与同色盘矢量正文框图总览](./assets/v10_viral_suite_storyboard.jpg)

---

## 精选流派实测画廊（文图强呼应 · 原寸直出）

| 01 · 宋韵宣纸飞白水墨（`oriental-zen-ink`） | 02 · 侘寂黑陶 24K 金缮（`kintsugi-ceramic`） |
| --- | --- |
| ![宋韵水墨](./assets/showcase_examples/01_oriental_zen_ink.jpg) | ![侘寂金缮](./assets/showcase_examples/02_kintsugi_ceramic.jpg) |

| 03 · 马格利特超现实诗意极简（`surreal-poetic`） | 04 · Kinfolk 植物标本晨窗影（`botanical-herbarium`） |
| --- | --- |
| ![马格利特超现实](./assets/showcase_examples/03_surreal_poetic.jpg) | ![植物标本](./assets/showcase_examples/04_botanical_herbarium.jpg) |

| 05 · 普鲁士蓝晒星盘 · 左画右文反向构图（`cinematic-right`） | 06 · 宋韵汝窑天青水晶焦散（`refractive-caustics`） |
| --- | --- |
| ![普鲁士蓝晒](./assets/showcase_examples/05_cyanotype_cinematic_right.jpg) | ![水晶焦散](./assets/showcase_examples/06_refractive_caustics.jpg) |

| 07 · 瑞士 80/20 磨砂减法（`swiss-grid`） | 08 · 巴黎高定丝绒价值天平（`parisian-luxury`） |
| --- | --- |
| ![瑞士减法](./assets/showcase_examples/07_swiss_grid_reduction.jpg) | ![价值天平](./assets/showcase_examples/08_parisian_luxury_scale.jpg) |

| 09 · 百页消散与未闭口 `0` 环（`architectural-light`） | 10 · 纯英文原生字偶距 `10x` 支点杠杆（`tech-futurist`） |
| --- | --- |
| ![未闭环 0 环](./assets/showcase_examples/09_architectural_light_zero.jpg) | ![英文杠杆](./assets/showcase_examples/10_english_futurist_leverage.jpg) |

| 11 · 雾紫盲压 9 空 1 留排除盘（`lavender-slate`） | 12 · Dieter Rams 博朗减法旋钮（`industrial-precision`） |
| --- | --- |
| ![雾紫排除盘](./assets/showcase_examples/11_lavender_elimination_grid.jpg) | ![博朗旋钮](./assets/showcase_examples/12_braun_industrial_dial.jpg) |

---

## 电脑端 `760px` + 手机端 `358×143px` 1:1 真实窄屏安全区验收

内置梯度硬边检测器，严防四周出血裁切与左下角 **`X 文章` 胶囊徽标区（`x: 0%–28%, y: 68%–100%`）** 遮挡：

| `classic-left` 经典构图验收板（`0.00%` 零侵入） | `cinematic-right` 电影感反向构图验收板（`0.00%` 零侵入） |
| --- | --- |
| ![经典构图验收](./assets/showcase_examples/qa_classic_left_safezone.jpg) | ![反向构图验收](./assets/showcase_examples/qa_cinematic_right_safezone.jpg) |

---

## 核心特性（`v11.0` 旗舰插件版）

- **正式模块化 AI 插件 + 通用 Skill 一仓双形态（`v11.0`）**：
  - 在 **Antigravity / Claude Code** 中可直接作为正式 **AI 插件** 安装（含 `plugin.json`、专属矢量图标 `assets/logo.svg`、常驻全局路由规则 `rules/AGENTS.md`，以及 `x-cover-studio`、`x-inline-visuals`、`x-article-pack` 三大按需渐进加载子技能）；
  - 仓库根目录同时完整保留 `SKILL.md`，**OpenAI Codex / Cursor / OpenClaw / `npx skills add`** 用户无需任何改动即可一键安装使用。
- **三档自适应选风机制（默认全自动 + 随时支持编号/中文名点选 + 支持锁死个人招牌风格池）**：
  - **默认全自动智能分流**：不传风格参数时，带字封面自动在 **01~24 极简雕塑画风**内匹配，无字封面（`--wordless`）自动在 **25~36（无字01~无字12）满幅无字宽银幕画风**内匹配；
  - **编号与中文直选 + 3 款秒推顾问**：直接支持 `--style 35`、`--style 无字12`、`--style 马格利特`、`--style 宋画`，或用 `--recommend` 0.1 秒推荐最搭的 3 款画风；
  - **个人招牌风格池锁定**：`--lock-pool "11,13,28,36"` 支持混合锁定带字与无字招牌画风池，长期维持主页高度统一的视觉辨识度。

- **智能段落分流 + 同色盘 `4×` 矢量高收藏信息框图引擎（`v10.0` · `scripts/diagram_engine.py`，`--inline-mode hybrid|diagram|art`）**：
  - 遇到讲原理、步骤、架构、对比的干货章节，自动在 1 秒内用本地真字库矢量渲染**中文字 100% 零变形的正文信息框图**（支持 `flow-loop` 闭环步骤流程图、`hub-spoke` 多输入汇聚架构图、`split-compare` 改前改后对比卡、`matrix-2x2` 四象限策略矩阵），且与封面共享完全相同的纸纹底色、建筑制图暗格线与唯一点睛色！
  - 遇到故事感悟段落则自动切换为 2 元素纯无字意象插画（`art`），末尾免责短声明自动跳过不硬塞废图。
- **新增两大英文区顶流高转化封面版式（共 `5` 种封面构图，`0.00%` 双端徽标零遮挡）**：
  - **`--layout workflow-split`（Anthropic 2.5万收藏同款）**：左 `4×` 真字库大标题 + 右侧建筑网格线、游标卡尺刻度、虚线贝塞尔分支节点与橙光验证菱形，2 秒纯矢量直出；
  - **`--layout showcase-wall`（Amir 1.8万收藏同款）**：左 `4×` 真字库大标题 + 右侧 `-9.5°` 倾斜 3×3 纯无字作品微缩画廊墙（`--gallery-dir`），合集与盘点类长文吸睛神器；
  - 连同 **`classic-left`**、**`editorial-split`**、**`cinematic-right`** 与 **`--wordless`** 无字封面（`v10.1` 起：**10 大叙事场景画风的无字封面与全部 `--mode inline` 正文内页配图自动解除安全区留白束缚，100% 全画幅满铺出图**；其余器物类风格亦可通过 `--full-bleed` / `--no-safe-zone` 一键开启满铺）。
- **严选扩充至 `36` 大流派（24 种极简雕塑 + 12 种满幅无字宽银幕）× `27` 套高定色盘（`972` 种组合）**：
  - 在原有 24 大博物馆极简流派（`01`~`24`）基础上，经过多轮跨界日常/科技/商业真实选题盲测严选，定版 **12 大专为 `5:2` 无字宽银幕与正文大图打造的 100% 满幅叙事流派（`25`~`36` / `无字01`~`无字12`，零安全区束缚）**：**`editorial-sketch`（钢笔淡彩概念手绘）**、**`noir-woodcut`（高反差黑白木刻）**、**`monolith-scale`（暗夜巨碑尺度）**、**`hopper-cinema`（霍普城市夜窗电影画幅）**、**`song-landscape-scroll`（宋画千里江山青绿手卷）**、**`gouache-pastoral`（重彩水粉天光远景）**、**`papercut-lightbox`（多层手工剪纸透光剧场）**、**`isometric-cutaway`（《纽约客》建筑横截面流水线）**、**`clay-diorama`（极简手作陶土定格微缩）**、**`pastel-chalk-grain`（陈志勇式炭笔粉彩绘本画幅）**、**`firewatch-twilight`（奥利·莫斯暮色层峦旷野丝网）**、**`magritte-horizon`（马格利特超现实诗意天际油画）**。
- **2 元素纯雕塑抽象铁律（`v8.0.1` · 神似而非形似）**：在 Stage 1 画师指令与 AI 主编提炼层双重硬约束——每张主视觉**最多只允许 2 个纯净雕塑/材质元素**（1 个克制结构主体 + 1 个唯一焦点色高光），严禁在极简画面里堆砌写实道具（控台、杯碗、黑横条、多余摆件等），确保每一篇真实长文封面都具备与 24 大样板模板同等的高级留白与超大号排版张力。
- **AI 主编级语义抽标题 & 原子级中文断行引擎（`v8.0`）**：直读 `.md` 长文或推文时，自动进行深度语义提炼，输出对仗利落的双行短钩子（每行 6–9 字）、平实完整副标与「一物一光一动作反差」专属物理隐喻；内置「数字+量词原子锁」（绝不把 `3 分钟`、`2000 人`、`4000 多万` 劈成两行）与双向黄金视觉体量校准。
- **单风格锁定 + 2~3 套专属栏目画风池锁定（`--lock-style` / `--lock-pool` / `--show-default` / `--unlock-style`）**：既可锁定唯一固定风格，也可把最中意的 2–3 套同色温画风锁定为「个人专属栏目池」（写入 `~/.x-minimal-visual/profile.json`）；此后新帖自动在你的专属画风池内按题材智能匹配，传 `--variants 3` 则直接并行出齐你锁定的 3 套专属风格供三选一。
- **24 大东西方博物馆级极简艺术流派 × 27 套大师高定色盘（`648` 种正交组合）**：涵盖**宋韵宣纸飞白水墨**、**侘寂黑陶 24K 金缮**、**汝窑天青水晶焦散**、**川濑巴水木刻水印**、**敦煌千年矿物岩彩**、**卡洛·斯卡帕罗马洞石镶铜**、**瑞士等高线测绘浮雕**、**一纸成型折痕光影**、**特瑞尔日食天体光冕**、**透明轴测线框与实心内核**、**磨砂树脂散射透光**、**牛津铜版蚀刻平行细线**、**马格利特超现实诗意极简**、**Kinfolk 植物标本**、**19 世纪普鲁士蓝晒**、**三宅一生雕塑丝绸**、**包豪斯手工撕边拼贴**、**原研哉手工纸浮雕**、**纽约客丝网叠印**、**安藤忠雄建筑丁达尔光影**、**瑞士磨砂透叠**、**博朗拉丝金属旋钮**、**巴黎高定丝绒天平**与 **Linear 暗夜光学棱镜**。
- **27 套大师高定色盘 + 无限自定义 Hex**：严守 `70 : 20 : 6 : 4` 黄金色彩配比（含 16 套浅色收藏底纸 + 11 套深色暗调底板），支持 `--custom-palette "#底色,#字色,#辅色,#焦点色"`。
- **强制「文图强呼应」隐喻引擎**：自动将标题里的具体比值（`80%`、`100 → 0`、`10 删 9`、`10x`）、核心转折与 `--highlight` 焦点色映射为右侧图形的物理结构。
- **放大版光学自适应真字库排印（中 / 英 / 双语全兼容）**：
  - `5:2` 画幅下主标题 `71–79px`、副标 `26px`，根据每行真实渲染宽度与高度自动收敛防越界；
  - `getbbox` 像素级对齐副标竖线 `|`，纯英文原生 OpenType GPOS 字偶距 + 中西混排 `0.19em` 盘古之白；
  - 内置去油腻文案门禁（自动拦截 `哥删了吧`、`市面四位数`、`！！！` 等低质营销词）。
- **3 种杂志构图 × `.md` 长文直读 × 多流派并行比稿 × 全览展板**：
  - 支持 `--layout classic-left | editorial-split | cinematic-right`；
  - 支持 `--md-file` 直接解析 Markdown 长文草稿（自动剥离 BOM/YAML/MD 语法，完美衔接推特长文发布流）；
  - 支持 `--variants 2/3` 多线程并行生成不同流派供比稿，以及 `--contact-sheet` 一键合成 3 列 Retina 博物馆级全览展板。

---

## 快速安装

### 方式一：通过 `skills` CLI 一键安装（推荐）

```bash
npx skills add rch618/x-minimal-visual
```

### 方式二：作为正式 AI 插件安装（Antigravity / Claude Code 推荐）或手动克隆到技能目录

```bash
# Antigravity AI 插件目录（推荐，自带插件面板图标、常驻路由规则与三大专职子技能）:
git clone https://github.com/rch618/x-minimal-visual.git ~/.gemini/config/plugins/x-minimal-visual

# 或作为通用 Skill 克隆到任意 Agent 技能目录:
# OpenAI Codex:  ~/.codex/skills/x-minimal-visual
# Claude Code:   ~/.claude/skills/x-minimal-visual
# 通用目录:       ~/.agents/skills/x-minimal-visual
git clone https://github.com/rch618/x-minimal-visual.git ~/.agents/skills/x-minimal-visual
pip install pillow numpy
```

---

## 使用指南

### 1. 在对话中直接唤起（最省心）

> “用 `x-minimal-visual` 给这篇 `.md` 长文生成一张 `5:2` 推特封面，走侘寂金缮风或宋韵水墨风”  
> “帮我用 `x-minimal-visual` 并行出 3 套不同极简流派的标题图比稿（`--variants 3`）”

### 2. 命令行调用（`scripts/generate.py`）

```bash
# 1. 环境、Codex CLI 与本地字库自检
python scripts/generate.py --self-check

# 2. 指定流派与色盘生成 5:2 标题图 + 双端安全区验收板（默认不生成多余眉标，保持极致纯净）
python scripts/generate.py \
  --style surreal-poetic --palette magritte-sky \
  --hook-title "看起来最轻的捷径，\n代价往往最重" --highlight "最重" \
  --sub-hook "所有命运馈赠的安逸，都在暗中标好了重量" \
  --ratio 5:2 --safe-zone-check --out-dir ./output --name cover_paradox

# 3. 整篇 .md 长文一键成套出图（v10.0）：四大范式封面 + 智能分流同色盘矢量正文框图 + 分镜总览板 + 插好图的 .md
python scripts/generate.py \
  --article-pack --md-file ./my_article.md --cover-type all --inline-mode hybrid --max-inline 4 \
  --safe-zone-check --out-dir ./article_visual_pack

# 4. 2 秒直出左字右流程图封面 (workflow-split)、作品墙封面 (showcase-wall)、无字封面 (--wordless) 或单张正文矢量框图 (--mode diagram)
python scripts/generate.py --layout workflow-split --workflow-labels "draft.md,AI 底图,真字库,零变形" --hook-title "27 种极简画风，\n中文字零变形" --highlight "零变形" --out-dir ./output --name cover_workflow
python scripts/generate.py --layout showcase-wall --gallery-dir ./assets/showcase_examples --hook-title "27 种极简画风，\n中文字零变形" --highlight "零变形" --out-dir ./output --name cover_showcase
python scripts/generate.py --wordless --md-file ./my_article.md --ratio 5:2 --safe-zone-check --out-dir ./output --name cover_wordless
python scripts/generate.py --mode diagram --tweet "这一节要讲的核心步骤或对比..." --ratio 16:9 --out-dir ./output --name sec01_diagram

# 4. 锁定唯一默认画风，或锁定 2~3 套专属栏目画风池（后续发帖自动保持统一主页视觉锤）
python scripts/generate.py --lock-style --style architectural-light --palette nordic-petrol --layout classic-left
python scripts/generate.py --lock-pool "industrial-precision:braun-industrial,architectural-light:nordic-petrol,refractive-caustics:song-celadon"
python scripts/generate.py --md-file ./next_post.md --out-dir ./output --name next_cover  # 自动在已锁定画风池内按题材匹配！
python scripts/generate.py --unlock-style                                                 # 随时解锁恢复 24 流派自动匹配

# 5. 一键合成 3 列 Retina 博物馆级全览大师展板
python scripts/generate.py --contact-sheet ./output --out-dir ./output --name master_lookbook
```

---

## 开源许可与商业双许可声明（License）

本项目采用 **[GNU Affero 通用公共许可证 v3.0（AGPL-3.0）](./LICENSE)** 与 **商业闭源双许可（Dual-Licensing）** 模式发布，中英双语摘要见 **[NOTICE](./NOTICE)**：

1. **开源与个人创作者免费使用（`AGPL-3.0`）**：个人自媒体日常创作、学习研究及遵循 AGPL-3.0 的开源项目可免费自由使用；任何修改、衍生或再分发**必须**保留原作者 **[rch618](https://github.com/rch618)** 版权署名及原始仓库链接（`https://github.com/rch618/x-minimal-visual`），并以相同的 **AGPL-3.0** 协议完整公开源码。
2. **云端/SaaS 强传染保护（`AGPL-3.0` 第 13 条）**：任何将本项目集成至网站、云端 API、SaaS 平台、在线插件或远程服务向用户提供功能的个人或机构，必须向用户免费公开该服务的完整对应源代码（采用 **AGPL-3.0** 协议）。
3. **商业闭源授权（Commercial License）**：若企业或开发者希望将本项目集成至闭源商业软件、收费 SaaS/插件或商业付费套件中而不公开自身产品源码，必须事先通过 GitHub Issues 联系作者 `rch618` 获取单独的书面商业授权。
4. **字库合规说明**：本仓库不打包分发任何第三方商业字体文件，排版脚本仅在用户本机调用系统内置字体或开源 SIL OFL 字体。
