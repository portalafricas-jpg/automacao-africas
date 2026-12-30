# Araraquara News: site, fontes e matérias

Atualizado em 29/12/2026

## Como está hoje
- 30/12: texto parecido com a fonte não derruba mais a matéria. O robô aponta as frases repetidas e reescreve até 2 vezes; fala entre aspas não conta. Limite: 15%, ou 35% em nota de órgão público. Antes, 39 matérias foram perdidas entre 26 e 29/12. Teste: teste-legendas.yml, opção reescrita.
- Fala Araraquara: descartado como fonte por Washington em 28/12 (o site proíbe por escrito o uso por inteligência artificial). Não propor de novo. Fotos com crédito Fala Araraquara ou Flávio Fernandes seguem bloqueadas. Foto sem crédito vinda do domínio dele também fica de fora (robo_an.py, 28/12).
- Araraquara Agora fora de tudo: não é fonte, não entra por RSS, página ou busca. O robô descarta os itens dele (26/12).
- Portal Morada só com caso policial ou tragédia (26/12). Esporte só das fontes de esporte.
- Canal do Pet (iG) é fonte de página, janela de 24 h, só com palavras de animais. Publica na primeira leitura (28/12).
- Futebol Interior sem filtro de título. iG Esporte com filtro de times, incluindo a Ferroviária. Janela de 6 h em Futebol Interior, Ferroviária e iG.
- RSS do DAAE e da Ferroviária em araraquara/fontes.json (23/12).
- Instagram de trânsito fora de fontes.json (25/12): a Meta não lê a conta.
- Fonte policial: só @policiacivil_sp_deinter3.
- Prefeituras de Araraquara, Matão, Borborema e Taquaritinga pelo XML oficial (feed_completo.py), com texto e fotos. Testadas em 28/12. Matão segue de reserva no Instagram.
- Notícia da Prefeitura vale 24 h na fila; as outras fontes, 3 h. Limite de 4 por hora e 30 por dia (urgente fica fora).
- O site recebe por RSS, por categoria. O robô araraquara.yml roda a cada 15 min pelo robo.yml. Feed geral: www.araraquaranews.com.br/noticias.xml.
- Foto: olho.py (Haiku) confere antes de usar. Todas as fotos vão à biblioteca; só as repetidas ficam de fora.
- Vagas: alerta diário no ar desde 22/12. vagas.py montado e desligado.
- Rodízio de clientes no fim da matéria: no ar, 9 clientes.
- Tempo: modelo DEFINITIVO (24/12), 4 telas às 19h30.
- Comentários: Comente APP no Instagram e no Facebook (regras_app_an.py).
- Painel 3W Control: o robô não entra sozinho. Correções só com login do Washington.

## Como se faz
- Redes: redes_an.py e an-redes.yml. Publica o RSS geral, até 3 por rodada, com 12 min entre posts. Registro em araraquara/estado/redes-an.json.
- Falecimento nas redes: tela 1 é a foto original, sem nada por cima. Tela 2 é a tela do app (url_tela_app). Legenda só com a chamada para o site.
- Carrossel: texto amarelo. Telas de número (telas_numeros, redes_an.py) só com números fortes: %, dinheiro, mil ou milhão, ou dois dígitos ou mais. Datas, horas e anos não contam.
- Régua de notas (linha-editorial.md), de 0 a 10. Entra nota 7 ou mais. Esporte nota 6 só com informação de jogo.
- Categorias: crime vai para "policial", com a cidade no título. Acidente em rodovia vai para "regiao". Acidente em Araraquara vai para "cotidiano".
- Texto: título até 60 caracteres; linha fina até 350; corpo até 3.500; pirâmide invertida; serviço no fim. Não citar o veículo de origem. Nunca inventar. frase_quebrada.py limpa.
- Cópia: robo_an.py recusa texto com mais de 15% de sequências iguais ao original (sobreposicao_copia).
- Respostas: respostas_comentarios.py e comentarios_an.py, em três tons.
- Legendas: legenda_interesse.py. Telefone só se estiver na matéria.
- Repetidas: mesmo_fato.py e anti_repeticao.py, janela de 5 dias.
- Banco de fotos: limpar_banco.py (an-limpar-banco.yml, manual). Catálogo em araraquara/biblioteca/catalogo.json.
- Parceiros de vídeo (De Bate e Pronto, TV Ferroviária, Guerreiras TV): entram com crédito (robo_an.py).
- Agenda Sesc e noturna: agenda_sesc.py.
- Cinema: cartazes do site do Moviecom (cinema_semana.py). Refazer com an-redes.yml e refazer_ig.

## Regras e decisões do Washington (com a data)
- 28/12 Sesc: matéria de cada show um dia antes, de segunda a quinta, a partir das 20h. Todos os shows do dia seguinte. Sexta fica com o Sextou.
- 28/12 noite (segunda a quinta, 20h à meia-noite): cultura às 20h, esporte geral às 21h30, futebol às 22h, do dia seguinte. Conflito de horário: sobe 15 min. Agenda de esporte só com calendário da semana.
- 28/12 agenda de terça a quinta: uma matéria por evento cultural ou esportivo do dia seguinte. Fontes: Sesc, SESI, Prefeitura. Câmara só para política.
- 28/12 segunda à noite: prévia da semana do futebol às 21h, só com calendário já publicado.
- 28/12 sexta às 18h: Sextou, pré-jogo do fim de semana e streaming, tudo de uma vez. Streaming sempre na sexta.
- 28/12 cinema de fim de semana: sexta às 18h30 e sábado de manhã, intercalado com cultura, a partir das 9h.
- 28/12 sábado e domingo: a partir das 9h, nunca às 7h. Um evento por horário. Jogos a partir das 10h. No domingo, depois das 21h ou 22h, resultado da rodada com gols (link do YouTube da fonte; o robô não baixa vídeo).
- 28/12 vagas: todo dia, a partir das 8h10, fora da janela noturna.
- 28/12 dia do jogo: 15 min antes da transmissão, só ALERTA no app, sem matéria e sem post. Só futebol transmitido. Pós-jogo à noite: matéria de todo jogo de futebol. Pré-jogo: um dia antes, à noite.
- 28/12 carrossel: toda agenda vira carrossel. Tudo de esporte, cultura e cinema vai à biblioteca de fotos.
- 28/12 lançamento: conferir o histórico. Filme que já estava na semana passada é continuação.
- 28/12 falecimento: se perguntarem o que houve, não especular: dizer que a informação é sobre o velório e convidar APP (25/12).
- 26/12 matéria de pesquisa, memória ou reportagem exclusiva de outro veículo não entra. Só fato oficial ou noticiado por vários veículos.
- 26/12 matéria nunca copia a fonte. Reescrever com as próprias palavras.
- 26/12 foto do Portal Morada só com crédito de divulgação ou rede social.
- 26/12 promoção de clube (sócio-torcedor) não é notícia. Texto não usa o clube como sujeito.
- 25/12 cartaz de filme vem sempre do site do Moviecom.
- 25/12 comentário de elogio ou reação recebe: "Digite APP que enviamos mais informações, caso queira." Uma vez.
- 24/12 modelo do tempo DEFINITIVO. Não trocar telas, cores nem música sem ele pedir.
- 22/12 link de vaga: a empresa, quando há página; senão, busca do Google. YouTube fora.
- 21/12 Polícia e Agentes de Trânsito só com ação, operação, prisão ou crime.
- 19/12 esporte dos quatro grandes só com informação de jogo, resultado ou contratação confirmada. 29/12: negociação de contratação (operação, proposta, acerto) também entra.
- 17/12 Edinho Silva é sempre coberto.
- 10/12 crime vai sempre para "policial"; acidente não é caso de polícia.

## Falta
- Quando o suporte liberar a API: tirar do ar os registros do Araraquara Agora já publicados (95 desde 10/12, em araraquara/estado/publicadas.json). Até lá, não mexer.
- Vagas: o sim do Washington para o link da vaga; conferir se o site mantém o desenho dos botões.
- Artigos pagos: publicidade identificada (discutir).
- Carrossel da Câmara: título, foto do vereador com frase, tela do APP.
- Falecimentos: resumo diário em carrossel ou Reels.
- Rosto na 1ª tela: avaliar capa própria no lugar da arte do site.
- Adoção de animais: carrossel semanal (site da Prefeitura bloqueado).
- Fotos do WhatsApp (SECOM e Notícias da Região), sem vítima, rosto ou placa.
- Conversão e painel: palavra por assunto; segunda oportunidade; painel por assunto; botão para tirar do ar e corrigir; threads; alarme para ação acima de 2 minutos.

## Onde abrir mais
- araraquara/PENDENCIAS.md
- araraquara/linha-editorial.md
- araraquara/REGRAS-REDES.md
- araraquara/regras_app_an.py
- araraquara/robo_an.py
- araraquara/redes_an.py
- araraquara/agenda_sesc.py
- araraquara/fontes.json
- araraquara/vagas-config.json
- araraquara/estado/redes-an.json
- araraquara/biblioteca/indice.json
- estado/ESTADO.md
- PADROES.md
- Esporte (30/12/2026): Ferroviária, Corinthians, Palmeiras, Santos e São Paulo, masculino e feminino, entram com fato confirmado de qualquer fonte de esporte das buscas; não precisam ter ligação com Araraquara. Texto parecido com a fonte é reescrito, não descartado.
- Tragédia (30/12/2026): jogador, técnico ou atleta de QUALQUER time, ou família, com fato confirmado: nota 9, urgente, a qualquer hora. Se a pessoa for negra, entra também no Áfricas.
- Texto parecido com a fonte nunca é jogado fora: o robô reescreve até 4 vezes e, se ainda faltar, fica na fila.
- Nota fixa em código (30/12/2026, função nota_certa): fato confirmado da Ferroviária vale 8, dos quatro grandes 6; crime em Araraquara 8, na região 7; contratação de clube que não é nosso, 0. A IA não derruba mais por opinião.
- Revisão das recusadas (30/12/2026): das 6h às 23h59, a cada duas horas, dentro do próprio robô (`ferramentas/revisao_recusadas.py`). O que caiu por engano volta para a fila; o que o robô não resolve aparece no painel, aba Hoje, sem alerta no celular.
- Matéria sem foto (30/12/2026): o título escolhe o tema no nosso banco (acidente, polícia, saúde, escola, região); sem foto, tenta de novo de hora em hora até 4 vezes e depois vai para a revisão.
