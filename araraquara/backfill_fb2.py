"""Araraquara News: manda para a página AraraquaraNews de ~900 seguidores (id 100901431618151) o que já saiu
no Instagram em 31/12/2026 e 01/01/2027, enquanto a página principal está travada pela Meta (pedido do Washington, 01/01/2027).
Pula a matéria antiga da Dudinha (com a foto errada) e o que já foi enviado para essa página."""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import redes_an as R

DATAS = ("2026-12-31", "2027-01-01")


def main():
    estado = R.ler(R.ARQ_ESTADO, {})
    mats = estado.setdefault("materias", {})
    acesso = R.contas()
    if "facebook_2" not in acesso:
        print("ERRO: página de 900 seguidores não encontrada")
        sys.exit(1)
    pag, tok = acesso["facebook_2"]
    cand = []
    for link, f in mats.items():
        v = f.get("visto_em", "")
        if v[:10] not in DATAS or f.get("antiga") or "dudinha" in (link + f.get("titulo", "")).lower():
            continue
        red = f.get("redes") or {}
        if not red or red.get("facebook_2") or not f.get("feed"):
            continue
        ig = str(red.get("instagram", ""))
        if not ig or ig.startswith(("erro", "pendente", "ensaio", "já")):
            continue
        cand.append((v, link, f))
    cand.sort()
    print("Candidatas:", len(cand))
    seguidos = 0
    for v, link, f in cand:
        texto = f"{f['titulo']}\n\n{R.CHAMADA_FACEBOOK.format(link=link)}"
        try:
            pid = R.fb_foto(pag, tok, f["feed"], texto, link)
            f["redes"]["facebook_2"] = pid
            seguidos = 0
            print("OK", f["titulo"][:60], pid)
        except Exception as e:
            f["redes"]["facebook_2"] = f"erro: {str(e)[:150]}"
            seguidos += 1
            print("ERRO", f["titulo"][:60], str(e)[:120])
            if seguidos >= 3:
                print("Parei: três erros seguidos")
                break
        R.gravar(R.ARQ_ESTADO, estado)
        time.sleep(45)
    R.gravar(R.ARQ_ESTADO, estado)


if __name__ == "__main__":
    main()
