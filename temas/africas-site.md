# Portal Áfricas: site, fontes e matérias
Atualizado em 24/12/2026

## Como está hoje

- O Áfricas (africas.com.br) é um portal de notícias sobre a temática racial, com foco na população negra. A linha editorial está em linha-editorial.md.
- O site lê 6 RSS do robô, na pasta feeds/: politica, mundo, cotidiano, cultura, ancestralidade e protagonista. Publicar uma matéria é gravar no RSS da categoria dela.
- Matérias de carrossel ou foto única também vão ao TikTok (@africasplay), até 5 por dia, com 90 min entre elas. Breaking pula o intervalo, não o limite.
- Nada registrado sobre o total de sites de fonte funcionando: o teste de sites de 27/11 não tem linhas.
- O teste de buscas de 27/11 deu OK nas 5 buscas (racismo, Quilombola, Angola, Emicida, igualdade racial), tanto no Bing por data quanto no Bing normal. O Bing por data trouxe mais notícias das últimas 48 horas.
- Desde 28/11, o site às vezes devolve página HTML (erro 415) no lugar das fotos para os robôs do GitHub. Nada registrado sobre a solução.
- 23/12: matéria sobre três ministras negras no governo Lula (Jack Rocha, Benedita da Silva e Margareth Menezes) no feeds/politica.xml. Capa com Benedita (Metrópoles, Ricardo Stuckert) e carrossel com as três.

## Como se faz (arquivos, robôs e comandos, com o nome exato)

- Rodar um robô: gh api -X POST repos/portalafricas-jpg/automacao-africas/actions/workflows/ARQUIVO.yml/dispatches -f ref=main
- Repositório principal: automacao-africas. Segundo repositório: aplicativo-africasplay (landing pages em aplicativo.africas.com.br).
- Robô do portal: acionado pelo cron-job.org nos minutos :02, :17, :32 e :47. Nome do arquivo do robô: nada registrado.
- Repetidas: mesmo_fato.py (compara o assunto), anti_repeticao (janela de 5 dias) e robo.py.
- Redes: redes.py. Ele também chama tiktok.publicar_materia() e grava o registro do dia em estado/tiktok-materias.json.
- Fotos: tratamento_foto.py (rosto centralizado e ampliação). Prévia: previa-tratamento.yml. Biblioteca de fotos: biblioteca/indice.json.
- Calendário Afro: calendario_imagens.py.
- Worker do TikTok: cloudflare/tiktok.js, que guarda as fotos no R2 e as apaga depois de publicadas.
- Comentários: comentarios.yml e comentarios.py, com as frases de respostas em respostas_comentarios.py.
- Se o GitHub não responder numa conversa nova: usar add_repo (owner=portalafricas-jpg, repo=automacao-africas, access=push) e clonar.
- Painel do Araraquara News: não entrar com robô, porque exige código de verificação (captcha). Correções só com login do Washington.

## Regras e decisões do Washington (com a data)

- 09/12: Wikipédia e Wikimedia Commons ficam suspensos como fonte de foto. Sem foto real do fato, a matéria não sai.
- 09/12: biblioteca limitada a 20 fotos por pessoa ou lugar, sem fotos da Expo nem da Wikimedia no índice.
- 09/12: carrossel com a capa e as fotos do corpo, no mínimo 4 telas. Se faltar foto, completa com fotos conferidas da biblioteca, com crédito. Sem nada, sai com as telas que tiver.
- 22/12: a foto tem de mostrar o fato (competição, prêmio, trabalho). Vida pessoal de atleta ou de qualquer pessoa não entra.
- 25/11: Gente e Música é prioridade. Entretenimento negro sem fofoca, nota mínima 7.
- 25/11: Expo África Brasil vale nota mínima 8. Não conta no limite diário das fontes África.
- Limite: no máximo 5 matérias por dia de fontes africanas (breaking não conta).
- 22/12 (protocolo v3 de repetidas): além de nome e foto, o robô compara o assunto (mesmo_fato.py) e o Claude confere. Mesmo fato não sai; fato que mudou de estado sai. A janela é de 5 dias (antes 3), contando o que entra direto no site. Boletim, PAT e previsão do tempo só repetem no mesmo dia.
- Filtro de 48 horas: notícia com mais de 48 horas não entra, salvo atualização relevante.
- 16/12: TikTok recebe as matérias automaticamente, com fotos da matéria.
- 21/12: se o RSS do site recusar (erro 403) depois das 3 tentativas, a rodada segue com a fila e as campanhas.
- 02/12: matéria sem título, linha fina ou texto volta para a fila e tenta mais uma vez (no máximo duas).
- 22/12: respostas aos comentários são variadas e não repetem as últimas 12. Sem direct, a resposta manda ver o link na bio.
- Formato: título até 60 caracteres; linha fina até 350; corpo até 3.500 caracteres, em HTML com só h2, p e strong.
- O robô não escreve o convite para o Instagram. Ele coloca sozinho.

## Falta

- Páginas da campanha: palavra "hoje" e agenda nos títulos, telas e benefícios do app.
- E-mail do Ricardo "ajustes no site": o robô lê, atualiza as páginas e responde.
- Campanha no Instagram em janeiro, com vídeo, junto com o app novo.
- Fontes a acrescentar: Jornal do Rap, Lista Preta, iG Carnaval.
- Coluna "Entre folhas e afetos: o Beiru ensina a cuidar" não foi para o Instagram. Motivo: nada registrado.
- Vídeo diário pelo direct: a Meta não permite envio em massa. Ver Canal de Transmissão.
- Matéria de 20/12 sobre o tricampeonato mundial de salto: trocar a foto que não mostra o fato.
- Biblioteca: conferir a relação foto x fato. Apagar fotos de vida pessoal de atletas, mostrando a lista ao Washington antes.
- Short de matéria: alternar todas as fotos (hoje usa uma só). Precisa de prévia antes de valer.
- Calendário Afro: decisão sobre o uso de Commons para heróis históricos.
- Avaliação geral: conexões, gastos e o que já devia ter sido apagado.

## Onde abrir mais (só o nome dos arquivos)

- linha-editorial.md
- relatorio-fontes.md
- estado/pendencias/africas-lista-22-12.md
- biblioteca/indice.json
- redes.py
- tratamento_foto.py
- calendario_imagens.py
- estado/tiktok-materias.json
- cloudflare/tiktok.js
- Tragédia (30/12/2026): morte, desaparecimento ou acidente grave com atleta (qualquer time), artista ou figura pública negra, ou família: nota 9, urgente, mesmo sem recorte racial no texto.
- Revisão das recusadas (30/12/2026): das 6h às 23h59, a cada duas horas (`ferramentas/revisao_recusadas.py africas`): engano volta para a fila; sem foto ou dúvida vai para o painel, aba Hoje.
- Foto sem crédito (30/12/2026, substitui a regra de 24/11): se for da própria matéria, pode usar, com o crédito "Reprodução/nome do site". Continuam proibidas: agência paga, grande veículo, logo, imagem de IA e foto de arquivo (dois meses ou mais). Foto pega em outra cobertura continua exigindo crédito.
- Biblioteca de pessoas (30/12/2026): `ferramentas/biblioteca_pessoas.py`, dentro do robô do portal. Toda matéria sobre pessoa guarda a foto dela em `biblioteca/indice.json` (até 20) e o robô confere sozinho: nome na matéria de origem e uma pessoa só na foto. Sem foto que sirva, a matéria usa a da biblioteca, mesmo já usada, desde que não tenha saído nos últimos 3 dias.
- Travas da foto sem crédito e da revisão (30/12/2026): o robô olha a foto sem crédito e recusa a que parece feita por IA; matéria com endereço antigo ou já vista há mais de dois dias não volta pela revisão.
- Decisões de 30/12/2026: samba e demais gêneros pretos entram sem precisar de recorte racial no texto; balanço ou relatório vale depois da data (agenda velha, não); em musa e celebridade de Carnaval o destaque é das mulheres negras.
