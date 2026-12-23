"""Postagem rápida (ao vivo) — página "Enviar material — Áfricas" (02/12/2026).

Caminho: na página, Washington sobe a foto ou o vídeo, vê a prévia e toca em Aprovar.
A página grava um RASCUNHO no Gmail (conta do Secret GMAIL_CONTA), com assunto "AFRICAS-PUBLICAR <id>",
o texto em JSON e o arquivo anexado. Rascunho não gera notificação nem aparece na caixa de entrada.

Este robô (ao-vivo.yml, a cada 5 minutos, sem usar o Claude):
  1. lê os rascunhos "AFRICAS-PUBLICAR";
  2. publica: story (foto com arte do Áfricas), post no feed (foto + legenda no Instagram e no Facebook)
     ou Reels (vídeo no Instagram e no Facebook);
  3. apaga o rascunho e grava o resultado na etiqueta "aovivo-status" (a página lê para mostrar "publicado").
Se der erro, o rascunho fica e o robô tenta de novo na rodada seguinte (no máximo 3 vezes).
"""
import email
import imaplib
import io
import json
import os
import re
import tempfile
import time
from email.message import EmailMessage

from PIL import Image, ImageDraw, ImageOps

import redes as R

CONTA = os.environ.get("GMAIL_CONTA", "")  # e-mail da conta: Secret GMAIL_CONTA no GitHub
ASSUNTO = "AFRICAS-PUBLICAR"
ETIQUETA_STATUS = "aovivo-status"
ARQ_TENTATIVAS = os.path.join(R.PASTA_ESTADO, "aovivo-tentativas.json")
MAX_TENTATIVAS = 3


def conectar():
    senha = (os.environ.get("GMAIL_SENHA_APP") or "").replace(" ", "").strip()
    imap = imaplib.IMAP4_SSL("imap.gmail.com", 993, timeout=60)
    imap.login(CONTA, senha)
    return imap


def pasta_rascunhos(imap):
    """Acha a pasta de rascunhos pelo marcador \\Drafts (o nome muda com o idioma da conta)."""
    _, linhas = imap.list()
    for l in linhas or []:
        t = l.decode(errors="ignore")
        if "\\Drafts" in t:
            nome = t.rsplit(' "/" ', 1)[-1].strip()
            return nome if nome.startswith('"') else f'"{nome}"'
    return '"[Gmail]/Drafts"'


def gravar_status(imap, envio, situacao, detalhe=""):
    msg = EmailMessage()
    msg["From"] = msg["To"] = CONTA
    msg["Subject"] = f"aovivo-status {envio} {situacao}"
    msg.set_content(json.dumps({"envio": envio, "situacao": situacao, "detalhe": detalhe[:500],
                                "em": R.agora_sp().strftime("%d/%m %H:%M")}, ensure_ascii=False))
    imap.create(ETIQUETA_STATUS)
    imap.append(ETIQUETA_STATUS, "(\\Seen)", imaplib.Time2Internaldate(time.time()), msg.as_bytes())


def ler_rascunho(bruto):
    m = email.message_from_bytes(bruto)
    dados, arquivo, tipo, nome = {}, None, "", ""
    fotos = []  # carrossel: todas as fotos anexadas, na ordem (07/12/2026)
    for parte in m.walk():
        ct = parte.get_content_type()
        disp = (parte.get("Content-Disposition") or "").lower()
        if ct == "text/plain" and "attachment" not in disp and not dados:
            texto = (parte.get_payload(decode=True) or b"").decode(parte.get_content_charset() or "utf-8", "ignore")
            achado = re.search(r"\{.*\}", texto, re.S)
            if achado:
                try:
                    dados = json.loads(achado.group(0))
                except ValueError:
                    pass
        elif ct.startswith(("image/", "video/")):
            if ct.startswith("image/"):
                fotos.append(parte.get_payload(decode=True))
            if arquivo is None:
                arquivo, tipo, nome = parte.get_payload(decode=True), ct, parte.get_filename() or ""
    dados["_fotos"] = fotos
    return dados, arquivo, tipo, nome


def arte_story(foto, frase):
    """Story 1080x1920: a foto cobrindo a tela, logo no alto e a frase embaixo com a barra amarela."""
    largura, altura = 1080, 1920
    img = R.cobrir(foto, largura, altura)
    img = R.degrade_escuro(img, inicio=0.5 if frase else 0.75)
    R.colar_logo(img, 70, 90, 300)
    if frase:
        d = ImageDraw.Draw(img)
        margem = 90
        f, linhas = R.caber(d, frase, "forte", 66, largura - 2 * margem - 40, altura * 0.25)
        passo = f.size * 1.18
        y0 = altura - 260 - len(linhas) * passo
        d.rectangle((margem, y0 + 6, margem + 12, y0 + len(linhas) * passo), fill=R.COR_AMARELO)
        y = y0
        for linha in linhas:
            d.text((margem + 40, y), linha, font=f, fill=R.COR_TEXTO, stroke_width=2, stroke_fill=(0, 0, 0))
            y += passo
    return img


def subir_foto_facebook(img, token, pagina, legenda="", publicada=False):
    """Sobe a imagem na página do Facebook e devolve (id, endereço público da imagem para o Instagram)."""
    dados = {"published": "true" if publicada else "false"}
    if legenda:
        dados["caption"] = legenda
    r = R.meta("POST", f"{pagina}/photos", token, dados, {"source": ("foto.jpg", R.jpeg(img), "image/jpeg")})
    info = R.meta("GET", r["id"], token, {"fields": "images"})
    imgs = sorted(info.get("images", []), key=lambda x: x.get("width", 0), reverse=True)
    return r["id"], (imgs[0]["source"] if imgs else "")


def publicar(dados, arquivo, tipo, token, pagina, ig):
    formato = dados.get("formato", "story")
    legenda = (dados.get("legenda") or "").strip()
    if tipo.startswith("video/"):
        import video
        caminho = os.path.join(tempfile.mkdtemp(), "aovivo.mp4")
        with open(caminho, "wb") as f:
            f.write(arquivo)
        midia, link = video.publicar_instagram(caminho, legenda, token, ig)
        try:
            video.publicar_facebook(caminho, legenda, token, pagina)
        except Exception as e:
            R.log(f"  Reels no Facebook falhou: {e}")
        return f"Reels publicado {link}".strip()
    if formato == "carrossel":  # várias fotos + collab (07/12/2026)
        urls = []
        for b in dados.get("_fotos") or [arquivo]:
            img = ImageOps.exif_transpose(Image.open(io.BytesIO(b))).convert("RGB")
            urls.append(subir_foto_facebook(img, token, pagina)[1])
        colab = [c.lstrip("@") for c in (dados.get("colaboradores") or [])][:3]
        midia, link = R.publicar_carrossel(urls, [dados.get("alt", "")] * len(urls), legenda, token, ig, colab)
        try:
            fotos_fb = [{"media_fbid": subir_foto_facebook(ImageOps.exif_transpose(Image.open(io.BytesIO(b))).convert("RGB"),
                                                           token, pagina)[0]} for b in (dados.get("_fotos") or [arquivo])]
            R.meta("POST", f"{pagina}/feed", token, {"message": legenda, "attached_media": json.dumps(fotos_fb)})
        except Exception as e:
            R.log(f"  álbum no Facebook falhou: {e}")
        if dados.get("link"):  # entra no Comente APP: quem comentar APP recebe a matéria no direct
            posts = R.ler_json(os.path.join(R.PASTA_ESTADO, "posts-redes.json"), [])
            posts.append({"titulo": dados.get("titulo", ""), "link": dados["link"], "ig_media": midia, "ig_link": link,
                          "prioridade": "manual", "publicado_em": R.datetime.now(R.timezone.utc).isoformat()})
            R.salvar_json(os.path.join(R.PASTA_ESTADO, "posts-redes.json"), posts)
        return f"Carrossel publicado no Instagram e no Facebook {link}".strip()
    foto = ImageOps.exif_transpose(Image.open(io.BytesIO(arquivo))).convert("RGB")
    if formato == "post":
        _, url = subir_foto_facebook(foto, token, pagina, legenda, publicada=True)
        c = R.meta("POST", f"{ig}/media", token, {"image_url": url, "caption": legenda})["id"]
        R.esperar_container(c, token)
        midia = R.meta("POST", f"{ig}/media_publish", token, {"creation_id": c})["id"]
        try:
            link = R.meta("GET", midia, token, {"fields": "permalink"}).get("permalink", "")
        except R.ErroMeta:
            link = ""
        return f"Post publicado no Instagram e no Facebook {link}".strip()
    arte = arte_story(foto, (dados.get("frase") or "").strip())
    _, url = subir_foto_facebook(arte, token, pagina)
    R.publicar_story(url, token, ig)
    return "Story publicado no Instagram"


def _main_email():
    token = os.environ["META_PAGE_TOKEN"]
    pagina, ig = os.environ["FB_PAGE_ID"], os.environ["IG_USER_ID"]
    tentativas = R.ler_json(ARQ_TENTATIVAS, {})
    imap = conectar()
    pasta = pasta_rascunhos(imap)
    imap.select(pasta)
    _, ids = imap.search(None, "SUBJECT", f'"{ASSUNTO}"')
    lista = ids[0].split() if ids and ids[0] else []
    if not lista:
        print("Nenhuma postagem rápida esperando.")
        imap.logout()
        return
    apagar = []
    for num in lista:
        _, partes = imap.fetch(num, "(RFC822)")
        bruto = next((p[1] for p in partes if isinstance(p, tuple)), b"")
        dados, arquivo, tipo, nome = ler_rascunho(bruto)
        envio = str(dados.get("envio") or nome or num.decode())
        if not arquivo:
            gravar_status(imap, envio, "erro", "o rascunho chegou sem foto ou vídeo")
            apagar.append(num)
            continue
        try:
            if dados.get("conta") == "pessoal":  # páginas pessoais do Washington (02/12/2026)
                import pessoal
                ctx = pessoal.contexto()
                if not ctx:
                    raise RuntimeError("a chave das páginas pessoais não respondeu")
                tk, ig_p = ctx
                pag_p = R.meta("GET", "me", tk, {"fields": "id"})["id"]
                resultado = "Pessoal: " + publicar(dados, arquivo, tipo, tk, pag_p, ig_p)
            elif dados.get("conta") == "araraquara":  # Araraquara News: página e Instagram da conta araraquara_news (23/12/2026)
                import sys as _s
                _s.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "araraquara"))
                import redes_an
                if dados.get("formato") == "story":
                    raise RuntimeError("story do Araraquara News ainda não tem arte própria")
                c = redes_an.contas()
                if "facebook" not in c or "instagram" not in c:
                    raise RuntimeError("não achei a página e o Instagram do Araraquara News na chave da Meta")
                fb_id, fb_tok = c["facebook"]
                ig_id, ig_tok = c["instagram"]
                resultado = "Araraquara News: " + publicar(dados, arquivo, tipo, fb_tok, fb_id, ig_id)
            else:
                resultado = publicar(dados, arquivo, tipo, token, pagina, ig)
            R.log(f"AO VIVO {envio}: {resultado}")
            gravar_status(imap, envio, "publicado", resultado)
            apagar.append(num)
            tentativas.pop(envio, None)
        except Exception as e:
            n = tentativas.get(envio, 0) + 1
            tentativas[envio] = n
            R.log(f"AO VIVO {envio}: erro (tentativa {n}): {e}")
            if n >= MAX_TENTATIVAS:
                gravar_status(imap, envio, "erro", str(e))
                apagar.append(num)
                tentativas.pop(envio, None)
    imap.select(pasta)
    for num in apagar:
        imap.store(num, "+FLAGS", "\\Deleted")
    imap.expunge()
    imap.logout()
    R.salvar_json(ARQ_TENTATIVAS, tentativas)



def _conta_destino(conta):
    """Devolve (token, página, Instagram, nome) da conta pedida pela página."""
    if conta == "pessoal":
        import pessoal
        ctx = pessoal.contexto()
        if not ctx:
            raise RuntimeError("a chave das páginas pessoais não respondeu")
        tk, ig_p = ctx
        return tk, R.meta("GET", "me", tk, {"fields": "id"})["id"], ig_p, "Pessoal"
    if conta == "araraquara":
        import sys as _s
        _s.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "araraquara"))
        import redes_an
        c = redes_an.contas()
        if "facebook" not in c or "instagram" not in c:
            raise RuntimeError("não achei a página e o Instagram do Araraquara News na chave da Meta")
        return c["facebook"][1], c["facebook"][0], c["instagram"][0], "Araraquara News"
    return os.environ["META_PAGE_TOKEN"], os.environ["FB_PAGE_ID"], os.environ["IG_USER_ID"], "Áfricas"


def processar_fila_material():
    """Fila da página "Enviar material" (Worker material-africas no Cloudflare; sem Gmail).
    Lê os pedidos m:<id> no KV, baixa cada arquivo do R2, publica e grava a situação em s:<id>."""
    import mimetypes
    import urllib.parse
    from cloudflare_publicar import api, balde, conta
    import cloudflare_material as M
    cid = conta()
    ns = M.namespace_fila(cid)
    bucket = balde(cid)
    lista = api("GET", f"/accounts/{cid}/storage/kv/namespaces/{ns}/keys?prefix=m:&limit=50").get("result") or []
    for item in lista:
        nome_chave = item["name"]
        pid = nome_chave[2:]
        p = json.loads(api("GET", f"/accounts/{cid}/storage/kv/namespaces/{ns}/values/{urllib.parse.quote(nome_chave)}", cru=True))
        contas = p.get("contas") or [p.get("conta", "africas")]
        detalhes, erro = [], ""
        try:
            for chave in p.get("chaves", []):
                bruto = api("GET", f"/accounts/{cid}/r2/buckets/{bucket}/objects/{urllib.parse.quote(chave)}", cru=True)
                tipo = mimetypes.guess_type(chave)[0] or "image/jpeg"
                ext = os.path.splitext(chave)[1] or ".jpg"
                with tempfile.NamedTemporaryFile(suffix=ext, delete=False) as f:
                    f.write(bruto)
                    caminho = f.name
                for c in contas:
                    tk, pag, ig, nome = _conta_destino(c)
                    dados = {"formato": p.get("formato", "post"), "frase": p.get("frase", ""),
                             "legenda": p.get("legenda", ""), "alt": (p.get("texto") or "")[:100]}
                    detalhes.append(nome + ": " + publicar(dados, caminho, tipo, tk, pag, ig))
                os.unlink(caminho)
        except Exception as e:
            erro = str(e)[:300]
        situacao = {"status": "erro" if erro else "publicado", "detalhe": erro or "; ".join(detalhes),
                    "atualizado": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        api("PUT", f"/accounts/{cid}/storage/kv/namespaces/{ns}/values/{urllib.parse.quote('s:' + pid)}",
            json.dumps(situacao).encode(), {"Content-Type": "application/json"})
        api("DELETE", f"/accounts/{cid}/storage/kv/namespaces/{ns}/values/{urllib.parse.quote(nome_chave)}")
        R.log(f"MATERIAL {pid}: {situacao['status']} {situacao['detalhe'][:200]}")


def main():
    try:
        _main_email()
    except Exception as e:
        R.log(f"AO VIVO e-mail: {e}")
    try:
        processar_fila_material()
    except (SystemExit, Exception) as e:
        R.log(f"MATERIAL: fila não lida ({e})")


if __name__ == "__main__":
    main()
