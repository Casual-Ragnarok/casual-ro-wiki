"""Render orientation diagrams from pinned map cells for broken community links."""
from pathlib import Path
import struct,subprocess,sys,zlib
ROOT=Path(__file__).resolve().parents[2]
MAPS={'abyss03':'abyss_03','airplane_01':'airplane_01','c_tower':'1@ch_t','gl_k':'1@gl_k','job_dun':'job_gun','moc_paraup':'moc_para01','jupe_core2':'jupe_core2'}

# Match exact map names in the pinned Renewal cache before using any alias.
for name in ('dic_dun03','ecl_tdun04','himinn','lhz_airport','que_dan02','te_aldecas1','te_prtcas01'):
    MAPS[name]=name

def render(repo):
    from import_ra import REV
    from PIL import Image
    data=subprocess.check_output(['git','-C',repo,'show',REV+':db/map_cache.dat'])
    out=ROOT/'assets/diagrams'
    out.mkdir(parents=True,exist_ok=True)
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
