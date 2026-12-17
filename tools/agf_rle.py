import sys,struct,zlib
from PIL import Image
def frames(p):
    b=open(p,'rb').read();n,=struct.unpack('<I',b[12:16])
    offs=struct.unpack(f'<{n}I',b[0x4c0:0x4c0+4*n])
    rects=[struct.unpack('<4H',b[0x970+8*i:0x978+8*i]) for i in range(n)]
    base=0x970+8*n;z=base
    while not(b[z]==0x78 and b[z+1] in(1,0x5e,0x9c,0xda)):z+=1
    o=zlib.decompress(b[z:])
    res=[]
    for i in range(n):
        x,y,w,h=rects[i];e=offs[i+1] if i<n-1 else len(o)
        W=struct.unpack(f'<{(e-offs[i])//4}I',o[offs[i]:e])
        px=bytearray(w*h*4);k=0
        for t in W:
            if t&0xff==0: k+=(t>>8)&0xffffff;continue
            if k<w*h:
                a=t&0xff;r=(t>>8)&0xff;g=(t>>16)&0xff;bb=(t>>24)&0xff
                px[k*4:k*4+4]=bytes((r,g,bb,a))
            k+=1
        res.append((Image.frombytes('RGBA',(w,h),bytes(px)),k,w*h))
    return res
if __name__=='__main__':
    fs=frames(sys.argv[1]);C=20;w,h=fs[0][0].size
    print([(k,t) for _,k,t in fs[:8]])
    s=Image.new('RGBA',(w*C,h*((len(fs)+C-1)//C)),(60,60,60,255))
    for i,(f,_,_) in enumerate(fs): s.paste(f,((i%C)*w,(i//C)*h),f)
    s.save(sys.argv[2])
