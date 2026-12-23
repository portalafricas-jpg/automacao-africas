# Áfricas: redes sociais e respostas
Atualizado em 23/12/2026

## Como está hoje
- Contas do Áfricas: Instagram @africasplay, Facebook (página Áfricas Play), Threads @africasplay, LinkedIn da página e TikTok @africasplay.
- Comente APP no Instagram: quem comenta APP recebe a matéria no direct. Quem aciona o robô é o cron-job.org.
- Respostas no Facebook ligadas desde 16/12/2026. Respostas no Threads ligadas desde 16/12/2026.
- LinkedIn da página: robô de respostas pronto e testado. As fontes não confirmam se está ligado.
- TikTok em modo rascunho desde 16/12/2026: o vídeo vai para a caixa de entrada do app do TikTok e o Washington toca em Publicar no celular.
- Pensar Africanamente (Facebook) recebe cópia do que o robô publica no Facebook do Áfricas.
- Instagram pessoal do Washington (@washington_andrade1) recebe cópia de carrossel e story, com legenda em primeira pessoa, desde 28/11/2026.
- Legendas do Instagram: novo padrão aprovado em 22/12/2026.

## Como se faz (arquivos, robôs e comandos)
- Legenda do Instagram: `legenda_interesse.py`, usada pelos robôs.
- Respostas nos comentários: `respostas_comentarios.py`.
- Comentários de Facebook, LinkedIn e Threads: passos no `comentarios.yml` (`comentarios_fb.py`, `linkedin_comentarios.py`, `threads_comentarios.py`).
- Ligar ou desligar as respostas: `comentarios-fb-config.json`, `linkedin-comentarios-config.json`, `threads-comentarios-config.json`.
- Carrossel: `redes.py`, pelo `redes.yml`. Fotos da matéria primeiro, mínimo de 4 telas.
- Threads: `threads.py` posta uma frase com link depois de cada carrossel. Liga e desliga em `threads-config.json`.
- LinkedIn da página: `linkedin_pagina.py` e `linkedin-pagina.yml`. Ligar e desligar em `linkedin-pagina-config.json`.
- TikTok: `tiktok.py` roda no `redes.yml`. O modo fica em `tiktok-config.json` (campo "modo"). A mesa fica em aplicativo.africas.com.br/tiktok/.
- Espelho do Facebook: `espelho.py`, configurado em `espelho-config.json`. Teste: `espelho.yml`.
- Instagram pessoal: `pessoal.py`, configurado em `pessoal-config.json`. Prévia: `pessoal-previa.yml`.
- Repetição de matéria: `mesmo_fato.py`.
- Testar legendas sem publicar: Actions > "Testar legendas (não publica)" > repetidas.
- Números do painel: `painel_numeros.py`, pelo `painel-numeros.yml`.
- Não rodar testes seguidos na Meta. A cota por hora é a mesma das respostas e dos posts.

## Regras e decisões do Washington (com a data)
- 22/12/2026, legendas: um pedido só, "Quer saber ...? Digite APP e receba a matéria no direct." Sem data, preço, endereço, desfecho nem pergunta genérica ao público.
- 22/12/2026, falecimento: legenda sóbria, sem pergunta. Risco à saúde ou à segurança: traz a orientação e o telefone, só se estiverem na matéria.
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
- Pedido à Meta para o Acesso Avançado às mensagens do Instagram (`instagram_manage_messages`): preparado, não enviado. Só envia com o sim do Washington. Antes, conferir a verificação da empresa.
- Medir de 23 a 29/12 contra 16 a 22/12: comentários APP, envios, alcance e seguidores novos.
- TikTok: a auditoria do Direct Post foi enviada em 16/12, com prazo de 2 a 4 semanas. Quando aprovar, trocar o modo para "direto", com o sim do Washington. Depois, apagar o vídeo de demonstração.
- TikTok nos números do painel: precisa do escopo user.info.stats, que só entra depois da auditoria. Depois, reconectar a mesa (o "Continuar" é do Washington).
- Threads: ajustar a bio. Conferir se já houve a primeira resposta real.
- LinkedIn da página: confirmar se as respostas estão ligadas.
- Reels no Instagram pessoal: fase 2, não feita.

## Onde abrir mais (só o nome dos arquivos)
- PADROES.md
- estado/pendencias/2026-12-22-pedido-meta-mensagens.md
- ajustes/tiktok-auditoria.md
- tiktok-config.json
- threads-config.json
- linkedin-pagina-config.json
- comentarios-fb-config.json
- pessoal-config.json
- espelho-config.json
