"""Render orientation diagrams from pinned map cells for broken community links."""
from pathlib import Path
import struct,subprocess,sys,zlib
ROOT=Path(__file__).resolve().parents[2]
MAPS={'abyss03':'abyss_03','airplane_01':'airplane_01','c_tower':'1@ch_t','gl_k':'1@gl_k','job_dun':'job_gun','moc_paraup':'moc_para01','jupe_core2':'jupe_core2'}

# Reference diagrams only. Preserve the community map name and all quest coordinates.
# Merchant#ep18_gorge, Merchant#ep18_rachel, Bob#mal, Pinkamenia and Shepherdess#rus10.
MAPS.update(ra_fld10='ra_fild10',ra_fld11='ra_fild11',mal_in='mal_in02',mosc_in='mosk_in',
            mosc_fild02='mosk_fild02',job_dancer='job_duncer',morroc_in='morocc_in',
            hu_in='hu_in01',moc_para='moc_para01',kunlun='gonryun',lutie='xmas',
            prt_maze03_i='prt_mz03_i',moc_pyrd04='moc_pryd04',ayothoya='ayothaya',abyss02='abyss_02')

# Match exact map names in the pinned Renewal cache before using any alias.
for name in ('dic_dun03','ecl_tdun04','himinn','lhz_airport','que_dan02','te_aldecas1','te_prtcas01','ba_lost','har_in01','pay_fild04'):
    MAPS[name]=name

MAPS.update(airship='airplane_01',gloria='te_prtcas01',kafragarten='te_aldecas1',lhz_cu_evt='lhz_cube')

def landmarks(out):
    from PIL import Image,ImageDraw
    for name,points in {'auction_03':[(165,44,'Black Marketeer'),(165,41,'Rune Seller')],
                        'gl_ch_evt':[(114,188,'Diary')]}.items():
        im=Image.new('RGB',(440,245),'#fbf8fa')
        d=ImageDraw.Draw(im)
        d.text((20,12),name+'   /   N ^',fill='#39334a',font_size=20)
        for x,y,label in points:
            v=76+(points[0][1]-y)*32
            d.ellipse((35,v-6,47,v+6),fill='#b94268')
            d.text((65,v-13),label+'  ('+str(x)+', '+str(y)+')',fill='#39334a',font_size=19)
        d.text((20,212),'iRO  /  Coordinates only, no terrain',fill='#85536a',font_size=16)
        im.save(out/(name+'.png'))

def render(repo):
    from import_ra import REV
    from PIL import Image
    data=subprocess.check_output(['git','-C',repo,'show',REV+':db/map_cache.dat'])
    out=ROOT/'assets/diagrams'
    out.mkdir(parents=True,exist_ok=True)
    landmarks(out)
    pos=8
    found=set()
    while pos<len(data):
        name,w,h,size=struct.unpack_from('<12shhi',data,pos)
        pos+=20
        name=name.split(b'\0')[0].decode()
        if name in MAPS.values():
            raw=zlib.decompress(data[pos:pos+size])
            assert len(raw)==w*h
            im=Image.new('RGB',(w,h))
            im.putdata([(239,233,207) if cell==0 else (105,172,190) if cell==3 else (43,54,67) for cell in raw])
            im=im.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
            im.resize((w*2,h*2),Image.Resampling.NEAREST).save(out/(name+'.png'))
            found.add(name)
        pos+=size
    assert found==set(MAPS.values())
if __name__=='__main__':render(sys.argv[1])
