import re,base64,io,sys,os
from fontTools import subset
from fontTools.ttLib import TTFont
SRC='src/index.src.html'
src=open(SRC,encoding='utf-8').read()
chars=set(src)|set(chr(c) for c in range(0x20,0x7f))|set('‘’“”「」·,.!?')
def ranges(u):
    out=[]
    for part in u.split(','):
        part=part.strip()[2:]
        if '-' in part:
            a,b=part.split('-');out.append((int(a,16),int(b,16)))
        else:
            out.append((int(part,16),int(part,16)))
    return out
def fontcss(pkg,fam):
    css=open(f'node_modules/@fontsource/{pkg}/400.css',encoding='utf-8').read()
    blocks=re.findall(r'@font-face\s*\{(.*?)\}',css,re.S)
    res=[];n=0
    for b in blocks:
        m=re.search(r'url\(\./files/([^)]+?\.woff2)\)',b);ur=re.search(r'unicode-range:\s*([^;]+);',b)
        rg=ranges(ur.group(1))
        used=[c for c in chars if any(a<=ord(c)<=z for a,z in rg)]
        if not used: continue
        f=f'node_modules/@fontsource/{pkg}/files/{m.group(1)}'
        opts=subset.Options();opts.flavor='woff2';opts.layout_features=['*'];opts.notdef_outline=True
        font=TTFont(f);sub=subset.Subsetter(opts);sub.populate(text=''.join(used));sub.subset(font)
        bio=io.BytesIO();font.flavor='woff2';font.save(bio)
        data=base64.b64encode(bio.getvalue()).decode()
        res.append("@font-face{font-family:'%s';font-style:normal;font-weight:400;font-display:block;src:url(data:font/woff2;base64,%s) format('woff2');unicode-range:%s}"%(fam,data,ur.group(1).strip()))
        n+=len(data)
    print(fam,len(res),'slices',n//1024,'KB',file=sys.stderr)
    return '\n'.join(res)
fonts=fontcss('jua','Jua')+'\n'+fontcss('gowun-dodum','Gowun Dodum')
gsap=open('node_modules/gsap/dist/gsap.min.js',encoding='utf-8').read()
import json
cfg=open('cfg.json',encoding='utf-8').read()
band=base64.b64encode(open('audio/band_small.png','rb').read()).decode()
audio=base64.b64encode(open('audio/mix.mp3','rb').read()).decode()
out=src.replace('/*CFG*/','var CFG='+cfg+';').replace('/*BAND*/','data:image/png;base64,'+band).replace('/*AUDIO*/',audio).replace('/*FONTS*/',fonts).replace('/*GSAP*/',gsap.replace('</script>','<\\/script>'))
os.makedirs('out',exist_ok=True)
open('out/index.html','w',encoding='utf-8').write(out)
print(len(out)//1024,'KB',file=sys.stderr)
