# Araraquara News: site, fontes e matérias

Atualizado em 23/12/2026

## Como está hoje
- O site recebe matérias por RSS, por categoria. O robô araraquara.yml roda a cada 15 min pelo robo.yml. Feed geral: www.araraquaranews.com.br/noticias.xml.
- Prefeitura de Araraquara e Matão entram pelo XML oficial (feed_completo.py), com texto e fotos. Começou em 22/12 (primeira matéria às 18h04). O XML de Matão às vezes dá erro 403. O Instagram de Matão segue como reserva.
- O Instagram da Prefeitura de Araraquara foi DESLIGADO como fonte em 22/12 (o XML substitui). Notícia da Prefeitura vale por 24 horas na fila; as outras fontes, 3 horas.
- Limites: 4 matérias por hora e 30 por dia (urgente fica fora do limite).
- Vagas do Google (alerta diário): ligadas em 22/12, na primeira página e no carrossel. Matéria única; matéria separada só para empresa grande. Vaga sem empresa ou sem link confiável não entra.
- Rodízio de clientes no fim da matéria: no ar desde 22/12 (clientes.py, clientes.json, cartão aplicativo.africas.com.br/an/clientes.js). Hoje são 9 clientes. Entrar ou sair é só mudar o arquivo.
- Fotos novas da assessoria vão para a pasta "Biblioteca Araraquara News" no Drive e para o carrossel. Hoje não entram na matéria do site.
- Previsão do tempo: tempo.py, às 18h, pelo Open-Meteo.
- Painel 3W Control: o robô NÃO entra sozinho (login tem código de verificação). Correções e exclusões no painel só com login feito pelo Washington.
- Comentários: Comente APP (comentarios_an.py) ligado; respostas no Facebook do AN e do Portal Cidade ligadas (comentarios_fb_an.py).
- dlvr.it desligado. O Portal Cidade no Facebook recebe tudo.

## Como se faz
- Redes: redes_an.py e an-redes.yml. Publica só o que está no RSS geral, até 3 matérias por rodada, com 12 min entre posts (alerta pula a fila). Registro em araraquara/estado/redes-an.json.
- Régua de notas (araraquara/linha-editorial.md), de 0 a 10. Entra nota 7 ou mais. Esporte nota 6 só com informação de jogo. Falecimento, edital burocrático, fofoca e Câmara dos Deputados: nota 0.
- Categorias: crime vai para "policial", com a cidade no título. Acidente em rodovia vai para "regiao". Acidente em Araraquara vai para "cotidiano". Cidades da região vão para "regiao". Cidades vizinhas fora da lista (ex.: São Carlos) só entram com tragédia, crime, rodovia ou caso de engajamento.
- Texto: título até 60 caracteres; linha fina até 350; texto até 3.500; pirâmide invertida; serviço no fim, em parágrafo próprio; datas por extenso. Não citar o veículo de origem. Nunca inventar fato, número, nome ou aspas.
- Sesc: cita e marca @sescararaquara. Uniara: cita e marca @uniara, mais o @ do grupo citado.
- Cultura, séries fixas: "Agenda cultural de Araraquara" (segunda), "Cinema em Araraquara" (quinta a quarta) e "Fim de semana em Araraquara" (sexta).
- Fotos: toda foto da pauta entra no corpo, com legenda e crédito. A capa é a foto mais forte da própria matéria.
- Jogo da Ferroviária com vídeo da De Bate e Pronto: capa com "Reprodução / De Bate e Pronto" e vídeo logo após o 1º parágrafo (aplicar_video_parceiro em robo_an.py).

## Regras e decisões do Washington (com a data)
- 10/12: crime vai sempre para "policial"; acidente não é caso de polícia (regra acima).
- 10/12: séries fixas de cultura e fotos no corpo da matéria, aprovadas.
- 10/12: fotos novas vão para a Biblioteca Araraquara News no Drive.
- 16/12: carrossel com todas as fotos da matéria e a tela final do app. Foto única urgente, policial ou falecimento vira capa mais tela do app.
- 16/12: falecimento e imagem com texto usam a foto original, nunca a arte do site.
- 17/12: vídeo da De Bate e Pronto sempre entra nos jogos da Ferroviária.
- 17/12: Edinho Silva, político de Araraquara, é sempre coberto.
- 17/12: painel 3W Control sem login automático (não burlar).
- 19/12: fim de semana, esporte e cultura úteis ganham mais espaço; fofoca continua fora.
- 19/12: esporte dos quatro grandes só com informação de jogo, resultado ou contratação confirmada.
- 22/12: YouTube fora por enquanto. Pedido à Meta fica por último.
- 22/12: link de vaga: a empresa quando há página; senão busca do Google com cargo e empresa (robô vagas.py, LIGADO desde 22/12, todo dia às 8h10).
- 22/12: campanha "Divulgue sua loja" NÃO publica agora (ele vai decidir depois).

## Falta
- Quarta 23/12: ligar @agentesdetransitoararaquara e @policiacivil_sp_deinter3 (só casos); lista de ajustes do Washington para o AN, e protocolo de tempo das ações (nenhuma passa de 2 minutos; criar alarme).
- Fotos da assessoria na matéria do site, e vídeo montado pelo robô no padrão (robô ainda não feito; vídeo bruto guardado).
- Robô para corrigir o painel com login do cofre: depende de decisão sobre a 3W Control.
- Facebook AN: a Meta limitou a conta em 16/12; conferir se voltou a publicar.
- Threads do AN: adiado para 23 ou 24/12.
- Fontes a abrir: Daae, site da Ferroviária, Futebol Interior, pautas de 15/12 que não entraram, vídeo da GCM.
- Adoção de animais: depende do desbloqueio do site da Prefeitura.
- Fotos de grupos de WhatsApp (sem vítima, rosto ou placa) e desbloqueio de Matão com o suporte.
- Falecimento: resumo diário em carrossel ou Reels (sem decisão).
- Rosto na 1ª tela: avaliar uma capa própria no lugar da arte do site.

## Onde abrir mais
- araraquara/PENDENCIAS.md
- araraquara/linha-editorial.md
- araraquara/REGRAS-REDES.md
- araraquara/clientes.json
- araraquara/vagas-config.json
- araraquara/comente-app-an.json
- araraquara/comentarios-fb-an.json
- araraquara/estado/redes-an.json
