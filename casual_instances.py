# Kept separate from iRO reference records. No runtime availability claim.
GUIDES = {
    "Infinity_Space": {
        "source": "CasualRO 脚本静态核对，需先确认对应 DLC 已加载",
        "script": "_cro/dlc/0101-zh-cn/npc/re/instances/InfiniteSpace.txt",
        "line": 35,
        "entry": [
            "cmd_fild07",
            58,
            278
        ],
        "npc": "鲁莽的冒险家",
        "steps": [
            "100 级起组队找鲁莽的冒险家。",
            "在同图 (54,280) 的临时出入口进入遗迹。",
            "挑战 50 层，队长每十层开箱。"
        ]
    },
    "Tomb_of_Remorse": {
        "source": "CasualRO 脚本静态核对，需先确认对应 DLC 已加载",
        "script": "_cro/dlc/0202-instances/official-ext/tomb_of_remorse-220/npc/tor.txt",
        "line": 143,
        "entry": [
            "dali02",
            79,
            117
        ],
        "npc": "提亚拉公主",
        "steps": [
            "220 级起组队，队长向提亚拉公主申请。入场冷却 24 小时。",
            "收集过去的碎片，见证王宫回忆。两项探索奖励分别需要八块碎片和两段回忆。",
            "挑战提亚拉和萨克莱，四项委托合计最多 20 枚忏悔宝石。"
        ]
    },
    "EDDA_Fall_of_Glast_Heim": {
        "source": "CasualRO 脚本静态核对，需先确认对应 DLC 已加载",
        "script": "_cro/dlc/0202-instances/official-ext/fall_of_glast_heim-130/npc/fogh.txt",
        "line": 53,
        "entry": [
            "glast_01",
            241,
            290
        ],
        "npc": "奥斯卡",
        "steps": [
            "130 级起向奥斯卡申请剧情路线。",
            "完成剧情后开放古城净化，困难路线还需达到 180 级。",
            "困难路线通过火焰荆棘，击败施密特后找奥斯卡领奖。"
        ]
    },
    "Sanctuary_Purification": {
        "source": "CasualRO 脚本静态核对，需先确认对应 DLC 已加载",
        "script": "_cro/dlc/0202-instances/ep18-ext/sanctuary_purification-99/npc/sp.txt",
        "line": 46,
        "entry": [
            "rachel",
            169,
            237
        ],
        "npc": "杏婉",
        "steps": [
            "组成 1 至 12 人队伍，找杏婉。",
            "按已加载的难度选择体验版（99 级起）或普通版（175 级起）。",
            "队长创建副本，其他队员逐人进入。"
        ]
    }
}

GUIDES['Airship_Crash'] = {
    'source': 'CasualRO 0202-0063，开发服联测。其他服务器需确认已加载选装包。',
    'availability': 'development',
    'entry': ['prontera', 190, 204],
    'script': '_cro/dlc/0201-episodes/EPs/ep19/npc/instances/airship_crash.txt',
    'npc': '飞空艇坠落地接待员',
    'steps': ['99～250 级，1～12 人，队长申请、成员逐人确认，成功入场冷却 3 小时。小怪约 230 级，首领 255、264 级。',
              '第一张图救出五位乘客可解锁第二场首领战。经 (273,253) 前往第二张图。',
              '队长在 1@mjo2 找陶教授 (363,363) 开始调查。米兹 (356,365) 提供个人讨伐，依次击杀 100、200、350 只并交付，分获 1、2、3 个魔力碎石。进度仅在本次副本有效。',
              '队长交给札克 (372,371) 10 个污染碎石，再找札克 (208,365) 开战。击败第一位首领后按救援情况选择是否继续。每人限开一次宝箱。第一阶段奖励 6 或 8 颗魔力珠子，第二阶段为 6、8 或 11 颗。另有 0.7% 或 1.5% 概率获得战靴。背包不足时可在本次副本内整理后重试，奖品不变。']
}
