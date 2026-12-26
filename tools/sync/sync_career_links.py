"""Follow selected iRO career and growth links, only index targets with readable articles."""
import json
from sync_iro_text import extract,OUT
from sync_iro import BeautifulSoup,ROOT,OUT as FACTS,save,read,parse,requests,hashlib,time,re
from urllib.robotparser import RobotFileParser

PARENTS = ('Eden_Group Merchant Hunter Knight Ranger Mechanic Novice '
           'Gunslinger Ninja TaeKwon_Kid Kagerou Oboro Summoner Star_Emperor Soul_Reaper '
           'Dragon_Knight Imperial_Guard Arch_Mage Elemental_Master Windhawk Troubadour Trouvere '
           'Cardinal Inquisitor Meister Biolo Shadow_Cross Abyss_Chaser Night_Watch Shinkiro '
           'Shiranui Spirit_Handler Sky_Emperor Soul_Ascetic Hyper_Novice').split()
TOPICS = set(('Eden_Group_Equipments_Quests Eden_Merit_Badge Kafra Pushcart Vending '
              'Weight_Limit Discount Enlarge_Weight_Limit Overcharge Buying_Store '
              'Falconry_Mastery Falcon_Assault Peco_Peco_Ride Dragon_Training '
              'Warg_Mastery Warg_Ride Tooth_of_Warg Madogear Madogear_License '
              'High_Speed_Cart_Ram Cart_Cannon Cart_Boost Training_Grounds Arrows').split())

def main():
    path=ROOT/'sources/iro-links.json'
    links=read(path)
    session=requests.Session()
    ua='CasualROWikiReference'
    session.headers['User-Agent']=ua+'/1.0 (private offline reference)'
    rules=RobotFileParser()
    bot=session.get('https://irowiki.org/robots.txt',timeout=15)
    bot.raise_for_status()
    if 'search=yes' not in bot.text:raise RuntimeError('Review indexing rules')
    rules.parse(bot.text.splitlines())
    def get(slug):
        url='https://irowiki.org/wiki/'+slug
        if (ROOT/'.pause-sync').exists():raise SystemExit('paused')
        if not rules.can_fetch(ua,url):return None
        time.sleep(1.25)
        res=session.get(url,timeout=18,allow_redirects=False)
        if res.status_code in (403,429,503):raise SystemExit('paused '+str(res.status_code))
        if res.status_code!=200:
            print('skip',url,res.status_code,flush=True)
            return None
        return res.content.decode('utf8')
    seen=set(links)
    for parent in PARENTS:
        if parent not in links:raise ValueError(parent)
        try:
            html=get(parent)
            if not html:continue
            doc=BeautifulSoup(html,'html.parser')
            for a in doc.select('#mw-content-text a[href^="/wiki/"]'):
                slug=a['href'][6:].split('#')[0]
                if slug in seen or not (slug in TOPICS or re.fullmatch('[A-Za-z_]+_Job_Change_Guide',slug)):continue
                seen.add(slug)
                url='https://irowiki.org/wiki/'+slug
                raw=get(slug)
                if not raw:continue
                article=extract(raw,url)
                facts=parse(raw,url)
                filename=hashlib.sha256(url.encode()).hexdigest()[:24]+'.json'
                save(FACTS/filename,facts)
                save(OUT/filename,article)
                links[slug]=[parent]
                tmp=path.with_suffix('.tmp')
                tmp.write_text(json.dumps(dict(sorted(links.items())),ensure_ascii=False,indent=1)+'\n',encoding='utf8',newline='\r\n')
                tmp.replace(path)
                print(parent,slug,article['revision'],len(article['blocks']),flush=True)
        except (requests.RequestException,ValueError) as err: print(parent,str(err),flush=True)
if __name__=='__main__':main()
