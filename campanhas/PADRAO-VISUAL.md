# Padrão visual das campanhas (regra fixa do Washington, 01/12/2026)

Vale para TODA peça de campanha (carrossel, story, Reels, Short), feita por robô ou por qualquer conversa do Claude.

1. A foto ocupa a peça inteira, de ponta a ponta. Nada de faixa preta em cima nem "buraco" preto embaixo.
2. Letras grandes: título e nome da pessoa ficam sobre a parte de baixo da foto (degradê escuro), legíveis no celular.
3. Story e vídeo são montados já no formato vertical (1080x1920). Nunca colocar arte 1080x1350 no meio do story com fundo desfocado.
4. Vídeo: nunca ampliar o card oficial (corta o texto da esquerda no YouTube e no Instagram). Cada tela do vídeo é montada inteira na vertical.
5. Recorte das pessoas a partir do card oficial: só a parte da foto, sem pedaço do texto do card.
6. Conferência foto × nome continua obrigatória, e nada vai para campanhas/ (que publica sozinho) sem o "sim" do Washington. Prévia fica fora da pasta campanhas/.

Modelo aprovado: campanhas/expo/2026-12-02 (capa c1.jpg e stories).

## Final de todo vídeo (regra fixa do Washington, 03/12/2026: "não pode errar mais")

Vale para TODO vídeo do Áfricas Play (Reels, Short, campanha, evento, vídeo enviado pelo Washington), feito por robô ou por conversa do Claude.

1. O final usa SEMPRE a tela final padrão do Radar (hyperframes_radar.py, tela "c-final"): fundo #0e0e0e, faixa amarela #ffcc00 no alto (14 px), logo AP_500_140_negativo.png (esquerda, 420 px de largura, a 300 px do topo), letra Poppins, botões Google Play e App Store em preto com borda #c8c8c8.
2. Tela final do Áfricas (validada pelo Washington em 31/12/2026): fundo preto, logo africasPLAY no alto à esquerda, "Quer saber mais?" + "Comente" + "APP" (amarelo, gigante) + "O link chega no seu direct.", e os botões DISPONÍVEL NO Google Play e BAIXAR NA App Store fixos embaixo, em linha. Araraquara News: mesmo modelo, com o logo do jornal e o APP em vermelho. Nunca "Escreva APP". Só troca o logo e a cor do APP.
3. YouTube Shorts (link na descrição não é clicável): "[assunto] no" + "APP" (amarelo, 330 px) + "Áfricas Play". Por isso Reels e Short saem em DOIS arquivos diferentes.
4. Vídeo com "Comente APP" precisa entrar no robô Comente APP. Vídeos de campanha entram sozinhos desde 03/12/2026 (campanha.py grava tipo "reels_campanha"; o direct manda "Baixar o app" e "Seguir o Áfricas", com o texto do campo "direct" do plano.json).
5. Vinheta de abertura (curta, para abrir outros vídeos): termina só com o logo no fundo padrão, sem chamada.
6. Vídeo recebido pronto: cartela com data é trocada pela tela final padrão (data só na legenda); logo do Áfricas pequeno no canto de cima durante o vídeo.
7. Pessoas brancas no vídeo: cortar os trechos (inclusive ao fundo), conferindo quadro a quadro pelo tempo real do vídeo.

Modelo aprovado: campanhas/expo-abertura/2026-12-03 (abertura da Expo, vídeos no galho midia).
