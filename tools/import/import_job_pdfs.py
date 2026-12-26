"""Read the user's existing job PDFs locally. Page numbers refer to the original PDF."""
import hashlib
import json
import re
import sys
from pathlib import Path
from wiki_index import ROOT

sys.path[:0]=[str(ROOT/'.deps/pdf'), str(ROOT/'.deps/chinese')]
import pymupdf
from opencc import OpenCC
from PIL import Image

cc=OpenCC('t2s')
OUT=ROOT/'assets/job-pages'
INDEX=ROOT/'database/job-pdfs.json'
NAV=set('仙境全書 最新消息 素質介紹 屬性體型 異常狀態 轉職任務 技能配點 卡片效果 寵物資料 世界地圖 推介網站 隐私权 使 用条款 哈啦區 回列表 文章列表 精華區 板規 水桶 ？樓 回 列 表 圖'.split())


def body(raw, page, total):
    lines=raw.splitlines()
    for n,line in enumerate(lines[:6]):
        if line.strip()==f'{page}/{total}':
            lines=lines[n+1:]
            break
    output=[]
    for line in lines:
        line=re.sub(r'[\ue000-\uf8ff]', '',line).strip()
        if not line or line in NAV or line in ('隐私权 - 使','⭐','銀雪的 RO 筆記本',"G INYUKI'S RO NOTE"):
            continue
        if line.startswith(('輸入 1 或多字元','拜託你看一下的','●','RO 仙境傳說 Online','G INYUKI','本站所有文章禁止','改檔全死','沒有開私服')):
            continue
        line=cc.convert(line)
        if output and len(output[-1])>22 and not re.search(r'[。！？：，」)）]$',output[-1]) and not re.match(r'^(\d+[.)、]|[-⭐🚀💡])',line):
            output[-1]+=line
        else:
            output.append(line)
    cleaned=re.sub(r'(?:英杰确定ガチャ|本格的タワー)[\s\S]{0,120}?DMM GAMES','', '\n'.join(output))
    cleaned=re.sub(r'(?m)^(?:老王加速器|广告dmm.com|首页|版本任务|活动任务|新手任务 \(.+?\)|伊甸园|香水|翻译机任务|\(https://bit.ly/\w+\))$','',cleaned)
    return re.sub(r'\n{2,}','\n',cleaned).strip()


def run(root):
    entries=[]
    for p in sorted(root.glob('*/*.pdf')):
        digest=hashlib.sha256(p.read_bytes()).hexdigest()
        name=re.sub(r'^(?:[\d-]+\.|「职业相关任务」之\s*)','',p.stem)
        record=dict(filename=p.relative_to(root).as_posix(),name=name,sha256=digest,pages=[])
        with pymupdf.open(p) as doc:
            for n,page in enumerate(doc,1):
                raw=page.get_text()
                if n==1:
                    url=re.search(r'https?://[^\s]+',raw[:250])
                    if url:record['url']=url[0]
                text=body(raw,n,len(doc))
                if '\ufffd' in text:raise ValueError(p)
                target=OUT/digest[:16]/f'{n}.webp'
                if not target.is_file():
                    target.parent.mkdir(exist_ok=True, parents=True)
                    pix=page.get_pixmap(matrix=pymupdf.Matrix(2,2),alpha=False,colorspace=pymupdf.csRGB)
                    Image.frombytes('RGB',(pix.width,pix.height),pix.samples).save(target,quality=88,method=2)
                record['pages'].append(dict(page=n,text=text,image=target.relative_to(ROOT).as_posix()))
        entries.append(record)
        if len(entries)%10==0: print(len(entries),p.name,flush=True)
    if not entries:raise ValueError('No job documents in '+str(root))
    INDEX.write_text(json.dumps(entries,ensure_ascii=False,indent=2)+'\n',encoding='utf8',newline='\n')
    print(len(entries),'documents',sum(len(d['pages']) for d in entries),'pages')


if __name__=='__main__':
    run(Path(sys.argv[1]))
