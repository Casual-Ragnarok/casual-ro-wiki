"""Check machine translations against the pinned iRO article, one cell at a time."""
import re

ICON = re.compile(r'\b[\w@-]+\.png\s*', re.I)
MAP = re.compile(r'\(\s*([a-zA-Z0-9_@-]+ \d+/\d+)\s*\)')
NUMBER = re.compile(r'\d+(?:\.\d+)?%?')
ID = re.compile(r'#(\d+)')
NOISE = re.compile(r'国家计生|垃圾邮件|号机车|混蛋|他妈的|王八蛋|全国人民代表大会|全国人大|新唐书|习近平|共产党|中华人民共和国|卧龙挑战敦煌|操你|去死吧|白痴|笨蛋|美元|美金|英镑|人民币|欧元')


def entities(row, dictionaries):
    # Numbers embedded in translated entity names and game IDs are not quantities.
    result = {}
    for group, entries in row.get('facts', {}).get('entities', {}).items():
        names = dictionaries.get(group, {})
        for number, name in entries.items():
            if number in names:
                result.setdefault(number, []).append((name, names[number]))
    return result


def numbers(text):
    # Chinese can name the building before its occupant. Compare whole map references
    # separately and allow reordered clauses, preserving percentages and multiplicity.
    text = MAP.sub('', text).replace('％', '%')
    text = re.sub(r'(?<=\d)\s+%', '%', text)
    text = re.sub(r'(?<=\d), +(?=\d)', ',', text)
    text = re.sub(r'(?<=\d)[, ](?=\d{3}(?!\d))', '', text)
    return sorted(NUMBER.findall(text))


def issue(en, cn, names):
    if en == cn:
        return
    if NOISE.search(cn):
        return 'wording'
    if sorted(MAP.findall(en)) != sorted(MAP.findall(cn)):
        return 'coordinate'
    if '=' in en and any(en.count(op)!=cn.count(op) for op in ('÷','×','+','%')):
        return 'formula'
    if not re.search(r'\d', en + cn):
        return
    source = ICON.sub('', en)
    for number in ID.findall(cn):
        if number in ID.findall(source):
            continue
        for word, zh in names.get(number, []):
            label = zh+' #'+number
            if label in cn and word.casefold() in source.casefold():
                source = re.sub(re.escape(word), '', source, count=1, flags=re.I)
                cn = cn.replace(label, '', 1)
                break
        else:
            return 'entity'
    if numbers(source) != numbers(cn):
        return 'number'


def check(en, cn, names, terms):
    """Fall back only for the unsafe cell. Never discard the whole table row."""
    cells = cn.split(' | ')
    issues = set()
    for i, (source, text) in enumerate(zip(en.split(' | '), cells, strict=True)):
        if terms.get(source.strip().rstrip(':').rstrip()) == text:
            continue
        reason = issue(source, text, names)
        if reason:
            issues.add(reason)
            cells[i] = source
    return ' | '.join(cells), issues
