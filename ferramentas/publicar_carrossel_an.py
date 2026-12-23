# Publica o carrossel do Araraquara News (fiscalização em ferros-velhos, 23/12/2026) no Instagram da conta "araraquara".
# As telas ficam na branch carrossel-an-saida (pasta saida/), e os links são as imagens cruas dessa branch.
import os, sys
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ); sys.path.insert(0, os.path.join(RAIZ, "araraquara"))
import ao_vivo
import redes as R

BASE = "https://raw.githubusercontent.com/portalafricas-jpg/automacao-africas/carrossel-an-saida/saida/"
TELAS = ["slide1.jpg", "slide2.jpg", "slide3.jpg", "slide4.jpg"]
ALTS = ["Capa: viatura da Guarda Civil Municipal em frente a ferro-velho, com o título da fiscalização",
        "Fiscal de colete preto em frente aos estabelecimentos fiscalizados",
        "Viaturas da Guarda Civil Municipal estacionadas no centro",
        "Tela final: operação integrada e chamada para ler a matéria completa"]
LEGENDA = ("Fiscalização em ferros-velhos nas regiões Oeste, São José e Carmo. Três estabelecimentos foram vistoriados e duas notificações foram emitidas.\n\n"
           "Quer ler a matéria completa? Digite APP e receba o link no direct.\n\n@araraquara_news")
LINK_MATERIA = "https://regiaoemdestake.com.br/fiscalizacao-ferros-velhos-araraquara/"

tk, pag, ig, nome = ao_vivo._conta_destino("araraquara")
resultado = R.publicar_carrossel([BASE + t for t in TELAS], ALTS, LEGENDA, tk, ig)
print(nome + ": carrossel publicado " + str(resultado))
