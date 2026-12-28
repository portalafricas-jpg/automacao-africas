# Eventos e página Washington — Enviar material

Atualizado em 28/12/2026

## Como está hoje

- Todo evento que o Áfricas participa segue o padrão da campanha da Expo África Brasil 2026.
- O plano de cada evento aparece na página "Washington — Enviar material", no bloco "Plano do evento".
- Cada peça tem uma situação: falta material → em produção → prévia pronta → aprovada → publicada.
- A Expo de 2, 3 e 4/12 foi publicada no padrão visual, com o "sim" do Washington.
- Cobranças de evento foram corrigidas para só 3 e 4/12 (29/11).
- Página de Salvador (aplicativo-africasplay, salvador/index.html): Lavagem do Bonfim no ar desde 24/12, âncora #lavagem-do-bonfim, some sozinha em 15/01. Pedidos da agência de anúncios: e-mail "Ajustes site", de 18/12; sem ingresso nem preço na página.

## Como se faz (arquivos, robôs e comandos, com o nome exato)

- Fases da cobertura:
  - Antes (até 7 dias): matéria de anúncio, carrossel dos palestrantes, 1 Reels/Short por dia com palestrantes, stories de contagem e playlist. Sai no portal, Instagram, Facebook e YouTube.
  - Durante: stories ao vivo (postagem rápida) e Reels/Short da noite. Sai no Instagram, Facebook e YouTube.
  - Depois (D+1 e D+2): matéria "Como foi", carrossel "Como foi", vídeo no YouTube e post de balanço do CEO. Sai no portal, redes, YouTube e perfis pessoais.
- Peça aprovada vira plano.json em campanhas/<evento>/<AAAA-MM-DD>/. O robô das redes publica no horário, inclusive no YouTube.
- Campanha grava com campanha.py. Vídeos de campanha entram no robô Comente APP sozinhos (tipo "reels_campanha").
- Postagem rápida: a página tem a escolha "Áfricas" ou "Pessoal". Com "conta":"pessoal", o ao_vivo.py publica no Instagram e no Facebook pessoais.
- A página grava rascunho "AFRICAS-ACAO" no Gmail. O painel_acoes.py (painel-acoes.yml) aplica a ação, inclusive "evento", e responde na etiqueta painel-status.
- Vídeo final: tela final padrão do hyperframes_radar.py (tela "c-final").
- Modelos aprovados: campanhas/expo/2026-12-02 (capa e stories) e campanhas/expo-abertura/2026-12-03 (abertura da Expo).
- Carrossel de agenda do Araraquara News: araraquara/redes_an.py, com telas_agenda(). Os nomes e datas dos eventos vêm de araraquara/agenda_cultural.py e ficam em telas_titulos do materia.json.

## Regras e decisões do Washington (com a data)

- 02/12/2026: conteúdo de evento em que o Washington participa (CEO, palestrante, reunião) sai nas duas linhas: Áfricas e pessoal. Conteúdo só do Áfricas sai só no Áfricas. Esta regra vale mais que a de 28/11.
- 28/11/2026: cópia automática do @africasplay no Instagram pessoal foi desligada. Pessoal só com conteúdo próprio, em primeira pessoa.
- 01/12/2026: padrão visual das campanhas.
  - A foto ocupa a peça inteira, de ponta a ponta.
  - Letras grandes sobre degradê escuro.
  - Story e vídeo na vertical (1080x1920).
  - Nunca ampliar o card oficial em vídeo.
  - Conferência foto × nome é obrigatória.
  - Nada vai para campanhas/ sem o "sim" do Washington. A prévia fica fora de campanhas/, porque o robô publica tudo o que estiver lá.
- 03/12/2026: final de vídeo padrão para todo vídeo (tela final do Radar, Comente APP, Reels e Short em arquivos diferentes).
- Regras fixas do evento:
  - Editoria Cotidiano (Expo África Brasil = Mundo).
  - Nada de data nem "hoje" dentro do vídeo.
  - Fotos e dados vêm da página: link do site, programação, fotos dos palestrantes com nome e cargo.
- 09/12/2026: Wikipédia e Wikimedia Commons estão suspensas para fotos. Sem foto real do fato, a matéria não sai.
- 28/12/2026: carrossel de agenda do Araraquara News. A tela 1 é a arte do site, limpa, sem texto por cima. Da tela 2 em diante, cada foto original do evento leva a data grande em cima e o nome embaixo. Foto sem nome na fonte não entra. Carrossel com menos de 2 telas não sai.

## Falta

- Araraquara News na página: aprovação ligada (post no feed e Reels, pelo ao_vivo.py com a conta "araraquara"). Falta: story, com arte própria do Araraquara News.
- App "Áfricas Play – Perfil" para o LinkedIn pessoal ainda não foi criado. Hoje o LinkedIn pessoal é publicado pelo Chrome do Washington.
- Cada peça de evento depende do "sim" do Washington antes de ir para campanhas/.
- Nada registrado sobre o plano de eventos de 2027.

## Onde abrir mais (só o nome dos arquivos)

- campanhas/PADRAO-EVENTOS.md
- campanhas/PADRAO-VISUAL.md
- estado/posts-redes.json
- estado/painel/acoes.json
- estado/painel/correcoes.json
