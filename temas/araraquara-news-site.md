# Araraquara News: site, fontes e matérias

Atualizado em 26/12/2026

## Como está hoje
- Araraquara Agora está fora de tudo: não é fonte, não entra por RSS, página ou busca do Google Notícias, e as fotos e entradas dele saíram da biblioteca (26/12).
- Portal Morada só entra com caso policial ou tragédia (26/12). Esporte só das fontes de esporte.
- Futebol Interior sem filtro de título (23/12). iG Esporte com filtro de times, que inclui a Ferroviária. Janela de 6 horas em Futebol Interior, Ferroviária e iG.
- RSS do DAAE e da Ferroviária em araraquara/fontes.json (23/12, testados).
- Instagram de trânsito saiu de fontes.json (25/12): a Meta não lê a conta, que não é profissional.
- Fontes policiais: só @policiacivil_sp_deinter3.
- O site recebe matérias por RSS, por categoria. O robô araraquara.yml roda a cada 15 min pelo robo.yml. Feed geral: www.araraquaranews.com.br/noticias.xml.
- Prefeituras de Araraquara, Matão, Borborema e Taquaritinga entram pelo XML oficial (feed_completo.py), com texto e fotos; as quatro liberadas pelo suporte e testadas em 28/12. Matão segue como reserva no Instagram.
- Notícia da Prefeitura vale 24 horas na fila; as outras fontes, 3 horas.
- Limites: 4 matérias por hora e 30 por dia (urgente fica fora).
- Foto: olho.py (Haiku) confere antes de usar. Todas as fotos da matéria vão à biblioteca. Só repetidas ficam de fora.
- Vagas do Google: alerta diário no ar desde 22/12. vagas.py montado e desligado.
- Rodízio de clientes no fim da matéria: no ar, 9 clientes.
- Tempo: modelo DEFINITIVO (24/12), 4 telas às 19h30. A tela "Escreva APP" é só das redes.
- Cinema: cartazes do site do Moviecom, salvos na pasta da matéria (cinema_semana.py).
- Natal (25/12): story de Feliz Natal do Araraquara News no Instagram, pelo endereço público da imagem (natal_publicar.py). O Facebook não publicou por limite da Meta.
- Comentários: Comente APP ligado no Instagram e no Facebook (regras_app_an.py).
- Lojas: listar_apps.py lê o Google Play e a Apple (só leitura).
- Painel 3W Control: o robô NÃO entra sozinho. Correções só com login do Washington.

## Como se faz
- Redes: redes_an.py e an-redes.yml. Publica o RSS geral, até 3 por rodada, com 12 min entre posts. Registro em araraquara/estado/redes-an.json.
- Carrossel: texto amarelo. Matéria com número e só uma foto ganha telas de número (telas_numeros, redes_an.py), só com números fortes: %, dinheiro, mil ou milhão, ou dois dígitos ou mais. Datas, horas e anos não contam.
- Régua de notas (linha-editorial.md), de 0 a 10. Entra nota 7 ou mais. Esporte nota 6 só com informação de jogo.
- Categorias: crime vai para "policial", com a cidade no título. Acidente em rodovia vai para "regiao". Acidente em Araraquara vai para "cotidiano". Cidades da região vão para "regiao".
- Texto: título até 60 caracteres; linha fina até 350; texto até 3.500; pirâmide invertida; serviço no fim. Não citar o veículo de origem. Nunca inventar fato, número, nome ou aspas. frase_quebrada.py limpa título, linha fina e corpo.
- Cópia: robo_an.py recusa texto com mais de 15% de sequências iguais ao original (sobreposicao_copia).
- Respostas: respostas_comentarios.py e comentarios_an.py, em três tons.
- Legendas: legenda_interesse.py. Telefone só se estiver na matéria.
- Repetidas: mesmo_fato.py e anti_repeticao.py. Janela de 5 dias.
- Banco de fotos: limpar_banco.py (an-limpar-banco.yml, manual). Catálogo em araraquara/biblioteca/catalogo.json.
- Parceiros de vídeo (De Bate e Pronto, TV Ferroviária, Guerreiras TV): entram em jogos, com crédito (robo_an.py).
- Cartazes de cinema: refazer com an-redes.yml e refazer_ig.

## Regras e decisões do Washington (com a data)
- 28/12 (fim de semana, regra do Washington): sexta às 18h sai o Sextou, o pré-jogo de todos os esportes do fim de semana e o streaming (tudo de uma vez, à noite, para a pessoa ter a programação de casa). Streaming é sempre na sexta, mesmo se o filme estrear na quarta; não anunciar a estreia separadamente.
- 28/12 cinema de fim de semana: sexta às 18h30, e também no sábado de manhã, intercalado com a cultura (a partir das 9h, um evento por horário).
- 28/12 (links dos gols da rodada): o Washington envia o link do YouTube; o robô não baixa vídeo, só incorpora a fonte. Depois das 21h ou 22h no domingo.
- 28/12 sábado: a partir das 9h (nunca às 7h, as pessoas estão descansando). Cultura e cinema intercalados, um evento por horário, a partir das 9h, e nunca batendo com matéria de notícia (notícia tem prioridade). Esporte: jogos do sábado a partir das 10h, de manhã. Sábado tem a cara de cultura e esporte, e o streaming já saiu na sexta.
- 28/12 domingo: mesma pegada do sábado, a partir das 9h, com a programação cultural de manhã e os jogos do dia. No fim do domingo, depois das 21h ou 22h, o resultado da rodada do futebol com os gols (link do YouTube incorporado da fonte; não há acesso a vídeo direto).
- 28/12 (carrossel): toda agenda (cultural, esportiva, Sesc) vira carrossel nas redes. Sábado: pré-jogo de jogo do fim de semana pode usar a semana inteira de matérias e fotos do time, com a foto da biblioteca.
- 28/12 (lançamento x continuação): antes de dizer "lançamento da semana" para cinema ou streaming, conferir o histórico. Filme que já estava na semana passada é continuação, não lançamento (ex.: Doutor Estranho).
- 28/12 (biblioteca de fotos): tudo que entra de esporte, cultura e cinema é salvo na biblioteca de fotos para uso futuro.
- 28/12 previsão do tempo: todos os dias. Redes sociais: publicação a cada 15 minutos.
- 28/12 (dia do jogo, 15 min antes da transmissão): só um ALERTA no app ("falta 15 minutos para o jogo X"), sem matéria, sem post e sem nada nas redes. Só dos jogos que transmitimos, só futebol. Regra geral: 15 minutos antes de qualquer atividade é alerta, nunca matéria.
- 28/12 (pós-jogo, noite do dia do jogo): matéria de pós-jogo de TODO jogo de futebol (não de outros esportes), feita a partir do conteúdo do Futebol Interior: resultado, o principal do jogo, lista de jogadores e o que mais interessar.
- 28/12: cinema (semana de quinta e fim de semana de sábado) sai às 18h, no padrão aprovado, com cartazes do site do Moviecom.
- 28/12 (pré-jogo, noite): um dia antes de cada jogo, à noite, matéria dizendo que amanhã tem o jogo; resumo de matérias já publicadas sobre o confronto (Futebol Interior e outras fontes de esporte), com valor do jogo; quando houver transmissão, "em breve" do vídeo e o vídeo incorporado. Protocolo na memória do esporte (agenda-esportiva).
- 28/12 (dia do jogo): nada de manhã. 15 minutos antes da transmissão, só alerta (ver regra acima).
- 28/12: segunda: agendas da semana (cultura e esporte). Sexta: Sextou, que cobre o fim de semana.
- 28/12 (janela noturna, de segunda a quinta): cultura, esporte, cinema e streaming entram das 20h à meia-noite, encaixados. Esporte geral às 21h30 e futebol às 22h, sempre com o evento do dia seguinte. O Sesc (um dia antes de cada show) também sai à noite, a partir das 20h.
- 28/12: vagas de emprego continuam de manhã (a partir das 8h10), fora da janela noturna. Não é campanha da noite.
- 28/12 (agenda de terça a quinta): à noite, uma matéria por evento cultural ou esportivo do dia seguinte. Fontes: Sesc, SESI, Prefeitura. Câmara Municipal só entra para política, nunca para cultura ou esporte.
- 28/12 (esporte, terça a quinta): 21h30 a agenda de esporte geral do dia seguinte (judô, capoeira, basquete etc., sem futebol); 22h a agenda de futebol, separada.
- 28/12 (segunda à noite): prévia da semana do futebol (calendário do Campeonato Paulista e do Brasileiro), às 21h, só quando o calendário já tiver chegado.
- 28/12: vagas de emprego saem todo dia, a partir das 8h10 (não só na quarta).
- 28/12: segunda à noite: Agenda cultural às 20h; agenda esportiva dos jogos da semana às 21h (antes 7h e à noite, respectivamente). Conflito de horário: outra agenda que caia no mesmo horário sobe 15 minutos (20h, depois 20h15, 20h30 e assim por diante), para nunca bater. A agenda esportiva só sai se já houver o calendário de jogos da semana; sem calendário, não sai.
- 28/12: Sesc: matéria de cada show um dia antes (shows de amanhã), de segunda a quinta, a partir das 8h; show de sexta ganha matéria na quinta; sexta não tem post de Sesc (fica com o Sextou). Substitui a regra de 2 a 3 dias.
- 26/12: Araraquara Agora NÃO é fonte nem entra por busca. O robô descarta qualquer item dele (VEICULO_EXCLUIDO, robo_an.py). Não citar, como se não existisse.
- 26/12: matéria com conteúdo de pesquisa, memória ou reportagem exclusiva de outro veículo NÃO entra. Só fato de fonte oficial ou noticiado por vários veículos. Casos já apagados nas redes e pausados no site em 26/12.
- 26/12: matéria NUNCA copia o texto da fonte. Reescrever com as próprias palavras.
- 26/12: Portal Morada só caso policial ou tragédia. Esporte só das fontes de esporte (ESPORTE_TEXTO).
- 26/12: foto do Portal Morada só com crédito de divulgação ou rede social. Sem isso, vai ao nosso banco de imagens.
- 26/12: promoção de clube, como sócio-torcedor, não é notícia nem é divulgada de graça. Texto não usa a instituição ou o clube como sujeito.
- 25/12: cartaz de filme vem SEMPRE do site do Moviecom.
- 25/12: comentário de elogio, agradecimento, opinião ou reação curta recebe resposta com convite: "Digite APP que enviamos mais informações, caso queira." Uma vez por resposta. Quem só recusa não recebe convite. Pêsames também levam o convite.
- 25/12: em falecimento, se perguntarem o que aconteceu, não especular. Dizer que a informação divulgada é sobre o velório e convidar APP.
- 24/12: modelo do tempo DEFINITIVO. Não trocar telas, cores nem música sem ele pedir.
- 23/12: carrossel com texto amarelo; todas as fotos vão à biblioteca.
- 22/12: link de vaga: a empresa quando há página; senão busca do Google.
- 22/12: YouTube fora.
- 21/12: Polícia e Agentes de Trânsito só com ação, operação, prisão ou crime.
- 19/12: esporte dos quatro grandes só com informação de jogo, resultado ou contratação confirmada.
- 17/12: Edinho Silva é sempre coberto. Painel 3W sem login automático.
- 16/12: carrossel com todas as fotos e a tela final do app. Falecimento e imagem com texto usam a foto original.
- 10/12: crime vai sempre para "policial"; acidente não é caso de polícia.

## Falta
- Quando o suporte do site liberar a API: tirar do ar os registros do Araraquara Agora já publicados (95 desde 10/12, em araraquara/estado/publicadas.json, pelo campo veiculo ou link). Até lá, não mexer.
- Vagas: o sim do Washington para o link da vaga; conferir se o site mantém o desenho dos botões.
- Artigos pagos: publicidade identificada (discutir).
- Carrossel da Câmara: título, foto do vereador com frase, tela do APP.
- Falecimentos: foto original; resumo diário em carrossel ou Reels.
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
- araraquara/fontes.json
- araraquara/vagas-config.json
- araraquara/estado/redes-an.json
- araraquara/biblioteca/indice.json
- ferramentas/natal_publicar.py
- estado/ESTADO.md
- PADROES.md
