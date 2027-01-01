# Vídeos, narração e YouTube
Atualizado em 24/12/2026

## Como está hoje
- Vídeos saem no YouTube (canal @Africasplay) como Shorts e vídeos longos.
- Short de matéria única está ligado desde 29/11/2026. Roda às 7h45, 13h45 e 19h45 e publica às 9h, 15h e 21h, só no YouTube.
- Radar do meio-dia é narrado e sai só no YouTube (desde 29/11/2026). Radar das 19h segue em todas as redes.
- Radar narrado usa o locutor masculino. A palavra falada aparece em amarelo, e a música abaixa na fala.
- Campanhas (ex.: Expo) entram sozinhas pelo campanha.py, no padrão visual de 01/12/2026.
- Calendário Afro está SUSPENSO desde 16/12/2026 (decisão do Washington).
- A narração (VoxCPM2) está com torch 2.8.0 fixado nos workflows de voz (22/12/2026). Isso corrigiu a parada dos vídeos narrados.
- Leitor de vídeos de referência (22/12/2026): mostra o formato de Reels públicos, só para estudo.
- Narração livre feminina validada pelo Washington em 23/12/2026. Gera a fala frase por frase, com tempos exatos. Padrão: respiro de 0,8 s no começo, pausa de 0,35 s entre frases, chamada final soletrada "A P P", e música de fundo afrobeat-1 por baixo da fala (ducking, fade in e out, -14 LUFS).

## Como se faz (arquivos, robôs e comandos, com o nome exato)
- Robôs: short_materia.py (workflow short-materia.yml), video.py (redes.yml), campanha.py, narracao.py (chave radar_narracao).
- Narração livre: narracao-livre.yml (entrada "texto", sem siglas, números por extenso). Frases separadas por "|". Gera narracao-livre/gerar.py. Não publica nada. O resultado vai para o ramo narracao-livre-saida, na pasta saida-narracao/ (narracao-feminina.mp3 e tempos.json).
- YouTube: youtube.py. Antes de enviar, confere no canal se um vídeo com o mesmo título subiu nas últimas 3 horas (desde 29/11/2026). Vídeo agendado usa publicar_em. Quem envia grava youtube.txt na pasta do episódio ou do aprovado.
- Agendamento de episódio: yt-agendar-aprovado.yml, a partir de agendamentos/ARQUIVO.json.
- Final de todo vídeo: tela final padrão do Radar (hyperframes_radar.py, tela "c-final"). No YouTube Shorts, o texto é "[assunto] no" + "APP" + "Áfricas Play". Link na descrição não é clicável. Por isso Reels e Short saem em arquivos diferentes.
- Vídeo com "Comente APP" precisa entrar no robô Comente APP.
- Vídeo bruto e gaveta: guardar com `bash guardar_midia.sh "mensagem" caminho/do/video.mp4` (galho "midia"). Nunca .mp4 no galho main. Os robôs leem com midia.arquivo().
- Foto de vídeo: Wikipédia e Wikimedia Commons estão suspensos para vídeos (09/12/2026). Sem foto real do fato, o vídeo não sai. Travas: sem foto ilustrativa de banco e sem foto de pessoa tirada de outro site.
- Modelos de efeito: video-hyperframes/teste_hyperframes.py, teste_efeitos_calendario.py, piloto_calendario.py e piloto_calendario_deitado.py.
- Vozes padrão: vozes-padrao/masculina.mp3 e feminina.mp3. Calendário: calendario-fm.wav e calendario-historiador.wav.
- Narração: VoxCPM2 (gratuito, roda no GitHub, workflow teste-voz.yml). Os workflows calendario-voz*.yml, calendario-montar.yml, formulario-audios.yml e narracao-livre.yml instalam torch==2.8.0 e torchaudio==2.8.0.
- Leitor de vídeos de referência: ler-videos.yml (campos perfis, quantos, link) → ferramentas/ler_videos.py. Usa a consulta oficial da Meta (business_discovery) e mostra visualizações, duração, cortes, volume e fala. Não usa a API do Claude. Quando a Meta não entrega o vídeo (música protegida ou download desligado), fica só a capa. O resultado (artifact "leitura") some em 3 dias.

## Regras e decisões do Washington (com a data)
- 28/11/2026: nunca alterar o vídeo original. Nada sai sem prévia e sem o "sim" do Washington.
- 28/11/2026: áudio final em -14 LUFS. Legenda de até 3 palavras, embaixo, palavra falada em amarelo. Nunca cobrir o rosto.
- 28/11/2026: sem data, "hoje" ou "desta manhã" dentro do vídeo. No YouTube, data nem no título nem na descrição.
- 28/11/2026: material de terceiros só liberado para imprensa, com crédito. Trailer entra como link, nunca baixado.
- 29/11/2026: toda foto parada tem movimento lento (Ken Burns). Foto de pessoa: zoom de 1,00 a 1,16 no rosto. Momento de emoção: de 1,00 a 1,10.
- 29/11/2026: imagem em primeiro plano. Não escurecer a foto inteira para pôr texto.
- 29/11/2026: depósito de mídia guarda até 15 dias. Fica para sempre o banco-fotos/ e auditorias/ (nunca apagados).
- 29/11/2026: a limpeza tem tudo o que é de "parar de guardar" e o Calendário Afro episódios ficam PRIVADOS até a hora.
- 02/12/2026: gaveta: testes saem com 2 dias, pilotos com 15 dias. Aprovado só sai 15 dias depois de ir ao YouTube.
- 03/12/2026: final de vídeo é regra para todo vídeo (campanhas/PADRAO-VISUAL.md).
- 29/11/2026: Calendário Afro com dois vídeos por episódio (vertical e deitado). Suspenso em 16/12/2026.
- 30/11/2026: se o robô do Short não rodou, o robô das redes aciona o short-materia.yml.
- 16/12/2026: Calendário Afro SUSPENSO. Nada dele vai ao TikTok enquanto estiver suspenso.
- 22/12/2026: leitor de Reels públicos é só para estudo pedido pelo Washington. Não publica e não guarda o vídeo. O vídeo é apagado no fim e nunca é republicado nem reaproveitado.
- 23/12/2026: narração livre é só geração de áudio. Não publica nada.

## Falta
- Decidir se o Calendário Afro volta, e quando.
- Calendário Afro ainda usa Wikimedia Commons para heróis históricos (calendario_imagens.py). Aguarda decisão.
- Voz clonada do Washington ainda não testada.
- Washington avaliar os testes de efeitos do HyperFrames (título, número e zoom, e os quadros do catálogo). Ainda não há decisão.
- Efeito "palavra atrás da cabeça" ainda não testado. Depende de máscara da pessoa.
- Relatório antigo dizia que o VoxCPM2 não estava ligado aos robôs de vídeo. A nota mais nova diz que o Radar narrado já usa o motor. Confirmar.

## Onde abrir mais (só o nome dos arquivos)
- manual-estilo-video.md
- campanhas/PADRAO-VISUAL.md
- PADROES.md
- vozes-padrao/LEIA-ME.md
- musicas/LEIA-ME.md
- ferramentas/ler_videos.py
- narracao-livre/gerar.py
- Histórico de conexões (conexoes)

## Canais do YouTube dos clubes (registrado em 01/01/2027, pedido do Washington)
- Ferroviária: canal oficial "TV Ferroviária OFICIAL", @tvferroviaria (confirmado pelo Washington em 01/01/2027, 15,7 mil inscritos). Entrevistas do pós-jogo saem aqui; o Washington já passou essas entrevistas.
- Série feminina da Ferroviária: sai no canal do Paulistão (FPF), um episódio por semana (busca de 01/01/2027).
- Palmeiras: TV Palmeiras/FAM (canal oficial).
- Corinthians: Corinthians TV.
- São Paulo: São Paulo FC (SãoPauloFCTV).
- Santos: Santos TV.
- Os nomes acima vieram de busca na web. Conferir o endereço de cada canal antes de usar.

## Transmissões da Copinha (registrado em 01/01/2027, pedido do Washington)
- Página de transmissões (aba Ao vivo) do canal do Paulistão: https://www.youtube.com/@paulistao/streams. Não é a home do canal: a lista de jogos fica nesta aba.
- Uso: ao montar a agenda da semana e antes de cada matéria, conferir nesta aba se há jogo da Copinha dos times acompanhados (Ferroviária, Guerreiras Grenás, Corinthians, Santos, São Paulo e Palmeiras), para destacar que o jogo será transmitido.
- Matéria com transmissão: a capa é sempre a capa da matéria, e o vídeo vai embutido dentro dela, com o crédito do canal.
- Quando o site tiver a API: um campo recebe o link do vídeo, e a capa e o vídeo são preenchidos automaticamente. Até lá, fazer à mão como descrito acima.

## Vídeo nas matérias de esporte (registrado em 01/01/2027, pedido do Washington)
- Sempre que a matéria tiver vídeo, o vídeo entra embutido na matéria, logo depois do título.
- Fontes de vídeo, por enquanto: os três links que o Washington indicou (Diego: Copinha e GE, gols da rodada e jogos em breve) e vídeos do Instagram que ele anexar (Reels, entrevistas que saíram só no Instagram).
- Transmissão da Copinha: conferir a aba Ao vivo do canal do Paulistão antes de cada matéria.
- Depois que o site tiver a API: campo próprio para o vídeo, que substitui a foto de capa. Até lá, o básico: vídeo embutido.

## Fontes de vídeo indicadas pelo Washington (01/01/2027)
- Copinha (Paulistão): https://youtube.com/@paulistao (aba Ao vivo: https://www.youtube.com/@paulistao/streams).
- De Bate e Pronto: https://youtube.com/@debateepronto (parceiro do esporte).
- GE: https://youtube.com/@getv (gols da rodada no pós-jogo e jogos em breve).
- Uso: gols e pós-jogo para matéria com vídeo embutido; jogos em breve para destacar transmissão. Vídeos do Instagram anexados pelo Washington também entram.
