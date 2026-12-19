import re,base64,io,sys,json,os
from fontTools import subset
from fontTools.ttLib import TTFont
vid=open('src/index.src.html',encoding='utf-8').read()
app=open('src/app.src.html',encoding='utf-8').read()
# --- 영상 CSS ---
css=re.search(r'<style>(.*?)</style>',vid,re.S).group(1)
css=css.replace('/*FONTS*/','')
css=re.sub(r'html,body\{.*?\}\n','',css,count=1,flags=re.S)
css=re.sub(r'#vp\{.*?\}\n','',css,count=1,flags=re.S)
css=re.sub(r'#stage\{.*?\}\n','',css,count=1,flags=re.S)
css=re.sub(r'#snd\{.*?\}\n','',css,count=1,flags=re.S)
css=re.sub(r'#snd svg\{.*?\}\n','',css,count=1,flags=re.S)
# --- 영상 JS ---
i0=vid.index("<script>\n(function(){");i1=vid.index("</script>",i0)
js=vid[i0+len("<script>\n"):i1]
def rep(a,b):
    global js
    assert a in js,a[:50]; js=js.replace(a,b)
rep("function fit(){var s=Math.min(innerWidth/1920,innerHeight/1080);stage.style.transform='scale('+s+')';}\naddEventListener('resize',fit);fit();","")
rep("repeat:-1,paused:false","repeat:0,paused:true")
a=js.index("/* ---- 소리:");b=js.index("window.__ready=true;")
js=js[:a]+"window.VID={tl:tl,CFG:CFG,T:T};window.__tl=tl;\n"+js[b:]
js=js.replace("/*CFG*/","var CFG="+open('cfg.json',encoding='utf-8').read()+";")
# --- 글꼴 (앱+영상에 쓰인 글자만) ---
final_pre=app.replace('/*VIDEOCSS*/',css).replace('/*VIDEOJS*/',js)
chars=set(final_pre)|set(chr(c) for c in range(0x20,0x7f))|set('‘’“”「」·,.!?')
def ranges(u):
    out=[]
    for part in u.split(','):
        part=part.strip()[2:]
        if '-' in part:
            a,b=part.split('-');out.append((int(a,16),int(b,16)))
        else:out.append((int(part,16),int(part,16)))
    return out
def fontcss(pkg,fam):
    c=open(f'node_modules/@fontsource/{pkg}/400.css',encoding='utf-8').read()
    res=[]
    for blk in re.findall(r'@font-face\s*\{(.*?)\}',c,re.S):
        m=re.search(r'url\(\./files/([^)]+?\.woff2)\)',blk);ur=re.search(r'unicode-range:\s*([^;]+);',blk)
        rg=ranges(ur.group(1));used=[x for x in chars if any(a<=ord(x)<=z for a,z in rg)]
        if not used:continue
        opts=subset.Options();opts.flavor='woff2';opts.layout_features=['*'];opts.notdef_outline=True
        font=TTFont(f'node_modules/@fontsource/{pkg}/files/{m.group(1)}');sub=subset.Subsetter(opts);sub.populate(text=''.join(used));sub.subset(font)
        bio=io.BytesIO();font.flavor='woff2';font.save(bio)
        res.append("@font-face{font-family:'%s';font-style:normal;font-weight:400;font-display:block;src:url(data:font/woff2;base64,%s) format('woff2');unicode-range:%s}"%(fam,base64.b64encode(bio.getvalue()).decode(),ur.group(1).strip()))
    return '\n'.join(res)
fonts=fontcss('jua','Jua')+'\n'+fontcss('gowun-dodum','Gowun Dodum')
gsap=open('node_modules/gsap/dist/gsap.min.js',encoding='utf-8').read().replace('</script>','<\\/script>')
band=base64.b64encode(open('audio/band_small.png','rb').read()).decode()
audio=base64.b64encode(open('audio/mix.mp3','rb').read()).decode()
out=final_pre.replace('/*FONTS*/',fonts).replace('/*GSAP*/',gsap).replace('/*BAND*/','data:image/png;base64,'+band).replace('/*AUDIO*/',audio)
os.makedirs('out',exist_ok=True)
open('out/app.html','w',encoding='utf-8').write(out)
print(len(out)//1024,'KB')
