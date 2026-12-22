"""Teste da conferência de fotos do Araraquara News. Não publica nada."""
import os, sys
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(RAIZ, "araraquara"), RAIZ]
import redes_an, robo_an
from datetime import datetime
B = "https://www.araraquaranews.com.br/uploads/images/2026/12/"
for nome, f in [("Via Expressa (foto)", "via-expressa-e-interditada-para-reparo-do-daae1797866776.jpg"),
                ("Consórcio Nordeste (foto)", "governadores-do-nordeste-discutem-recursos-e-crise-climatica-com-uniao1797871924.jpg"),
                ("PAT Matão (cartaz)", "pat-de-matao-tem-vagas-de-ajudante-e-acougueiro1797861138.jpg")]:
    print("RESULTADO", nome, "| palavras:", redes_an.tem_texto(B + f)[1], "| cartaz:", redes_an.olho.e_cartaz(B + f))
for t in ["Rumo abre três vagas em Araraquara; prazo acaba hoje", "Coca-Cola Andina abre vagas efetivas em Araraquara"]:
    agora = datetime.now(robo_an.robo.BRT if hasattr(robo_an.robo, "BRT") else redes_an.SP)
    print("BIBLIOTECA", t, "|", robo_an.foto_da_biblioteca("emprego", "araraquara", set(), t))
    print("RESULTADO", t, "|", robo_an.foto_reserva("emprego", set(), agora, "araraquara", t))
