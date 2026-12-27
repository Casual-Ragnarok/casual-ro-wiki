"""Short bilingual atlas labels. Map membership and order come from the client."""
import re

# Group headings, keyed by the first destination rather than regional message
# numbers (the same number can refer to different entrances on other sheets).
HEADINGS = {
    'tha_t01': ('达纳托斯之塔', 'Thanatos Tower'),
    'mag_dun01': ('诺可罗德洞穴', 'Magma Dungeon'),
    'ice_dun01': ('拉赫冰洞', 'Ice Cave'),
    'ra_san01': ('拉赫神殿圣域', 'Rachel Sanctuary'),
    'abyss_01': ('深渊湖水地下洞穴', 'Abyss Lake'),
    'juperos_01': ('优配擂斯与贝鲁兹', 'Juperos & Verus'),
    'kh_dun01': ('机械娃娃工厂', 'Robot Factory'),
    'alde_dun01': ('艾尔帕兰钟塔', 'Clock Tower'),
    'ein_dun01': ('艾音贝赫矿山', 'Einbech Mine'),
    'mjo_dun01': ('妙勒尼废弃矿场', 'Mjolnir Dead Pit'),
    'lhz_dun01': ('生体研究所', 'Biolabs'),
    'thor_v01': ('托尔火山洞穴', 'Thor Volcano'),
    'gl_cas01': ('克雷斯特汉姆古城', 'Glast Heim'),
    'gef_dun00': ('吉芬地下密穴', 'Geffen Dungeon'),
    'gefenia01': ('葛帔尼亚密穴', 'Geffenia'),
    'niflheim': ('尼芙菲姆', 'Niflheim'),
    'orcsdun01': ('兽人地下洞穴', 'Orc Dungeon'),
    'moc_pryd01': ('梦罗克金字塔', 'Pyramids'),
    'in_sphinx1': ('史芬克斯', 'Sphinx'),
    'prt_sewb1': ('普隆德拉地下水道', 'Prontera Culvert'),
    'iz_dun00': ('依斯鲁得海底洞穴', 'Byalan Dungeon'),
    'pay_dun00': ('斐扬洞穴', 'Payon Cave'),
    'treasure01': ('艾尔贝塔沉船', 'Sunken Ship'),
    'tur_dun02': ('乌龟岛密穴', 'Turtle Island Dungeon'),
    'anthell01': ('蚂蚁地狱密穴', 'Ant Hell'),
    'abbey01': ('无名岛修道院', 'Cursed Monastery'),
    'prt_maze01': ('普隆德拉北森迷宫', 'Labyrinth Forest'),
    'oz_dun01': ('奥兹迷宫', 'Oz Dungeon'),
    'xmas_dun01': ('玩具工厂', 'Toy Factory'),
    'ecl_tdun01': ('彩虹桥高塔', 'Bifrost Tower'),
    'dic_dun01': ('甲虫洞穴', 'Scaraba Hall'),
    'moro_cav': ('火焰洞穴与盆地', 'Flame Cave & Basin'),
    'ama_dun01': ('樱花城洞穴', 'Amatsu Dungeon'),
    'lou_dun02': ('龙之城王陵', 'Louyang Tomb'),
    'ayo_dun01': ('哎哟泰雅古代神殿', 'Ayothaya Temple'),
    'bra_dun01': ('巴西瀑布洞穴', 'Brasilis Dungeon'),
    'lasa_dun01': ('龙巢穴', 'Dragon Nest'),
}

# Named branches and split floors use the local map table and wiki aliases.
# Neither a numeric map suffix nor its position in the menu indicates depth.
AREAS = {
    'ra_san01': ('1层·北区', '1F North'), 'ra_san02': ('1层·西区', '1F West'),
    'ra_san03': ('1层·东区', '1F East'), 'ra_san04': ('1层·南区', '1F South'),
    'ra_san05': ('2层·中央', '2F Center'),
    'juperos_01': ('废墟外部', 'Exterior'), 'juperos_02': ('废墟内部', 'Interior'),
    'jupe_core': ('中心部', 'Core'), 'ver_eju': ('东部废墟', 'East ruins'),
    'ver_tunn': ('外围隧道', 'Tunnel'), 'verus03': ('中央广场', 'Plaza'),
    'verus04': ('考古地', 'Dig site'),
    'gl_cas01': ('城堡1层', 'Castle 1F'), 'gl_cas02': ('城堡2层', 'Castle 2F'),
    'gl_church': ('修道院', 'Abbey'), 'gl_chyard': ('地下公墓', 'Cemetery'),
    'gl_dun01': ('洞穴1层', 'Cave 1F'), 'gl_dun02': ('洞穴2层', 'Cave 2F'),
    'gl_in01': ('室内', 'Interior'), 'gl_step': ('楼梯密穴', 'Stairs'),
    'gl_knt01': ('骑士团1层', 'Knights 1F'), 'gl_knt02': ('骑士团2层', 'Knights 2F'),
    'gl_prison': ('监狱1层', 'Prison 1F'), 'gl_prison1': ('监狱2层', 'Prison 2F'),
    'niflheim': ('亡者国都', 'City'), 'nif_fild01': ('偏远村落', 'Village'),
    'nif_fild02': ('鬼峡谷', 'Valley'),
    'dic_dun01': ('卡米达隧道', 'Tunnel'), 'dic_dun02': ('熔岩区', 'Hall'),
    'dic_dun03': ('梦魇区', 'Nightmare'),
    'moro_cav': ('火焰洞穴', 'Cave'), 'moro_vol': ('火焰盆地', 'Basin'),
    'ama_dun01': ('榻榻米密穴', 'Tatami'), 'ama_dun02': ('地下森林', 'Forest'),
    'ama_dun03': ('地下庙堂', 'Temple'), 'lou_dun02': ('王陵内部', 'Tomb'),
    'lou_dun03': ('审良宫', 'Palace'), 'ayo_dun01': ('神殿迷宫', 'Maze'),
    'ayo_dun02': ('神殿内部', 'Interior'), 'bra_dun01': ('洞穴入口', 'Entrance'),
    'bra_dun02': ('洞穴内部', 'Interior'),
}


def describe(marker):
    maps = marker['maps']
    first = maps[0]['id']
    marker['heading'] = HEADINGS.get(first, (maps[0]['name'], first))
    floors = True
    for entry in maps:
        code = entry['id']
        title = entry.pop('worldTitle')
        match = re.search(r'(地下)?\s*F(\d+)', title)
        if not match:
            match = re.search(r'(地下)?\s*(\d+)\s*[楼层]', entry['name'])
        if code in AREAS or not match:
            entry['short'] = AREAS.get(code, (entry['name'], code))
            floors = False
        elif code.startswith('gl_sew'):
            entry['short'] = ('水道' + match[2] + '层', 'Sewer ' + match[2] + 'F')
            floors = False
        else:
            prefix = '地下' if match[1] else ''
            entry['short'] = (prefix + match[2] + '层', ('B' if prefix else '') + match[2] + 'F')
    marker['floors'] = floors and len({m['short'] for m in maps}) == len(maps)

