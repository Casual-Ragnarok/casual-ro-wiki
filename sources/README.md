# 外部资料收录记录

资料仅供本地查阅，按来源分别记录正文、原页图和人工整理的流程。

地图按代码关联 rAthena 刷怪、NPC、传送目标和 iRO 刷怪、商店记录。中文显示名见 `sources/zh-CN/maps.json`，检索别名见 `sources/map-aliases.json`。本地运行 `python wiki.py import_maps` 读取当前索引中的地图代码和客户端补丁的 `System/_/mis/base/mapInfo.lua`、`data/mapnametable.txt`、`navi_map_krpri.lub`，补充经核对的常用地名及 0101 任务地图名，再运行 `python wiki.py build`。中文名仅供显示与检索，不能据此认定地图在开发服开放。

- ro-docs 转职转生资料共 96 份 PDF、713 页。保留文件名、哈希、页码和可提取的来源网址。截图中的关键操作另作图注，空白或广告页不进入 Bot 的流程。原始文件仍在 ro-docs。
- 本服准入流程见 `content/casualro/entrance-walkthroughs.json`。同一页面分别列出 0101 脚本与 iRO 社区的步骤。MCP 查询时可在标题前加「本服」或「国际服」，也可按本服脚本路径与坐标定位。
- 本服对话商店见 `content/casualro/dialogue-shops.json`。每项报价依次记录道具编号、单价、单次购买上限和发放脚本行号，按 NPC 内部名和脚本路径匹配。仅收录已核实的购买分支，任务赠送不算出售。
- iRO 目录按修订号合并别名，收录量见 [构建报告](coverage.json)。中英正文与分步攻略分别统计。校订记录在 `content/community/iro/zh-CN/reviewed.json`，以页面修订号和段落编号定位。自动检查数字、地图坐标和术语的结果不计入逐段校订。参考表和索引的中文说明在 `route-index.json`，不推断任务步骤。
- 国际服魔物优先查 [iRO DB](https://db.irowiki.org/)。只有攻略引用时保留原文、修订号和链接。补充属性见 [国际服魔物资料](iro-monster-stats.json)，来自 [Divine Pride](https://www.divine-pride.net/) 的 iRO 分区。查询原页时须选 iRO。同一编号下的攻略称呼、国际服数据库名称和 rAthena 资料分别展示，未确认的掉落和分布留空。
- 构建报告的 `lookup` 中，`monsters_without_db_record` 表示 iRO DB 缺失的编号，其中 `community_monsters` 有其他社区属性记录，`reference_only_monsters` 只有攻略引用。`unnamed_items` 单列原始表未给出名称的道具编号。
- [分服译名](zh-CN/regional.json) 按来源、类别、编号和原文匹配。[NPC 检索名](zh-CN/npc-labels.json) 供搜索使用，保留原始脚本名。固定传送点显示脚本目标地图和坐标。只有内部标识的节点按脚本和地图定位。中文显示名不代表角色可与该节点交互。
- 风鹰的两种英文拼写、影狼与胧、蜃气楼与不知火分别指向相同修订版。各职业仍可按原名搜索。新增转职攻略中，深渊追踪者页面缺少完整地图号，按上一处位置提供带说明的参考图。机甲资料所引 `auction_03` 地图返回 404，未用其他地图替代。

- [韩国官方指南示例](https://ro.gnjoy.com/guide/runemidgarts/popup/jobChangeQuest.asp?jobgamecode=4258) 按职业页面独立核实，jobgamecode 仅用于定位韩服指南。未核实的页面不靠猜测补齐。
- [RO321 制作表](https://ro.ro321.com/index.php?op=4&page=creation_db) 结合页面通用要求和单项材料，单列制作书和药钵。没有确认整库转载许可，不批量镜像。
- [iRO Wiki](https://irowiki.org/wiki/Main_Page) 通过 Main_Page、Quests、Quest_Table、Access_Quests、Daily_Quest、Classes、Instances、Quest_Skills 发现页面。将页面标识接在 https://irowiki.org/wiki/ 后可回查。正文保留原页、修订号、贡献历史链接和许可信息。自动翻译未逐句校对。图片版权另计。遵守[站点访问说明](https://irowiki.org/robots.txt)，不用于模型训练。

更新时先比对目录标识，再核实目标页正文。遇到拒绝访问就保留待核状态。涉及地区或版本冲突时保存平行记录，附原始证据，不覆盖已有结论。

魔物编号对照见 `content/casualro/monster-encounters.json`。按 iRO 页名、修订号和链接文字核对后，在攻略中采用本地 RA 编号。原始页保留原链接。开发服的脚本召唤和地图刷新单列在 `casualRO.spawns`，不计入国际服分布或掉落。注释中预留的编号标为 `reserved`。更新脚本后用 `wiki.py verify_routes` 核对脚本和模组数据库。

- [国际服数据库](https://db.irowiki.org/db/item-info/929/) 从道具详情、魔物详情、地图位置和商店货架提取事实，保留每条来源和访问时间。按 [数据库访问规则](https://db.irowiki.org/robots.txt) 仅供离线参考。
- [国际服药剂制作](https://irowiki.org/wiki/Potion_Creation) 用于核对制作材料编号与地区译名。[配药书](https://irowiki.org/wiki/Potion_Books) 用于核对风、水两种抵抗药剂所用魔力矿石。
- [韩服职业攻略示例](https://ro.gnjoy.com/guide/runemidgarts/popup/jobChangeQuest.asp?jobgamecode=7) 的图片来自原页引用的 Gravity 图像服务器。保留来源和原页展示顺序。
