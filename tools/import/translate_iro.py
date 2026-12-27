"""Optional offline reading aid. Never overwrite a verified walkthrough."""
from pathlib import Path
import json,re,sys,hashlib,time
from collections import Counter
from wiki_index import ROOT,read

sys.path.insert(0,str(ROOT/'.deps/translation'))
import ctranslate2
import sentencepiece
MODEL=ROOT/'.deps/translate-en_zh-1_9'
OUT=ROOT/'database/iro-zh'
OUT.mkdir(exist_ok=True)
tok=sentencepiece.SentencePieceProcessor(model_file=str(MODEL/'sentencepiece.model'))
model=ctranslate2.Translator(str(MODEL/'model'),device='cpu',compute_type='int8',intra_threads=3,inter_threads=3)
names={k:read('sources/zh-CN/'+k+'.json') for k in ['jobs','items','mobs','skills','instances']}
base={**names['jobs'],**names['instances'],'prontera':'普隆德拉','geffen':'吉芬','alberta':'艾尔贝塔','morroc':'梦罗克','izlude':'依斯鲁得',
      'payon':'斐扬','comodo':'克魔岛','lighthalzen':'里希塔乐镇','juno':'朱诺','al de baran':'艾尔帕兰','kafra':'卡普拉',
      'zeny':'Zeny','base level':'Base 等级','job level':'Job 等级','job class':'职业','base experience':'基础经验','job experience':'职业经验',
      'experience':'经验','job change':'转职','npc':'NPC','npcs':'NPC','skill points':'技能点','quest log':'任务日志','quest window':'任务窗口',
      'quest':'任务','hunts':'狩猎','quest reward(s)':'任务奖励','requirements':'条件','rewards':'奖励','item(s)':'道具','map':'地图',
      'item(s) (consumed)':'消耗道具','item(s) (not consumed)':'所需道具（不消耗）','location':'位置','monsters':'魔物','monster':'魔物',
      'quest prerequisite(s)':'前置任务','none':'无','amount':'数量','name':'名称','party':'队伍','skills':'技能','notes':'备注',
      'see also':'另见','overview':'概览','cooldown':'冷却时间','level':'等级','weight':'重量','item':'道具'}
maps=r'(?:\([a-zA-Z0-9_@-]+ \d+/\d+\)|\b\w+_\w+\b|https?://\S+|[A-Za-z0-9_-]+\.png|\b(?:HP|SP|NPC|MVP|EXP|ATK|DEF|STR|INT|LUK|DEX|AGI|VIT|MDEF|MATK|ASPD)\b)'
protected=re.compile(r'X\d+')
digits=re.compile(r'\d+(?:\.\d+)?')
cache={}


def prepare(article,key):
    fact=read('database/pages/'+key+'.json')
    table=dict(base)
    for group,items in fact.get('entities',{}).items():
        terms=names.get({'item':'items','mob':'mobs','monster':'mobs','skill':'skills'}.get(group),{})
        for i,word in items.items():
            if i in terms and len(word)>2 and word[0].isalpha():
                table[word.lower()]=terms[i]+' #'+i
    rex=re.compile(maps+r'|(?<![\w])(?:'+'|'.join(re.escape(t) for t in sorted(table,key=len,reverse=True))+r')(?![\w])',re.I)
    def segment(s):
        refs=[]
        def wrap(m):
            refs.append(table.get(m[0].lower(),m[0]))
            return 'X'+str(len(refs))
        masked=rex.sub(wrap,re.sub(r'\b[\w@-]+\.png\s*','',s))
        if re.search(r'X\d+',s):return s,'X1',[s]
        return s,masked,refs
    groups=[]
    for typ,s in article['blocks']:
        pieces=re.split(r'(\s+\|\s+|(?<=[.?!])\s+(?=[A-Z]))',s) if len(s)>150 or typ=='tr' else [s]
        groups.append([segment(p) for p in pieces])
    return groups


def render(segment):
    src,masked,refs=segment
    def replace(s):
        return protected.sub(lambda m:refs[int(m[0][1:])-1],s)
    if not re.search('[a-zA-Z]{2}',protected.sub('',masked)):
        return replace(masked)
    out=cache.get(masked,'')
    if ('<unk>' in out or not re.search('[一-龥]',out) or Counter(protected.findall(out))!=Counter(protected.findall(masked))
            or sorted(digits.findall(masked))!=sorted(digits.findall(out))
            or re.search(r'(.)\1{6}|(.{2,15})\2{3}',out) or len(out)>len(src)*2+20):
        return replace(masked)
    return replace(out)


def process(batch):
    needed={}
    for _,_,gs in batch:
        for group in gs:
            for _,s,_ in group:
                if s not in cache and len(s)<480 and re.search('[a-zA-Z]{2}',protected.sub('',s)):
                    needed[s]=None
    if needed:
        encoded=tok.encode(list(needed),out_type=str)
        results=model.translate_batch(encoded,beam_size=1,max_decoding_length=180,max_batch_size=40,repetition_penalty=1.06)
        for s,out in zip(needed,results):
            cache[s]=''.join(out.hypotheses[0]).replace('▁',' ').strip() if len(out.hypotheses[0])<180 else ''
    for path,article,groups in batch:
        texts=[''.join(render(seg) for seg in g) for g in groups]
        dst=OUT/path.name
        dst.with_suffix('.tmp').write_text(json.dumps(dict(revision=article['revision'],engine='Argos en-zh 1.9',blocks=texts),ensure_ascii=False,indent=2)+'\n',encoding='utf8',newline='\n')
        dst.with_suffix('.tmp').replace(dst)


def main():
    start=time.time()
    batch=[]
    pages=[]
    for p in sorted((ROOT/'database/iro-text').glob('*.json')):
        a=read(p)
        if (OUT/p.name).exists() and read(OUT/p.name).get('revision')==a['revision'] and '--refresh' not in sys.argv:
            continue
        pages.append((p,a))
    pages.sort(key=lambda pair:('Job_Change' not in pair[1]['url'],'Skill_Quest' not in pair[1]['url'],'Quest' not in pair[1]['url']))
    for n,(p,a) in enumerate(pages,1):
        batch.append((p,a,prepare(a,p.stem)))
        if len(batch)>=10 or n==len(pages):
            process(batch)
            batch=[]
            print(n,len(cache),round(time.time()-start,1),flush=True)
            if (ROOT/'.pause-translate').exists():break


if __name__=='__main__':main()
