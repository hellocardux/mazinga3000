"""Generate a local multi-resolution Windows icon using the standard library."""
import struct
from pathlib import Path

def icon_image(size):
    pixels=bytearray()
    for y in range(size-1,-1,-1):
        for x in range(size):
            u,v=(x+.5)/size,(y+.5)/size
            dx=max(.12-u,0,u-.88)
            dy=max(.12-v,0,v-.88)
            inside=dx*dx+dy*dy<=.12**2
            # Stylized M with two vertical stems and diagonal center.
            mark=(.23<=u<=.32 and .26<=v<=.75) or (.68<=u<=.77 and .26<=v<=.75) or (.28<=u<=.51 and abs(v-(.29+(u-.28)*1.25))<.055) or (.49<=u<=.72 and abs(v-(.29+(.72-u)*1.25))<.055)
            r,g,b=(245,249,255) if mark else (41,75,121)
            pixels.extend((b,g,r,255 if inside else 0))
    mask=bytes(((size+31)//32)*4*size)
    return struct.pack("<IiiHHIIiiII",40,size,size*2,1,32,0,len(pixels),0,0,0,0)+pixels+mask

def main():
    sizes=(16,32,48,64,128,256)
    images=[icon_image(s) for s in sizes]
    offset=6+16*len(sizes)
    entries=[]
    for size,data in zip(sizes,images):
        entries.append(struct.pack("<BBBBHHII",size%256,size%256,0,0,1,32,len(data),offset))
        offset+=len(data)
    path=Path(__file__).parent/"build_assets"/"mazinga_next.ico"
    path.parent.mkdir(exist_ok=True)
    path.write_bytes(struct.pack("<HHH",0,1,len(sizes))+b"".join(entries)+b"".join(images))
    print(path)
if __name__=="__main__": main()
