"""Robô da triagem do redacao@ (Fase 2, 09/12/2026). ETAPA 1: só lê e separa. NÃO envia e-mail, NÃO publica.

Lê a caixa da conta do Gmail (Secret GMAIL_CONTA, onde chega o redacao@africas.com.br), pega os e-mails para o redacao@ que
ainda não foram respondidos, classifica cada um pelo PROTOCOLO.md das assessorias e manda o resultado para a fila
do painel (estado/painel/fila/tri-*.json, fase "info"): o que é, quem mandou, se está no cadastro e o que o robô
FARIA na etapa 2. Washington confere no painel antes de qualquer envio.

Classificação: Claude pela API (a mesma chave e o mesmo modelo barato do robô do portal), um e-mail por vez.
Cadastro: assessorias/cadastro.json (o e-mail é a chave; mesmo domínio de empresa vale).
"Já respondido": a conversa tem e-mail nosso (pasta Enviados) ou o remetente recebeu e-mail do robô (emails/enviados/).
"""
import email
import glob
import hashlib
import imaplib
import json
import os
import re
import sys
from datetime import datetime, timezone, timedelta
from email.header import decode_header, make_header
from email.utils import parseaddr, parsedate_to_datetime, getaddresses

PASTA = os.path.dirname(os.path.abspath(__file__))
SP = timezone(timedelta(hours=-3))
CONTA = os.environ.get("GMAIL_CONTA", "")  # e-mail da conta: Secret GMAIL_CONTA no GitHub
NOSSOS = {CONTA, "redacao@africas.com.br"}
DIAS = int(os.environ.get("TRIAGEM_DIAS", "12"))
MAX_EMAILS = 150
GENERICOS = {"gmail.com", "hotmail.com", "outlook.com", "yahoo.com", "yahoo.com.br", "icloud.com", "live.com", "uol.com.br", "bol.com.br", "terra.com.br"}
AUTOMATICO = re.compile(r"no-?reply|mailer-daemon|postmaster|notifica|notification|newsletter|^news@|marketing@|@mail\.instagram|@facebookmail|@accounts\.google|calendar-notification|@github\.com|@linkedin\.com|@youtube\.com|@google\.com$")
PASTA_FILA = os.path.join(PASTA, "estado", "painel", "fila")
ARQ_RESULTADO = os.path.join(PASTA, "estado", "triagem", "etapa1.json")


def ler(caminho, padrao):
    try:
        return json.load(open(caminho, encoding="utf-8"))
    except Exception:
        return padrao


def texto_cab(v):
    try:
        return str(make_header(decode_header(v or "")))
    except Exception:
        return v or ""


def corpo_e_anexos(msg):
    texto, html, anexos = "", "", []
    for p in msg.walk():
        if p.is_multipart():
            continue
        nome = texto_cab(p.get_filename() or "")
        tipo = p.get_content_type()
        if nome or (p.get("Content-Disposition") or "").lower().startswith("attachment"):
            tam = len(p.get_payload(decode=True) or b"")
            anexos.append({"nome": nome or "(sem nome)", "tipo": tipo, "kb": tam // 1024})
            continue
        try:
            dados = p.get_payload(decode=True).decode(p.get_content_charset() or "utf-8", "replace")
        except Exception:
            continue
        if tipo == "text/plain" and not texto:
            texto = dados
        elif tipo == "text/html" and not html:
            html = dados
    if not texto and html:
        texto = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", html, flags=re.S | re.I)
        texto = re.sub(r"<br\s*/?>|</p>|</div>", "\n", texto, flags=re.I)
        texto = re.sub(r"<[^>]+>", " ", texto)
        texto = re.sub(r"&nbsp;", " ", texto)
    links = re.findall(r"https?://[^\s\"'<>)]+", (html or "") + " " + texto)
    texto = re.sub(r"[ \t]+", " ", texto)
    texto = re.sub(r"\n{3,}", "\n\n", texto).strip()
    return texto, anexos, links


def material(anexos, links):
    fotos = [a for a in anexos if a["tipo"].startswith("image/")]
    videos = [a for a in anexos if a["tipo"].startswith("video/")]
    nuvem = sorted({l.split("?")[0][:90] for l in links if re.search(r"drive\.google|wetransfer|we\.tl|dropbox|photos\.app|flickr|mega\.nz|onedrive|1drv", l)})
    redes = sorted({l.split("?")[0][:90] for l in links if re.search(r"youtube\.com/watch|youtu\.be|instagram\.com/(p|reel)/", l)})
    return {"fotos_anexas": len(fotos), "videos_anexos": len(videos), "links_nuvem": nuvem[:5], "links_redes": redes[:5]}


def pasta_por_marcador(imap, marcador, padrao):
    _, linhas = imap.list()
    for l in linhas or []:
        t = l.decode(errors="ignore")
        if marcador in t:
            nome = t.rsplit(' "/" ', 1)[-1].strip()
            return nome if nome.startswith('"') else f'"{nome}"'
    return padrao


def conversas_respondidas(imap, desde):
    """X-GM-THRID das conversas em que nós escrevemos (pasta Enviados) desde a data."""
    imap.select(pasta_por_marcador(imap, "\\Sent", '"[Gmail]/Sent Mail"'), readonly=True)
    _, ids = imap.search(None, f'(SINCE "{desde}")')
    nums = ids[0].split() if ids and ids[0] else []
    tids = set()
    for i in range(0, len(nums), 200):
        _, resp = imap.fetch(b",".join(nums[i:i + 200]), "(X-GM-THRID)")
        for r in resp:
            m = re.search(rb"X-GM-THRID (\d+)", r if isinstance(r, bytes) else r[0])
            if m:
                tids.add(m.group(1).decode())
    return tids


def ja_recebeu_do_robo():
    """Quem recebeu e-mail do robô (texto 1, 3, 4, modelos), pelo registro emails/enviados/ e emails/agendados/
    (o nome do arquivo começa pela data AAAA-MM-DD)."""
    saida = {}
    for f in glob.glob(os.path.join(PASTA, "emails", "enviados", "*.json")) + glob.glob(os.path.join(PASTA, "emails", "cobrar", "*.json")):
        d = ler(f, {})
        if d.get("para"):
            saida.setdefault(d["para"].lower(), []).append(os.path.basename(f))
    return saida


def ja_tratada(rec, data_email):
    """O robô já escreveu para esse remetente no mesmo dia da pauta ou depois: a pauta já foi tratada
    (o texto 1 sai como e-mail novo, fora da conversa da pauta)."""
    try:
        dia = datetime.strptime(data_email[:10], "%d/%m/%Y").strftime("%Y-%m-%d")
    except Exception:
        return False
    return any(nome[:10] >= dia for nome in rec)


def no_cadastro(endereco, cadastro):
    endereco = endereco.lower()
    dominio = endereco.split("@")[-1]
    for p in cadastro:
        if (p.get("email") or "").lower() == endereco:
            return p, "e-mail"
    if dominio not in GENERICOS:
        for p in cadastro:
            if (p.get("email") or "").lower().endswith("@" + dominio) and p.get("tipo") == "assessoria":
                return p, "mesma empresa"
    return None, ""


FERRAMENTA = {
    "name": "classificar_email",
    "description": "Classifica um e-mail que chegou no redacao@ do portal Áfricas (cultura e protagonismo negro).",
    "input_schema": {
        "type": "object",
        "properties": {
            "tipo": {"type": "string", "enum": ["pauta_assessoria", "resposta_com_material", "resposta_sem_material",
                                                 "nao_pauta", "spam_newsletter", "aviso_sistema"],
                     "description": "pauta_assessoria = release/pauta pronta para publicar; resposta_* = resposta a e-mail nosso; nao_pauta = convite, proposta comercial séria, pedido de entrevista com o CEO, parceria; spam_newsletter = propaganda, boletim automático, pedido de post pago, guest post, venda de links ou de seguidores, golpe; aviso_sistema = login, cobrança, notificação."},
            "titulo_pauta": {"type": "string", "description": "Em 1 linha, do que se trata (ex.: 'BaianaSystem lança álbum X')."},
            "pessoa_principal": {"type": "string", "description": "Artista, autor ou pessoa central da pauta, se houver."},
            "protagonismo_negro": {"type": "boolean"},
            "evento": {"type": "boolean", "description": "É evento com data (show, festa, exposição, palestra)?"},
            "data_evento": {"type": "string", "description": "AAAA-MM-DD da data principal do evento, se houver; vazio se não houver."},
            "categoria": {"type": "string", "enum": ["protagonista", "cultura", "ancestralidade", "cotidiano", "mundo", "politica", ""]},
            "importancia": {"type": "string", "enum": ["alta", "normal", "baixa"],
                            "description": "alta = artista ou fato muito conhecido, pauta forte para o público negro."},
            "resumo": {"type": "string", "description": "1 ou 2 frases, em português simples."},
            "pede_algo": {"type": "string", "description": "Se o remetente pede algo específico (entrevista, parceria, orçamento), qual; vazio se não."},
            "nome_contato": {"type": "string", "description": "Primeiro nome de quem assina o e-mail (ex.: 'Loreta'); vazio se não houver nome de pessoa."},
            "assessoria_nome": {"type": "string", "description": "Nome da assessoria ou empresa que mandou (ex.: 'Phideias Comunicação'); vazio se não aparecer."},
            "convite_real": {"type": "boolean", "description": "Só para nao_pauta: true se é convite, proposta ou pedido dirigido de verdade ao Áfricas Play ou ao Washington (podcast, reunião, parceria, entrevista); false para agenda de governo, câmara, release genérico."},
            "resposta_sugerida": {"type": "string", "description": "Só se convite_real: resposta curta e cordial em português, sem prometer nada, assinada 'Equipe Áfricas Play'. Vazio nos outros casos."},
            "veiculo": {"type": "string", "enum": ["africas", "araraquara_news", "ambos"],
                        "description": "araraquara_news = assunto local de Araraquara e região (câmara, prefeitura, comércio local, cinema da cidade) ou e-mail dirigido ao Araraquara News; africas = cultura e protagonismo negro, África e diáspora."},
        },
        "required": ["tipo", "titulo_pauta", "resumo", "categoria", "importancia", "evento", "protagonismo_negro", "veiculo"],
    },
}

SISTEMA = ("Você faz a triagem dos e-mails do redacao@ do Áfricas Play, portal de cultura, mídia e protagonismo negro. "
           "Classifique com cuidado e responda só pelos campos. Não invente datas nem nomes: use só o que está no e-mail. "
           "Categorias do site: protagonista (pessoas negras em destaque, carreira, empreendedorismo, livros, opinião), "
           "cultura (música, shows, cinema, teatro, exposições), ancestralidade (história, religiões de matriz africana, memória, quilombos), "
           "cotidiano (cidades, serviços, saúde, educação), mundo (África e diáspora, internacional), politica.")


def classificar(remetente, assunto, data, texto, mat):
    sys.path.insert(0, PASTA)
    import robo as R
    pedido = (f"Remetente: {remetente}\nAssunto: {assunto}\nData do e-mail: {data}\n"
              f"Material: {mat['fotos_anexas']} foto(s) anexa(s), {mat['videos_anexos']} vídeo(s) anexo(s), "
              f"links de arquivos: {', '.join(mat['links_nuvem']) or 'nenhum'}\n\nTexto do e-mail (pode estar cortado):\n{texto[:6000]}")
    return R.enviar_claude(SISTEMA, pedido, FERRAMENTA, max_tokens=800), dict(R.USO)


def acao_proposta(c, quem, como, recebeu, mat, hoje):
    """O que o robô FARIA na etapa 2, pelas regras do PROTOCOLO.md (09/12/2026)."""
    tipo = c.get("tipo")
    tem_foto = mat["fotos_anexas"] > 0 or bool(mat["links_nuvem"])
    passou = bool(c.get("evento") and c.get("data_evento") and c["data_evento"] < hoje)
    if tipo in ("spam_newsletter", "aviso_sistema"):
        return "ignorar", "Ignorar (spam, newsletter ou aviso automático).", ""
    if tipo == "nao_pauta":
        return "painel_resposta", "Vai para o painel com uma resposta pronta para você aprovar.", "Resposta pronta"
    if tipo == "resposta_com_material":
        return "material", "Baixar o material, agradecer e mandar o texto 4 (convite ao cadastro); liberar carrossel e vídeo.", ""
    if tipo == "resposta_sem_material":
        return "nada", "Só registrar: resposta sem material não para o relógio da cobrança.", ""
    if c.get("araraquara") or c.get("veiculo") == "araraquara_news":
        return "araraquara", "É do Araraquara News, não do Áfricas: fica de fora desta triagem.", ""
    # pauta de assessoria
    if not c.get("protagonismo_negro"):
        return "fora_linha", "Fora da linha editorial do Áfricas (sem protagonismo negro): não publica e não responde.", ""
    if passou:   # 09/12/2026 (Washington): o que já passou, esquecer
        return "passou", f"O evento já passou ({c['data_evento']}): esquecer, sem publicar e sem responder.", ""
    nova = quem is None or (quem.get("situacao") == "novo")
    if nova and not recebeu:
        if not tem_foto:
            return "pedir_fotos", "Assessoria nova, pauta boa sem foto real: pedir as fotos pela página (texto 5); a matéria sai quando chegarem.", ""
        return "publicar", "Assessoria nova, primeira pauta: publicar a matéria (categoria automática) e mandar o texto 1 quando ela aparecer no site.", ""
    extra = " É pauta forte: vai também para o painel, para você decidir se publica." if c.get("importancia") == "alta" else ""
    return "lembrete", "Já recebeu convite ou e-mail nosso: NÃO publicar; mandar o texto 2 (lembrete educado da plataforma)." + extra, ("Pauta forte" if extra else "")


def main():
    senha = (os.environ.get("GMAIL_SENHA_APP") or "").replace(" ", "").strip()
    imap = imaplib.IMAP4_SSL("imap.gmail.com", 993, timeout=60)
    imap.login(CONTA, senha)
    desde_dt = datetime.now(SP) - timedelta(days=DIAS)
    desde = desde_dt.strftime("%d-%b-%Y")
    respondidas = conversas_respondidas(imap, desde)
    # 09/12/2026: as pautas chegam com o redacao@ em cópia oculta, direto para o portalafricas@ ou encaminhadas do
    # contato@araraquaranews; por isso o robô lê tudo o que chegou (menos promoções e redes sociais) e a classificação decide.
    imap.select(pasta_por_marcador(imap, "\\All", '"[Gmail]/All Mail"'), readonly=True)
    _, ids = imap.search(None, "X-GM-RAW", f'"newer_than:{DIAS}d -in:sent -in:drafts -in:spam -in:trash -category:promotions -category:social"')
    nums = ids[0].split() if ids and ids[0] else []
    candidatos = []
    for i in range(0, len(nums), 100):
        _, resp = imap.fetch(b",".join(nums[i:i + 100]), "(X-GM-THRID BODY.PEEK[HEADER.FIELDS (FROM SUBJECT TO CC BCC DELIVERED-TO X-FORWARDED-TO X-ORIGINAL-TO)])")
        for r in resp:
            if not isinstance(r, tuple):
                continue
            m = re.search(rb"^(\d+) .*X-GM-THRID (\d+)", r[0])
            if not m:
                continue
            cab = email.message_from_bytes(r[1])
            de = parseaddr(cab.get("From", ""))[1].lower()
            assunto = texto_cab(cab.get("Subject", ""))
            if (de in NOSSOS or AUTOMATICO.search(de) or assunto.startswith(("painel-", "aovivo-status", "AFRICAS-"))):
                continue
            destinos = " ".join(cab.get(h, "") for h in ("To", "Cc", "Bcc", "Delivered-To", "X-Forwarded-To", "X-Original-To")).lower()
            candidatos.append((m.group(1), m.group(2).decode(), de, "araraquaranews" in destinos and "africas" not in destinos))
    cadastro = ler(os.path.join(PASTA, "assessorias", "cadastro.json"), {}).get("pessoas", [])
    recebeu = ja_recebeu_do_robo()
    hoje = datetime.now(SP).strftime("%Y-%m-%d")
    vistos_conversa, saida, uso = set(), [], {}
    pulados = {"respondida": 0, "repetida": 0}
    for num, tid, de, para_arq in reversed(candidatos):          # mais novos primeiro
        if tid in respondidas:
            pulados["respondida"] += 1
            continue
        if tid in vistos_conversa:
            pulados["repetida"] += 1
            continue
        vistos_conversa.add(tid)
        if len(saida) >= MAX_EMAILS:
            break
        _, partes = imap.fetch(num, "(BODY.PEEK[])")
        msg = email.message_from_bytes(partes[0][1])
        assunto = texto_cab(msg.get("Subject", ""))
        nome_rem = texto_cab(parseaddr(msg.get("From", ""))[0])
        try:
            data = parsedate_to_datetime(msg.get("Date")).astimezone(SP).strftime("%d/%m/%Y %H:%M")
        except Exception:
            data = ""
        dom = de.split("@")[-1]
        rec_empresa = recebeu.get(de, []) + ([n for e, ns in recebeu.items() if dom not in GENERICOS and e.endswith("@" + dom) for n in ns])
        if ja_tratada(rec_empresa, data):
            pulados["tratada"] = pulados.get("tratada", 0) + 1
            print(f"- {data} | {de} | já tratada pelo robô | {assunto[:70]}")
            continue
        texto, anexos, links = corpo_e_anexos(msg)
        mat = material(anexos, links)
        try:
            c, uso = classificar(f"{nome_rem} <{de}>", assunto, data, texto, mat)
        except Exception as e:
            c = {"tipo": "erro", "titulo_pauta": assunto, "resumo": f"não consegui classificar ({type(e).__name__})",
                 "categoria": "", "importancia": "normal", "evento": False}
        if para_arq and c.get("tipo") in ("pauta_assessoria", "nao_pauta"):
            c["araraquara"] = True
        quem, como = no_cadastro(de, cadastro)
        rec = recebeu.get(de, [])
        acao, explica, selo = acao_proposta(c, quem, como, bool(rec), mat, hoje) if c.get("tipo") != "erro" else ("painel", "Não consegui classificar: vai para o painel.", "Conferir")
        item = {"conversa": tid, "de": de, "nome": nome_rem, "assunto": assunto, "data": data,
                "classificacao": c, "material": mat, "anexos": [a["nome"] for a in anexos][:10],
                "cadastro": ({"situacao": quem.get("situacao"), "convite": quem.get("convite"), "nome": quem.get("nome"),
                              "empresa": quem.get("empresa"), "achado_por": como} if quem else None),
                "ja_recebeu_do_robo": rec, "acao": acao, "explica": explica, "selo": selo}
        saida.append(item)
        print(f"- {data} | {de} | {c.get('tipo')} | {acao} | {assunto[:70]}")
    imap.logout()
    custo = (uso.get("input_tokens", 0) * 1 + uso.get("output_tokens", 0) * 5) / 1_000_000   # Haiku: ~US$1 e US$5 por milhão
    resumo = {"gerado_em": datetime.now(SP).strftime("%d/%m/%Y %H:%M"), "dias": DIAS, "lidos": len(saida),
              "pulados": pulados, "uso_api": uso, "custo_estimado_usd": round(custo, 4), "emails": saida}
    os.makedirs(os.path.dirname(ARQ_RESULTADO), exist_ok=True)
    json.dump(resumo, open(ARQ_RESULTADO, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    # 09/12/2026 (Washington): a leitura não vai mais para o painel; fica só em estado/triagem/etapa1.json
    for f in glob.glob(os.path.join(PASTA_FILA, "tri-*.json")):
        os.remove(f)
    print(f"Triagem etapa 1: {len(saida)} e-mail(s) classificados; pulados {pulados}; API ~US$ {custo:.4f}.")


ROTULO = {"passou": "Já passou", "pedir_fotos": "Pedir fotos", "ignorar": "Ignorar", "araraquara": "Araraquara News", "fora_linha": "Fora da linha", "painel_resposta": "Para responder", "material": "Material recebido",
          "nada": "Só registrar", "painel": "Para decidir", "publicar": "Publicar + texto 1", "lembrete": "Texto 2 (lembrete)"}


def gravar_no_painel(saida, resumo):
    """Etapa 1: um cartão por e-mail na fila do painel, só para conferir (fase info, sem botão de publicar)."""
    os.makedirs(PASTA_FILA, exist_ok=True)
    for f in glob.glob(os.path.join(PASTA_FILA, "tri-*.json")):
        os.remove(f)
    for it in saida:
        if it["acao"] in ("ignorar", "araraquara", "fora_linha", "nada"):
            continue
        c = it["classificacao"]
        cad = it["cadastro"]
        quem = (f"No cadastro ({cad['situacao']}, convite {cad['convite']}, achado por {cad['achado_por']})" if cad
                else "Fora do cadastro (assessoria nova)")
        if it["ja_recebeu_do_robo"]:
            quem += "; já recebeu e-mail do robô"
        mat = it["material"]
        mtxt = f"{mat['fotos_anexas']} foto(s) anexa(s)" + (f", {len(mat['links_nuvem'])} link(s) de arquivos" if mat["links_nuvem"] else "")
        texto = (f"{c.get('resumo', '')} · De: {it['nome'] or it['de']} <{it['de']}>, {it['data']}. {quem}. "
                 f"Material: {mtxt}. Categoria: {c.get('categoria') or '—'}. O robô faria: {it['explica']}")
        chave = hashlib.sha1(it["conversa"].encode()).hexdigest()[:10]
        json.dump({"tipo": f"Triagem · {ROTULO.get(it['acao'], it['acao'])}", "titulo": c.get("titulo_pauta") or it["assunto"],
                   "texto": texto, "quando": it["data"][:5], "aba": "assessorias", "fase": "info",
                   "selo": it["selo"] or ROTULO.get(it["acao"], ""), "fotos": []},
                  open(os.path.join(PASTA_FILA, f"tri-{chave}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    from collections import Counter
    cont = Counter(it["acao"] for it in saida)
    ign = cont["ignorar"]
    json.dump({"tipo": "Triagem · resumo da etapa 1", "titulo": f"Triagem do redacao@: {len(saida)} e-mails não respondidos ({resumo['dias']} dias)",
               "texto": (f"Nada foi enviado nem publicado. Fora da fila: {ign} spam, newsletter ou aviso; {cont['araraquara']} do Araraquara News; "
                         f"{cont['fora_linha']} fora da linha editorial (sem protagonismo negro); {cont['nada']} respostas sem material. "
                         f"Na fila, abaixo: {cont['publicar']} para publicar + texto 1; {cont['lembrete']} para o texto 2 (lembrete); "
                         f"{cont['painel']} para você decidir; {cont['painel_resposta']} para responder; {cont['material']} com material recebido. "
                         f"Custo da API nesta leitura: cerca de US$ {resumo['custo_estimado_usd']}."),
               "quando": resumo["gerado_em"][:5], "aba": "assessorias", "fase": "info", "selo": "Etapa 1", "fotos": []},
              open(os.path.join(PASTA_FILA, "tri-0-resumo.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
