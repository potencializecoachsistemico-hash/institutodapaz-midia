"""Vídeo v3 do Instituto da Paz: 3 estilos visuais que se alternam.

Uso:
    from video3 import make_video3
    make_video3(cenas, "saida.mp4", estilo="ouro"|"papel"|"conversa", logo_path=".../logo.png")

Cada cena: {"d": segundos, "texto": "frase com <br> e <em>destaque</em>", "label"?: str,
            "cta"?: true, "sub"?: str, "quem"?: "ela"|"ele"|"lauro" (só no estilo conversa)}
O 1º quadro já mostra a frase inteira do gancho (vira a capa do vídeo).
Áudio: usa make_audio do video2.py (trilha oficial) se existir; senão, vídeo mudo.
"""
import base64, os, subprocess, tempfile, json

FPS = 30
W, H = 1080, 1920

CSS_COMUM = """
*{margin:0;padding:0;box-sizing:border-box}
body{width:1080px;height:1920px;overflow:hidden;-webkit-font-smoothing:antialiased}
.w{display:inline-block;position:relative;will-change:transform,opacity}
#prog{position:absolute;top:96px;left:80px;right:80px;display:flex;gap:10px;z-index:9}
#prog b{flex:1;height:7px;border-radius:4px;overflow:hidden;position:relative}
#prog b i{position:absolute;inset:0;width:0}
#grain{position:absolute;inset:0;width:1080px;height:1920px;pointer-events:none}
"""

HTML_OURO = """<html><head><meta charset="utf-8"><style>__CSS__
body{background:#090806;font-family:'Montserrat',sans-serif;color:#fff}
#bg{position:absolute;inset:-200px}
#prog b{background:rgba(255,255,255,.18)} #prog b i{background:linear-gradient(90deg,#F6E3A1,#D4AF37)}
#marca{position:absolute;top:150px;left:80px;display:flex;align-items:center;gap:22px;z-index:5}
#marca img{height:118px}
#marca div{font-size:30px;font-weight:700;letter-spacing:.06em;color:#E9DDBF;line-height:1.25}
#marca div small{display:block;font-size:24px;font-weight:600;color:#B9A570;letter-spacing:.14em;text-transform:uppercase}
#box{position:absolute;left:80px;right:120px;top:430px;bottom:470px;display:flex;flex-direction:column;justify-content:center}
#label{font-size:34px;font-weight:800;letter-spacing:.24em;text-transform:uppercase;color:#D4AF37;margin-bottom:34px;display:flex;align-items:center;gap:20px}
#label i{display:block;height:5px;width:0;background:#D4AF37;border-radius:3px}
#texto{font-weight:900;line-height:1.06;letter-spacing:-.025em}
.hl{background:linear-gradient(100deg,#FFF1BF,#E8C25A 45%,#B8892B);-webkit-background-clip:text;background-clip:text;color:transparent;position:relative}
.hlw{position:relative;display:inline}
.hlw u{position:absolute;left:0;bottom:.02em;height:.09em;border-radius:.05em;background:linear-gradient(90deg,#F6E3A1,#D4AF37);width:0;text-decoration:none}
#sub{margin-top:40px;font-size:44px;font-weight:600;color:#E7DFCF;line-height:1.3}
#cta{position:absolute;inset:0;display:none;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:0 90px 160px}
#cta img{height:430px;margin-bottom:60px;filter:drop-shadow(0 0 40px rgba(212,175,55,.45))}
#cta h2{text-wrap:balance;font-size:84px;font-weight:900;line-height:1.08;letter-spacing:-.02em}
#cta .btn{margin-top:56px;background:linear-gradient(100deg,#F6E3A1,#D4AF37 50%,#A8802A);color:#14110B;font-weight:900;font-size:54px;padding:34px 64px;border-radius:999px;box-shadow:0 0 70px rgba(212,175,55,.5)}
#cta p{margin-top:34px;font-size:40px;font-weight:600;color:#E7DFCF}
</style></head><body>
<canvas id="bg" width="740" height="1160" style="width:1480px;height:2320px"></canvas>
<div id="prog"></div>
<div id="marca"><img src="__LOGO__"><div>Lauro Henrique<small>Instituto da Paz</small></div></div>
<div id="box"><div id="label"></div><div id="texto"></div><div id="sub"></div></div>
<div id="cta"><img src="__LOGO__"><h2 id="ctah"></h2><div class="btn">Comente TESTE</div><p id="ctap"></p></div>
<canvas id="grain" width="540" height="960" style="opacity:.09;mix-blend-mode:overlay"></canvas>
<script>__JS__
function fundo(t,u){const g=document.getElementById('bg').getContext('2d');g.fillStyle='#090806';g.fillRect(0,0,740,1160);
 const blob=(x,y,r,c)=>{const gr=g.createRadialGradient(x,y,0,x,y,r);gr.addColorStop(0,c);gr.addColorStop(1,'rgba(0,0,0,0)');g.fillStyle=gr;g.fillRect(0,0,740,1160)};
 blob(370+170*Math.sin(t*.35),330+90*Math.cos(t*.27),520,'rgba(140,105,35,.55)');
 blob(250+120*Math.cos(t*.22),900+80*Math.sin(t*.31),420,'rgba(90,62,18,.45)');
 blob(560,640+60*Math.sin(t*.4),300,'rgba(212,175,55,'+(.10+.10*Math.exp(-u*3))+')');
 grain(t)}
function cena(c,i){
 document.getElementById('label').innerHTML=c.label?'<span>'+c.label+'</span><i></i>':'';
 const box=document.getElementById('box'),cta=document.getElementById('cta');
 if(c.cta){box.style.display='none';cta.style.display='flex';document.getElementById('ctah').innerHTML=limpa(c.texto);document.getElementById('ctap').textContent=c.sub||'Link no perfil @institutodapaz';return}
 box.style.display='flex';cta.style.display='none';
 document.getElementById('texto').innerHTML=palavras(c.texto,'hl');
  document.getElementById('sub').textContent=c.sub||'';
 ajusta(document.getElementById('texto'),165,80,document.getElementById('box'),i)}
function anima(c,u,i,last){
 if(c.cta){const k=ease(u/.5);const cta=document.getElementById('cta');cta.style.opacity=k;cta.querySelector('img').style.transform='scale('+(0.85+0.15*back(u/.7))+')';
  const b=cta.querySelector('.btn');b.style.transform='scale('+(u<.6?back((u-.15)/.45):1+0.045*Math.max(0,Math.sin((u-.6)*5.5)))+')';return}
 entra(u,i===0,0.055,46);
 document.querySelectorAll('#texto .hlw u').forEach(x=>x.style.width=(100*ease((u-(i===0?0:.35))/.45))+'%');
 const li=document.querySelector('#label i');if(li)li.style.width=(120*ease(u/.5))+'px';
 const sai=Math.max(0,Math.min(1,(c.d-u)/.2));document.getElementById('box').style.opacity=sai;
 document.getElementById('box').style.transform='translateY('+(-(1-sai)*40)+'px) scale('+(1+0.025*Math.min(u/c.d,1))+')'}
</script></body></html>"""

HTML_PAPEL = """<html><head><meta charset="utf-8"><style>__CSS__
body{background:#F2EADC;font-family:'Lora',serif;color:#221B12}
#bg{position:absolute;inset:0;background:radial-gradient(120% 70% at 30% 20%,#FBF6EC,#F1E7D6 55%,#E6D8BF)}
#prog b{background:rgba(34,27,18,.14)} #prog b i{background:#A8802A}
#num{position:absolute;right:70px;top:150px;font-family:'Montserrat';font-weight:900;font-size:230px;line-height:1;color:transparent;-webkit-text-stroke:3px rgba(168,128,42,.45)}
#marca{position:absolute;left:80px;top:170px;font-family:'Montserrat';font-size:28px;font-weight:800;letter-spacing:.2em;text-transform:uppercase;color:#8A6A23}
#marca small{display:block;margin-top:8px;font-size:26px;letter-spacing:.06em;font-weight:600;text-transform:none;color:#6B5A3E}
#box{position:absolute;left:90px;right:110px;top:470px;bottom:500px;display:flex;flex-direction:column;justify-content:center}
#label{font-family:'Montserrat';font-size:32px;font-weight:800;letter-spacing:.22em;text-transform:uppercase;color:#A8802A;margin-bottom:36px}
#texto{font-weight:600;line-height:1.14;letter-spacing:-.01em}
.hl{font-style:italic;font-weight:700;color:#7A5714}
.hlw{position:relative;display:inline;z-index:1}
.hlw u{position:absolute;left:-.06em;right:-.12em;bottom:.08em;height:.42em;z-index:-1;text-decoration:none;background:#EBC860;opacity:.75;border-radius:.2em .5em .3em .6em;transform-origin:left;transform:scaleX(0) rotate(-1deg)}
#sub{margin-top:40px;font-family:'Montserrat';font-size:42px;font-weight:600;color:#4A3D2A;line-height:1.3}
#rod{position:absolute;left:0;right:0;bottom:430px;text-align:center}
#rod img{height:170px;filter:drop-shadow(0 4px 10px rgba(80,55,10,.25))}
#cta{position:absolute;inset:0;display:none;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:0 100px 140px}
#cta h2{text-wrap:balance;font-size:92px;font-weight:700;line-height:1.1}
#cta .btn{margin-top:60px;background:#221B12;color:#F6E7B8;font-family:'Montserrat';font-weight:900;font-size:52px;padding:34px 64px;border-radius:999px}
#cta p{margin-top:34px;font-family:'Montserrat';font-size:40px;font-weight:600;color:#4A3D2A}
#cta img{height:340px;margin-bottom:50px}
</style></head><body>
<div id="bg"></div><div id="prog"></div><div id="num"></div>
<div id="marca">Instituto da Paz<small>Lauro Henrique</small></div>
<div id="box"><div id="label"></div><div id="texto"></div><div id="sub"></div></div>
<div id="rod"><img src="__LOGO__"></div>
<div id="cta"><img src="__LOGO__"><h2 id="ctah"></h2><div class="btn">Comente TESTE</div><p id="ctap"></p></div>
<canvas id="grain" width="540" height="960" style="opacity:.10;mix-blend-mode:multiply"></canvas>
<script>__JS__
function fundo(t,u){grain(t)}
function cena(c,i){
 document.getElementById('num').textContent=c.cta?'':String(i+1).padStart(2,'0');
 document.getElementById('label').textContent=c.label||'';
 const box=document.getElementById('box'),cta=document.getElementById('cta');
 document.getElementById('rod').style.display=c.cta?'none':'block';
 if(c.cta){box.style.display='none';cta.style.display='flex';document.getElementById('ctah').innerHTML=limpa(c.texto);document.getElementById('ctap').textContent=c.sub||'Link no perfil @institutodapaz';return}
 box.style.display='flex';cta.style.display='none';
 document.getElementById('texto').innerHTML=palavras(c.texto,'hl');
  document.getElementById('sub').textContent=c.sub||'';
 ajusta(document.getElementById('texto'),150,78,document.getElementById('box'),i)}
function anima(c,u,i,last){
 if(c.cta){const k=ease(u/.5);const cta=document.getElementById('cta');cta.style.opacity=k;cta.style.transform='translateY('+(1-k)*40+'px)';
  cta.querySelector('.btn').style.transform='scale('+(u<.6?back((u-.15)/.45):1+0.04*Math.max(0,Math.sin((u-.6)*5.5)))+')';return}
 entra(u,i===0,0.06,34,true);
 document.querySelectorAll('#texto .hlw u').forEach(x=>x.style.transform='scaleX('+ease((u-(i===0?0:.4))/.5)+') rotate(-1deg)');
 const n=document.getElementById('num');n.style.opacity=ease(u/.4);n.style.transform='translateY('+(1-ease(u/.5))*30+'px)';
 const sai=Math.max(0,Math.min(1,(c.d-u)/.22));const b=document.getElementById('box');b.style.opacity=sai;b.style.transform='translateX('+(-(1-sai)*60)+'px)'}
</script></body></html>"""

HTML_CONVERSA = """<html><head><meta charset="utf-8"><style>__CSS__
body{background:#ECE3D3;font-family:'Montserrat',sans-serif;color:#1C1710}
#bg{position:absolute;inset:0;background:linear-gradient(#F4EDE1,#E7DCC8)}
#prog{display:none}
#top{position:absolute;left:0;right:0;top:0;height:300px;background:#16130E;display:flex;align-items:flex-end;gap:26px;padding:0 70px 44px;z-index:5;box-shadow:0 8px 30px rgba(0,0,0,.25)}
#top img{height:120px;width:120px;object-fit:contain;background:#000;border-radius:50%;padding:10px;border:3px solid #D4AF37}
#top h1{font-size:44px;font-weight:800;color:#fff}
#top p{font-size:30px;font-weight:600;color:#D4AF37;margin-top:6px}
#chat{position:absolute;left:56px;right:56px;top:330px;bottom:430px;overflow:hidden}
#lista{position:absolute;left:0;right:0;top:20px;display:flex;flex-direction:column;gap:30px}
.b{max-width:82%;font-size:58px;line-height:1.22;font-weight:600;padding:30px 38px;border-radius:40px;box-shadow:0 6px 18px rgba(60,40,10,.12);transform-origin:bottom left}
.b small{display:block;font-size:26px;font-weight:800;letter-spacing:.14em;text-transform:uppercase;margin-bottom:10px;opacity:.7}
.ela{align-self:flex-start;background:#fff;border-bottom-left-radius:10px}
.ele{align-self:flex-end;background:#D9E7D2;border-bottom-right-radius:10px;transform-origin:bottom right}
.lauro{align-self:center;max-width:92%;text-align:center;background:#16130E;color:#fff;border-radius:34px;font-weight:700}
.lauro small{color:#D4AF37;opacity:1}
.b em{font-style:normal;background:linear-gradient(transparent 55%,rgba(235,200,96,.85) 55%);padding:0 .05em}
.lauro em{background:none;color:#F0CF6A}
.dig{align-self:flex-start;background:#fff;padding:26px 34px;border-radius:40px;display:flex;gap:12px}
.dig.d{align-self:flex-end;background:#D9E7D2}.dig.c{align-self:center;background:#16130E}
.dig i{width:18px;height:18px;border-radius:50%;background:#9A8B70;display:block}
#gancho{position:absolute;left:70px;right:70px;bottom:470px;font-weight:900;font-size:84px;line-height:1.05;letter-spacing:-.02em;color:#16130E;text-wrap:balance}
#gancho em{font-style:normal;color:#A8802A}
#cta{position:absolute;inset:0;display:none;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:0 90px 140px;background:#16130E;color:#fff;z-index:8}
#cta img{height:380px;margin-bottom:56px}
#cta h2{text-wrap:balance;font-size:86px;font-weight:900;line-height:1.08}
#cta .btn{margin-top:56px;background:linear-gradient(100deg,#F6E3A1,#D4AF37 50%,#A8802A);color:#14110B;font-weight:900;font-size:52px;padding:34px 64px;border-radius:999px}
#cta p{margin-top:34px;font-size:40px;font-weight:600;color:#E7DFCF}
</style></head><body>
<div id="bg"></div><div id="prog"></div>
<div id="top"><img src="__LOGO__"><div><h1>__TITULO__</h1><p>Instituto da Paz · Lauro Henrique</p></div></div>
<div id="chat"><div id="lista"></div></div><div id="gancho"></div>
<div id="cta"><img src="__LOGO__"><h2 id="ctah"></h2><div class="btn">Comente TESTE</div><p id="ctap"></p></div>
<canvas id="grain" width="540" height="960" style="opacity:.06;mix-blend-mode:multiply"></canvas>
<script>__JS__
const NOME={ela:'Ela',ele:'Ele',lauro:'Lauro Henrique'};
function fundo(t,u){grain(t)}
function bolha(c){const q=c.quem||'lauro';return '<div class="b '+q+'"><small>'+NOME[q]+'</small>'+c.texto.replace(/<br>/g,' ')+'</div>'}
function cena(c,i){
 const cta=document.getElementById('cta');
 if(c.cta){cta.style.display='flex';document.getElementById('ctah').innerHTML=limpa(c.texto);document.getElementById('ctap').textContent=c.sub||'Link no perfil @institutodapaz';return}
 cta.style.display='none';
 const ant=C.slice(0,i).filter(x=>!x.cta).map(bolha).join('');
 const q=c.quem||'lauro';const cls=q==='ela'?'':q==='ele'?' d':' c';
 document.getElementById('lista').innerHTML=ant+(i===0?'':'<div class="dig'+cls+'" id="dig"><i></i><i></i><i></i></div>')+bolha(c);}
function anima(c,u,i,last){
 if(c.cta){const k=ease(u/.45);const cta=document.getElementById('cta');cta.style.opacity=k;
  cta.querySelector('.btn').style.transform='scale('+(u<.6?back((u-.15)/.45):1+0.045*Math.max(0,Math.sin((u-.6)*5.5)))+')';return}
 const g=document.getElementById('gancho');g.innerHTML=C[0].label||'';const nb=document.querySelectorAll('#lista .b').length;g.style.opacity=nb>=3?Math.max(0,1-(u/.4)):1;
 const bs=document.querySelectorAll('#lista .b');const nova=bs[bs.length-1];const dig=document.getElementById('dig');
 const td=i===0?0:.55;
 if(dig){dig.style.display=u<td?'flex':'none';dig.querySelectorAll('i').forEach((d,k)=>d.style.transform='translateY('+(-10*Math.max(0,Math.sin(u*9-k*.9)))+'px)')}
 nova.style.display=u<td?'none':'block';const L=document.getElementById('lista'),ch=document.getElementById('chat');L.style.transform='translateY('+Math.min(0,ch.clientHeight-L.scrollHeight-40)+'px)';const k=(u-td)/.35;nova.style.transform='scale('+(i===0?1:back(k))+')';nova.style.opacity=i===0?1:ease(k*1.5)}
</script></body></html>"""

JS_COMUM = r"""
let C=[],T=0,S=[],cur=-1;
function rng(s){return function(){s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
const ease=x=>{x=Math.max(0,Math.min(1,x));return 1-Math.pow(1-x,3)};
const back=x=>{x=Math.max(0,Math.min(1,x));const c1=1.70158,c3=c1+1;return 1+c3*Math.pow(x-1,3)+c1*Math.pow(x-1,2)};
const limpa=s=>s.replace(/<\/?em>/g,'');
function palavras(html,cls){const out=[];html.split(/(<br>|<em>.*?<\/em>)/).forEach(seg=>{if(!seg)return;if(seg==='<br>'){out.push('<br>');return}
 const m=seg.match(/^<em>(.*)<\/em>$/);
 if(m){out.push('<span class="hlw">'+m[1].split(/\s+/).filter(Boolean).map(w=>'<span class="w '+cls+'">'+w+'<u></u></span>').join(' ')+'</span>');return}
 seg.split(/\s+/).filter(Boolean).forEach(w=>out.push('<span class="w">'+w+'</span>'))});return out.join(' ').replace(/ <br> /g,'<br>')}
function ajusta(el,max,min,box,i){let f=max;el.style.fontSize=f+'px';const lim=box.clientHeight-(document.getElementById('label').offsetHeight+document.getElementById('sub').offsetHeight+80);
 while(f>min&&(el.scrollHeight>lim||el.scrollWidth>el.clientWidth+2)){f-=4;el.style.fontSize=f+'px'}}
function entra(u,primeira,passo,dy,suave){const ws=[...document.querySelectorAll('#texto .w')];
 ws.forEach((el,k)=>{if(primeira){el.style.opacity=1;el.style.transform='none';return}
  const x=(u-0.04-k*passo)/.3;el.style.opacity=ease(x*1.6);el.style.transform='translateY('+(1-ease(x))*dy+'px)'+(suave?'':' scale('+(1.18-0.18*back(x))+')')})}
function grain(t){const n=document.getElementById('grain').getContext('2d');const im=n.createImageData(540,960);const r=rng(Math.floor(t*6)+3);
 for(let j=0;j<im.data.length;j+=4){const q=r()*255;im.data[j]=im.data[j+1]=im.data[j+2]=q;im.data[j+3]=255}n.putImageData(im,0,0)}
function init(c){C=c;let a=0;S=c.map(x=>{const s=a;a+=x.d;return s});T=a;
 const p=document.getElementById('prog');p.innerHTML=c.map(()=>'<b><i></i></b>').join('')}
function render(t){let i=C.length-1;for(let k=0;k<C.length;k++){if(t<S[k]+C[k].d){i=k;break}}
 const c=C[i],u=t-S[i];if(i!==cur){cur=i;cena(c,i)}
 fundo(t,u);anima(c,u,i,i===C.length-1);
 document.querySelectorAll('#prog b i').forEach((x,k)=>x.style.width=(k<i?100:k>i?0:100*Math.min(u/c.d,1))+'%')}
"""

ESTILOS = {"ouro": HTML_OURO, "papel": HTML_PAPEL, "conversa": HTML_CONVERSA}


def _html(estilo, logo_path, titulo):
    logo = ""
    if logo_path and os.path.exists(logo_path):
        logo = "data:image/png;base64," + base64.b64encode(open(logo_path, "rb").read()).decode()
    return (ESTILOS[estilo].replace("__CSS__", CSS_COMUM).replace("__JS__", JS_COMUM)
            .replace("__LOGO__", logo).replace("__TITULO__", titulo))


def _audio(cenas, wav):
    try:
        from video2 import make_audio
        make_audio(cenas, wav)
        return True
    except Exception:
        return False


def make_video3(cenas, out_mp4, estilo="ouro", logo_path="/home/claude/gen/brand/logo.png",
                titulo="Conversa de consultório", audio_wav=None):
    tmpd = tempfile.mkdtemp(); silent = os.path.join(tmpd, "v.mp4")
    total = sum(c["d"] for c in cenas)
    with __import__("playwright.sync_api", fromlist=["sync_playwright"]).sync_playwright() as pw:
        b = pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pg = b.new_page(viewport={"width": W, "height": H})
        pg.set_content(_html(estilo, logo_path, titulo)); pg.wait_for_timeout(500)
        pg.evaluate("c=>init(c)", cenas)
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-i", "-",
                               "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", silent],
                              stdin=subprocess.PIPE)
        for k in range(int(total * FPS)):
            pg.evaluate(f"render({k / FPS})")
            ff.stdin.write(pg.screenshot(type="jpeg", quality=90))
        ff.stdin.close(); ff.wait(); b.close()
    wav = audio_wav or os.path.join(tmpd, "a.wav")
    tem_audio = os.path.exists(wav) if audio_wav else _audio(cenas, wav)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", silent]
    if tem_audio:
        cmd += ["-i", wav, "-c:a", "aac", "-b:a", "128k", "-shortest"]
    cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "24", "-maxrate", "950k", "-bufsize", "1900k", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out_mp4]
    subprocess.run(cmd, check=True)
    return out_mp4


def capa(cenas, out_png, estilo="ouro", logo_path="/home/claude/gen/brand/logo.png", t=0.0, titulo="Conversa de consultório"):
    """Salva um quadro (para conferir o design ou usar como capa)."""
    with __import__("playwright.sync_api", fromlist=["sync_playwright"]).sync_playwright() as pw:
        b = pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pg = b.new_page(viewport={"width": W, "height": H})
        pg.set_content(_html(estilo, logo_path, titulo)); pg.wait_for_timeout(500)
        pg.evaluate("c=>init(c)", cenas); pg.evaluate(f"render({t})")
        pg.screenshot(path=out_png); b.close()
    return out_png
