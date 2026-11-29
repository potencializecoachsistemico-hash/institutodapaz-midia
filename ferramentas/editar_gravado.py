"""Edita um vídeo gravado pelo Lauro para Reels/TikTok, sem perder qualidade.

Uso: python3 editar_gravado.py entrada.(mp4|mov) saida.mp4 [--sem-final]
- corta o silêncio do começo e do fim;
- deixa vertical 1080x1920 (sem esticar: preenche com fundo desfocado do próprio vídeo se não for 9:16);
- áudio: limpa ruído leve, nivela o volume (-14 LUFS, padrão das redes);
- logo discreta no canto superior;
- acrescenta 3 s de encerramento no estilo Ouro ("Comente TESTE"), se video3.py estiver na mesma pasta;
- qualidade alta: H.264 CRF 18, mesma resolução vertical 1080x1920, 30 fps, áudio AAC 192k.
"""
import json, os, re, subprocess, sys, tempfile

AQUI = os.path.dirname(os.path.abspath(__file__))
LOGO = os.path.join(AQUI, "brand", "logo.png")


def sh(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode:
        raise RuntimeError("ffmpeg falhou: " + r.stderr[-800:])
    return r


def dur(p):
    return float(sh(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).stdout.strip())


def tem_audio(p):
    return bool(sh(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", p]).stdout.strip())


def limites_fala(p, total):
    """Início e fim da fala (corta silêncio das pontas)."""
    if not tem_audio(p):
        return 0.0, total
    r = subprocess.run(["ffmpeg", "-i", p, "-af", "silencedetect=noise=-38dB:d=0.35", "-f", "null", "-"],
                       capture_output=True, text=True)
    ini, fim = 0.0, total
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r.stderr)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r.stderr)]
    if starts and starts[0] < 0.05 and ends:
        ini = max(0.0, ends[0] - 0.15)
    if starts and (not ends or starts[-1] > ends[-1] or ends[-1] >= total - 0.15) and starts[-1] > ini + 1:
        fim = min(total, starts[-1] + 0.35)
    if fim - ini < 3:
        return 0.0, total
    return ini, fim


def encerramento(tmp):
    try:
        sys.path.insert(0, AQUI)
        from video3 import make_video3
        out = os.path.join(tmp, "fim.mp4")
        make_video3([{"d": 3.0, "cta": True, "texto": "Quer entender o que acontece na sua relação?",
                      "sub": "Link no perfil @institutodapaz"}], out, "ouro", logo_path=LOGO,
                    audio_wav=os.path.join(tmp, "nao_existe.wav"))
        return out
    except Exception as e:
        print("sem encerramento:", e)
        return None


def editar(entrada, saida, com_final=True):
    tmp = tempfile.mkdtemp()
    total = dur(entrada)
    ini, fim = limites_fala(entrada, total)
    corpo = os.path.join(tmp, "corpo.mp4")
    vf = ("[0:v]split=2[a][b];"
          "[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:2,eq=brightness=-0.12[fundo];"
          "[b]scale=1080:1920:force_original_aspect_ratio=decrease[frente];"
          "[fundo][frente]overlay=(W-w)/2:(H-h)/2,eq=contrast=1.04:saturation=1.06,format=yuv420p[v0]")
    inputs = ["-ss", f"{ini:.2f}", "-to", f"{fim:.2f}", "-i", entrada]
    if os.path.exists(LOGO):
        inputs += ["-i", LOGO]
        vf += ";[1:v]scale=-1:130,format=rgba,colorchannelmixer=aa=0.85[lg];[v0][lg]overlay=W-w-60:150[v]"
    else:
        vf += ";[v0]copy[v]"
    if tem_audio(entrada):
        af = ["-map", "0:a:0", "-af", "highpass=f=70,afftdn=nf=-30,loudnorm=I=-14:TP=-1.5:LRA=9", "-ar", "48000"]
    else:
        inputs += ["-f", "lavfi", "-t", f"{fim - ini:.2f}", "-i", "anullsrc=r=48000:cl=stereo"]
        af = ["-map", f"{2 if os.path.exists(LOGO) else 1}:a:0"]
    sh(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", vf, "-map", "[v]", *af,
        "-r", "30", "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-c:a", "aac", "-b:a", "192k", "-ac", "2", corpo])
    partes = [corpo]
    fimv = encerramento(tmp) if com_final else None
    if fimv:
        fim2 = os.path.join(tmp, "fim2.mp4")
        sh(["ffmpeg", "-y", "-loglevel", "error", "-i", fimv, "-f", "lavfi", "-t", "3", "-i", "anullsrc=r=48000:cl=stereo",
            "-map", "0:v", "-map", "1:a", "-r", "30", "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-ac", "2", "-shortest", fim2])
        partes.append(fim2)
    if len(partes) == 1:
        os.replace(corpo, saida)
    else:
        ins = []
        for p in partes:
            ins += ["-i", p]
        n = len(partes)
        sh(["ffmpeg", "-y", "-loglevel", "error", *ins, "-filter_complex",
            "".join(f"[{i}:v]scale=1080:1920,setsar=1,fps=30,format=yuv420p[v{i}];[{i}:a]aresample=48000,aformat=channel_layouts=stereo[a{i}];" for i in range(n)) + "".join(f"[v{i}][a{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=1[v][a]", "-map", "[v]", "-map", "[a]",
            "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
            "-movflags", "+faststart", saida])
    info = {"entrada_s": round(total, 1), "cortado_de": round(ini, 2), "ate": round(fim, 2), "saida_s": round(dur(saida), 1),
            "mb": round(os.path.getsize(saida) / 1e6, 1)}
    print(json.dumps(info))
    return info


if __name__ == "__main__":
    editar(sys.argv[1], sys.argv[2], "--sem-final" not in sys.argv)
