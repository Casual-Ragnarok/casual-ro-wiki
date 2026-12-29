"""Import one explicit NPC inventory, sweep manifest and a completed development startup."""
import argparse,collections,csv,hashlib,json,re,sqlite3
from pathlib import Path
from contextlib import closing
from datetime import datetime
from dlc_tools import SOURCE,ROOT,build_catalog

def read(f):
    return f.read_text(encoding='utf-8-sig')

def field(text,pattern,default=''):
    m=re.search(pattern,text,re.M)
    return m[1].strip() if m else default

def extract(p,source):
    raw=read(p)
    text=re.sub(r'/\*.*?\*/',lambda m:'\n'*m[0].count('\n'),raw,flags=re.S)
    portals=[]
    npcs=[]
    for i,line in enumerate(text.splitlines(),1):
        # Expose only static public city links. Scripted warps can be conditional.
        if source.startswith('_cro/dlc/0203-') and '/npc/warps/cities/' in source:
            link=re.fullmatch(r'([\w@]+),(\d+),(\d+),\d+\t+warp\t+([^\t]+)\t+\d+,\d+,([\w@]+),(\d+),(\d+)',line.partition('//')[0].rstrip())
            if link:
                name=link[4].split('::')
                portals.append(dict(map=link[1],x=int(link[2]),y=int(link[3]),name=name[-1],display=name[0].split('#')[0],
                                    target=link[5],value=link[6]+','+link[7],line=i))
        m=re.match(r'^([\w@]+),(\d+),(\d+),\d+\t+(script|shop|cashshop|marketshop|duplicate\([^\t]*\))\t+([^\t]+)\t+([^,\s]+)',line)
        if not m or m[6] in ('-1','FAKE_NPC','HIDDEN_NPC') or not int(m[2])*int(m[3]):continue
        label=m[5].split('::')
        npcs.append(dict(map=m[1],x=int(m[2]),y=int(m[3]),name=label[-1],display=label[0].split('#')[0],line=i))
    header=raw[:6000]
    title=field(header,r'<\s*脚本名称\s*>[ \t]*([^\n]+)',(npcs and npcs[0]['display']) or p.stem)
    intro=field(header,r'<\s*脚本介绍\s*>\s*([^\n]+)')
    if re.search(r'http|密码|密钥|口令|[{};]|^[-*]',intro):intro=''
    if source.startswith(('_cro/dlc/0401-','_cro/dlc/9900-')):npcs=[];intro=''
    module=field(header,r'^\s*id:\s*(\d{4}-\d{4})\s*$')
    return dict(title=title[:90],intro=intro[:180],npcs=npcs,modules={module:title[:90]} if module else {},
                sha256=hashlib.sha256(raw.encode()).hexdigest(),**({'portals':portals} if portals else {}))

# A capability summary does not assert runtime activation.
CAPABILITIES={
 '0000':'依据 DLC 开关选择配置、数据库和脚本入口。',
 '0001':'UTF-8 资源、本地化文字转换与副本显示名支持。',
 '0002':'扩展脚本指令、召唤魔物等级缩放、背包护身符和道具唯一编号。',
 '0003':'职业阶段、封包与 NPC 对话框等服务器规则支持。',
 '0004':'师徒关系与成长记录，登记和出师奖励由 0218 提供。',
 '0102':'数据库、职业开放阶段、对话框、倍率和账号等设置入口。',
 '0300':'通过角色服提供余额、货币划转、邮件和角色服务。',
 '0304':'Alt+L 扩展表情包，支持免费领取、购买、绑定和限时授权。'
}

def subpackages(root,lookup):
    import yaml
    manifests={}
    def entries():
        # A shared NPC can be published from a root catalog without a second
        # script or a duplicate product ID in the base translation header.
        for f in sorted(root.glob('*/dlc.yml')):
            for item in yaml.safe_load(read(f)).get('items',[]) or []:
                if any(path in lookup for path in item.get('core') or []):
                    yield f,item
        for f in sorted(root.glob('*/*/**/dlc.yml')):
            yield f,yaml.safe_load(read(f))
    for f,doc in entries():
        key=str(doc['id'])
        if key in manifests or not re.fullmatch(r'\d{4}-\d{4}',key):raise ValueError(f)
        manifests[key]=dict(dlc=key[:4],id=key,title=doc['title'],manifest=f.relative_to(root.parents[1]).as_posix())
        references=[dict(source=path,status=lookup[path]['status']) for path in doc.get('dependencies') or [] if path in lookup]
        if references:manifests[key]['npc_dependencies']=references
        for path in doc.get('core') or []:
            if path in lookup:lookup[path].setdefault('modules',{})[key]=doc['title']
    for r in lookup.values():
        for key,title in r.get('modules',{}).items():
            manifests.setdefault(key,dict(dlc=key[:4],id=key,title=title,manifest=r['source']))
    for key,m in sorted(manifests.items()):
        rows=[r for r in lookup.values() if key in r.get('modules',{})]
        counts=collections.Counter(r['status'] for r in rows)
        status='no_npc' if not rows else 'mixed' if len(counts)>1 else rows[0]['status']
        m.update(total=len(rows),formal=counts['formal'],sweep=counts['sweep'],off=counts['off'],loaded=len(rows)-counts['off'],status=status)
        yield m

def audit(server,log):
    root=server/'_cro/dlc'
    dev=server/'_cro/local_records/development'
    reasons={r['source']:r['reason'] for r in json.loads(read(dev/'npc_inventory.json'))}
    files={p.relative_to(server).as_posix() for p in root.rglob('*.txt') if 'npc' in p.relative_to(root).parts}
    if files!=reasons.keys():raise ValueError(('请先更新 npc_inventory.json',sorted(files^reasons.keys())[:4]))
    sweep=set(re.findall(r'^npc:\s*(\S+)',read(dev/'npc_sweep.conf'),re.M))
    lines=log.read_bytes().decode('utf8','replace').splitlines()
    end=next((i for i,s in enumerate(lines) if 'map-server is now online' in s.lower() or 'map server is now online' in s.lower()),None)
    if end is None:raise ValueError('未读到地图服就绪标志')
    startup='\n'.join(lines[:end])
    found=re.findall(r'Loading NPC file: (_cro/dlc/\S+\.txt)',startup)
    loaded=set(found)
    if not loaded or len(loaded)!=len(found) or not loaded<=files or not re.search(r"Done loading '\d+' NPCs:",startup) or re.search(r'\[(Error|Fatal Error|Fatal)\]',startup):
        raise ValueError('启动异常、脚本重复或日志不完整，请先核对原服')
    if any(x in startup for x in ('[Warning]: npc_parse','[Warning]: npc_load')):raise ValueError('请先复核 NPC 加载警告')
    if sweep!={s for s,r in reasons.items() if r=='开发走访'} or any(reasons[s] not in ('配置已启用','开发走访') for s in loaded):
        raise ValueError('启动日志与走访清单不一致')
    defs=dict(re.findall(r'^#define CASUALRO_(\w+)\s+(true|false)',read(server/'src/custom/casual.hpp'),re.M))
    groups={'01':'CONTENT','02':'GAMEPLAY','03':'SYSTEMS','04':'PRIVILEGES','99':'DEV_TOOLS'}
    data=dict(snapshot=datetime.fromtimestamp(log.stat().st_ctime).astimezone().isoformat(timespec='seconds'),packages=[],scripts=[],guides=[])
    spots=collections.Counter()
    for folder in sorted(root.glob('[0-9][0-9][0-9][0-9]-*')):
        dlc=folder.name[:4]
        title=field(read(folder/'dlc.yml'),r'^title:[ \t]*(.*)',folder.name)
        enabled=defs.get('DLC_'+dlc)=='true' and (dlc.startswith('00') or all(defs.get('LOAD_'+x)=='true' for x in ('CONTENT',groups[dlc[:2]])) and defs.get('DLC_0000')=='true')
        rows=[]
        for source in sorted(f for f in files if f.startswith('_cro/dlc/'+folder.name+'/')):
            status='off' if source not in loaded else 'sweep' if source in sweep else 'formal'
            reason=reasons[source] if status=='off' else ''
            if status=='off' and reason in ('配置已启用','开发走访'):reason='入口已列出，启动日志未加载'
            if not enabled and status=='off':reason='分组或包开关关闭'
            row=dict(dlc=dlc,package=title,source=source,status=status,reason=reason,**extract(server/source,source))
            if status!='off':spots.update((n['map'],n['x'],n['y']) for n in row['npcs'])
            rows.append(row)
        data['scripts'].extend(rows)
        counts=collections.Counter(r['status'] for r in rows)
        formal,sampled=counts['formal'],counts['sweep']
        state='mixed' if formal and sampled else 'formal' if formal else 'sweep' if sampled else 'off' if rows or not enabled else 'no_npc'
        data['packages'].append(dict(dlc=dlc,title=title,folder=folder.name,capability=CAPABILITIES.get(dlc),configured=enabled,status=state,total=len(rows),
            formal=formal,sweep=sampled,loaded=formal+sampled,off=counts['off'],reasons=dict(collections.Counter(r['reason'] for r in rows if r['reason']))))
    lookup={r['source']:r for r in data['scripts']}
    if lookup.keys()!=files:raise ValueError('DLC 目录未完整覆盖')
    data['modules']=list(subpackages(root,lookup))
    for row in lookup.values():
        for n in row['npcs']:
            if spots[n['map'],n['x'],n['y']]>1:n['shared_tile']=True
    for guide in json.loads(read(ROOT/'content/casualro/dlc-guides.json')):
        deps=set()
        for path,digest in guide.pop('reviewed_dependencies',{}).items():
            if lookup[path]['sha256']!=digest:raise ValueError(('配套脚本已变更',path))
            deps.add(path)
        for step in guide['steps']:
            row=lookup[step['source']]
            npc=next((n for n in row['npcs'] if all(n[k]==step[k] for k in ('map','name','x','y'))),None)
            if not npc or row['dlc']!=guide['dlc'] or guide['reviewed'].get(step['source'])!=row['sha256']:raise ValueError(('NPC 位置或标识变更',step))
            needed={step['source'],*step.get('requires',[])}
            deps.update(needed)
            step.update(status=row['status'] if needed<=loaded else 'off',line=npc['line'],display=npc['display'],sha256=row['sha256'])
            if npc.get('shared_tile'):step['shared_tile']=True
        del guide['reviewed']
        guide['status']='off' if not deps<=loaded else 'sweep' if deps&sweep else 'formal'
        data['guides'].append(guide)
    return data

def reports(data,dev,coverage):
    evidence=collections.defaultdict(set)
    if coverage:
        with closing(sqlite3.connect(coverage.resolve().as_uri()+'?mode=ro',uri=True)) as c:
            for s,r in c.execute("select distinct source,result from npc_coverage where source like '_cro/dlc/%'"):
                evidence[s].add(r)
    confirmed={'read','shop_seen','lesson_advanced','lesson_confirmed','metal_received'}
    partial={'first_page','dialog','menu_seen'}
    tally=collections.Counter()
    with (dev/'dlc_scripts.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(['DLC','脚本','路径','本次加载','未加载原因或走访阻碍','历史交互证据','历史结果'])
        for r in data['scripts']:
            events=evidence[r['source']]
            tier='已读或服务反馈' if events&confirmed else '部分对话' if events&partial else '仅尝试' if events else '无记录' if coverage else '未统计'
            if r['status']!='off':tally[r['dlc'],tier]+=1
            title=r['title']
            w.writerow([r['dlc']+'-'+r['package'],("'"+title if title[:1] in '=+-@' else title),r['source'],r['status'],r['reason'],tier,','.join(sorted(events))])
    report=['# 开发服 DLC 脚本覆盖率',data['snapshot'],'',
        '以地图服启动日志为准，按 npc 目录中的 .txt 文件去重。正式和开发走访互斥。无 NPC 的包不计入脚本分母。未加载原因来自入口检查和走访筛选，不代表脚本运行失败。',
        '历史反馈按当前已加载路径匹配，含读完对白、查看商店或任务进展。部分对话为仅见对白或菜单。两列均不能证明本次启动后已完成任务。'+('' if coverage else '本次未提供走访库，历史列未统计。'),'',
        '|DLC|总数|正式|走访|已加载|未加载|历史反馈|部分对话|未加载原因及份数|','|---|---:|---:|---:|---:|---:|---:|---:|---|']
    # Shared tiles can be deliberate for phased quests or battlefields.
    # Keep evidence distinct from verified runtime collisions.
    tiles=collections.defaultdict(list)
    for r in data['scripts']:
        if r['status']=='off':continue
        for n in r['npcs']:
            if n.get('shared_tile') and n['display']:
                tiles[n['map'],n['x'],n['y']].append((r['dlc'],r['status'],n['display'],r['source'],n['line']))
    pending={k:v for k,v in tiles.items() if len(set(n[0] for n in v))>1}
    with (dev/'dlc_shared_tiles.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(['地图','X','Y','DLC','加载来源','NPC 显示名','路径','行号'])
        for k,entries in sorted(pending.items()):
            for dlc,state,name,path,line in entries:
                w.writerow([*k,'DLC-'+dlc,state,("'"+name if name[:1] in '=+-@' else name),path,line])
    total=[0]*7
    for p in data['packages']:
        dlc=p['dlc']
        vals=[p[k] for k in ('total','formal','sweep','loaded','off')]+[tally[dlc,k] for k in ('已读或服务反馈','部分对话')]
        total=[a+b for a,b in zip(total,vals)]
        why='、'.join(f'{k} × {v}' for k,v in p['reasons'].items()) or ('无 NPC 脚本' if not p['total'] else '—')
        report.append('|'+dlc+' '+p['title']+'|'+'|'.join(map(str,vals))+'|'+why+'|')
    report.append('|合计|'+'|'.join(map(str,total))+'|详见同目录 dlc_scripts.csv|')
    report.extend(['',f'跨包同坐标待复核 {len(pending)} 处。仅统计已加载、静态声明有显示名的 NPC。分阶段显隐及战场控制器可能共用坐标，详见 dlc_shared_tiles.csv。'])
    (dev/'dlc_coverage.md').write_text('\n'.join(report)+'\n',encoding='utf8')
    print(len(data['packages']),report[-3],report[-1])

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('server',type=Path)
    parser.add_argument('--log',required=True,type=Path)
    parser.add_argument('--coverage',type=Path)
    args=parser.parse_args()
    data=audit(args.server,args.log)
    reports(data,args.server/'_cro/local_records/development',args.coverage)
    SOURCE.write_text(json.dumps(data,ensure_ascii=False,indent=1)+'\n',encoding='utf8')
    build_catalog()
