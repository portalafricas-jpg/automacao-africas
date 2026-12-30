# Portal Áfricas: site, fontes e matérias
Atualizado em 30/12/2026

## Como está hoje

- O Áfricas (africas.com.br) é um portal de notícias sobre a temática racial, com foco na população negra. A linha editorial está em linha-editorial.md.
- O site lê 6 RSS do robô, na pasta feeds/: politica, mundo, cotidiano, cultura, ancestralidade e protagonista. Publicar uma matéria é gravar no RSS da categoria dela.
- Fonte nova em 30/12: iG Gente - Carnaval (gente.ig.com.br/carnaval/), categoria cultura.
- 30/12: matéria sobre o goleiro Diógenes (desaparecido após acidente em Búzios) no feeds/cotidiano.xml.
- Matérias de carrossel ou foto única também vão ao TikTok (@africasplay), até 5 por dia, com 90 min entre elas. Breaking pula o intervalo, não o limite.
- Nada registrado sobre o total de sites de fonte funcionando.
- O teste de buscas de 27/11 deu OK nas 5 buscas, no Bing por data e no Bing normal. O Bing por data trouxe mais notícias das últimas 48 horas.
- Desde 28/11, o site às vezes devolve página HTML (erro 415) no lugar das fotos para os robôs do GitHub. Nada registrado sobre a solução.
- 23/12: matéria sobre três ministras negras no governo Lula no feeds/politica.xml. Capa com Benedita (Metrópoles, Ricardo Stuckert) e carrossel com as três.

## Como se faz (arquivos, robôs e comandos, com o nome exato)

- Rodar um robô: `gh api -X POST repos/portalafricas-jpg/automacao-africas/actions/workflows/ARQUIVO.yml/dispatches -f ref=main`
- Repositório principal: automacao-africas. Segundo repositório: aplicativo-africasplay (landing pages em aplicativo.africas.com.br).
- Robô do portal: robo.py, rodado pelo robo.yml. O cron-job.org o aciona nos minutos :02, :17, :32 e :47.
- Depois do robô, o robo.yml roda `ferramentas/biblioteca_pessoas.py` (guarda e confere as fotos de pessoas em biblioteca/indice.json).
- Revisão das recusadas: `ferramentas/revisao_recusadas.py africas`, das 6h às 23h59, a cada duas horas.
- Repetidas: mesmo_fato.py (compara o assunto), anti_repeticao (janela de 5 dias) e robo.py.
- Redes: redes.py. Ele também chama tiktok.publicar_materia() e grava o registro do dia em estado/tiktok-materias.json.
- Fotos: tratamento_foto.py (rosto centralizado e ampliação). Prévia: previa-tratamento.yml. Biblioteca de fotos: biblioteca/indice.json.
- Calendário Afro: calendario_imagens.py.
- Worker do TikTok: cloudflare/tiktok.js, que guarda as fotos no R2 e as apaga depois de publicadas.
- Comentários: comentarios.yml e comentarios.py, com as frases de respostas em respostas_comentarios.py.
- Se o GitHub não responder numa conversa nova: usar add_repo (owner=portalafricas-jpg, repo=automacao-africas, access=push) e clonar.
- Painel do Araraquara News: não entrar com robô, porque exige captcha. Correções só com login do Washington.

## Regras e decisões do Washington (com a data)

- 09/12: Wikipédia e Wikimedia Commons ficam suspensos como fonte de foto. Sem foto real do fato, a matéria não sai.
- 09/12: biblioteca limitada a 20 fotos por pessoa ou lugar, sem fotos da Expo nem da Wikimedia no índice.
- 09/12: carrossel com a capa e as fotos do corpo, no mínimo 4 telas. Se faltar foto, completa com fotos conferidas da biblioteca, com crédito. Sem nada, sai com as telas que tiver.
- 22/12: a foto tem de mostrar o fato (competição, prêmio, trabalho). Vida pessoal de atleta ou de qualquer pessoa não entra.
- 30/12: foto da própria matéria pode ser usada sem crédito, com o crédito "Reprodução/nome do site". Continuam proibidas: agência paga, grande veículo, logo, imagem de IA e foto de arquivo (dois meses ou mais). Foto de outra cobertura exige crédito. Substitui a regra de 24/11.
- 30/12: biblioteca de pessoas automática. Toda matéria sobre pessoa guarda a foto dela (até 20). O robô confere o nome na matéria de origem e uma pessoa só na foto. Sem foto que sirva, usa a da biblioteca, mesmo já usada, desde que não tenha saído nos últimos 3 dias.
- 30/12: o robô olha a foto sem crédito e recusa a que parece feita por IA. Matéria com endereço antigo, ou já vista há mais de dois dias, não volta pela revisão.
- 30/12: tragédia com atleta, artista ou figura pública negra brasileira, ou com a família (morte, desaparecimento ou acidente grave confirmado), entra na hora: nota 9, prioridade breaking, mesmo sem recorte racial no texto. Só pessoa sabidamente negra; na dúvida, não afirmar raça. Só fato confirmado por polícia, bombeiros, hospital, clube ou família. Briga, lesão comum e aniversário de morte não são tragédia.
- 30/12: samba, pagode, capoeira, rap, funk, bloco afro, jongo, maracatu, candomblé, umbanda, soul, charme e reggae são cultura preta. Entram com nota mínima 7, sem precisar de recorte racial no texto. Recusa por "falta de recorte racial" nesses casos é engano.
- 30/12: balanço, relatório, pesquisa e recorde de instituição entram mesmo semanas depois, com o período claro. Agenda e programa que já passaram continuam fora.
- 30/12: em musas, rainhas e celebridades de Carnaval, o destaque é das mulheres negras. Se a pessoa não for negra, ou se não houver certeza, nota no máximo 6. Escola, enredo e comunidade entram normalmente.
- 30/12: as travas do robô de foto e de revisão valem para todas as matérias.
- 25/11: Gente e Música é prioridade. Entretenimento negro sem fofoca, nota mínima 7.
- 25/11: Expo África Brasil vale nota mínima 8. Não conta no limite diário das fontes África.
- Limite: no máximo 5 matérias por dia de fontes africanas (breaking não conta).
- 22/12 (protocolo v3 de repetidas): além de nome e foto, o robô compara o assunto (mesmo_fato.py) e o Claude confere. Mesmo fato não sai; fato que mudou de estado sai. A janela é de 5 dias, contando o que entra direto no site. Boletim, PAT e previsão do tempo só repetem no mesmo dia.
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
- Fontes a acrescentar: Jornal do Rap, Lista Preta.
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
- fontes.json
- feeds/cotidiano.xml
- robo.py
- .github/workflows/robo.yml
- ferramentas/biblioteca_pessoas.py
- ferramentas/revisao_recusadas.py
- biblioteca/indice.json
- estado/fila.json
- redes.py
- tratamento_foto.py
- calendario_imagens.py
- estado/tiktok-materias.json
- cloudflare/tiktok.js
