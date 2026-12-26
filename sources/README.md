# 外部资料收录记录

2026-12-27 更新。资料仅供本地查阅，按来源分别记录正文、原页图和人工整理的流程。

地图按代码关联 rAthena 刷怪、NPC、传送目标和 iRO 刷怪、商店记录。中文显示名见 `sources/zh-CN/maps.json`，检索别名见 `sources/map-aliases.json`。本地运行 `python wiki.py import_maps` 读取当前索引中的地图代码和客户端补丁的 `System/_/mis/base/mapInfo.lua`、`data/mapnametable.txt`、`navi_map_krpri.lub`，补充经核对的常用地名及 0101 任务地图名，再运行 `python wiki.py build`。中文名仅供显示与检索，不能据此认定地图在开发服开放。

- ro-docs 转职转生资料共 96 份 PDF、713 页。保留文件名、哈希、页码和可提取的来源网址。截图中的关键操作另作图注，空白或广告页不进入 Bot 的流程。原始文件仍在 ro-docs。
- 本服准入流程见 `content/casualro/entrance-walkthroughs.json`。同一页面分别列出 0101 脚本与 iRO 社区的步骤。MCP 查询时可在标题前加「本服」或「国际服」，也可按本服脚本路径与坐标定位。
- 本服对话商店见 `content/casualro/dialogue-shops.json`。每项报价依次记录道具编号、单价、单次购买上限和发放脚本行号，按 NPC 内部名和脚本路径匹配。仅收录已核实的购买分支，任务赠送不算出售。
- iRO 收录范围含 813 个目录链接和 2 项制作资料。合并 3 个已核对修订号的转职别名后，807 页有本地正文，对应 754 个修订号。另有 4 个失效链接和 1 个纯图片页。英文与机译按修订号对应，供对照阅读。人工整理的 119 条国际服流程独立维护。按修订号与段落编号校订的正文保存在 `content/community/iro/zh-CN/reviewed.json`，构建时同步写入双语阅读页与 MCP 索引。离线缺图有同编号客户端道具图标时标明替代来源。详见 `sources/coverage.json`。
- 风鹰的两种英文拼写、影狼与胧、蜃气楼与不知火分别指向相同修订版。各职业仍可按原名搜索。新增转职攻略中，深渊追踪者页面缺少完整地图号，按上一处位置提供带说明的参考图。机甲资料所引 `auction_03` 地图返回 404，未用其他地图替代。

- [韩国官方指南示例](https://ro.gnjoy.com/guide/runemidgarts/popup/jobChangeQuest.asp?jobgamecode=4258) 按职业页面独立核实，jobgamecode 仅用于定位韩服指南。未核实的页面不靠猜测补齐。
- [RO321 制作表](https://ro.ro321.com/index.php?op=4&page=creation_db) 结合页面通用要求和单项材料，单列制作书和药钵。没有确认整库转载许可，不批量镜像。
- [iRO Wiki](https://irowiki.org/wiki/Main_Page) 通过 Main_Page、Quests、Quest_Table、Access_Quests、Daily_Quest、Classes、Instances、Quest_Skills 发现页面。将页面标识接在 https://irowiki.org/wiki/ 后可回查。正文保留原页、修订号、贡献历史链接和许可信息。自动翻译未逐句校对。图片版权另计。遵守[站点访问说明](https://irowiki.org/robots.txt)，不用于模型训练。

更新时先比对目录标识，再核实目标页正文。遇到拒绝访问就保留待核状态。涉及地区或版本冲突时保存平行记录，附原始证据，不覆盖已有结论。

- [国际服数据库](https://db.irowiki.org/db/item-info/929/) 从道具详情、魔物详情、地图位置和商店货架提取事实，保留每条来源和访问时间。按 [数据库访问规则](https://db.irowiki.org/robots.txt) 仅供离线参考。
- [国际服药剂制作](https://irowiki.org/wiki/Potion_Creation) 用于核对制作材料编号与地区译名。[配药书](https://irowiki.org/wiki/Potion_Books) 用于核对风、水两种抵抗药剂所用魔力矿石。
- [韩服职业攻略示例](https://ro.gnjoy.com/guide/runemidgarts/popup/jobChangeQuest.asp?jobgamecode=7) 的图片来自原页引用的 Gravity 图像服务器。保留来源和原页展示顺序。
