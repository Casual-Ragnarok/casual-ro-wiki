// UI strings are separate from the game terminology in sources/zh-CN.
const locale = (() => {
  const url=new URL(location.href)
  let saved
  try{saved=localStorage.getItem('cro.wiki.lang')}catch{}
  const en=(url.searchParams.get('lang')||saved)==='en'
  const labels={
    '冒险者资料馆　/　Casual RO':'Field Guide / Casual RO','分步攻略目录':'Walkthroughs','转生筹款与 P 点兑换':'Rebirth costs & P points',
    '随缘仙境百科':'RO Encyclopedia','随缘仙境 · 冒险者百科':'Casual RO · Encyclopedia','冒险者百科':'Adventurer’s Encyclopedia',
    '冒险者资料馆　/　离线版':'Field Guide / Offline','资料查询':'Database','冒险手册':'Adventures','本服':'Our server','常用查询':'Popular',
    '攻略书 ↗':'Guides ↗','获取途径 ↗':'Item sources ↗','百科首页':'Home','新手指南':'Getting started','职业与转职':'Jobs & promotion',
    '技能百科':'Skills','道具数据库':'Items','魔物数据库':'Monsters','商店编号':'Shops','世界地图':'Maps','NPC 百科':'NPCs','商店':'Shops','任务攻略':'Quests',
    '副本攻略':'Instances','制作与合成':'Crafting','活动攻略':'Events','EP 章节':'Episodes','随缘仙境特色':'CasualRO',
    '全部来源':'All sources','全部资料':'All entries','搜索结果':'Search results','清除筛选':'Reset','‹ 上一页':'‹ Previous','下一页 ›':'Next ›',
    '搜索道具、职业、地图、NPC 或编号':'Search items, jobs, maps, NPCs or IDs','全局搜索':'Search','资料来源':'Source','百科分类':'Categories',
    '任务限定魔物':'Requires active quest · dropped by','任务限定掉落':'Requires active quest · drops','掉落魔物':'Dropped by','掉落道具':'Drops','栖息地图':'Spawns','魔物编号':'Monsters','来源':'Source','步骤':'Steps','入口':'Entrance',
    '脚本':'Script','地图':'Map','等级':'Level','技能编号':'Skill ID','材料':'Ingredients','类型':'Type','买价':'Buy','卖价':'Sell',
    '重量（十分之一）':'Weight (tenths)','生命值':'HP','基础经验':'Base EXP','职业经验':'Job EXP','最高等级':'Max level',
    '装备等级':'Required level','攻击':'ATK','防御':'DEF','坐标':'Coordinates','时限':'Time limit','目标':'Objectives','起点':'Start',
    '阅读攻略 →':'Read guide →','查看关联资料 →':'Related data →','查关联攻略':'Related guides','对照 iRO 同编号 →':'Compare iRO ID →',
    '上游静态资料，实际开放情况以服务器为准。':'Upstream data. Availability varies by server.',
    '没有匹配的记录':'No matches','试试其他译名、编号或切换资料来源。':'Try another name, ID or source.',
    '在攻略全文中搜索 →':'Search full guides →','正在加载…':'Loading…','资料文件加载失败，请确认 data/portal 目录完整。':'Missing data. Check the data/portal folder.',
    '帝国圣卫军':'Imperial Guard','圣水':'Holy Water','毒药瓶':'Poison Bottle','毕莱特':'Verit','飞空艇坠落地':'Airship Crash',
    '攻略书':'Guides','← 百科首页':'← Home','✿　CASUAL RO　 /　冒险者资料馆':'✿　CASUAL RO / Field Guide','道具与获取途径':'Item sources',
    '查询道具获取途径、魔物分布与 NPC 商店 →':'Items, monsters and shops →','按职业、地图或材料查找。不同地区的任务条件可能有差异，外链需要联网阅读。':'Search by job, map or material. Requirements vary by region. External links need internet access.',
    '掉落、出售和地图来自国际服社区数据库。制作按各自来源列出。数量、掉率和售价可能与本服不同。':'Drops, shops and maps use iRO community data. Recipes cite their sources. Local rates may differ.',
    '名称、编号或地图，例如 929、木乃伊犬、moc_pryd03':'Name, ID or map, e.g. 929, Verit, moc_pryd03',
    '搜索名称、别名、材料、地图或坐标…':'Search names, materials, maps or coordinates…','全部分类':'All categories','全部收录方式':'All formats',
    '摘要':'Summary','结构数据':'Structured data','目录索引':'Index','外链':'Link','查看更多':'Show more','单次消耗':'Ingredients','道具':'Items',
    '魔物及分布':'Monsters','商店位置':'Shop locations','掉落表':'Drops','商品 · 原价 / 折扣价':'Stock · Regular / Discount',
    '国际服数据库 ↗':'iRO database ↗','制作资料 ↗':'Recipe ↗','魔物掉落 · 点击名称查看完整分布':'Dropped by · Select for locations',
    '特殊奖励 · 需要满足领奖条件':'Special rewards · Conditions apply','NPC 商店 · 原价 / 折扣价':'Shops · Regular / Discount',
    '任务奖励 · 注意条件和任选项':'Quest rewards · Conditions apply','任务所需 · 以整组要求为准':'Quest requirements · Check the full set',
    '可用于制作':'Used in','制作书对应成品':'Manual products','道具数据库的任务记录':'Related quests','查看原文 ↗':'Original ↗',
    '查询原料和成品来源 →':'Find ingredients and products →','交叉核对 · iRO Wiki':'Compare · iRO Wiki',
    '暂无匹配数据，可尝试英文名或编号。':'No results. Try a name or ID.','尚未核实获取方式。':'Acquisition not verified.',
    '未收录刷怪地图':'No spawn map recorded','暂无可核实的掉落行':'No verified drops','已打开指定攻略':'Selected guide',
    '任务相关':'Quests','任务技能':'Quest skills','技能资料':'Skill reference','活动相关':'Events','职业相关':'Jobs','副本相关':'Instances','准入相关':'Access','日常相关':'Daily',
    '转职':'Job change','配药':'Pharmacy','四转':'Fourth jobs','三转':'Third jobs','二转':'Second jobs','一转':'First jobs','扩展职业':'Expanded jobs',
    '资料导航':'Resources','技能制作':'Crafting','装备附魔':'Equipment enchantment','制作配方':'Recipe','任务记录':'Quest','韩服官方':'Official kRO','地区待核':'Region unverified',
    '传送点':'Warp','复制节点':'Duplicate','脚本节点':'Script','本地图片':'Local image','联网查看原图':'Online image',
    '文件页':'File page','魔物':'Monster','技能':'Skill','名称待核':'Unverified name','参考表':'Table',
    '待核掉落 · 概率不明、显示为零或缺少地点':'Unverified drops · Unknown rate, zero chance or missing location',
    '名称取自页面链接文字，未核对正式名称。':'Name from the link text. Official spelling unverified.',
    '目录收录 · 未逐页核对':'Listed but not verified individually','随缘仙境 · 官服攻略书':'Casual RO · Guides',
    '获取途径 · 随缘仙境':'Item sources · Casual RO','十字军':'Crusader','强酸瓶':'Acid Bottle','仙人掌刺':'Cactus Needle','筛选':'Filter','无':'None'
  }
  const t=value=>en&&typeof value==='string'&&Object.hasOwn(labels,value)?labels[value]:value
  function setLanguage(lang){
    try{localStorage.setItem('cro.wiki.lang',lang)}catch{}
    url.search=location.search
    url.searchParams.set('lang',lang)
    url.hash=location.hash
    if(globalThis.wikiLayers)url.searchParams.set('world',wikiLayers.mode)
    if(typeof category==='string')url.searchParams.set('group',category)
    for(const id of ['q','src','cat','mode','type']){
      const input=document.getElementById(id)
      if(input)url.searchParams.set(id==='src'?'source':id,input.value)
    }
    location.replace(url)
  }
  document.documentElement.lang=en?'en':'zh-CN'
  document.addEventListener('DOMContentLoaded',()=>{
    const control=document.getElementById('language')
    control.value=en?'en':'zh-CN'
    control.onchange=()=>setLanguage(control.value)
    if(!en)return
    document.title=document.querySelector?.('title')?.dataset.en||t(document.title)
    for(const el of document.querySelectorAll('header,header *,h1,.logo span,#quick span,.foot button,#clear,#more,body>a,body>small,footer a,#src option,#cat option,#mode option')){
      if(el.closest('#language'))continue
      if(el.tagName==='OPTION'&&!el.hasAttribute('value'))el.value=el.textContent
      for(const n of el.childNodes)if(n.nodeType===3)n.nodeValue=t(n.nodeValue.trim())||n.nodeValue
    }
    for(const el of document.querySelectorAll('[placeholder]'))el.placeholder=t(el.placeholder)
  })
  document.addEventListener('click',e=>{
    const link=e.target.closest('a[href]')
    if(!link||link.target==='_blank')return
    const dest=new URL(link.href)
    if(dest.protocol===location.protocol&&dest.host===location.host&&dest.pathname.endsWith('.html')){
      dest.searchParams.set('lang',en?'en':'zh-CN')
      link.href=dest.href
    }
  })
  return {en,t,params:url.searchParams}
})()
