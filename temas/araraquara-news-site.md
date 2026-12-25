# Araraquara News: site, fontes e matérias

Atualizado em 24/12/2026

## Como está hoje
- Fontes de esporte: Futebol Interior sem filtro de título (23/12). Vale sobre o filtro dos 4 grandes. Janela de 6 horas em Futebol Interior, Ferroviária e iG.
- iG Esporte (página de notícias) entrou como fonte, com filtro de times que inclui a Ferroviária (23/12).
- RSS do DAAE e do site da Ferroviária estão em araraquara/fontes.json (23/12, testados).
- O site recebe matérias por RSS, por categoria. O robô araraquara.yml roda a cada 15 min pelo robo.yml. Feed geral: www.araraquaranews.com.br/noticias.xml.
- Prefeitura de Araraquara e Matão entram pelo XML oficial (feed_completo.py), com texto e fotos. Desde 23/12, 17h49, o robô entra como RoboAraraquaraNews/1.0. O Instagram de Matão segue como reserva.
- Notícia da Prefeitura vale 24 horas na fila; as outras fontes, 3 horas.
- Fontes policiais: @policiacivil_sp_deinter3 e @agentesdetransitoararaquara (só fatos; o de trânsito está cadastrado desde 24/12, mas a Meta responde erro 400 ao ler a conta: provavelmente não é conta profissional, e só o dono da conta pode mudar isso).
- Limites: 4 matérias por hora e 30 por dia (urgente fica fora).
- Foto: o robô olha a imagem antes de usar (olho.py, com o Haiku).
- Biblioteca: todas as fotos da matéria vão ao catálogo e ao Drive, pasta "Biblioteca Araraquara News" (23/12). Só repetidas ficam de fora.
- Vagas do Google: alerta diário ligado desde 22/12, na primeira página e no carrossel. Matéria única. Robô do link da vaga (vagas.py) montado e desligado.
- Rodízio de clientes no fim da matéria: no ar desde 22/12, 9 clientes.
- Clique no WhatsApp do Galpão: aviso por e-mail a cada clique (cliques_an.py, a cada 5 min), validado 23/12.
- Tempo: modelo DEFINITIVO (24/12, regras em PADROES.md; não usar outro). 4 telas, no ar às 19h30 pelo robô principal (araraquara.yml chama tempo.py e tempo_carrossel.py). A matéria entra no RSS de Cidade e quando ela sai no site, o redes_an.py publica o vídeo com música (tempo_video.py: as mesmas telas, 16 s, noticias-1.mp3); se o vídeo falhar, vai o carrossel. A tela "Escreva APP" é só das redes, nunca na matéria do site. A versão vermelha das 18h foi apagada em 24/12. Data curta ("25 dez").
- Painel 3W Control: o robô NÃO entra sozinho (login com código). Correções só com login do Washington.
- Comentários: Comente APP ligado. Respostas no Facebook do AN e do Portal Cidade ligadas. Crítica vai por e-mail à redação.
- dlvr.it desligado. O Portal Cidade no Facebook recebe tudo.

## Como se faz
- Redes: redes_an.py e an-redes.yml. Publica o que está no RSS geral, até 3 por rodada, com 12 min entre posts. Registro em araraquara/estado/redes-an.json.
- Carrossel: texto amarelo (redes_an.py), para Áfricas e AN.
- Régua de notas (araraquara/linha-editorial.md), de 0 a 10. Entra nota 7 ou mais. Esporte nota 6 só com informação de jogo.
- Categorias: crime vai para "policial", com a cidade no título. Acidente em rodovia vai para "regiao". Acidente em Araraquara vai para "cotidiano". Cidades da região vão para "regiao".
- Texto: título até 60 caracteres; linha fina até 350; texto até 3.500; pirâmide invertida; serviço no fim. Não citar o veículo de origem. Nunca inventar fato, número, nome ou aspas.
- Frase quebrada: frase_quebrada.py limpa título, linha fina e corpo.
- Respostas: respostas_comentarios.py, em três tons. Não tomar lado sobre polícia, política ou suspeito.
- Legendas: legenda_interesse.py. Telefone só se estiver na matéria.
- Repetidas: mesmo_fato.py e anti_repeticao.py. Janela de 5 dias.
- Banco de fotos: limpar_banco.py (workflow an-limpar-banco.yml, manual). Catálogo em araraquara/biblioteca/catalogo.json.
- Vídeos de parceiros: De Bate e Pronto, TV Ferroviária (@tvferroviaria) e Guerreiras TV (@GuerreirasTV) entram em jogos da Ferroviária ou das Guerreiras, com crédito do canal (aplicar_video_parceiro e video_de_canal em robo_an.py).
- Leitura de arrobas da Ferroviária e Guerreiras: ferramentas/arrobas_ferroviaria.py (arrobas-ferroviaria.yml). Só lê.
- Lojas: lojas/listar_apps.py confere também o app Araraquara News no Google Play.

## Regras e decisões do Washington (com a data)
- 25/12: cartaz de filme vem SEMPRE do site do Moviecom (as imagens da própria matéria do Moviecom). A API do app às vezes vem sem cartaz: não usar só ela. O cinema_semana.py salva os cartazes na pasta da matéria (foto-N.jpg) e o carrossel lê essa pasta. Refazer de matéria que já saiu do RSS: an-redes.yml com refazer_ig lê a pasta.
- 10/12: crime vai sempre para "policial"; acidente não é caso de polícia.
- 16/12: carrossel com todas as fotos e a tela final do app. Falecimento e imagem com texto usam a foto original.
- 17/12: Edinho Silva é sempre coberto. Painel 3W sem login automático.
- 19/12: esporte dos quatro grandes só com informação de jogo, resultado ou contratação confirmada.
- 21/12: Polícia e Agentes de Trânsito só com ação, operação, prisão ou crime. Nada de palestra, curso ou campanha.
- 22/12: YouTube fora. Pedido à Meta por último.
- 22/12: link de vaga: a empresa quando há página; senão busca do Google. A página pública do alerta não serve (abre só a lista geral).
- 22/12: campanha "Divulgue sua loja" NÃO publica agora. Memória de Araraquara fora.
- 23/12: Futebol Interior sem filtro de título.
- 23/12: carrossel com texto amarelo.
- 23/12: todas as fotos da matéria vão à biblioteca.
- 23/12: aviso por e-mail a cada clique do Galpão, para a caixa do Washington.
- 24/12: ordem geral: zerar tarefas; AN completo; Áfricas; apps nas lojas; Hora Bus até 15/01/2027. Cada etapa fecha e não volta.

## Falta
- Vagas: o sim dele para o link da vaga e conferir se o site mantém o desenho dos botões.
- Campanha "Divulgue sua loja": aval do Galpão, Unimed e Skinão, e print dos 10 milhões. Ele decide quando.
- Venda "Divulgue seu Instagram" (cadastro, cobrança, relatório), banner comercial, artigos pagos (publicidade identificada) e campanhas 2027.
- Reels: voz narrada, ganchos, palavras grandes. Testar voz do Washington (VoxCPM2). Documentário de 2 ou 3 casos.
- Concorrentes: discutir menos posts e mais vídeo.
- Carrossel da Câmara; quadros Na Tela, Sextou, Onde Ir, Informação útil.
- Rosto na 1ª tela: avaliar capa própria no lugar da arte do site.
- Adoção de animais: carrossel semanal (site da Prefeitura bloqueado).
- Fotos do WhatsApp (SECOM e Notícias da Região), sem vítima, rosto ou placa.
- Borborema e Taquaritinga: XML liberado pelo nome; incluir em fontes.json e FEEDS, se liberar.
- Vereadores: lista do Drive, e-mail com o link, marcar e pedir collab.
- Conversão e painel: palavras por assunto, segunda oportunidade, painel por assunto.
- Lista de ajustes do Washington para o AN; alarme para ação que passar de 2 minutos.
- Etapas completas: araraquara/PENDENCIAS.md, a partir de "LISTA ÚNICA".

## Onde abrir mais
- araraquara/PENDENCIAS.md
- araraquara/linha-editorial.md
- araraquara/REGRAS-REDES.md
- araraquara/fontes.json
- araraquara/clientes.json
- araraquara/vagas-config.json
- araraquara/comente-app-an.json
- araraquara/comentarios-fb-an.json
- araraquara/estado/redes-an.json
- araraquara/biblioteca/indice.json
- estado/ESTADO.md
- PADROES.md
