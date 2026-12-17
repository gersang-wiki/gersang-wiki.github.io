"""Decode Gersang RLE AGF sprites (portrait files etc.). frames(path) -> list of RGBA images of the header cell size."""
import sys,struct,zlib
from PIL import Image
def frames(p):
    b=open(p,'rb').read();_,CW,CH,n=struct.unpack('<4I',b[:16])
    offs=struct.unpack(f'<{n}I',b[0x4c0:0x4c0+4*n])
    rects=[struct.unpack('<4H',b[0x970+8*i:0x978+8*i]) for i in range(n)]
    z=0x970+8*n
    while not(b[z]==0x78 and b[z+1] in(1,0x5e,0x9c,0xda)):z+=1
    o=zlib.decompress(b[z:]);res=[]
    for i in range(n):
        x,y,w,h=rects[i];e=offs[i+1] if i<n-1 else len(o)
        W=struct.unpack(f'<{(e-offs[i])//4}I',o[offs[i]:e]);px=bytearray(w*h*4);k=0
        for t in W:
            if t&0xff==0: k+=(t>>8)&0xffffff;continue   # alpha 0 word = skip N transparent pixels
            if k<w*h: px[k*4:k*4+4]=bytes(((t>>8)&0xff,(t>>16)&0xff,(t>>24)&0xff,t&0xff))
            k+=1
        cell=Image.new('RGBA',(CW,CH),(0,0,0,0))
        if w and h: cell.paste(Image.frombytes('RGBA',(w,h),bytes(px)),(x,y))
        res.append(cell)
    return res
if __name__=='__main__':
    fs=frames(sys.argv[1]);C=20;w,h=fs[0].size
    s=Image.new('RGBA',(w*C,h*((len(fs)+C-1)//C)),(60,60,60,255))
    for i,f in enumerate(fs): s.paste(f,((i%C)*w,(i//C)*h),f)
    s.save(sys.argv[2])
