"""Image-only index shared by offline artwork importers."""
import struct, zlib

files={}
def index(f):
 h=f.open('rb')
 h.seek(30);h.seek(46+struct.unpack('<I',h.read(4))[0])
 n,m=struct.unpack('<II',h.read(8))
 b=zlib.decompress(h.read(n));i=0
 while i<len(b):
  j=b.index(0,i)
  name=b[i:j].lower().replace(b'/',b'\\')
  n,_,size,flag,pos=struct.unpack_from('<IIIBI',b,j+1);i=j+18
  if name.endswith((b'.bmp',b'.spr',b'.act',b'.jpg',b'.png')) and flag==1:
   files[name]=(h,pos+46,n)
def read(k):
 h,pos,n=files[k];h.seek(pos);return zlib.decompress(h.read(n))
