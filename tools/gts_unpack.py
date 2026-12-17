# Unpack a Gersang .gts/.gcs archive (LZO1X entries). Usage: python3 tools/gts_unpack.py <file.gts> <out dir>  (needs: pip install python-lzo)
import struct,lzo,sys,os
p,outd=sys.argv[1],sys.argv[2];os.makedirs(outd,exist_ok=True)
b=open(p,'rb').read()
i=0x30;n=0;K=None
names=[]
while i+8<len(b):
    hs,nl=struct.unpack('<II',b[i:i+8])
    if hs==0x10 and 0<nl<260: names.append((b[i+8:i+8+nl],'DIR',0));i+=8+nl;continue
    if hs!=0x20 or nl==0 or nl>260: print('stop',hex(i),hs,nl);break
    nm=b[i+8:i+8+nl];j=i+8+nl
    cs,us=struct.unpack('<II',b[j:j+8]);d0=j+8+16
    data=b[d0:d0+cs]
    try: raw=lzo.decompress(data,False,us)
    except Exception as e: raw=None;print('fail',n,e)
    names.append((nm,cs,us))
    if raw is not None: open(f'{outd}/{n:04d}.bin','wb').write(raw)
    n+=1;i=d0+cs
print('entries',n,'end',hex(i),len(b))
import pickle;pickle.dump(names,open(outd+'/names.pkl','wb'))
