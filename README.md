# 随缘仙境 · 冒险者百科

[GitHub Wiki](https://github.com/Casual-Ragnarok/casual-ro-wiki/wiki) · [在线百科](https://casual-ragnarok.github.io/casual-ro-wiki/) · [攻略书](https://casual-ragnarok.github.io/casual-ro-wiki/guides.html) · [道具获取途径](https://casual-ragnarok.github.io/casual-ro-wiki/lookup.html) · [世界地图](https://casual-ragnarok.github.io/casual-ro-wiki/index.html?group=maps) · [发布记录](https://github.com/Casual-Ragnarok/casual-ro-wiki/actions/workflows/pages.yml)

按道具编号、魔物名称、地图代码或 NPC 坐标搜索。默认显示简体中文，右上角可切换英文。想查本服玩法时，打开「随缘仙境特色」，或在攻略书里优先看标有「本服流程」的步骤。

## 近期整理的攻略

| 攻略 | 可以查到什么 |
| --- | --- |
| [吉芬吟游诗人任务](https://casual-ragnarok.github.io/casual-ro-wiki/guides.html?id=iro.link.Geffen_Bard_Quest) | 学习惊声尖叫的前置任务、英文输入、查古书与送信两种结局 |
| [柏伊亚岚岛与海底洞穴](https://casual-ragnarok.github.io/casual-ro-wiki/guides.html?id=iro.link.Byalan_Island) | 乘船地点、六层出入口、魔物分布及本服与国际服的准入差异 |
| [噩梦克雷斯特汉姆古城](https://casual-ragnarok.github.io/casual-ro-wiki/guides.html?id=iro.link.Nightmare_Glast_Heim) | 修道院墓地和二楼回廊的接待坐标、票价及返回地点 |
| [依斯鲁得竞技场](https://casual-ragnarok.github.io/casual-ro-wiki/guides.html?id=iro.link.Izlude_Arena) | 个人、五人组队和服事系赛道，房间目标、通关积分和兑换位置 |

## 收录进度

截至 2026 年 12 月 28 日，统计来自 [构建报告](sources/coverage.json)。

| 内容 | 收录量 |
| --- | ---: |
| iRO Wiki 离线中英对照正文 | 2,385 篇 |
| 有逐段校对记录的中文正文 | 343 篇，共 3,615 段 |
| 分步攻略与原文分段 | 810 个页面，898 条，其中 450 条含中文要点和英文分段 |
| 其中 iRO 中文流程 | 285 条，包含技能页关联的学习步骤 |
| 其中本服流程 | 157 条，含 35 项任务技能 |
| 本地攻略配图和替代示意图 | 8,803 张 |

已分类的 673 个 iRO 入口包括 36 篇社区中文整理、14 篇官方公告整理、34 个技能学习入口、450 篇中文要点、36 个关联或重定向入口、101 篇资料索引和 2 篇局部记录。450 篇要点包括此前只有英文分段的 429 篇和新增的 21 篇活动相关攻略。另有 3 篇活动档案计入资料索引。

查询 `guide_search(keywords="国际服吉芬魔法大赛")` 时，前 `summarySteps` 段是中文要点及原文坐标，后续保留英文选项、地图代码和物品编号。用 `nextStep` 续读。分段序号表示阅读顺序，坐标可能来自不同分支。查询 `guide_search(keywords="正文 Geffen Magic Tournament")` 可读中文对照，改用「原文」前缀可读英文正文。

[沙比塔](https://ragnaplace.com/en/ro/international/item/1010)只核实了国际服 NPC 和交易记录。国际服 WoE 公会币日常的[第一组 #7541](https://ragnaplace.com/es/ro/international/mob/2416/assassin-eremes)和[第二组 #7542](https://ragnaplace.com/es/ro/international/mob/2420/priest-margaretha)已按国际服社区数据库区分。详细页列出六个魔物各自的记录。[历史玩家视频](https://www.youtube.com/watch?v=GLm0f_7vMEY)仅供参考，接交位置、开放状态、刷新时间和现行奖励尚待核实。两页都列入构建报告的 `iro_text.partial_routes`。已有本服流程的入口不再计入 `walkthroughs.pending_by_category`。

本服以 rAthena 复兴版任务库、DLC 0101 脚本和开发服加载快照为准。[沙比塔的委托](guides.html?id=iro.link.Cavitar_Quest)交材料后实际得到神之金属锤子 #615。[格洛丽亚公会币日常](guides.html?id=iro.link.WoE_Coin_Daily_Quests)在 `te_prt_gld 112,150` 接交，Base 70 起。两项各给 1 枚攻城公会纪念币 #6615，按服务器当地时间 04:00 分别重置。Bot 可用 `guide_search(keywords="本服公会币日常")`。以上为脚本核对，未进行角色通关测试。

同一页面可以同时列出本服与国际服的不同走法。中文正文仍有机译部分，可打开中英对照核实。114 篇国际服原页标注未开放，保留历史正文和道具检索，但不把这些页面列作当前任务奖励或材料需求。此标记只适用于国际服。

## GitHub Wiki

推送到 `main` 时，[同步工作流](https://github.com/Casual-Ragnarok/casual-ro-wiki/actions/workflows/github-wiki.yml) 从已提交的 `guides.html` 和 `data/portal/local-*.js` 生成 Markdown。攻略、配方、本服特色和分类目录在 Wiki 阅读，配图、地图、精灵蛋图鉴和中英正文链接到在线百科。同步不依赖开发服或 MCP 数据库。

用 `python -X utf8 tools/build/github_wiki.py .deps/wiki-preview` 在独立目录预览。生成页首行带有 `<!-- casual-ro-wiki:generated -->` 标记，改名或下架时同步清理。请在主仓库修订攻略并重建。独立手写页不加标记，同名冲突会停止同步。手动重跑可用 `gh workflow run github-wiki.yml --ref main`。

## 离线阅读与在线发布

下载并完整解压仓库后，双击 `index.html`。保留 `web/`、`assets/` 和整个 `data/` 目录，方便打开攻略正文、转职图文和道具详情。离线阅读无需安装 Node.js 或 Python。查看原站链接需要联网。

- `guides.html` 支持全文检索、步骤、原文链接和离线插图。选「离线流程」可筛选带操作步骤的页面。
- `lookup.html` 可逐层查看掉落、配方、魔物分布和商店。
- 推送到 `main` 后，[GitHub Actions](.github/workflows/pages.yml) 从已跟踪的静态页面和资源生成 `_site/`，在无损转换能减小体积时将部分 PNG 转为 WebP。仓库中的离线原图保持不变。
- GitHub Pages 仅提供静态网页。Bot 查询使用本机 Python MCP 和 SQLite 索引，启动方式见[快速维护](#快速维护)和[本机 HTTP 查询](#本机-http-查询)。
- 首页按编号统计道具和魔物，按代码统计地图。Pages 构建会合并分类数据，按需加载攻略正文和图集，另生成 `guides/` 分步阅读页和 `sitemap.xml`。站点前缀在 `tools/build/pages_seo.py` 设置，离线版仍可双击打开。

## 离线流程和 Bot 查询

Bot 可以按任务脚本与 NPC 坐标查询。例如调用 `guide_search(keywords="npc/jobs/2-1/assassin.txt in_moc_16 21,165", limit=1, step=4)` 可查候场室。脚本名和坐标用于定位攻略，同一 NPC 可能涉及多个步骤，实际进度需要结合角色任务和当前菜单判断。

同一地图在不同版本中可能有不同的入口。可用以下查询对照海底洞穴的船员位置，或从指定步骤继续阅读。

| MCP 调用 | 查询内容 |
| --- | --- |
| `guide_search(keywords="本服海底洞穴", step=1, limit=1)` | 本服船员位于 `izlude 197,205` |
| `guide_search(keywords="国际服柏伊亚岚岛与海底洞穴", step=1, limit=1)` | iRO 资料列出的船员位于 `izlude 201,181` |
| `guide_search(keywords="本服惊声尖叫前置", step=2, limit=1)` | 从斐扬吟游诗人的两次英文输入开始 |

韩服、国际服的摘要、图片和表格保留原始来源。本服脚本和 rAthena 复兴版步骤单独署名，按对应版本使用。页面有本服攻略时优先展示本服步骤。只有原站资料的页面会明确标注缺少流程。

- [吟游诗人转职](guides.html?id=kr.job.19) 包含本服十二步和韩服图注。已完成雪人支线可跳到跟唱。
- [进阶转生](guides.html?id=iro.link.Rebirth_Walkthrough) 包含捐款、伊美乐之书、随机传送区和女武神殿。
- [四转](guides.html?cat=四转) 汇总本服职业任务。召唤师的深邃森林路线单独核对。
- 来源文件在 `content/casualro/job-walkthroughs.json` 和 `content/casualro/fourth-job-walkthroughs.json`。任务技能从已核对的 `skill_routes` 生成。更新脚本后需复核坐标、扣除、分支、过关和领奖条件。执行 `python -X utf8 wiki.py build` 和 `python -X utf8 wiki.py verify`。后者对照网页数据和每一页查询结果。
- `data/catalog.json` 的 `walkthroughs` 是操作步骤，`relatedRoute` 指向另一页的对应路线。原站 `mode` 单独保留。`sources/coverage.json` 统计独立流程和待核对条目，图和表本身不计入流程。
- MCP 工具 `guide_search` 用 `keywords` 指定转职或技能名称，`step` 从 1 开始，每次最多返回 3 步。按 `nextStep` 续读。0301 可用 `guide:吟游诗人转职@6`。同页有多个技能时指定技能名。
- 道具说明保存在 `sources/item-descriptions.json`，网页按编号读取 `data/item-details`。SQLite 索引保存从固定版本 rAthena 脚本提取的条件和数值。通过 `wiki.py import_equipment <服务器仓库路径>` 刷新提取数据，再运行 build。MCP 的 `item_lookup` 可传 `query=ra:item:480001`、`view=gear` 和 `refine=9`，套装用 `view=sets`。0301 支持 `gear:480001@9` 和 `sets:2518`。卡片使用宿主精炼值。复杂或未解析脚本标注 unresolved，不能据此推断没有效果。

### 本服步骤复核

构建后运行 `python -X utf8 wiki.py verify_routes ../casualro-server`，核对本服及复兴版任务技能的来源文件、NPC 坐标和传送落点。脚本里有位置记录只能证明坐标有出处，仍需结合任务阶段验证 NPC 是否可用。国际服原文与本服流程分开保留。

`sources/iro-references.json` 记录缺图时采用的底图、位置示意及对应依据。离线可用数包含这些替代图。原始链接仍保存在采集数据中。`sources/coverage.json` 分开统计术语规则调整的段落和逐段校对记录，两者可能重叠。自动检查覆盖其余 132,661 个原文段落，包括数字、部分公式运算符、地图坐标及译文中引用的道具和魔物编号。无法通过检查的单元格会保留英文，修订号和原文段号记入 [待核对清单](sources/iro-proofread.json)。清单为空只表示规则未再发现冲突。2,042 篇尚无逐段校对记录，仍需对照原文。

### 转职图文与国际服正文

攻略按一转、二转、转生与进阶、三转、四转排列。打开职业条目中的「社区图文」可按页对照简体文本和原页截图。ro-docs 资料单独标注，遇到版本差异时以本服已核实的流程为准。图注可在 `sources/job-page-notes.json` 按 PDF 内容哈希前 16 位和原页序号维护。

- 查本服用 `guide:本服租车`、`guide:本服猎鹰`、`guide:本服装死` 或 `guide:本服伊甸园高级装备@5`。本服前缀仅返回与脚本核对过的本服路线，没有记录就返回空列表。指定 `guide:国际服帝国圣卫军转职` 可对照国际服版本。两服的坐标、材料和试炼条件可能不同。
- `content/casualro/career-services.json` 存放职业服务和装备训练流程。`sources/iro-careers.json` 记录相关国际服页面、阶段和同一修订号的别名。运行 `python -X utf8 wiki.py sync_career_links` 可沿职业页面的实际链接查找新条目，随后用 `python -X utf8 wiki.py sync_reference_images --career` 补齐插图。新条目应按原页内容核对职业和前置任务后再加入分步流程。
- 0301 用 `guide:图文 牧师@2` 查图文，`guide:国际服游侠转职@5` 查分步攻略。序号是返回片段的起点，图文查询另附原页码。
- iRO 条目可打开离线中英对照。用 `guide:正文 Bard Job Change Guide` 查询机译，`guide:原文 Bard Job Change Guide` 复查英文。机译只供参考，短条目和失效链接不视为完整攻略。
- 重新提取用 `python -X utf8 wiki.py import_job_pdfs "D:\99_workspace\github\ro-docs\docs\03-players\副本攻略\RO各职业转职任务"`，需 PyMuPDF、Pillow 和 opencc-python-reimplemented。简体文本在 `database/job-pdfs.json`，原页渲染图在 `assets/job-pages`。
- 用 `python -X utf8 wiki.py sync_iro_text 20` 续传目录中缺失的正文，随后运行 `python -X utf8 wiki.py translate_iro`。离线翻译使用 ctranslate2、sentencepiece 和解压到 `.deps/translate-en_zh-1_9` 的 Argos 英译中模型。下载和翻译分别写入 `database/iro-text` 和 `database/iro-zh`。
- 更新以上资料后运行 `python -X utf8 wiki.py build`，生成 `data/job-reading`、`data/iro-reading` 并更新 SQLite。若社区修订号变化，先复核 `content/community/iro/zh-CN/walkthroughs.json` 对应流程。

### 扩充 iRO 目录

1. 执行 `python -X utf8 wiki.py sync_articles --scan --categories 50 --limit 0` 读取任务、职业、技能和副本目录。后续批次省略 `--scan`。待收录页面和来源分类保存在 `sources/iro-frontier.json`，未抓取的链接不计入攻略。也可用 `python -X utf8 wiki.py sync_articles --from-pages Honor_Token Grace_Equipment --limit 0` 从已收录的指定条目补查一层链接，再按原流程分批收录。
2. 执行 `python -X utf8 wiki.py sync_offline --publish-first --batch 128` 处理队列。每批下载后在本地翻译、重建网页和 SQLite，再检查网页与 MCP。命令中的 publish 仅指更新本地文件。一次运行只处理启动时队列中的数量，失败的链接保留到下一轮。创建空文件 `.pause-sync` 可以暂停抓取。移除标记后用原命令继续。
3. 执行 `python -X utf8 wiki.py sync_reference_images --all` 增量保存插图。创建 `.pause-iro-images` 可暂停。图片按内容去重，独立保存来源链接。不要同时运行两个写入同一图片清单的任务。若抓图晚于最后一次构建，重跑 `python -X utf8 wiki.py build` 和验证。遇到访问限制停止该批下载。
4. `sources/iro-expanded.json` 记录已取回的原页和修订号。只有中英数据齐全的新增正文才进入成品。相同修订且正文相同的新增链接并入已有页面的检索别名。正文和修订号均来自 iRO，技能异名在 `sources/zh-CN/iro-skill-ids.json` 对应技能编号，其余译名在 `sources/zh-CN/iro-guides.json` 维护。正文校对在 `content/community/iro/zh-CN/reviewed.json` 按修订号及段落编号记录。
5. 查看 `sources/coverage.json`。pages 是可读页面数，unique_revisions 是去重修订数，image_only 是纯图片页，zh_routes 是国际服中文流程数，包含按职业技能攻略拆出的学习入口。zh_summaries 单列含中文要点的原文分段，supplement 还记录资料索引和局部记录。补充流程见 `content/community/iro/zh-CN/supplement.json`，分类及选段见同目录 `route-index.json`。blocks 为从 0 开始、含起点不含终点的原文段落范围，末尾为 null 表示读到文末。原文修订后须复核选段，重定向还须比对完整正文。images.unresolved_urls 仅计没有本地文件且没有同编号本地图标的外链。可在 `sources/missing-images.json` 按原图网址反查受影响的页面编号。

通过 `item_lookup(query="ra:item:6008")` 或 `item_sources(item_id=6008,map_name="int_land")` 查询新手岛木材。普通掉落在 drops，任务限定掉落在 quest_drops。只有任务 requires_active_quest 进行中，击杀相应魔物才会触发该记录。rate 是数据库万分比，maps 是同编号魔物的静态分布。

## 语言与离线加载

右上角可在简体中文和 English 之间切换。默认简体中文，支持 ?lang=en 和 ?lang=zh-CN。术语优先使用项目 Excel 对照表，缺项再比对 0101-zh-cn 下的数据库、NPC 显示名和职业消息。未核实的名字、原始攻略段落和程序标识保留原文。语言切换不修改数据库编号、地图代码或原始记录。

- 首页只内嵌精选资料和文件清单。分类按需读取 data/portal 下的本地脚本，每份最多 2,000 条。全站搜索首次读取所有分片。
- sources/zh-CN 保存构建所用名称快照。sources/zh-pending.json 按类别列出待核标题，传送点单列。程序控制器及复制节点可能只有技术名称。
- 刷新词典时运行 python -X utf8 wiki.py import_names ../casualro-server "RO职业名称-中英对照.xlsx 的完整路径"。魔物及 NPC 工作簿取自 0101-zh-cn/doc。完成后执行构建和校验，原始工作簿不进入 Git。
- 仅修改界面词条可编辑 web/lang.js。仅修改游戏译名应先修正对应词典，重新生成快照。

## 文件放在哪里

| 目录 | 维护内容 |
| --- | --- |
| content/official、community | 官方与社区攻略 |
| content/casualro | 本服实装差异与选装说明 |
| database/rathena | 上游快照，按道具、魔物、技能、任务和 NPC 分表 |
| database/iro、pages | 国际服数据库分表和社区页面结构数据 |
| assets、sources | 离线图片、来源清单与覆盖报告 |
| web | 首页、攻略页与查询页模板及交互 |
| tools/import、sync、build、verify | 导入、采集、构建及校验 |
| server/api、mcp | Python 查询函数及只读 MCP 服务 |
| data | 生成的 JSON 和本地 SQLite 索引 |
| private、runtime、local | 不参与构建与提交 |

## 快速维护

在仓库根目录运行。首次使用 Bot 前先构建 SQLite，MCP 依赖见下文。

```powershell
python -X utf8 wiki.py build
python -X utf8 wiki.py search 圣水
python -X utf8 wiki.py lookup ra:item:929
python -X utf8 wiki_mcp.py
```

最后一条为 stdio 入口，由 MCP 客户端按需启动。构建后运行以下校验。

```powershell
python -X utf8 wiki.py verify
python -X utf8 wiki.py verify_data
python -X utf8 wiki.py verify_index
python -X utf8 wiki.py verify_mcp
node tools/verify/verify_home.cjs
node tools/verify/verify.cjs
node tools/verify/verify_lookup.cjs
```

### 开发服 DLC 查询

本服数据与官方、社区资料分开保存。只读工具 `dlc_search` 以启动快照为准。guides 另含当前脚本整理的 configured 条目，按 loaded 过滤时会排除这些条目。

Bot 可用 `dlc:转生没钱`、`dlc:挣钱方法` 或 `dlc:P点兑换Zeny`，对应 `dlc_search(view="guides", query="转生没钱", limit=1)`。攻略保存在 `content/casualro/points.json`，朱诺老爷爷的兑换比例按新版脚本记录，使用前核对现场菜单。运行 `python -X utf8 wiki.py verify_routes ../casualro-server` 可检查引用脚本是否变更。

| view | 用途 | 查询示例 |
|---|---|---|
| packages | 四位 DLC、配置开关、脚本统计和未加载原因 | `query=0208` |
| modules | 独立编号、清单位置、核心脚本数和引用的 NPC 脚本 | `query=0202-0063` |
| scripts | 编号、名称、文件、入口坐标与行号。每份最多展示 8 个地点，可加地图或 NPC 名缩小范围 | `query=神器&map_name=prontera` |
| guides | 按本服脚本核对的步骤、消耗、风险和奖励 | `query=世界隐藏任务` |

`status=loaded` 包括正式入口 formal 和开发走访 sweep。off 表示未加载，mixed 表示汇总中有多种状态。no_npc 表示本包无独立脚本，应另看功能说明或依赖。位置来自静态声明，重叠点标注 shared_tile，脚本加载不保证 NPC 当前可见或任务已验证。用 next_offset 分页。优先查 guides，尚无分步流程时查 scripts，按现场对白确认。不要根据配置开关或脚本标题推断通关条件。

#### 宝可梦世界

道具、魔物、NPC、世界地图页面都能切换到宝可梦世界。在随缘仙境特色里可以查询次元出入口、世界隐藏任务和神器觉醒。重跑 import_dimensions 时同步生成 data/pokemon.js。执行 wiki.py build 将同一份关联数据写入 data/dlc.sqlite。

- 用 dlc_search(view="guides", query="宝可梦世界") 查入口、条件和返回方式。
- 用 pokemon_search(group="mobs", query="31159", relation="栖息地") 查皮卡丘的地图等级。stats 是基础模板，出没记录是刷怪配置，不表示实时存活。
- 用 pokemon_search(group="items", query="1550000", relation="购买地点") 查电气珠价格。next_offset 翻条目，next_link_offset 翻关联记录。
- 0301 可查询 dlc:世界隐藏任务、pokemon:maps:prontera、pokemon:npcs:宝可梦补给员、pokemon:mobs:31159:栖息地。原世界入口为 world=0。次元为 world=1，和风首都使用 prontera2 图档，地图代码仍为 prontera。

#### 更新原服快照

1. 在服务端 `_cro/dlc/0301-bots/backend` 核对开发走访清单。运行中的原服使用 `node npc_sweep.mjs --inventory-only`，与清单不一致时停止导出。配置有变化时先按原服流程更新并验证服务。
2. 在本仓库运行以下命令，将日志换成本次启动的完整日志。导入需要 PyYAML。只读走访库是可选项，仅在服务端本地报告中统计历史结果。

```powershell
python -X utf8 wiki.py import_dlc ../casualro-server --log ../casualro-server/_cro/local_records/development/map_dlc_catalog.log --coverage ../casualro-server/_cro/dlc/0301-bots/backend/data/bots.sqlite
python -X utf8 wiki.py verify_mcp
```

快照位于 `database/casualro-dlc.json`，只读索引为 `data/dlc.sqlite`。导入命令和正常 build 都可重建索引。分步攻略在 `content/casualro/dlc-guides.json`，更新依赖脚本后需核对内容和摘要。导入不修改原服配置。报表 `dlc_coverage.md` 与 `dlc_scripts.csv` 留在原服的开发记录目录。

### 本机 HTTP 查询

在仓库根目录运行 `python -X utf8 wiki.py serve`，保持进程运行。服务仅监听本机，关闭后需重新启动。网页可独立使用。

- MCP 客户端使用 Streamable HTTP 地址 `http://127.0.0.1:20812/mcp`。
- 浏览器访问 [/api/v1/tools](http://127.0.0.1:20812/api/v1/tools) 查看参数，或[查询道具 929](http://127.0.0.1:20812/api/v1/item_lookup?query=ra:item:929)。
- 可通过环境变量 `WIKI_HTTP_TOKEN` 启用 Bearer 认证。Bot 使用 `BOT_WIKI_URL` 指向上述 MCP 地址，认证时设置相同的 `BOT_WIKI_TOKEN`。未设置 URL 时沿用 stdio。
- 服务运行时在另一终端执行 `python -X utf8 wiki.py verify_http` 校验接口。


## 收录口径

GF 指官服玩法。来源身份与适用地区独立判断，地区间的数值、译名和条件会有差异。官服资料不能直接证明开发服已经启用该玩法。

- content/official/kro 存放从韩国 Gravity 官方指南核对的中文要点。转职摘要侧重等级、起点、关键检查项。四转 start 是起始触发点，其他说明里的建筑入口不能当作 NPC 精确坐标。职业中文名为检索译名。
- content/community/ro321 存放中文社区资料中核过的配方。地区与版本未定，不能当成国服官方发布。
- `content/community/iro/` 存放社区资料。中文校对按原页修订号写入 `zh-CN/reviewed.json`，分步攻略写入 `zh-CN/walkthroughs.json`。
- sources/iro-links.json 只保存页面标识及发现它的目录。目录可能包括历史活动、重定向、辅助页面和失效链接。分类按引用目录推断。
- private/inbox 接收个人原件，按原目录放入即可。默认不跟踪、不扫描、不发布。以后人工确认出处和适用版本后再整理。runtime 留给 CasualRO 实际加载数据，独立维护，默认也不进入官服目录。

## 维护

离线构建和检索使用 Python 3.10 以上，内置 SQLite 需支持 FTS5 trigram。随项目提供的 YAML 使用单行流式记录，改为多行 YAML 需要 PyYAML。修改 content 或 web/template.html 后运行以下命令。index.html、guides.html 和 data/catalog.json 都是构建结果，不直接修改。

```powershell
python -X utf8 wiki.py build
python -X utf8 wiki.py search 仙人掌刺
python -X utf8 wiki.py search prt_cas 181 10
python -X utf8 wiki.py verify
node tools/verify/verify.cjs
```

韩服转职资料使用 Markdown，文件开头的分隔线内保存 JSON 格式元数据，正文分别写标题、条件和步骤。其他新增摘要可参照现有 JSON 数组。id 应长期稳定，title 为显示名，aliases 放别名，category 为分类，requires 写前提，steps 写独立概括的操作，inputs 是单次消耗清单，start 只填可验证的地图与坐标，url 指向证据。新来源须在 wiki.py 登记身份、地区和允许的域名。日期为本次核对日期，后续新记录单独标明日期。

## Bot 检索

data/catalog.json 是本地只读数据接口。先按 mode（摘要、结构数据或外链）、来源和区服筛选，外链只能提供进一步查证线索。按 inputs 反查用途，再用成品名寻找上游配方。例如火烟瓶需要酒精，酒精也有制作记录。不可把技能持有物当消耗品。

后续把掉落、商店、任务、技能、兑换分别建成获取途径，记录成品、数量、概率、限制、有效版本和来源。开发服启动完成后，按启用配置输出独立快照，保留地图、坐标、脚本来源和版本。查询本服时优先使用已验证的当前快照。动态脚本无法静态确定的条件应标明待验证。不要导出账号、隐藏奖励、GM 数据或密钥。MCP 只读查询本地索引，不直接操作游戏角色。

## 本地结构数据

database/pages 逐页存放公开参考数据。以来源网址的 SHA-256 前 24 位为文件名，文件内写入原网址、修订号和 UTC 抓取时间。直接看 data/catalog.json 可以按标题查回原始字段。自动提取不等于人工核验，页面没有可提取内容时只显示外链。国际服英文专名保留原文。

- fields 为资料表数组。每张表保留独立分组，表内每行依次是栏目、字段、值。Requirements 与 Rewards 分开，Consumed 是消耗，Not Consumed 是持有或穿戴。保留数量、任选分支等原始表述，不能把它们直接合成采购单。字段为空可能是未提取到，不能推断无前置。
- coordinates 中每项为地图名、X、Y。只收录带导航标记的位置，顺序按页面首次出现。可能是途经点或终点。
- entities 按 item、monster 等类型保存编号和页面显示名。页面可能包含同名、别名、示例或历史内容。用 item:523 搜索圣水相关页面，用 monster:1041 查提及木乃伊的页面。页面提及无法证明掉落或必需品关系。
- 中文配方的 inputs 是单次消耗，manual 是制作说明书。地区差异按来源保留。

### 重新同步

仅同步公开的 iRO Wiki 目录页面。下载器使用 requests 和 beautifulsoup4，离线阅读无需安装。同步按目录中已有 URL 进行，默认跳过成功保存的文件。限速串行访问，遇拒绝或限流停止。创建 .pause-sync 文件可在当前请求后暂停，移走该文件后可继续。更新缓存需再执行构建，HTML 不在本地保存。

```powershell
python -m pip install --target .deps -r requirements-sync.txt
python -X utf8 wiki.py sync_iro 800
python -X utf8 wiki.py build
python -X utf8 wiki.py verify
node tools/verify/verify.cjs
```

可用 sync_iro.py 10 --refresh 重读前十个候选。来源页面按 [iRO Wiki](https://irowiki.org/wiki/Main_Page) 页脚许可说明和单页例外处理，原页历史可查看贡献者。限定本地检索参考，不用于模型训练，sync_iro 只提取结构和检索线索，sync_iro_text 另存正文和表格，不导入可执行脚本或用户资料。所选攻略的配图另行缓存。RO321 和韩服官方目前为人工核对的摘要，未启用批量下载。

## 获取途径查询

lookup.html 与 data/acquisition.json 来自同一次构建。可从编号、已收录的中文别名或英文名开始，点配方中的材料继续查询。查询出现空白时只能说明当前证据不足。地区版本差异需在启用的目标服务器再次核实。

- 掉落只收录魔物详情表明确列出的物品、概率和该魔物的地图记录。缺少地点、掉率未知或显示为零的单列在 drop_hints 中。地图为该种魔物的分布，具体实例、事件或地图掉落限制仍需复核。
- shops 的价格顺序为基础价、折扣价。locations 包含来源的地图名和位置文字，室内商店可能只提供建筑入口。
- recipe 区分原料 ingredients 与持有的制作书 manual。used_in、guides_for 是反向关系。中文别名由 sources/item-zh.json 提供。
- rewards、required 保留资料表编号、原字段和整组条件。只对表格中明确链接的道具建立编号关联，条件可能包含任选、重复任务、等级档位或多人条件。db_quests 是数据库另列的任务说明。mentions 只供查阅，display_hint 不等同于正式名称。
- database/iro 下的 item、monster、shop 对应国际服社区数据库的事实记录。来源清单按已有攻略提及的魔物、重点材料及关联商店展开，未涵盖全部游戏内容。覆盖数字、未找到的编号、缺图在 sources/coverage.json。

```powershell
python -X utf8 wiki.py lookup 强酸瓶
python -X utf8 wiki.py lookup item:929
python -X utf8 wiki.py lookup monster:1032
python -X utf8 wiki.py lookup map:moc_pryd05
python -X utf8 wiki.py lookup shop:alde_tool
```

## 图片与更新

韩服原图清单在 sources/kro-images.json，assets/kro 按职业保留原文件。图片序号沿用原页展示顺序，不强行对应压缩后的中文步骤。国际服逐页 JSON 的 images 数组按文中位置保存网址、可识别的原图、响应式版本、章节、图注和链接。同一图片在多个位置出现时保留每个位置。失效链接可能无法在线打开。assets/maps 保存地图原文件，文件名按 URL 哈希计算。大小写错误且有同名小写地图可用时会单独标注。

iRO Wiki 的 /w/ 路径不自动下载。若已有允许使用的原图，可按原文件名放进 assets/manual，再运行构建。页面仅在点击外链后访问远端。刷新已收录的 iRO 页面时，如原有图片列表改变，旧记录会归档到 sources/image-history。图片与第三方资料限本地参考，公开前逐项复核授权、署名及素材条件。

```powershell
python -X utf8 wiki.py sync_iro 800
python -X utf8 wiki.py sync_db
python -X utf8 wiki.py sync_maps
python -X utf8 wiki.py sync_kro_images
python -X utf8 wiki.py build
python -X utf8 wiki.py verify
python -X utf8 wiki.py verify_data
node tools/verify/verify.cjs
node tools/verify/verify_lookup.cjs
```

各下载器默认跳过已保存的目标。后三个分别支持 .pause-db、.pause-maps、.pause-kro 暂停标志。验证图片需要 Pillow。离线查询不依赖游戏服、MySQL 或网络接口。

### 复核特殊掉落

special 保存单列的 MVP 奖励，使用物品编号、名称、掉率和栏目。道具侧保存魔物编号、概率和栏目。早期导入的疑似首领、超长掉落表和含占位编号的页面列于 sources/recheck-monsters.json。用 python -X utf8 wiki.py sync_db --recheck 补读尚未分栏的候选，再重新构建。新增下载自动按来源表头区分。编号为零的行不入库，名称仅有括号编号的行只作为待核线索。

## SQLite 索引

文件是维护入口。运行 python -X utf8 wiki.py build 重建网页、JSON 和 data/wiki.db。索引为本地生成物，不提交，不直接修改。程序先构建新文件，完整性检查通过后替换旧文件。查询以只读模式打开，支持多进程使用，无需安装独立客户端或启动服务。网页使用构建时导出的静态数据，普通浏览器不直接打开 SQLite。当前 rAthena 新增的资料通过命令行与 SQLite 查询。

```powershell
python -X utf8 wiki.py search 十字军
python -X utf8 wiki.py lookup item:929
python -X utf8 wiki.py lookup ra:item:929
python -X utf8 wiki.py lookup ra:monster:1032
python -X utf8 wiki.py lookup ra:map:moc_pryd05
python -X utf8 wiki.py lookup ra:skill:228
python -X utf8 wiki.py verify_index
```

records 存储分来源记录，aliases 和 search_idx 提供别名及全文检索。drops、spawns、recipes、stock、quests 和 images 用于关联。国际服索引沿用原有配药等社区参考，制作的实际来源看 recipe.source。ra 前缀专查 rAthena Renewal，不替换国际服资料。rAthena 原始 Rate 为万分比，国际服掉率保留百分号。配方数量 0 表示必须持有。静态刷怪行保留源文件与行号，不代表本服已启用。未解析动态刷怪、道具脚本和本服覆盖设置。

database/rathena 保存从 rAthena 上游固定提交提取的数据，版本和来源路径见 source.json。遵循上游 GPL 许可并保留归属。重新导入需要 PyYAML 的 LibYAML 支持，运行 python wiki.py import_ra <包含该提交的本地仓库路径>。导入只读上游 Git 对象，会重建该目录中的生成表。自有补充资料应单独存放。

## 原版 NPC 静态资料与 Python MCP

在 Wiki 目录安装依赖，使用 mcp.example.json 中的绝对路径配置支持 stdio 的调用方。换机器需改成对应路径。MCP 由客户端启动和关闭，不占端口。配置样例不代表 Bot 已加载。

```powershell
python -m pip install --target .mcp-deps -r requirements-mcp.txt
python -X utf8 wiki.py verify_mcp
```

原版 NPC 来源为固定提交的 npc/re/scripts_main.conf，递归解析公共和复兴版入口，排除 scripts_custom.conf。若需从上游重新采集，运行 python wiki.py import_npc <包含固定提交的仓库路径> 后运行 python wiki.py build。原始记录保存于 database/rathena/npc.jsonl，扫描报告为 npc-report.json。脚本中混杂的非 UTF-8 字节保留转义。标识符是本次构建的行号索引，重建后应重新查找 NPC。

- find_npc 用地图和名称查位置，npc_actions 查看指定 NPC 的命令及来源行。
- item_sources 查询固定货架、打开商店的角色和脚本给予线索，-1 表示数据库默认价，特殊商店须另核对币种。same_npc_checks 只表示附近代码，可能跨越互斥分支。
- quest_steps 返回任务号相关的接取、检查、切换与完成命令。源码顺序不能直接当成剧情顺序。
- transfers 查传送点和有条件传送，recipe 查制作表，guide_search 搜攻略，item_lookup 按来源查道具、地图、技能或魔物。
- 查询仅反映原版静态声明。未执行脚本，不模拟变量、函数返回、动态商店或当前玩家状态。缺少匹配不等于不存在。上游与本服有差异，执行动作前需用当前服务器实际信息核实。

## 兑换商店与箭矢制作

使用与原版 NPC 相同的 rAthena Renewal 固定提交。重新采集时在 import_ra.py 和 import_npc.py 之后运行 python wiki.py import_exchanges <上游仓库路径>，最后运行 python wiki.py build。原始来源为 npc/re/merchants/barters.yml 的导入表和 db/create_arrow_db.yml，不含自定义商店。

- MCP 的 item_lookup 查询 ra:item:580008 可查看 barters 的兑换材料、精炼门槛和 NPC 位置。barters_uses 反查用途。RequiredItems 是单次兑换要求，保留原表省略的字段。Zeny 为额外费用。
- Openers 记录固定调用和分店，template 指向脚本模板。ConditionalOpeners 是根据店名前缀或同一脚本的变量赋值推断的候选，不能认定当前角色符合职业、菜单或任务要求。坐标仅供定位。
- ra:item:713 的 arrow_crafting_uses 列出空瓶制箭，ra:item:1750 的 arrow_crafting 反查箭矢来源。Make 是同一次制作的产物列表，Amount 是产量。列表每页 10 条，按 totals 和 offset 翻页。

## 装备、礼包与职业技能

使用同一固定提交的 db/re/item_*.yml。运行 python wiki.py import_rewards <上游仓库路径> 生成 database/rathena/rewards.yml，重采 NPC 后运行 python wiki.py build。只提取静态字段和常量引用，不执行道具脚本。

- item_lookup 的 ra:item:500024 返回 reward_links。用 reward_details 查询 kind=reform、item_id=500024、role=result 可以反查改造前装备和材料。其他用途包括 tool、base、material。
- kind=packages 按自选组列出内容。kind=group_db 仅收录使用脚本直接调用 getgroupitem 常量的奖池，保留子组、算法及原始 Rate，不能直接当成百分比。role=box 查内容，role=reward 反查来源。上游示例和测试数据不代表游戏实际开放。
- kind=enchant 查看目标、顺序、槽位、费用和重置。用相同 key 查 enchant_results 的随机、指定和升级候选，entries 为分页片段。randomopt_group 用组名查随机属性范围，randomopt_db 用属性名查编号。Chance 保留原值。沿 next_offset 翻页至空。
- item_lookup 的 ra:skill:147 返回技能授予者、坐标和源文件行。范围限复兴版已引入的 quests/skills 脚本。menu_candidate 表示按数组推断的菜单候选。nearby_evidence 仅为授予前 25 行内的检查与扣除线索，不能拼成必经流程。

### 已复核的技能路线

skill_routes.py 记录六个一转职业的 15 个任务技能。构建时从固定提交生成的 NPC 索引关联坐标和材料。查询 ra:skill:TF_SPRINKLESAND 时，learning_route 按阶段列出交付和领取内容。job_level_exempt 只免除职业等级要求。random_one_of 只选其中一组，不能把各组消耗相加。ra:item:952 的 skill_uses 可反查任务用途。其余技能仍应查 teachers 的脚本证据。升级上游版本时须重新核对行号、菜单和职业条件。

### 二转职业任务技能和国际服参照

second_routes.py 收录 20 个二转任务技能的首次学习路线。与前述一转路线共 35 个，范围仅限当前固定提交的技能任务脚本，不包含所有职业技能。按 ra:skill:KN_CHARGEATK 查询时，learning_route 是复兴版脚本路线，iro_reference 指向单独的社区参照。步骤中的 line 为 NPC 定义行，grant_line 为技能授予行。随机地点、失败消耗和重试描述须结合当前任务阶段核实。

运行 python wiki.py sync_iro 20 --refresh --skills 只更新技能任务页。通过 iro_skill_quest 查询 Knight_Skill_Quest 等页名，返回页面修订号、表格、步骤索引、坐标和图片引用。字段分别分页，顺序号仅表示页面中的顺序，不代表角色进度。图片保留来源和链接，离线覆盖范围见下文。页面和 rAthena 的职业、等级、材料条件不能混用。

## 成长攻略与离线配图

- 运行 python wiki.py sync_iro 60 --refresh --growth 更新社区成长页，再运行 python wiki.py sync_reference_images 同步已登记的插图。sources/iro-local.json 按原 URL 指向本地文件，assets/iro 按内容哈希去重。保留重复出现的位置、图注和原始链接。仅供本地查阅。
- 运行 python wiki.py map_diagrams <本地 rAthena 仓库> 为原图失效的地图生成通行示意图。job_dun 按反叛者任务铁砧位置推定为 job_gun。伊甸园上层采用 moc_para01，机械工匠考场采用 jupe_core2。圣诞村采用 xmas 对应地图。各处替代均在页面单独说明。
- 运行 python wiki.py import_ra <仓库> 更新包含 db/re/quest_db.yml 的静态数据库，再运行 python wiki.py import_eden <仓库> 提取武器候选。运行 python wiki.py import_npc <开发服仓库> 前自动核对同坐标声明，使用原版固定提交生成资料。最后运行 python wiki.py build 与各项验证。
- audit_growth.py 只读配置和脚本，覆盖 jobs、quests/skills、quests/eden 涉及的同坐标组合，tools/verify/growth_overlaps.json 记录已复核的共用情况。按实际加载参数决定是否传 --sweep。发现新冲突先复核并修正源脚本，不要直接扩大豁免范围。静态分析不能证明玩家当前可见性，亦不替代实服交互。
- MCP growth_guide 的 topic=career 和 job=knight 可查一转至三转接待位置，topic=rebirth 查首次进阶。topic=eden 和 level=55 可查两块看板及装备任务。topic=weapons 和 job=Hunter 可查职业武器。quest_steps 返回任务定义及静态刷新地图，动态刷怪、临时加成、跨服差异须另行核实。

## iRO 数据表和目录

用 python wiki.py sync_iro 40 --gaps --refresh 复查外链，python wiki.py sync_iro 4 --tables --refresh 刷新经验和属性表，然后重新构建。目录索引只保留标题和关联条目，结构数据可能只有部分坐标、图表或物品关系。收录统计以当前来源清单为分母，不能代表全站完整率。

MCP 的 iro_table 支持 Base_EXP_Chart、Job_EXP_Chart、Experience 和 Element。先以 table=0 查询带名称的表目录，再传序号和可选的行首值 row。示例为 page=Base_EXP_Chart、table=7、row=260。数字按 iRO 社区页面修订版记录，不能用于判定本服的等级上限。

### iRO 副本离线资料

运行 `python wiki.py sync_iro 41 --instances --refresh` 更新选定的 41 篇副本参考页，再运行 `python wiki.py sync_reference_images` 和 `python wiki.py build` 更新配图与索引。已提取 439 个步骤索引、1,287 次图片引用。通过 MCP 工具 iro_instance 查询，例如 Faceworm_Nest。另有恶魔之塔的 thana_boss 外链使用同名底图代替，原图标注未核实。星座之塔 c_tower 原图失效，只提供本服 1@ch_t 入口层示意，坐标不可直接套用。社区攻略的坐标和奖励保留来源，实际玩法以本服加载脚本为准。古城入门篇的 gl_k 原图失效，按霸肋门德和海因里希两个坐标对照本服 1@gl_k，三处引用使用地图缓存示意图。

其中 36 页有原站步骤索引。另 5 页的原始索引为空，可通过 `iro_instance` 返回的 `international_guide.keywords` 查询单独整理的流程。原站失效的六张魔物图片使用同编号 Divine Pride 配图并标注来源。德瓦他传说的 7 张任务图、兽人的记忆宣传图和悔恨之墓长图已从互联网档案馆的 Imgur 快照恢复。原始链接和快照来源见 `sources/iro-local.json`。离线正文中点击图片可查看本地原图。

EDDA_Fall_of_Glast_Heim、Sanctuary_Purification 和 Airship_Crash 的国际服流程来自官方公告，Infinity_Space 和 Tomb_of_Remorse 的流程来自社区资料。五页的本服脚本说明单列在 `casualro_reference` 中，开发服配置不代表已开放。

## 离线图档

页面通过 `assets/wiki/index.js` 按编号查找 WebP。图档来自本地客户端，仅作外观参考，属性及掉落以所选数据源为准。浏览时无需客户端或 GRF。请勿把完整客户端、GRF 或解包目录放入仓库。

更新图档时先运行 `python -X utf8 wiki.py build`，再使用安装了 Pillow 13 的 Python 执行以下命令。三个参数分别指向含 data.grf 和 rdata.grf 的目录、含 System 和 data 的客户端补丁目录、含 npc 和 db 的服务端根目录。

```text
python -X utf8 tools/build/art.py <客户端目录> <补丁目录> <服务端目录>
python -X utf8 tools/verify/verify_art.py
```

构建器只读取索引匹配的资源。道具图标和大图按资源名复用，每页图集最多 100 张。魔物和 NPC 使用可解析的待机帧，复杂动作使用静态预览。NPC 通过脚本路径、地图、坐标和名称匹配。地图定位使用地图缓存尺寸，缺少尺寸时隐藏坐标标记。地图上的魔物列表表示该地图有对应刷新记录，不代表魔物实时位置。

### 离线世界地图

打开 [世界地图](index.html?group=maps)，选择地区后点击地图格或菱形入口。数字标记表示客户端世界地图在同一入口下收录的楼层或区域数量。点击入口后，在详情顶部选择楼层或分区，缩略图旁的等级取自客户端标注。地上和地下分开显示，未列入世界地图的地点仍可在地图列表搜索。加减按钮可缩放，点击百分比还原全图。地图列表可检索没有世界坐标的地图。已知地点可从详情返回世界地图定位。小地图同时有尺寸和 NPC 记录时，可展开定位菜单标记单个 NPC 或传送点。

地区图及格子坐标取自本地客户端和补丁的 `worldviewdata`，不代表开发服已开放。资料优先引用现有 rAthena 和 iRO 地图，缺少记录的地点只显示客户端名称与图档。客户端标注等级不作为准入条件。更新离线图档后执行

```text
python -X utf8 wiki.py import_world <客户端目录> <补丁目录>
python -X utf8 wiki.py verify_art
```

`data/world.js` 保存地图代码、格子、楼层与标记。仅将用到的地区底图和缺少的小地图提取到 `assets/wiki/world/`，无需启动游戏客户端。

### 宝可梦次元与自定义地图

[宝可梦次元](index.html?group=maps&world=pokemon)沿用世界地图的地理位置，按 DLC 0307 次元向导筛选开放路线。地图列表也收录没有世界坐标的目的地，可搜索宝可梦名称、魔物编号、地图名或代码。普通种群等级以每张地图的出生参数为准。展开条目可查看属性、捕捉标记和刷新间隔。闪光轮换展示候选池，MVP 另列，均为脚本配置，不提供实时存活状态。

原世界和次元均以 prontera 作为逻辑地图代码。次元首都单独使用 prontera2 的小地图和碰撞尺寸。自定义地图按本地 GRF 内成套的场景和地形文件收录，只保存小地图，不推定开放状态。按以下顺序传入 0307 目录、客户端补丁、特色地图文件和可选的完整客户端目录。

    python -X utf8 wiki.py import_dimensions <0307-pokemon> <casual-ro-client-patch> <data_maps_custom.grf> <客户端目录>
    python -X utf8 wiki.py verify_art

## 道具说明与交易限制

道具页的数值和限制来自 `database/rathena/source.json` 指定版本的 Renewal 数据库，按未绑定物品和普通玩家权限展示。原生拍卖、邮件、玩家交易各用自己的标志。插卡、绑定、租赁、地图限制及自定义市场可额外限制操作。介绍和道具图片按客户端补丁的 `System/_/iis.lua` 顺序读取，同号以首次生效为准。未使用外层道具文件。

以下命令在 Wiki 根目录运行，要求补丁来自可信来源。核对工具需要 PyYAML 和包含上游指定提交的服务端仓库，离线加载检查使用补丁自带 Lua 工具。第一步不会修改客户端，候选差异写入 `.deps/item-changes.json`。确认候选后再加 `--apply` 更新客户端说明与 Wiki 来源摘要。

```text
python -X utf8 tools/import/item_descriptions.py <服务端目录> <客户端补丁目录>
python -X utf8 tools/import/item_descriptions.py <服务端目录> <客户端补丁目录> --apply
python -X utf8 wiki.py build
python -X utf8 tools/verify/verify_items.py <客户端补丁目录>
```

`sources/item-review.json` 分别记录缺失模块、客户端缺号、同号身份待核、效果待核和复杂脚本。只有识别到的静态字段、白名单效果及已逐项检查的说明才可自动修正。离线文本比对仅检验 Wiki 与道具池一致，无法证明动态脚本的全部效果。


#### 宝可梦离线图档

    python -X utf8 wiki.py import_pokemon_art <0307-pokemon> <客户端补丁> <pokemon_merged.grf>

先导入次元资料。魔物编号按 mob_db 中的 ClientId、客户端 npcidentity 和 jobname 逐层匹配。只导出 ACT 第一帧站姿，包含多层精灵。道具按 System/_/iis.lua 载入顺序使用已鉴定资源名，相同图档只保存一套。卡片另按 num2cardillustnametable.txt 取插图。图档位于 assets/wiki/pokemon，网页按需加载，MCP 查询不传图像数据。原始 GRF 不随 Wiki 保存。

### 宝可梦精灵蛋

[宝可梦世界 · 精灵蛋图鉴](eggs.html) 位于「随缘仙境特色」。默认按全国编号展示 708 种宝可梦，切换「全部形态」可查看 1,934 颗蛋。点蛋编号查看道具，点魔物编号查看对应形态。Bot 可用 `dlc_search(view="guides", query="精灵蛋图鉴")` 查说明，用 `pokemon_search(group="eggs", query="0001")` 查具体形态，名称、魔物编号和蛋编号也可作为查询词。

运行 `wiki.py build` 会从现有宠物、道具和图标映射重建 `eggs.html`。运行 `wiki.py verify_routes ../casualro-server` 时需要 PyYAML，会逐颗对照本服 DLC 0307 的宠物、魔物和道具库。

[道具数据库 · 宝可梦世界 · 精灵蛋](index.html?group=items&world=pokemon&eggs=all) 可切换全部形态和每种一颗。道具名沿用本服数据库，搜索也支持精灵蛋、形态、全国编号、魔物编号。魔物详情与孵化道具可互相跳转。

图档按道具编号关联，覆盖客户端共用的精灵球图。普通 import_pokemon_art 会保留已导入的独立图档。更新原图时执行以下命令，核对编号、孵化关系、尺寸和原图摘要后生成离线 WebP 与映射。

    python -X utf8 wiki.py import_pokemon_art --eggs <pokeegg目录>
    python -X utf8 wiki.py verify_art

绘制源文件和 eggs.tsv 位于 tools/art/pokemon_eggs。需要重绘时使用已安装 playwright-core 和 Chrome 的环境执行 node tools/art/pokemon_eggs/export.cjs <pokeegg目录>，沿用目录内皮卡丘确认稿与 ACT 模板。导出目录仅含一棵 data，直接对应 GRF 内的 item、collection 和地面精灵路径。皮丘、皮卡丘、雷丘的原有专用图档沿用原名，其他图档沿用对应形态的原始魔物资源名。该操作不会更新客户端道具表。
