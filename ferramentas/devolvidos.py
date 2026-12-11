"""E-mails devolvidos (11/12/2026, pedido do Washington): o robô lê os avisos de "não entregue" e arruma o cadastro sozinho.

Roda junto com a triagem (a cada 15 minutos). Para cada aviso do mailer-daemon desde 09/12/2026:
  - erro definitivo (endereço não existe, domínio não encontrado, caixa desativada): marca a pessoa no cadastro
    (assessorias/cadastro.json) como situacao "email_invalido", e nenhum robô manda mais nada para esse endereço;
  - se o endereço tem erro óbvio de digitação (gmial.com, hotmial.com, .con, gmail.com.br, espaço, vírgula...), corrige,
    cria o cadastro com o endereço certo e manda de novo, uma vez, o mesmo e-mail que voltou;
  - atraso temporário (Delay): não faz nada, o próprio Gmail tenta de novo.
Registro: estado/devolvidos.json.
"""
import email, glob, imaplib, json, os, re, sys
from datetime import datetime, timedelta, timezone

PASTA = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PASTA)
import triagem as T  # noqa: E402

SP = timezone(timedelta(hours=-3))
ARQ = os.path.join(PASTA, "estado", "devolvidos.json")
CAD = os.path.join(PASTA, "assessorias", "cadastro.json")
FILA = os.path.join(PASTA, "emails", "fila-envio")
CORRECOES = [(r"@gmial\.com$|@gmai\.com$|@gamil\.com$|@gmail\.co$|@gmail\.com\.br$|@gmaill\.com$|@gmal\.com$", "@gmail.com"),
             (r"@hotmial\.com$|@hotmai\.com$|@hotmail\.co$|@hotmal\.com$", "@hotmail.com"),
             (r"@yaho\.com", "@yahoo.com"), (r"@outlok\.com$|@outlook\.co$", "@outlook.com"),
             (r"\.con$", ".com"), (r"\.com\.b$", ".com.br"), (r"\.comm$", ".com")]


def ler(c, p):
    try:
        return json.load(open(c, encoding="utf-8"))
    except Exception:
        return p


def gravar(c, d):
    os.makedirs(os.path.dirname(c), exist_ok=True)
    json.dump(d, open(c, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def corrigir(e):
    novo = e.strip().strip(".,;").replace(" ", "").replace(",", ".")
    for rx, troca in CORRECOES:
        novo = re.sub(rx, troca, novo)
    return novo if novo != e and re.match(r"^[^@\s]+@[^@\s]+\.[a-z]{2,}$", novo) else ""


def analisar(msg):
    """Devolve (endereço, definitivo?, motivo) do aviso de não entrega."""
    falhou = (msg.get("X-Failed-Recipients") or "").strip().lower()
    codigo, motivo = "", ""
    for p in msg.walk():
        if p.get_content_type() == "message/delivery-status":
            txt = str(p.get_payload(0) if p.is_multipart() else p.get_payload())
            for parte in p.get_payload() if p.is_multipart() else []:
                txt += str(parte)
            m = re.search(r"Final-Recipient:\s*rfc822;\s*([^\s]+)", txt, re.I)
            falhou = falhou or (m.group(1).lower() if m else "")
            m = re.search(r"Status:\s*([245]\.\d+\.\d+)", txt)
            codigo = m.group(1) if m else codigo
            m = re.search(r"Diagnostic-Code:\s*(.+)", txt)
            motivo = m.group(1).strip()[:200] if m else motivo
    if not codigo:
        assunto = T.texto_cab(msg.get("Subject", ""))
        codigo = "4.0.0" if "delay" in assunto.lower() else "5.0.0"
    return falhou, codigo.startswith("5"), motivo or codigo


def reenviar(antigo, novo):
    for arq in sorted(glob.glob(os.path.join(PASTA, "emails", "enviados", "*.json")), reverse=True):
        d = ler(arq, {})
        if (d.get("para") or "").lower() == antigo:
            d["para"] = novo
            d.pop("message_id", None)
            d.pop("enviado_em", None)
            gravar(os.path.join(FILA, f"reenvio-{os.path.basename(arq)}"), d)
            return True
    return False


def main():
    feitos = ler(ARQ, {})
    imap = imaplib.IMAP4_SSL("imap.gmail.com")
    imap.login(os.environ["GMAIL_CONTA"], os.environ["GMAIL_SENHA_APP"].replace(" ", "").strip())
    imap.select(T.pasta_por_marcador(imap, "\\All", '"[Gmail]/All Mail"'), readonly=True)
    _, ids = imap.search(None, "X-GM-RAW", '"from:mailer-daemon after:2026/12/09"')
    cad = ler(CAD, {})
    pessoas = cad.get("pessoas", [])
    mudou = False
    for num in (ids[0].split() if ids and ids[0] else []):
        _, d = imap.fetch(num, "(BODY.PEEK[])")
        msg = email.message_from_bytes(d[0][1])
        mid = (msg.get("Message-ID") or "").strip()
        if not mid or mid in feitos:
            continue
        end, definitivo, motivo = analisar(msg)
        acao = "atraso: o Gmail tenta de novo"
        if end and definitivo:
            novo = corrigir(end)
            for p in pessoas:
                if (p.get("email") or "").lower() == end and p.get("situacao") != "email_invalido":
                    p["situacao_antes"] = p.get("situacao")
                    p["situacao"] = "email_invalido"
                    p["obs"] = (p.get("obs", "") + f" · e-mail devolvido em {datetime.now(SP):%d/%m}: {motivo[:80]}").strip(" ·")
                    mudou = True
                    if novo and not any((x.get("email") or "").lower() == novo for x in pessoas):
                        pessoas.append({**{k: v for k, v in p.items() if k not in ("situacao", "situacao_antes", "obs")},
                                        "email": novo, "situacao": p.get("situacao_antes") or "parado",
                                        "obs": f"corrigido pelo robô a partir de {end} (e-mail devolvido)"})
            acao = "inválido: não recebe mais"
            if novo:
                acao += f"; corrigido para {novo}" + ("; e-mail reenviado" if reenviar(end, novo) else "")
        feitos[mid] = {"em": datetime.now(SP).isoformat(timespec="minutes"), "endereco": end, "acao": acao, "motivo": motivo}
        print(f"- {end or '?'}: {acao} ({motivo[:90]})")
    imap.logout()
    if mudou:
        cad["pessoas"] = pessoas
        gravar(CAD, cad)
    # escolas de samba: endereço inválido sai da lista da escola (fica guardado em "emails_invalidos")
    invalidos = {v["endereco"] for v in feitos.values() if v.get("acao", "").startswith("inválido") and v.get("endereco")}
    arq_esc = os.path.join(PASTA, "assessorias", "escolas-samba.json")
    esc = ler(arq_esc, {})
    mexeu = False
    for e in esc.get("escolas", []):
        ruins = [x for x in e.get("emails", []) if x.lower() in invalidos]
        if ruins:
            e["emails"] = [x for x in e["emails"] if x.lower() not in invalidos]
            e["emails_invalidos"] = sorted(set(e.get("emails_invalidos", []) + ruins))
            mexeu = True
    if mexeu:
        gravar(arq_esc, esc)
        sem = [e.get("nome") for e in esc.get("escolas", []) if not e.get("emails")]
        if sem:
            print("Escolas sem nenhum e-mail válido:", ", ".join(sem))
    gravar(ARQ, feitos)


if __name__ == "__main__":
    main()
