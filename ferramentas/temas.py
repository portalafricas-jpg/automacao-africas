"""Memória por tema (23/12/2026, pedido do Washington): um arquivo curto por assunto em temas/, atualizado sozinho.

python ferramentas/temas.py criar [nome]   monta o tema a partir dos documentos que já existem
python ferramentas/temas.py diario         lê o que as conversas mudaram desde ontem e atualiza só os temas tocados
O repositório é público: telefone, e-mail e chave são retirados na entrada e na saída.
"""
import datetime, json, os, re, subprocess, sys, urllib.request

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PASTA = os.path.join(RAIZ, "temas")
LIMITE = 6000
HOJE = (datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-3)))).strftime("%d/%m/%Y")
TEMAS = json.load(open(os.path.join(PASTA, "temas.json"), encoding="utf-8"))
FORMATO = """Formato (markdown, português simples, frases curtas, no máximo 4.500 caracteres):
# TÍTULO
Atualizado em DATA
## Como está hoje
## Como se faz (arquivos, robôs e comandos, com o nome exato)
## Regras e decisões do Washington (com a data)
## Falta
## Onde abrir mais (só o nome dos arquivos)
Quando dois textos se contradizem, vale o mais novo. Não deduza nem invente: só o que está nas fontes. Se uma seção não tem fonte, escreva "Nada registrado".
Nunca escreva telefone, e-mail, chave ou senha."""


def limpo(t):
    t = re.sub(r"[\w.+-]+@[\w-]+\.[\w.]+", "[e-mail]", t)
    t = re.sub(r"(?:\+?55\s?)?\(?\b\d{2}\)?[\s-]?9?\d{4}-\d{4}\b", "[telefone]", t)
    return re.sub(r"\b(?:sk-|EAA|ghp_|AIza)[\w-]{12,}", "[chave]", t)


def ler(p, corte=60000):
    try:
        return limpo(open(os.path.join(RAIZ, p), encoding="utf-8").read())[:corte]
    except OSError:
        return ""


def claude(sistema, texto, tokens=12000):
    corpo = json.dumps({"model": "claude-haiku-5-5", "max_tokens": tokens, "system": sistema,
                        "messages": [{"role": "user", "content": texto}]}).encode()
    req = urllib.request.Request("https://api.anthropic.com/v1/messages", data=corpo, headers={
        "x-api-key": os.environ["ANTHROPIC_API_KEY"].strip(), "anthropic-version": "2023-06-01", "content-type": "application/json"})
    r = json.load(urllib.request.urlopen(req, timeout=180))
    print("   uso:", r["usage"]["input_tokens"], "entrada,", r["usage"]["output_tokens"], "saída")
    if r.get("stop_reason") == "max_tokens":
        raise RuntimeError("resposta cortada")
    return "".join(b.get("text", "") for b in r["content"]).strip()


def git(*a):
    return subprocess.run(["git", "-C", RAIZ, *a], capture_output=True, text=True).stdout


def historico(t):
    linhas = [l for l in ler("CONEXOES.md", 200000).split("<!-- AUTOMATICO")[0].splitlines() if l.startswith("-") and re.search(t["palavras"], l, re.I)]
    return "\n".join(l[:900] for l in linhas)[:22000]


def gravar(t, texto):
    texto = limpo(texto).strip()
    texto = re.sub(r"^```\w*\n|\n```$", "", texto)
    if not texto.startswith("# ") or len(texto) < 300:
        raise RuntimeError("texto fora do formato")
    texto = re.sub(r"(?m)^Atualizado em .*$", f"Atualizado em {HOJE}", texto, count=1)
    open(os.path.join(PASTA, t["arquivo"] + ".md"), "w", encoding="utf-8").write(texto + "\n")
    print(f"   {t['arquivo']}: {len(texto)} caracteres")


def criar(t):
    print("==", t["arquivo"])
    fontes = "\n\n".join(f"### Fonte: {f}\n{ler(f, 24000)}" for f in t["fontes"])
    gravar(t, claude("Você organiza a memória de um projeto. Escreva o arquivo de UM tema, para uma conversa nova entender o assunto em um minuto.\n" + FORMATO,
                     f"Tema: {t['titulo']}\nDATA de hoje: {HOJE}\nTrate só deste tema; ignore o que for de outro.\n\n{fontes}\n\n### Histórico de conexões\n{historico(t)}"))


def mudancas():
    """O que as conversas gravaram (os robôs de rotina assinam com outro nome e ficam de fora)."""
    saida = []
    for h in git("log", "--since=26 hours ago", "--no-merges", "--author=Robô Áfricas", "--author=^Claude", "--format=%h").split():
        assunto = git("log", "-1", "--format=%s", h).strip()
        arqs = [a for a in git("show", "--format=", "--name-only", h).splitlines() if a and not a.startswith("temas/") and a != "CLAUDE.md"]
        if arqs:
            saida.append((h, assunto, arqs))
    return saida


def do_tema(t, assunto, arqs):
    return any(c.lower() in a.lower() for c in t["caminhos"] for a in arqs) or bool(re.search(t["palavras"], assunto, re.I))


def diario():
    todas, erros, usados = mudancas(), 0, set()
    print(len(todas), "mudanças das conversas")
    for t in TEMAS:
        minhas = [m for m in todas if do_tema(t, m[1], m[2])]
        usados |= {m[0] for m in minhas}
        if not minhas:
            continue
        print("==", t["arquivo"], len(minhas), "mudanças")
        partes = []
        for h, assunto, arqs in reversed(minhas):
            textos = [a for a in arqs if a.endswith((".md", ".json", ".py", ".yml")) and "estado/" not in a or a.endswith("ESTADO.md")]
            dif = "\n".join(l[:400] for l in git("show", "--format=", "--unified=0", h, "--", *textos[:6]).splitlines() if l[:1] in "+-" and l[:3] not in ("+++", "---"))[:2500] if textos else ""
            partes.append(f"* {assunto} [{', '.join(arqs[:5])}]\n{dif}")
        atual = ler(f"temas/{t['arquivo']}.md")
        lista = ""
        if "araraquara/PENDENCIAS.md" in t["fontes"]:      # a lista única de etapas manda na parte Falta
            lista = "### Lista oficial de etapas (para a parte Falta vale só ela: use o que é deste tema e está sem [x])\n" + ler("araraquara/PENDENCIAS.md").split("# LISTA ÚNICA")[-1][:9000] + "\n\n"
        pedido = lista + f"DATA de hoje: {HOJE}\n\n### Arquivo atual do tema\n{atual}\n\n### O que mudou desde ontem (do mais antigo para o mais novo)\n" + limpo("\n".join(partes))[:26000]
        try:
            novo = claude(f"Você mantém a memória de UM tema de um projeto: {t['titulo']}. Devolva o arquivo inteiro atualizado com o que mudou. "
                          "Mantenha tudo o que continua valendo, palavra por palavra quando possível; troque o que ficou velho em vez de acumular; tire de Falta o que ficou pronto. "
                          "Ignore teste, ajuste miúdo e mudança de outro tema. Se nada importante mudou, responda só: NADA\n" + FORMATO, pedido)
            if novo.strip().upper().startswith("NADA"):
                print("   nada importante")
                continue
            if atual and len(novo) < len(atual) * 0.6:
                raise RuntimeError("o texto novo perdeu conteúdo demais; fica o antigo")
            gravar(t, novo)
        except Exception as e:
            erros += 1
            print("   ERRO, fica o arquivo de antes:", str(e)[:160])
    soltas = [f"- {HOJE}: {a}" for h, a, _ in todas if h not in usados]
    arq = os.path.join(PASTA, "sem-tema.md")
    velhas = [l for l in ler("temas/sem-tema.md").splitlines() if l.startswith("- ")]
    novas = list(dict.fromkeys(soltas + velhas))[:30]
    open(arq, "w", encoding="utf-8").write("# Mudanças que não caíram em nenhum tema\n\nSe um assunto novo se repetir aqui, criar o tema em temas.json.\n\n" + limpo("\n".join(novas)) + "\n")
    print(len(soltas), "sem tema;", erros, "erros")


def conferir():
    """Índice em dia, cópia do CLAUDE.md igual e nenhum arquivo citado que não existe."""
    p = os.path.join(RAIZ, "COMECE-AQUI.md")
    s = open(p, encoding="utf-8").read()
    linhas = "\n".join(f"| `temas/{t['arquivo']}.md` | {t['quando']} |" for t in TEMAS)
    s = re.sub(r"(<!-- TEMAS -->\n).*?(<!-- /TEMAS -->)", lambda m: m[1] + "| Abrir | Quando o assunto for |\n|---|---|\n" + linhas + "\n" + m[2], s, flags=re.S)
    open(p, "w", encoding="utf-8").write(s)
    open(os.path.join(RAIZ, "CLAUDE.md"), "w", encoding="utf-8").write("<!-- Cópia automática do COMECE-AQUI.md. Mude lá, não aqui. -->\n" + s)
    robos = os.listdir(os.path.join(RAIZ, ".github", "workflows"))
    for nome in sorted(set(re.findall(r"`([\w/-]+\.(?:yml|md|json|py))`", s))):
        if nome not in robos and not os.path.exists(os.path.join(RAIZ, nome)):
            print("AVISO: COMECE-AQUI cita arquivo que não existe:", nome)
    print("COMECE-AQUI:", len(s), "caracteres")


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else "diario"
    if modo == "criar":
        falhas = 0
        for t in TEMAS:
            if t["arquivo"] == (sys.argv[2:] or [""])[0] or (not (sys.argv[2:] or [""])[0] and not ler(f"temas/{t['arquivo']}.md")):
                try:
                    criar(t)
                except Exception as e:
                    falhas += 1
                    print("   ERRO", str(e)[:200])
        conferir()
        sys.exit(1 if falhas else 0)
    if modo == "diario":
        diario()
    conferir()
