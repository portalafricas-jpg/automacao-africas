# Prévia do Short do Fundo de Quintal (50 anos). Arquivo NOVO, só para esta prévia.
# Não publica nada e não mexe no robô diário (short_materia.py continua igual).
# Reaproveita a montagem do Short de matéria única, trocando só o roteiro pelo texto aprovado pelo Washington.
# Execução: workflow "Prévia Fundo de Quintal" (manual). Saída em ensaio/previa-fundo-quintal/.
import io
import os
import sys

from PIL import Image

import redes as R
import short_materia as S

PASTA_SAIDA = os.path.join(R.PASTA, "ensaio", "previa-fundo-quintal")
ARQ_PUBLICADAS = os.path.join(R.PASTA_ESTADO, "publicadas.json")
TITULO = "Fundo de Quintal completa 50 anos com circuito"
LINK = "https://diariocampineiro.com.br/fundo-de-quintal-50-anos-de-uma-revolucao-que-comecou-na-roda/"

# Texto aprovado pelo Washington (30/12/2026): por extenso, sem siglas, sem data.
ABERTURA = "Há cinquenta anos, um grupo do subúrbio do Rio mudou o samba"
FRASES = [
    "O Fundo de Quintal nasceu no Cacique de Ramos, em rodas de conversa, música e cerveja.",
    "Sereno criou o tantã. Ubirany criou o repique de mão. Almir Guineto adaptou o banjo ao samba.",
    "Agora, um circuito leva o repertório para rodas tradicionais do Rio, como o Beco do Rato e o Bar da Lapa.",
    "Sereno também dá uma oficina para jovens no CAMP Mangueira.",
]
# Palavras-chave: no máximo 2 no vídeo (regra de 11/12/2026).
CHAVES = ["", "FUNDO DE QUINTAL", "TANTÃ", ""]


def post_da_materia():
    dados = R.ler_json(ARQ_PUBLICADAS, [])
    achado = next((p for p in dados if (p.get("titulo") or "") == TITULO), None)
    imagem = (achado or {}).get("imagem") or ""
    return {"titulo": TITULO, "link": LINK, "categoria": "cultura",
            "resumo": (achado or {}).get("linha_fina") or "", "imagem": imagem}


def roteiro_aprovado(post):
    return ABERTURA, FRASES, CHAVES


def main():
    os.makedirs(PASTA_SAIDA, exist_ok=True)
    post = post_da_materia()
    if not post["imagem"]:
        sys.exit("Foto da matéria não encontrada no registro do portal.")
    foto = Image.open(io.BytesIO(R.baixar(post["imagem"]))).convert("RGB")
    foto = R.melhorar_foto(foto)
    foto.save(os.path.join(PASTA_SAIDA, "foto-usada.jpg"), quality=90)
    S.roteiro = roteiro_aprovado   # só troca o texto; a montagem e a voz são as mesmas do robô
    caminho, dados = S.fazer(post, foto, PASTA_SAIDA, limite_voz=45 * 60)
    if not caminho:
        sys.exit(f"Prévia não saiu: {dados}")
    print(f"PRÉVIA PRONTA: {caminho}", flush=True)


if __name__ == "__main__":
    main()
