"""Leitor das RESPOSTAS das assessorias (10/12/2026, regra do Washington: "nunca pode ficar sem resposta").

Roda logo depois da triagem (triagem.yml, a cada 15 minutos). Lê tudo o que chega ao redacao@ numa conversa em que
nós já escrevemos (campanha de convites, texto 1, pedido de fotos, pedido de entrevista, escolas de samba), desde
09/12/2026 (início da campanha), e responde sempre, educadamente, pelo redacao@, na mesma conversa e com a mesma
assinatura:
  - só reagiu (coração, curtida): nada;
  - agradeceu ou prometeu mandar ("em breve", "vou falar com a curadora"): agradece, "ficamos no aguardo", e cobra
    com educação depois de 2, 4 e 8 dias (3 vezes e para; se responder, a sequência acaba);
  - mandou material por e-mail (fotos, vídeo, texto): vale como se tivesse usado a página. As fotos conferidas entram
    na matéria e no carrossel (materias/*.json), a matéria sai da espera das redes, o vídeo bruto vai para o R2 e chega
    um alerta no celular; resposta agradecendo e pedindo, com jeito, que da próxima vez usem a página;
  - pergunta simples (prazo, formato, como funciona): responde com o protocolo (material das redes: 24 horas;
    entrevista: 7 dias; dá para pedir mais prazo);
  - pedido de WhatsApp, telefone, reunião, contato pessoal ou proposta: responde "vamos entrar em contato em breve,
    nosso WhatsApp é (11) 95606-0503, pode chamar", alerta no celular do Washington e cartão no painel;
  - não tem interesse ou pede para sair: agradece e confirma que não recebe mais.
Registros: estado/respostas/feitas.json (Message-ID já tratado) e estado/respostas/acompanhar.json (cobranças).
"""
import email, glob, hashlib, imaplib, io, json, os, re, subprocess, sys, urllib.parse
from datetime import datetime, timedelta, timezone
from email.utils import parseaddr, parsedate_to_datetime

PASTA = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PASTA)
sys.path.insert(0, os.path.join(PASTA, "ferramentas"))
import robo  # noqa: E402
import triagem as T  # noqa: E402
import textos_assessoria as TX  # noqa: E402
import triagem_auto as TA  # noqa: E402
import alerta_celular as AL  # noqa: E402

SP = timezone(timedelta(hours=-3))
INICIO = "2026/12/09"
ARQ_FEITAS = os.path.join(PASTA, "estado", "respostas", "feitas.json")
ARQ_ACOMP = os.path.join(PASTA, "estado", "respostas", "acompanhar.json")
ARQ_SEGURAR = os.path.join(PASTA, "estado", "redes-segurar.json")
ARQ_ESPERA_MAT = os.path.join(PASTA, "estado", "espera-material.json")
RAW = "https://raw.githubusercontent.com/portalafricas-jpg/automacao-africas/main/"
WHATS = "(11) 95606-0503"
MAX_POR_RODADA = 12
INTERVALOS = [2, 4, 8]       # dias entre as cobranças (Washington: 2, depois dobra; 3 vezes e para)


def agora():
    return datetime.now(SP)


ler, gravar = TA.ler, TA.gravar


def data_email(v):
    d = parsedate_to_datetime(v)
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def sem_citacao(texto):
    linhas = []
    for l in (texto or "").splitlines():
        if re.match(r"\s*>", l) or re.match(r"\s*(Em|On|El)\s.+(escreveu|wrote|escribió)\s*:?\s*$", l) or \
                re.match(r"\s*-{2,}\s*(Mensagem original|Original Message)", l, re.I) or re.match(r"\s*De:\s.+", l):
            break
        linhas.append(l)
    return "\n".join(linhas).strip()


def registro_enviado(msg_id_nosso):
    """O e-mail nosso a que a assessoria respondeu (emails/enviados/*.json), para achar a matéria, o token e a assinatura."""
    if not msg_id_nosso:
        return {}
    for arq in sorted(glob.glob(os.path.join(PASTA, "emails", "enviados", "*.json")), reverse=True):
        d = ler(arq, {})
        if d.get("message_id") and d["message_id"] in msg_id_nosso:
            return d
    return {}


def materia_da_assessoria(reg, de):
    link = (reg.get("aguardar_link") or reg.get("link") or "").rstrip("/")
    slug = link.rsplit("/", 1)[-1] if link else ""
    candidatas = []
    for arq in glob.glob(os.path.join(PASTA, "materias", "*.json")):
        m = ler(arq, {})
        if not isinstance(m, dict):
            continue
        if slug and slug[:40] in (m.get("link") or ""):
            return arq, m
        if ((m.get("assessoria") or {}).get("email") or "").lower() == de:
            candidatas.append((os.path.basename(arq), arq, m))
    if candidatas:
        _, arq, m = sorted(candidatas)[-1]
        return arq, m
    return None, None


FERR = {
    "name": "resposta_assessoria",
    "description": "Classifica a resposta da assessoria e escreve a nossa resposta.",
    "input_schema": {"type": "object", "properties": {
        "tipo": {"type": "string", "enum": ["so_reacao", "agradecimento", "vai_mandar", "material", "pergunta",
                                            "contato_pessoal", "nao_interesse", "outro"]},
        "resumo": {"type": "string", "description": "uma linha: o que a assessoria disse"},
        "resposta": {"type": "string", "description": "nossa resposta em texto puro, sem saudação inicial nem assinatura; vazio se tipo = so_reacao"},
    }, "required": ["tipo", "resumo", "resposta"]},
}

INSTRUCAO = f"""Você é da equipe de redação do Áfricas Play (portal e app de cultura e protagonismo negro). Uma assessoria
de imprensa respondeu a um e-mail nosso. Classifique e escreva a NOSSA resposta: curta (2 a 5 frases), educada, calorosa,
em português do Brasil, sem saudação inicial ("Olá, fulano" é posto depois), sem repetir o nome da pessoa e sem assinatura.

Tipos:
- so_reacao: só um emoji, "reagiu pelo Gmail", curtida. resposta vazia.
- agradecimento: agradeceu, sem material e sem promessa. Agradeça e diga que ficamos no aguardo do material pela página.
- vai_mandar: prometeu mandar ou vai falar com alguém ("em breve", "vou falar com a curadora"). Agradeça e diga que
  ficamos no aguardo.
- material: mandou fotos, vídeos ou texto por e-mail. Agradeça, diga que o material já vai para a matéria e para as redes,
  e peça com jeito que da próxima vez enviem pela página de material da pauta, porque lá também escolhem as redes e o
  collab. Nunca peça material por e-mail. Não escreva o link: ele é posto depois, com a explicação de qual página é.
- pergunta: dúvida simples. Responda com o protocolo: material para as redes (fotos, vídeos, collab): até 24 horas pela
  página; entrevista em vídeo para o canal do YouTube: prazo de 7 dias, gravada com o celular deitado, de 3 a 4 minutos
  ou mais, com as perguntas sugeridas na página (podem mudar e acrescentar); vídeo-convite: celular em pé, de 20 a 60
  segundos. Diga sempre que, se precisarem de mais prazo, é só avisar. Tudo é gratuito.
- contato_pessoal: pediu WhatsApp, telefone, reunião, conversa, mais informações ou dados que só a direção pode dar, ou fez proposta. Responda que vamos entrar em contato em
  breve e que o nosso WhatsApp é {WHATS}, podem chamar também.
- nao_interesse: não quer ou pediu para sair da lista. Agradeça e confirme que não vai mais receber.
- outro: algo que depende de decisão da direção. Responda que recebemos e que vamos dar retorno em breve, sem prometer nada.
Nunca invente prazos, valores ou promessas além destes. Entregue com a ferramenta resposta_assessoria."""


def cobranca_texto(n):
    return [
        "Passando para saber se deu tudo certo por aí. Seguimos no aguardo do material pela página, sem pressa; se precisarem de mais prazo, é só avisar.",
        "Voltando a falar com vocês: ainda queremos levar essa pauta para as nossas redes e para o canal do YouTube. Quando o material estiver pronto, é só enviar pela página.",
        "Último lembrete por aqui, para não incomodar: a página continua aberta para o envio quando vocês puderem. Seguimos à disposição.",
    ][min(n, 2)]


def ja_respondida(responder_a):
    """Trava contra resposta em dobro: já existe e-mail nosso (na fila ou enviado) respondendo a esta mensagem."""
    for arq in glob.glob(os.path.join(PASTA, "emails", "fila-envio", "*.json")) + glob.glob(os.path.join(PASTA, "emails", "enviados", "*-resposta-*.json")):
        if ler(arq, {}).get("responder_a") == responder_a:
            return True
    return False


def responder(de, assunto, texto, saudacao, assin, responder_a, extra_link="", cobranca=False):
    if not cobranca and ja_respondida(responder_a):
        print(f"  Já respondida antes: {de}")
        return
    corpo = f"Olá, {saudacao}!\n\n{texto.strip()}"
    if extra_link and extra_link not in corpo:
        corpo += (f"\n\nA página para enviar as fotos, os vídeos e escolher o collab desta pauta é esta (não é a página de "
                  f"cadastro, é a de material desta matéria):\n👉 {extra_link}")
    corpo += f"\n\nUm abraço,\n{assin} | Equipe Áfricas Play\nredacao@africas.com.br · WhatsApp {WHATS}"
    assunto = re.sub(r"\s+", " ", re.sub(r"\*+\s*SPAM\s*\*+\s*", "", assunto)).strip()
    if not re.match(r"(?i)re:", assunto):
        assunto = "Re: " + assunto
    TA.na_fila(f"resposta-{hashlib.sha1((responder_a or assunto).encode()).hexdigest()[:10]}{'-cobranca-' + agora().strftime('%H%M') if cobranca else ''}", de, assunto, corpo,
               TX.para_html(corpo), assin, responder_a)


def guardar_material(msg, de, reg, contexto):
    """Fotos conferidas na matéria (carrossel), vídeo bruto no R2, redes liberadas. Devolve um resumo."""
    arq, m = materia_da_assessoria(reg, de)
    fotos = [(n, d) for n, d in TA.imagens_do_email(msg, []) + TA.documentos(msg)[1]]
    videos = []
    for p in msg.walk():
        nome = T.texto_cab(p.get_filename() or "")
        if (p.get_content_type() or "").startswith("video/") or nome.lower().endswith((".mp4", ".mov", ".m4v")):
            videos.append((nome or "video.mp4", p.get_payload(decode=True) or b""))
    feito = []
    if arq and fotos:
        prontas = TA.preparar(fotos)
        aprovadas, credito = TA.conferir_fotos(prontas, f"Matéria: {m.get('titulo')}\n\n{contexto}") if prontas else ([], "")
        slug = os.path.basename(arq)[11:-5]
        pasta = os.path.join(PASTA, "assets", "materias", slug)
        os.makedirs(pasta, exist_ok=True)
        figs = ""
        for i, (cam, leg) in enumerate(aprovadas[:8], 1):
            nome = f"{slug}-email-{hashlib.sha1(open(cam, 'rb').read()).hexdigest()[:6]}.jpg"
            dest = os.path.join(pasta, nome)
            if not os.path.exists(dest):
                import shutil
                shutil.copyfile(cam, dest)
                url = RAW + f"assets/materias/{slug}/{nome}"
                cred = credito or f"Divulgação/{(m.get('assessoria') or {}).get('nome') or 'assessoria'}"
                figs += f'<figure><img src="{url}" alt="{leg or m.get("titulo")}"><figcaption>{leg or "Divulgação"} Foto: {cred}.</figcaption></figure>'
                m.setdefault("fotos_extras", []).append({"url": url, "credito": cred, "legenda": leg or ""})
        if figs:
            m["corpo_html"] = (m.get("corpo_html") or "") + figs
            m["material_assessoria_em"] = agora().isoformat(timespec="seconds")
            gravar(arq, m)
            feito.append(f"{figs.count('<figure>')} foto(s) na matéria e no carrossel")
    titulo = (m or {}).get("titulo") or reg.get("assunto") or ""
    if videos:
        try:
            import cloudflare_publicar as CF
            d = CF._dados()
            for nome, dados in videos[:3]:
                chave = f"brutos/email/{agora():%Y-%m-%d}/{TA.slug(titulo, 40)}/{nome}"
                CF.api("PUT", f"/accounts/{d['conta']}/r2/buckets/{CF.NOME_R2}/objects/{urllib.parse.quote(chave, safe='/')}", dados,
                       {"Content-Type": "video/mp4"}, cru=True)
            feito.append(f"{len(videos)} vídeo(s) bruto(s) guardado(s) no R2; o vídeo é montado sozinho")
            arq_rel = os.path.relpath(arq, PASTA) if arq else ""
            if arq and not any(x.get("materia") in (arq, arq_rel) for x in ler(os.path.join(PASTA, "estado", "videos-assessorias.json"), [])):
                fila_v = ler(os.path.join(PASTA, "estado", "videos-assessorias.json"), [])
                chaves = [f"brutos/email/{agora():%Y-%m-%d}/{TA.slug(titulo, 40)}/{nome}" for nome, _ in videos[:3]]
                fila_v.append({"materia": arq_rel, "brutos": chaves, "assessoria": (m.get("assessoria") or {}).get("nome") or de,
                               "de": de, "em": agora().isoformat(timespec="minutes")})
                gravar(os.path.join(PASTA, "estado", "videos-assessorias.json"), fila_v)
        except Exception as e:
            feito.append(f"vídeo bruto não subiu ({type(e).__name__}); fica no e-mail")
    if titulo:
        seg = ler(ARQ_SEGURAR, [])
        seg2 = [t for t in seg if TA.slug(t, 60) != TA.slug(titulo, 60)]
        if len(seg2) != len(seg):
            gravar(ARQ_SEGURAR, seg2)
            feito.append("redes liberadas (carrossel e story saem com o material)")
        esp = ler(ARQ_ESPERA_MAT, {})
        esp[titulo] = {"situacao": "mandou material por e-mail: " + "; ".join(feito),
                       "assessoria": (m or {}).get("assessoria", {}).get("nome") if m else "", "para": de,
                       "token": reg.get("token", ""), "em": agora().isoformat(timespec="minutes")}
        gravar(ARQ_ESPERA_MAT, esp)
    if videos or fotos:
        AL.alerta(f"material-{de}-{titulo[:40]}", f"Material da assessoria chegou: {titulo[:60]}",
                  f"{de} mandou por e-mail: {'; '.join(feito) or 'material'}. Matéria: {titulo}.")
    return "; ".join(feito) or "material recebido (matéria não encontrada para anexar)"


def cuidar_acompanhamento():
    lista = ler(ARQ_ACOMP, [])
    hoje = agora()
    nova = []
    for a in lista:
        if a["proximo"] <= hoje.isoformat():
            responder(a["de"], a["assunto"], cobranca_texto(a["n"]), a["saudacao"], a["assinatura"], a["responder_a"], a.get("link", ""), cobranca=True)
            print(f"  Cobrança {a['n'] + 1}/3 para {a['de']}")
            a["n"] += 1
            if a["n"] >= len(INTERVALOS):
                continue
            a["proximo"] = (hoje + timedelta(days=INTERVALOS[a["n"]])).isoformat(timespec="minutes")
        nova.append(a)
    gravar(ARQ_ACOMP, nova)


def main():
    if agora().hour < 6:          # 10/12/2026 (Washington): das 6h à meia-noite, todos os dias; madrugada não roda
        print("Madrugada: o leitor de respostas volta às 6h.")
        return
    feitas = ler(ARQ_FEITAS, {})
    senha = (os.environ.get("GMAIL_SENHA_APP") or "").replace(" ", "").strip()
    imap = imaplib.IMAP4_SSL("imap.gmail.com")
    imap.login(os.environ["GMAIL_CONTA"], senha)
    imap.select(T.pasta_por_marcador(imap, "\\All", '"[Gmail]/All Mail"'), readonly=True)
    _, ids = imap.search(None, "X-GM-RAW", f'"to:redacao@africas.com.br after:{INICIO} -from:redacao@africas.com.br"')
    tratadas = 0
    acomp = ler(ARQ_ACOMP, [])
    for num in reversed(ids[0].split() if ids and ids[0] else []):
        if tratadas >= MAX_POR_RODADA:
            break
        _, cab = imap.fetch(num, "(X-GM-THRID BODY.PEEK[HEADER.FIELDS (MESSAGE-ID FROM SUBJECT DATE IN-REPLY-TO REFERENCES)])")
        bruto = cab[0][0].decode(errors="ignore")
        tid = re.search(r"X-GM-THRID (\d+)", bruto).group(1)
        h = email.message_from_bytes(cab[0][1])
        mid = (h.get("Message-ID") or "").strip()
        de = parseaddr(h.get("From", ""))[1].lower()
        if not mid or mid in feitas or de in T.NOSSOS or T.AUTOMATICO.search(de):
            continue
        try:
            quando = data_email(h.get("Date"))
        except Exception:
            continue
        # só conversa em que nós escrevemos ANTES desta mensagem; se já respondemos depois, está tratada
        _, nossos = imap.search(None, "X-GM-THRID", tid, "FROM", "redacao@africas.com.br")
        datas = []
        for n2 in (nossos[0].split() if nossos and nossos[0] else []):
            _, c2 = imap.fetch(n2, "(BODY.PEEK[HEADER.FIELDS (DATE MESSAGE-ID)])")
            h2 = email.message_from_bytes(c2[0][1])
            try:
                datas.append((data_email(h2.get("Date")), (h2.get("Message-ID") or "").strip()))
            except Exception:
                pass
        responde_nosso = any(d < quando for d, _ in datas)
        if not responde_nosso:
            # conversa nova, mas é resposta a e-mail nosso (servidor pôs "***SPAM***" no assunto, ou a pessoa mudou o
            # assunto): o In-Reply-To / References aponta para uma mensagem que nós enviamos (casos Rosenildo e Clóvis)
            refs = (h.get("In-Reply-To") or "") + " " + (h.get("References") or "")
            responde_nosso = "@africas.com.br>" in refs and bool(registro_enviado(refs) or re.search(r"\d+\.\d+\.\d+@africas\.com\.br", refs))
        if not responde_nosso:
            continue                              # não é resposta a e-mail nosso (a triagem cuida)
        if any(d > quando for d, _ in datas):
            feitas[mid] = {"em": agora().isoformat(timespec="seconds"), "acao": "já respondida depois", "de": de}
            continue
        _, partes = imap.fetch(num, "(BODY.PEEK[])")
        msg = email.message_from_bytes(partes[0][1])
        texto, anexos, links = T.corpo_e_anexos(msg)
        resposta = sem_citacao(texto) or texto[:800]
        assunto = T.texto_cab(msg.get("Subject", ""))
        nosso_id = (msg.get("In-Reply-To") or "") + " " + (msg.get("References") or "")
        reg = registro_enviado(nosso_id)
        nome_rem = T.texto_cab(parseaddr(msg.get("From", ""))[0])
        cob = reg.get("cobranca") if isinstance(reg.get("cobranca"), dict) else {}
        primeiro = nome_rem.split()[0] if nome_rem and "@" not in nome_rem else ""
        if re.match(r"(?i)(ascom|assessoria|imprensa|comunica|equipe|redação|redacao|contato)", primeiro):
            primeiro = "equipe da " + " ".join(nome_rem.split()[1:]) if len(nome_rem.split()) > 1 else "equipe"
        else:
            primeiro = primeiro.capitalize()
        saudacao = cob.get("saudacao") or primeiro or "equipe"
        assin = reg.get("assinatura") or TX.assinatura(de)
        token = reg.get("token") or next((ler(a, {}).get("token") for a in sorted(glob.glob(os.path.join(PASTA, "emails", "enviados", "*.json")), reverse=True)
                                          if ler(a, {}).get("para") == de and ler(a, {}).get("token")), "")
        link_pagina = f"{TA.FORM}/?t={token}" if token else ""
        tem_arquivo = bool(TA.imagens_do_email(msg, [])) or any((p.get_content_type() or "").startswith("video/") for p in msg.walk())
        pedido = (f"E-MAIL NOSSO (assunto): {assunto}\nLINK DA PÁGINA DA ASSESSORIA: {link_pagina or 'nenhum'}\n"
                  f"ANEXOS NA RESPOSTA: {', '.join(str(a.get('nome') if isinstance(a, dict) else a) for a in anexos) or 'nenhum'}{' (tem fotos/vídeos)' if tem_arquivo else ''}\n\n"
                  f"RESPOSTA DA ASSESSORIA ({nome_rem} <{de}>):\n{resposta[:4000]}")
        try:
            r = robo.enviar_claude(INSTRUCAO, pedido, FERR, max_tokens=1200)
        except Exception as e:
            print(f"  Claude indisponível para {de} ({e}); tenta na próxima rodada.")
            break
        tipo = "material" if tem_arquivo else r.get("tipo", "outro")
        print(f"- {quando.astimezone(SP):%d/%m %H:%M} | {de} | {tipo} | {r.get('resumo', '')[:90]}")
        acao = tipo
        # qualquer nova resposta encerra a sequência de cobranças desta conversa
        acomp = [a for a in acomp if a.get("tid") != tid]
        if tipo == "material":
            acao += ": " + guardar_material(msg, de, reg, f"Resposta da assessoria:\n{resposta}")
        if tipo in ("contato_pessoal", "outro"):
            AL.agendar(f"agenda-{mid}", f"Retorno: {nome_rem or de}", f"{r.get('resumo', '')}\n\nAssunto: {assunto}\nDe: {nome_rem} <{de}>\n\n{resposta[:800]}\n\nJá respondemos dizendo que vamos entrar em contato em breve.")
        if tipo == "contato_pessoal":
            AL.alerta(f"contato-{mid}", f"{nome_rem or de} pediu contato", f"{r.get('resumo', '')}\n\nAssunto: {assunto}\nDe: {de}\n\n{resposta[:600]}")
            TA.cartao_painel(tid, "Pedido de contato de assessoria", assunto, f"{r.get('resumo', '')} · De: {nome_rem} <{de}>. Já respondemos que vamos entrar em contato e mandamos o nosso WhatsApp.", "Para responder")
        if tipo != "so_reacao" and (r.get("resposta") or "").strip():
            responder(de, assunto, r["resposta"], saudacao, assin, mid, link_pagina if tipo in ("agradecimento", "vai_mandar", "material", "pergunta") else "")
        if tipo in ("agradecimento", "vai_mandar"):
            acomp.append({"tid": tid, "de": de, "assunto": assunto, "saudacao": saudacao, "assinatura": assin, "responder_a": mid,
                          "link": link_pagina, "n": 0, "proximo": (agora() + timedelta(days=INTERVALOS[0])).isoformat(timespec="minutes")})
        feitas[mid] = {"em": agora().isoformat(timespec="seconds"), "acao": acao, "de": de, "assunto": assunto[:120]}
        tratadas += 1
        gravar(ARQ_FEITAS, feitas)          # grava a cada uma: se algo quebrar depois, não responde de novo
        gravar(ARQ_ACOMP, acomp)
    gravar(ARQ_ACOMP, acomp)
    gravar(ARQ_FEITAS, dict(list(feitas.items())[-3000:]))
    imap.logout()
    cuidar_acompanhamento()
    print(f"Respostas das assessorias: {tratadas} tratada(s) nesta rodada.")
    if glob.glob(os.path.join(TA.FILA_EMAIL, "*.json")):
        subprocess.run([sys.executable, os.path.join(PASTA, "ferramentas", "enviar_email.py")])


if __name__ == "__main__":
    main()
