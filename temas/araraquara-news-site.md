# Araraquara News: site, fontes e matérias

Atualizado em 25/12/2026

## Como está hoje
- Futebol Interior sem filtro de título (23/12). iG Esporte entrou com filtro de times, que inclui a Ferroviária. Janela de 6 horas em Futebol Interior, Ferroviária e iG.
- RSS do DAAE e da Ferroviária em araraquara/fontes.json (23/12, testados).
- O site recebe matérias por RSS, por categoria. O robô araraquara.yml roda a cada 15 min pelo robo.yml. Feed geral: www.araraquaranews.com.br/noticias.xml.
- Prefeitura de Araraquara e Matão entram pelo XML oficial (feed_completo.py), com texto e fotos. Matão segue como reserva no Instagram.
- Notícia da Prefeitura vale 24 horas na fila; as outras fontes, 3 horas.
- Fontes policiais: só @policiacivil_sp_deinter3. O Instagram de trânsito saiu de fontes.json (25/12): a Meta não lê a conta, que não é profissional.
- Limites: 4 matérias por hora e 30 por dia (urgente fica fora).
- Foto: olho.py (Haiku) confere antes de usar. Todas as fotos da matéria vão à biblioteca (catálogo e Drive). Só repetidas ficam de fora.
- Vagas do Google: alerta diário no ar desde 22/12, na primeira página e no carrossel. vagas.py montado e desligado.
- Rodízio de clientes no fim da matéria: no ar, 9 clientes. Aviso por e-mail a cada clique no WhatsApp do Galpão (cliques_an.py, a cada 5 min).
- Tempo: modelo DEFINITIVO (24/12). 4 telas às 19h30, pelo araraquara.yml. Na matéria, capa e telas 2 e 3 no texto; nome longo de cidade em duas linhas (25/12). O vídeo com música de 16 s sai nas redes (tempo_video.py); se falhar, vai o carrossel. A tela "Escreva APP" é só das redes. Se o RSS do site vier vazio, tenta até 3 vezes.
- Cinema: cartazes de filme vêm do site do Moviecom, salvos na pasta da matéria.
- Natal (25/12): story de Feliz Natal do Araraquara News no Instagram.
- Comentários: Comente APP ligado no Instagram e no Facebook, com as mesmas regras (regras_app_an.py). Elogio, agradecimento, opinião e reação curta recebem resposta com convite para APP. Comentário curto sobre a matéria também recebe resposta.
- Lojas: listar_apps.py lê o Google Play e as versões e builds da Apple (só leitura).
- Painel 3W Control: o robô NÃO entra sozinho. Correções só com login do Washington.
- dlvr.it desligado. O Portal Cidade no Facebook recebe tudo.

## Como se faz
- Redes: redes_an.py e an-redes.yml. Publica o RSS geral, até 3 por rodada, com 12 min entre posts. Registro em araraquara/estado/redes-an.json.
- Carrossel: texto amarelo (redes_an.py), para Áfricas e AN.
- Régua de notas (linha-editorial.md), de 0 a 10. Entra nota 7 ou mais. Esporte nota 6 só com informação de jogo.
- Categorias: crime vai para "policial", com a cidade no título. Acidente em rodovia vai para "regiao". Acidente em Araraquara vai para "cotidiano". Cidades da região vão para "regiao".
- Texto: título até 60 caracteres; linha fina até 350; texto até 3.500; pirâmide invertida; serviço no fim. Não citar o veículo de origem. Nunca inventar fato, número, nome ou aspas. frase_quebrada.py limpa título, linha fina e corpo.
- Respostas: respostas_comentarios.py e comentarios_an.py, em três tons. Não tomar lado sobre polícia, política ou suspeito.
- Legendas: legenda_interesse.py. Telefone só se estiver na matéria.
- Repetidas: mesmo_fato.py e anti_repeticao.py. Janela de 5 dias.
- Banco de fotos: limpar_banco.py (an-limpar-banco.yml, manual). Catálogo em araraquara/biblioteca/catalogo.json.
- Parceiros de vídeo (De Bate e Pronto, TV Ferroviária, Guerreiras TV): entram em jogos, com crédito do canal (robo_an.py).
- Arrobas da Ferroviária e Guerreiras: ferramentas/arrobas_ferroviaria.py (só lê).
- Cartazes de cinema: cinema_semana.py salva foto-N.jpg na pasta da matéria. Refazer: an-redes.yml com refazer_ig.

## Regras e decisões do Washington (com a data)
- 25/12: cartaz de filme vem SEMPRE do site do Moviecom. A API do app às vezes vem sem cartaz.
- 25/12: comentário de elogio, agradecimento, opinião ou reação curta recebe resposta com convite: "Digite APP que enviamos mais informações, caso queira." Uma vez por resposta. Quem só recusa não recebe convite. Pêsames também levam o convite.
- 25/12: em falecimento, se perguntarem o que aconteceu, não especular. Dizer que a informação divulgada é sobre o velório e convidar APP.
- 24/12: modelo do tempo DEFINITIVO. Não trocar telas, cores nem música sem ele pedir.
- 24/12: ordem geral: zerar tarefas; AN completo; Áfricas; apps nas lojas; Hora Bus até 15/01/2027. Cada etapa fecha e não volta.
- 23/12: carrossel com texto amarelo; todas as fotos vão à biblioteca; Futebol Interior sem filtro de título.
- 23/12: aviso por e-mail a cada clique do Galpão, para a caixa do Washington.
- 22/12: YouTube fora. Pedido à Meta por último.
- 22/12: link de vaga: a empresa quando há página; senão busca do Google. Página pública do alerta não serve.
- 26/12: matéria com conteúdo de pesquisa, memória ou reportagem exclusiva de outro veículo (ex.: Araraquara Agora, "Álbum de Araraquara de 1915") NÃO entra no site nem nas redes. Regra da linha editorial: exclusivo de outro veículo fica fora; só entra fato de fonte oficial ou noticiado por vários veículos. Casos já apagados nas redes e pausados no site em 26/12.
- 26/12 (Washington): Araraquara Agora NÃO é fonte, nem por RSS, página ou busca do Google News. Saiu de fontes.json e o robô descarta qualquer item dele (robo_an.py, VEICULO_EXCLUIDO). Não consultar, não citar, como se não existisse.
- 26/12: matéria NUNCA copia o texto da fonte. O robô recusa texto parecido demais com o original (robo_an.py, sobreposicao_copia, acima de 15%) e o redator é instruído a reescrever com as próprias palavras. Pauta de prefeitura ou Câmara vinda de fonte oficial entra normalmente, mesmo que outro veículo também tenha publicado.
- 26/12 (Washington): do Portal Morada só entra caso policial ou tragédia (fontes.json, filtro "exigir"). Esporte só das fontes de esporte: notícia de esporte de outro jornal é descartada (robo_an.py, ESPORTE_TEXTO). Foto com crédito do Portal Morada continua proibida (foto_proibida).
- 26/12 (Washington): foto de matéria do Portal Morada só com crédito de divulgação ou rede social. Sem isso, não usa a foto dele: vai direto ao nosso banco de imagens (biblioteca do Araraquara News ou banco do Drive).
- 26/12 (Washington): matéria com número no texto e só uma foto ganha carrossel com números grandes: capa, 2 ou 3 telas de número (a capa de fundo), tela do APP (redes_an.py, telas_numeros). Só números fortes: porcentagem, dinheiro, mil ou milhão, ou quantidade de dois dígitos ou mais; datas, horas e anos não contam.
- 26/12: texto do Araraquara News não usa a instituição ou o clube (CGM, Ferroviária) como sujeito nem para divulgar de graça (ex.: campanha de sócio-torcedor). Conta o caso, o cálculo e o que muda para o leitor, pensando no engajamento.
- 22/12: campanha "Divulgue sua loja" NÃO publica agora. Memória de Araraquara fora.
- 21/12: Polícia e Agentes de Trânsito só com ação, operação, prisão ou crime.
- 19/12: esporte dos quatro grandes só com informação de jogo, resultado ou contratação confirmada.
- 17/12: Edinho Silva é sempre coberto. Painel 3W sem login automático.
- 16/12: carrossel com todas as fotos e a tela final do app. Falecimento e imagem com texto usam a foto original.
- 10/12: crime vai sempre para "policial"; acidente não é caso de polícia.

## Falta
- Quando o suporte do site liberar a API: entrar pela API e tirar do ar os registros do Araraquara Agora já publicados (95 desde 10/12, em araraquara/estado/publicadas.json, pelo campo veiculo ou link). Até lá, deixar como está; não mexer nisso antes da API.
- Vagas: o sim do Washington para o link da vaga; conferir se o site mantém o desenho dos botões.
- Campanha "Divulgue sua loja": aval de Galpão, Unimed e Skinão, e print dos 10 milhões. Ele decide quando.
- Venda "Divulgue seu Instagram" (cadastro, cobrança, relatório semanal). Banner comercial e carrossel de divulgação.
- Artigos pagos: responder, cobrar antes, publicar e agradecer. Publicidade identificada (discutir).
- Campanhas 2027 com carrossel e vídeo, com antecedência combinada com o Ricardo.
- Reels: voz narrada, ganchos nos 3 primeiros segundos, palavras grandes. Testar voz (VoxCPM2). Documentário de 2 ou 3 casos. Imagem do Washington só depois e se for gratuita.
- Concorrentes: discutir menos posts e mais vídeo.
- Carrossel da Câmara: título, foto do vereador com frase, tela do APP.
- Quadros: Na Tela, Sextou, Onde Ir, Informação útil.
- Falecimentos: foto original; resumo diário em carrossel ou Reels.
- Stories com link; Canal de Transmissão, Notas e Destaques.
- Rosto na 1ª tela: avaliar capa própria no lugar da arte do site.
- Comparar formatos depois de 30 dias.
- Adoção de animais: carrossel semanal (site da Prefeitura bloqueado).
- Fotos do WhatsApp (SECOM e Notícias da Região), sem vítima, rosto ou placa.
- Vereadores: lista do Drive, e-mail com o link, marcar e pedir collab.
- Conversão e painel: palavra por assunto; segunda oportunidade; painel por assunto; botão para tirar do ar e corrigir; threads; alarme para ação acima de 2 minutos.
- App nas lojas; campanha "Um presente para você"; botões das lojas na tela final; rádio Uniara; horário de ônibus em tempo real.

## Onde abrir mais
- araraquara/PENDENCIAS.md
- araraquara/linha-editorial.md
- araraquara/REGRAS-REDES.md
- araraquara/regras_app_an.py
- araraquara/fontes.json
- araraquara/clientes.json
- araraquara/vagas-config.json
- araraquara/comente-app-an.json
- araraquara/comentarios-fb-an.json
- araraquara/estado/redes-an.json
- araraquara/biblioteca/indice.json
- estado/ESTADO.md
- PADROES.md
