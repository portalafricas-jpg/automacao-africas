# Áfricas: redes sociais e respostas
Atualizado em 31/12/2026

## Como está hoje
- Contas do Áfricas: Instagram @africasplay, Facebook (página Áfricas Play), Threads @africasplay, LinkedIn da página e TikTok @africasplay.
- Comente APP no Instagram: quem comenta APP recebe a matéria no direct, em cartão com foto e botões. Quem aciona o robô é o cron-job.org.
- Quem agradece ou elogia no Instagram e no Facebook também recebe no direct, em cartão com os botões "Ler a matéria" e "Baixar o app". Não entra em venda nem em falecimento. Desde 25/12/2026.
- Comente APP em dois passos (seguir antes do link): desligado para o público. Só a conta do Washington passa pelo fluxo novo, em teste. A Meta não deixa conferir quem segue, porque falta o Acesso Avançado.
- Respostas nos comentários: falas variadas, sem repetir as recentes. Se o direct não sair, a resposta manda procurar o app ou a matéria na bio. Em elogio, agradecimento e reação curta, a resposta orienta sobre o que a pessoa disse e convida para o app. Quando o artista, a equipe ou a fonte agradece, a resposta agradece de volta e convida a comentar APP. Desde 25/12/2026.
- Respostas no Facebook e no Threads ligadas desde 16/12/2026.
- LinkedIn da página: robô de respostas pronto e testado. As fontes não confirmam se está ligado.
- TikTok em modo rascunho desde 16/12/2026: o vídeo vai para a caixa de entrada do app do TikTok e o Washington toca em Publicar no celular.
- Feed do Instagram: 13 a 15 carrosséis por dia, aprovado pelo Washington em 30/12/2026. Títulos em `estado/redes-feed-ja.json` (ex.: Somália) vão ao feed por pedido do Washington e passam por cima da cota dos pilares.
- Samba e música preta entram no feed (pilar pop leve) só quando o fato é lançamento, homenagem ou marco de carreira. Aprovado em 30/12/2026.
- Pensar Africanamente (Facebook) recebe cópia do que o robô publica no Facebook do Áfricas.
- Instagram pessoal do Washington (@washington_andrade1) recebe cópia de carrossel e story, com legenda em primeira pessoa, desde 28/11/2026.
- Legendas do Instagram: novo padrão aprovado em 22/12/2026. Em risco à saúde ou à segurança, a legenda traz o fato e depois a orientação.

## Como se faz (arquivos, robôs e comandos)
- Legenda do Instagram: `legenda_interesse.py`, usada pelos robôs.
- Respostas nos comentários: `respostas_comentarios.py`. Ver como respondem, sem publicar: `ferramentas/teste_respostas.py`.
- Regras de comentário do Áfricas Play: `regras_app_africas.py`. Entra em `comentarios.py` (Instagram) e `comentarios_fb.py` (Facebook). Mudou ali, muda nas duas redes.
- Comente APP em dois passos: `comente_app_seguir.py`, configurado em `comente-app-seguir.json`.
- Comentários de Facebook, LinkedIn e Threads: passos no `comentarios.yml` (`comentarios_fb.py`, `linkedin_comentarios.py`, `threads_comentarios.py`).
- Ligar ou desligar as respostas: `comentarios-fb-config.json`, `linkedin-comentarios-config.json`, `threads-comentarios-config.json`.
- Carrossel e feed: `redes.py`, pelo `redes.yml`. Cotas, janelas e a regra de samba e música preta ficam no próprio `redes.py`. Títulos que vão ao feed por pedido: `estado/redes-feed-ja.json`. Fotos da matéria primeiro, mínimo de 4 telas.
- Threads: `threads.py` posta uma frase com link depois de cada carrossel. Liga e desliga em `threads-config.json`.
- LinkedIn da página: `linkedin_pagina.py` e `linkedin-pagina.yml`. Ligar e desligar em `linkedin-pagina-config.json`.
- TikTok: `tiktok.py` roda no `redes.yml`. O modo fica em `tiktok-config.json` (campo "modo"). A mesa fica em aplicativo.africas.com.br/tiktok/.
- Espelho do Facebook: `espelho.py`, configurado em `espelho-config.json`. Teste: `espelho.yml`.
- Instagram pessoal: `pessoal.py`, configurado em `pessoal-config.json`. Prévia: `pessoal-previa.yml`.
- Repetição de matéria: `mesmo_fato.py`.
- Testar legendas sem publicar: Actions > "Testar legendas (não publica)" > repetidas.
- Números do painel: `painel_numeros.py`, pelo `painel-numeros.yml`.
- Não rodar testes seguidos na Meta. A cota por hora é a mesma das respostas e dos posts.

## Regras e decisões do Washington
- 30/12/2026, feed: 13 a 15 carrosséis por dia. Cota por pilar no feed: base 5, fé e ancestralidade 3, gente e história 3, justiça 2, pop leve 2. Janela das 18h às 23h: 7 posts.
- 30/12/2026, feed: samba e música preta entram como pop leve, só em lançamento, homenagem ou marco de carreira.
- 30/12/2026, feed: títulos em `estado/redes-feed-ja.json` vão ao feed por pedido do Washington e passam por cima da regra dos pilares (Somália, a pedido dele).
- 25/12/2026, respostas do Áfricas: em elogio, agradecimento, opinião ou reação curta, responder com educação e convidar: "Temos muito mais matérias no app Áfricas Play. Comente APP aqui que a gente te manda a matéria e o link para baixar o app." Uma vez só por resposta. Sem emoji alegre em excesso.
- 25/12/2026, reciprocidade: quando o artista, a equipe ou a fonte agradecer pela divulgação, agradecer de volta e convidar: "Você já viu a matéria completa? Comente APP aqui que a gente te manda mais informações." Uma vez só por resposta. Não usar esse convite em post de morte, velório ou sepultamento.
- 25/12/2026, direct de elogio: quem agradece ou elogia recebe os botões "Ler a matéria" e "Baixar o app". Não em venda nem em falecimento.
- 25/12/2026, respostas: quem só recusar ("não, muito obrigado") recebe resposta curta e cordial, sem convite.
- 23/12/2026, matéria com mais de uma foto vira carrossel, uma foto por tela, com o amarelo do Áfricas nas telas com texto (no lugar do vermelho). Vale para Áfricas, Araraquara News e qualquer site novo.
- 23/12/2026, Comente APP: o cartão de um passo vale para todos. O fluxo de dois passos fica desligado para o público até o sim do Washington.
- 23/12/2026, direct: cartão com foto e botões, sem emoji de celular. Até três botões por caixa. Falecimento: só o botão "Ler a matéria", sem pergunta.
- 22/12/2026, legendas: um pedido só, "Quer saber ...? Digite APP e receba a matéria no direct." Sem data, preço, endereço, desfecho nem pergunta genérica ao público.
- 22/12/2026, falecimento: legenda sóbria, sem pergunta. Risco à saúde ou à segurança: a legenda traz o fato e a orientação, com o telefone só se estiver na matéria.
- 22/12/2026, respostas: falas variadas, em três tons (comum, notícia séria, falecimento). Não repetir as últimas. Só afirmar o que está na matéria. Não tomar lado sobre polícia, política ou suspeito. Nunca negar que as respostas são automáticas.
- 22/12/2026, crítica: o robô não responde. Vai por e-mail para a redação.
- 22/12/2026, repetição (v3): mesmo fato não sai; fato que mudou de estado sai. Janela de 5 dias. Previsão do tempo, boletim e PAT só se repetem no mesmo dia.
- 17/12/2026, repetição (v2): o mesmo fato não vai duas vezes para as redes, mesmo com duas matérias no site.
- 16/12/2026, pessoal: evento em que o Washington participa sai nas duas contas (Áfricas e pessoal). Conteúdo só do Áfricas sai só no Áfricas.
- 16/12/2026, LinkedIn da página: até 3 matérias por dia útil e 1 no fim de semana, só de assuntos com perfil de LinkedIn. 1 Reels por dia.
- 16/12/2026, Threads: ofensa e spam são escondidos e avisados.
- 16/12/2026, LinkedIn: ofensa e spam só são avisados, não apagados.
- 16/12/2026, TikTok: modo rascunho, com o sim do Washington. A regra de publicar direto no automático foi substituída por essa.
- 16/12/2026, Calendário Afro suspenso: nada dele vai ao TikTok enquanto estiver suspenso.

## Falta
- Lista de trabalho atual: `ajustes/AJUSTES-30-DEZEMBRO.md` (regra do feed, volume, vídeos, crescimento).
- Pedido à Meta para o Acesso Avançado às mensagens do Instagram (`instagram_manage_messages`): preparado, não enviado. Só envia com o sim do Washington. Antes, conferir a verificação da empresa. Sem ele, o Comente APP em dois passos não liga.
- Medir de 23 a 29/12 contra 16 a 22/12: comentários APP, envios, alcance e seguidores novos.
- TikTok: auditoria do Direct Post RECUSADA em 30/12/2026 (referência 20261216162438; e-mail do TikTok em 30/12). O app segue no ar e o modo rascunho continua funcionando. O motivo fica na página do TikTok (developers.tiktok.com/application/content-posting-api), que em 31/12 dava 'Internal Error'. Próximo passo: ler o motivo, corrigir a mesa ou o vídeo de demonstração e reenviar. Não apagar o vídeo de demonstração.
- TikTok nos números do painel: precisa do escopo user.info.stats, que só entra depois da auditoria. Depois, reconectar a mesa (o "Continuar" é do Washington).
- Threads: ajustar a bio. Conferir se já houve a primeira resposta real.
- LinkedIn da página: confirmar se as respostas estão ligadas.
- Reels no Instagram pessoal: fase 2, não feita.

## Onde abrir mais (só o nome dos arquivos)
- PADROES.md
- regras_app_africas.py
- redes.py
- estado/redes-feed-ja.json
- estado/pendencias/2026-12-22-pedido-meta-mensagens.md
- ajustes/AJUSTES-30-DEZEMBRO.md
- ajustes/tiktok-auditoria.md
- comente-app-seguir.json
- tiktok-config.json
- threads-config.json
- linkedin-pagina-config.json
- comentarios-fb-config.json
- pessoal-config.json
- espelho-config.json
