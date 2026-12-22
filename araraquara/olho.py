"""Conferência de foto do Araraquara News (22/12/2026). O robô OLHA a imagem antes de usar.

Motivos (relatório do Washington): 1) placa, logo ou painel ao fundo era confundido com cartaz e a foto saía sem título;
2) a foto de reserva era sorteada dentro da pasta, sem ver se combinava (ex.: vaga de emprego com pessoa desesperada).
Usa o Haiku com imagem pequena (menos de um décimo de centavo de dólar por conferência). Se falhar, devolve None e o robô
segue a regra antiga."""
import base64, io, os
import requests

MODELO = "claude-haiku-5-5"
UA = {"User-Agent": "Mozilla/5.0 (robo-araraquara-news)"}


def _bloco(url, lado):
    from PIL import Image
    im = Image.open(io.BytesIO(requests.get(url, timeout=40, headers=UA).content)).convert("RGB")
    im.thumbnail((lado, lado))
    b = io.BytesIO()
    im.save(b, "JPEG", quality=80)
    return {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": base64.b64encode(b.getvalue()).decode()}}


def _perguntar(conteudo, nome, campos):
    chave = (os.environ.get("ANTHROPIC_API_KEY") or "").strip()
    if not chave:
        return None
    corpo = {"model": MODELO, "max_tokens": 600, "messages": [{"role": "user", "content": conteudo}],
             "tools": [{"name": nome, "description": "Resultado da conferência.",
                        "input_schema": {"type": "object", "properties": campos, "required": list(campos)}}],
             "tool_choice": {"type": "tool", "name": nome}}
    r = requests.post("https://api.anthropic.com/v1/messages", json=corpo, timeout=60,
                      headers={"x-api-key": chave, "anthropic-version": "2023-06-01"}).json()
    return next(b["input"] for b in r.get("content", []) if b.get("type") == "tool_use")


def e_cartaz(url):
    """True = arte/cartaz/print com informação escrita; False = fotografia (mesmo com placa ou logo ao fundo); None = não deu."""
    try:
        r = _perguntar([_bloco(url, 640), {"type": "text", "text":
            "Esta imagem é um CARTAZ (arte gráfica, banner, folheto, print de tela ou tabela, em que o texto foi diagramado por cima "
            "para informar) ou uma FOTOGRAFIA? Placa de rua, fachada, painel de patrocinador, camiseta, cavalete, viatura ou logo que "
            "aparece dentro da cena continua sendo fotografia."}],
            "conferir", {"tipo": {"type": "string", "enum": ["cartaz", "fotografia"]}})
        return None if not r else r["tipo"] == "cartaz"
    except Exception as e:
        print(f"  (conferência de cartaz falhou: {type(e).__name__})", flush=True)
        return None


def melhor_foto(titulo, urls):
    """Escolhe, entre as candidatas, a que combina com a matéria. Devolve o endereço, "" (nenhuma serve) ou None (não deu)."""
    try:
        conteudo, validas = [], []
        for u in urls[:6]:
            try:
                b = _bloco(u, 400)
            except Exception:
                continue
            validas.append(u)
            conteudo += [{"type": "text", "text": f"Foto {len(validas)}:"}, b]
        if not validas:
            return ""
        conteudo.append({"type": "text", "text":
            f"Matéria de um jornal local de Araraquara: \"{titulo}\".\nEscolha a foto ilustrativa que melhor combina. Recuse foto que: "
            "contradiz o tom (vaga de emprego com pessoa triste ou desesperada), mostra outra empresa, marca ou cidade pelo nome, mostra "
            "pessoa identificável que o leitor acharia ser da notícia sem ser, é cartaz com texto de outro assunto, brasão ou logotipo "
            "solto, ou não tem relação com o tema. Foto neutra do tema (carteira de trabalho, fachada, ferramenta) é boa. Só em matéria de emprego, "
            "imagem genérica de há vagas ou carteira de trabalho, sem empresa, data, telefone ou número de vagas, também serve. "
            "Responda o número, ou 0 se nenhuma serve."})
        r = _perguntar(conteudo, "escolher", {"numero": {"type": "integer"}, "motivo": {"type": "string", "description": "até 12 palavras"}})
        if not r:
            return None
        n = int(r["numero"])
        print(f"  Olho: foto {n} de {len(validas)} ({r['motivo'][:110]})", flush=True)
        return validas[n - 1] if 1 <= n <= len(validas) else ""
    except Exception as e:
        print(f"  (escolha da foto falhou: {type(e).__name__})", flush=True)
        return None
