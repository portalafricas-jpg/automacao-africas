"""Botões do painel que aplicam de verdade (Parte B, 09/12/2026). Sem usar o Claude e sem gastar o crédito do plano.

Como funciona (o Gmail faz a ponte, como na página "Enviar material"):
  1. Washington aperta um botão no painel. A página grava um RASCUNHO no Gmail do Áfricas com o assunto
     "AFRICAS-ACAO <id>" e, no corpo, o pedido em JSON: {"id", "acao", "alvo", "texto"}.
  2. Este robô (painel-acoes.yml, acionado pelo robô das redes a cada 15 minutos) lê os rascunhos, aplica no
     repositório e apaga o rascunho.
  3. Grava o resultado na etiqueta "painel-status" do Gmail (sem enviar e-mail). O painel lê e mostra
     "Aplicado às 15h42".

Ações:
  teste         confere a ligação; não muda nada.
  aprovar       alvo.arquivo (JSON): "aprovado": true e tira o "pausado". Matéria pausada (materias/X.json.pausada) volta a valer.
  pausar        alvo.arquivo: "pausado": true e "aprovado": false. Matéria agendada (materias/X.json) vira .pausada e não sai.
  corrigir      guarda o texto em estado/painel/correcoes.json para a próxima rodada do Claude; a peça fica sem aprovação.
  tirar_do_ar   alvo.youtube: deixa o vídeo PRIVADO no YouTube (reversível) e tira das playlists.
  automatico    alvo.pacote + alvo.ligado: grava a chave de cada linha em estado/painel/config.json.
  evento        alvo.evento + alvo.feito: marca o evento como realizado em estado/painel/eventos.json.
Por segurança, só mexe em arquivos .json dentro de materias/, calendario/, campanhas/ e estado/painel/fila/.
"""
import email
import imaplib
import json
import os
import re
import time
from datetime import datetime, timezone, timedelta
from email.message import EmailMessage
from email.header import decode_header, make_header

PASTA = os.path.dirname(os.path.abspath(__file__))
SP = timezone(timedelta(hours=-3))
CONTA = os.environ.get("GMAIL_CONTA", "")  # e-mail da conta: Secret GMAIL_CONTA no GitHub
ASSUNTO = "AFRICAS-ACAO"
ETIQUETA_STATUS = "painel-status"
PASTA_PAINEL = os.path.join(PASTA, "estado", "painel")
PERMITIDAS = ("materias/", "calendario/", "campanhas/", "estado/painel/fila/")


def ler(caminho, padrao):
    try:
        return json.load(open(caminho, encoding="utf-8"))
    except Exception:
        return padrao


def gravar(caminho, dados):
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    json.dump(dados, open(caminho, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def agora_txt():
    return datetime.now(SP).strftime("%d/%m/%Y %H:%M")


# ------------------------------------------------------------------ ações
class Recusado(Exception):
    pass


def caminho_seguro(rel):
    rel = str(rel or "").strip().lstrip("/")
    if not rel or ".." in rel.split("/") or not rel.startswith(PERMITIDAS):
        raise Recusado(f"arquivo fora das pastas permitidas: {rel or '(vazio)'}")
    if not (rel.endswith(".json") or rel.endswith(".json.pausada")):
        raise Recusado(f"só arquivos .json: {rel}")
    return rel, os.path.join(PASTA, rel)


def rel_de(cam):
    return os.path.relpath(cam, PASTA).replace(os.sep, "/")


def mudar_json(cam, **campos):
    dados = ler(cam, None)
    if not isinstance(dados, dict):
        raise Recusado("o arquivo não é um JSON de peça")
    for k, v in campos.items():
        if v is None:
            dados.pop(k, None)
        else:
            dados[k] = v
    gravar(cam, dados)


def aprovar(alvo, pedido):
    rel, cam = caminho_seguro(alvo.get("arquivo"))
    if rel.endswith(".json.pausada"):
        if not os.path.exists(cam):
            raise Recusado(f"não achei {rel}")
        novo = cam[: -len(".pausada")]
        os.rename(cam, novo)
        return f"liberada: {rel[:-len('.pausada')]} volta a sair no horário marcado"
    if not os.path.exists(cam) and rel.startswith("materias/prontas/"):
        import glob as _g
        ja = _g.glob(os.path.join(PASTA, "materias", "*-" + os.path.basename(cam)))
        if ja:
            return f"já estava aprovada ({rel_de(ja[0])})"
    if not os.path.exists(cam):
        if os.path.exists(cam + ".pausada"):
            os.rename(cam + ".pausada", cam)
            return f"liberada: {rel} volta a sair no horário marcado"
        raise Recusado(f"não achei {rel}")
    if rel.startswith("materias/prontas/"):
        return publicar_pronta(rel, cam, alvo)
    campos = dict(aprovado=True, pausado=None, aprovado_em=agora_txt(), aprovado_por="painel")
    if rel.startswith("estado/painel/fila/"):
        campos["decidido"] = True
        if alvo.get("categoria"):
            campos["categoria"] = alvo["categoria"]
    mudar_json(cam, **campos)
    return f"aprovado em {rel}"


CATEGORIAS = {"protagonista", "cultura", "ancestralidade", "cotidiano", "mundo", "politica"}


def publicar_pronta(rel, cam, alvo):
    """Matéria pronta aprovada no painel (Parte C): grava a categoria (automática: a do robô, salvo troca no painel) e agenda para daqui a 5 minutos
    em materias/ (o materia_manual.py publica no RSS da categoria e o site publica). Regra: sem categoria, não sai."""
    m = ler(cam, None)
    if not isinstance(m, dict) or not m.get("titulo"):
        raise Recusado("a matéria pronta não pôde ser lida")
    # 09/12/2026 (Washington): a categoria é automática; vale a escolhida no painel ou, sem escolha, a do robô
    cat = str(alvo.get("categoria") or m.get("categoria") or "").strip().lower()
    if cat not in CATEGORIAS:
        raise Recusado("a matéria está sem categoria válida do site")
    quando = datetime.now(SP) + timedelta(minutes=int(alvo.get("minutos") or 5))
    m.update(categoria=cat, publicar_em=quando.isoformat(timespec="seconds"), aprovado=True,
             aprovado_em=agora_txt(), aprovado_por=alvo.get("por") or "painel")
    for k in ("pendente", "pausado", "correcao"):
        m.pop(k, None)
    slug = os.path.basename(cam)[:-5]
    if not m.get("link"):     # mesmo padrão das matérias da redação (ex.: Ouro de Tolo)
        m["link"] = f"https://www.africas.com.br/artigo/{slug}"
    destino_rel = f"materias/{quando.strftime('%Y-%m-%d')}-{slug}.json"
    destino = os.path.join(PASTA, destino_rel)
    if os.path.exists(destino):
        raise Recusado(f"já existe {destino_rel}")
    gravar(destino, m)
    os.remove(cam)
    return f"aprovada em {cat}: vai ao ar no site por volta das {quando.strftime('%Hh%M')} ({destino_rel})"


def pausar(alvo, pedido):
    rel, cam = caminho_seguro(alvo.get("arquivo"))
    if rel.endswith(".json.pausada") or (not os.path.exists(cam) and os.path.exists(cam + ".pausada")):
        return "já estava pausada"
    if not os.path.exists(cam):
        raise Recusado(f"não achei {rel}")
    if re.fullmatch(r"materias/[^/]+\.json", rel):     # matéria agendada: o robô só lê *.json
        os.rename(cam, cam + ".pausada")
        return f"pausada: {rel} não sai até você liberar"
    mudar_json(cam, pausado=True, aprovado=False, pausado_em=agora_txt())
    return f"pausado em {rel}"


def corrigir(alvo, pedido):
    texto = str(pedido.get("texto") or "").strip()
    if not texto:
        raise Recusado("a correção chegou sem texto")
    arq = os.path.join(PASTA_PAINEL, "correcoes.json")
    lista = ler(arq, [])
    lista.append({"id": pedido["id"], "alvo": alvo, "texto": texto[:2000], "em": agora_txt(), "situacao": "pendente"})
    gravar(arq, lista[-200:])
    if alvo.get("arquivo"):
        try:
            rel, cam = caminho_seguro(alvo["arquivo"])
            if os.path.exists(cam) and rel.endswith(".json"):
                mudar_json(cam, aprovado=False, correcao={"texto": texto[:2000], "em": agora_txt()})
        except Recusado:
            pass
    return "correção guardada: a peça fica parada e a correção entra na próxima rodada do Claude"


def tirar_do_ar(alvo, pedido):
    vid = str(alvo.get("youtube") or "")
    if not re.fullmatch(r"[A-Za-z0-9_-]{11}", vid):
        raise Recusado("id de vídeo do YouTube inválido")
    import requests
    import youtube
    H = {"Authorization": "Bearer " + youtube.token()}
    API = "https://www.googleapis.com/youtube/v3/videos"
    v = requests.get(API, headers=H, params={"part": "status,snippet", "id": vid}, timeout=30).json().get("items", [])
    if not v:
        raise Recusado("vídeo não encontrado no canal")
    st, titulo = v[0]["status"], v[0]["snippet"]["title"][:80]
    if st.get("privacyStatus") != "private":
        st["privacyStatus"] = "private"
        for k in ("uploadStatus", "failureReason", "rejectionReason", "publishAt"):
            st.pop(k, None)
        r = requests.put(API, headers={**H, "Content-Type": "application/json"}, params={"part": "status"},
                         data=json.dumps({"id": vid, "status": st}), timeout=30)
        if r.status_code != 200:
            raise RuntimeError(f"YouTube recusou ({r.status_code})")
    try:
        youtube.tirar_das_playlists(vid)
    except Exception:
        pass
    return f"privado no YouTube (dá para voltar): {titulo}"


def automatico(alvo, pedido):
    pacote = re.sub(r"[^a-z0-9_-]", "", str(alvo.get("pacote") or "").lower())
    if not pacote:
        raise Recusado("faltou dizer qual linha")
    arq = os.path.join(PASTA_PAINEL, "config.json")
    cfg = ler(arq, {})
    cfg.setdefault("automatico", {})[pacote] = bool(alvo.get("ligado"))
    cfg["atualizado_em"] = agora_txt()
    gravar(arq, cfg)
    return f"Automático {'ligado' if alvo.get('ligado') else 'desligado'} em {pacote}"


def evento(alvo, pedido):
    ev = re.sub(r"[^a-z0-9_-]", "", str(alvo.get("evento") or "").lower())
    if not ev:
        raise Recusado("faltou dizer qual evento")
    arq = os.path.join(PASTA_PAINEL, "eventos.json")
    dados = ler(arq, {})
    dados[ev] = {"feito": bool(alvo.get("feito")), "em": agora_txt()}
    gravar(arq, dados)
    return f"evento {ev} marcado como {'realizado' if alvo.get('feito') else 'próximo'}"


ACOES = {"teste": lambda a, p: "ligação funcionando: o robô leu o seu botão e respondeu",
         "aprovar": aprovar, "pausar": pausar, "corrigir": corrigir, "tirar_do_ar": tirar_do_ar,
         "automatico": automatico, "evento": evento}


def aplicar(pedido):
    acao = str(pedido.get("acao") or "")
    if acao not in ACOES:
        raise Recusado(f"ação desconhecida: {acao or '(vazia)'}")
    alvo = pedido.get("alvo") if isinstance(pedido.get("alvo"), dict) else {}
    return ACOES[acao](alvo, pedido)


# ------------------------------------------------------------------ Gmail
def conectar():
    senha = (os.environ.get("GMAIL_SENHA_APP") or "").replace(" ", "").strip()
    imap = imaplib.IMAP4_SSL("imap.gmail.com", 993, timeout=60)
    imap.login(CONTA, senha)
    return imap


def pasta_rascunhos(imap):
    _, linhas = imap.list()
    for l in linhas or []:
        t = l.decode(errors="ignore")
        if "\\Drafts" in t:
            nome = t.rsplit(' "/" ', 1)[-1].strip()
            return nome if nome.startswith('"') else f'"{nome}"'
    return '"[Gmail]/Drafts"'


def ler_pedido(bruto):
    msg = email.message_from_bytes(bruto)
    assunto = str(make_header(decode_header(msg.get("Subject", ""))))
    corpo = ""
    for parte in msg.walk():
        if parte.get_content_type() == "text/plain" and not parte.get_filename():
            corpo = parte.get_payload(decode=True).decode(parte.get_content_charset() or "utf-8", "replace")
            break
    if not corpo:
        for parte in msg.walk():
            if parte.get_content_type() == "text/html":
                corpo = re.sub(r"<[^>]+>", "", parte.get_payload(decode=True).decode(parte.get_content_charset() or "utf-8", "replace"))
                break
    ini, fim = corpo.find("{"), corpo.rfind("}")
    pedido = json.loads(corpo[ini:fim + 1]) if ini >= 0 and fim > ini else {}
    if not pedido.get("id"):
        pedido["id"] = assunto.replace(ASSUNTO, "").strip() or f"sem-id-{int(time.time())}"
    pedido["id"] = re.sub(r"[^A-Za-z0-9_.:-]", "", str(pedido["id"]))[:80]
    return pedido


def gravar_status(imap, pedido, situacao, detalhe):
    msg = EmailMessage()
    msg["From"] = msg["To"] = CONTA
    msg["Subject"] = f"painel-status {pedido['id']} {situacao}"
    msg.set_content(json.dumps({"id": pedido["id"], "acao": pedido.get("acao"), "situacao": situacao,
                                "detalhe": detalhe, "em": agora_txt()}, ensure_ascii=False))
    imap.create(ETIQUETA_STATUS)
    imap.append(ETIQUETA_STATUS, "(\\Seen)", imaplib.Time2Internaldate(time.time()), msg.as_bytes())


def limpar_status(imap, ficam=40):
    imap.select(ETIQUETA_STATUS)
    _, ids = imap.search(None, "ALL")
    velhos = ids[0].split()[:-ficam]
    if velhos:
        imap.store(b",".join(velhos), "+X-GM-LABELS", "\\Trash")


def main():
    imap = conectar()
    pasta = pasta_rascunhos(imap)
    ok, info = imap.select(pasta)
    # lê o assunto de cada rascunho (a busca do IMAP por assunto falhou com os rascunhos da página)
    _, todos = imap.search(None, "ALL")
    nums, assuntos = [], []
    for num in (todos[0].split() if todos and todos[0] else []):
        _, cab = imap.fetch(num, "(BODY.PEEK[HEADER.FIELDS (SUBJECT)])")
        bruto = cab[0][1] if cab and isinstance(cab[0], tuple) else b""
        assunto = str(make_header(decode_header(email.message_from_bytes(bruto).get("Subject", ""))))
        assuntos.append(assunto[:40])
        if assunto.strip().upper().startswith(ASSUNTO):
            nums.append(num)
    print(f"Rascunhos: pasta {pasta} ({ok}), {len(assuntos)} no total, botões esperando: {len(nums)}. Assuntos: {assuntos[:5]}")
    if not nums:
        print("Nenhum botão do painel esperando.")
        imap.logout()
        return
    historico = ler(os.path.join(PASTA_PAINEL, "acoes.json"), [])
    feitos = {h.get("id") for h in historico}
    pedidos = []
    for num in nums:
        _, partes = imap.fetch(num, "(RFC822)")
        try:
            pedidos.append((num, ler_pedido(partes[0][1])))
        except Exception as e:
            pedidos.append((num, {"id": f"ilegivel-{num.decode()}", "erro_leitura": str(e)[:120]}))
    resultados = []
    for num, p in pedidos:
        if p["id"] in feitos:
            situacao, detalhe = "ok", "já tinha sido aplicado"
        elif p.get("erro_leitura"):
            situacao, detalhe = "erro", "não consegui ler o pedido"
        else:
            try:
                situacao, detalhe = "ok", aplicar(p)
            except Recusado as e:
                situacao, detalhe = "erro", str(e)
            except Exception as e:
                situacao, detalhe = "erro", f"{type(e).__name__}: {str(e)[:150]}"
        print(f"Botão {p['id']} ({p.get('acao')}): {situacao} — {detalhe}")
        resultados.append((num, p, situacao, detalhe))
        historico.append({"id": p["id"], "acao": p.get("acao"), "alvo": p.get("alvo"), "situacao": situacao,
                          "detalhe": detalhe, "em": agora_txt()})
    gravar(os.path.join(PASTA_PAINEL, "acoes.json"), historico[-300:])
    for num, p, situacao, detalhe in resultados:
        gravar_status(imap, p, situacao, detalhe)
    imap.select(pasta)
    for num, *_ in resultados:
        imap.store(num, "+FLAGS", "\\Deleted")
    imap.expunge()
    limpar_status(imap)
    imap.logout()


def publicar_prontas_sozinhas(minutos=30):
    """09/12/2026 (Washington): matéria de assessoria entra direto, sem pedir aprovação. Fica agendada para daqui a
    30 minutos e aparece no painel com o botão Pausar, para ele segurar se precisar. Pausada (campo "pausado") não sai."""
    import glob
    hist = ler(os.path.join(PASTA_PAINEL, "acoes.json"), [])
    for cam in sorted(glob.glob(os.path.join(PASTA, "materias", "prontas", "*.json"))):
        m = ler(cam, {})
        if not isinstance(m, dict) or m.get("pausado") or m.get("aprovado") or m.get("segurar"):
            continue
        rel = rel_de(cam)
        try:
            det = publicar_pronta(rel, cam, {"minutos": minutos, "por": "automatico"})
            sit = "ok"
        except Recusado as e:
            det, sit = str(e), "erro"
        print(f"Automático: {rel}: {det}")
        hist.append({"id": f"auto-{os.path.basename(cam)[:-5]}", "acao": "aprovar", "alvo": {"arquivo": rel},
                     "situacao": sit, "detalhe": "automático: " + det, "em": agora_txt()})
    gravar(os.path.join(PASTA_PAINEL, "acoes.json"), hist[-300:])


if __name__ == "__main__":
    main()
    publicar_prontas_sozinhas()
