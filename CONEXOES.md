# Conexões do Áfricas Play (fonte única para todas as conversas)

Toda conversa nova do Claude lê este arquivo ANTES de responder ao Washington, e nunca diz que algo "não está conectado" sem checar aqui.
Toda conversa que fizer uma conexão nova, ganhar uma autorização ou mudar o estado de algo atualiza este arquivo na hora (commit no repositório).
A parte entre as marcas AUTOMATICO é refeita sozinha pelo robô conexoes.yml sempre que um robô muda.

## Como acessar
- Repositório principal: portalafricas-jpg/automacao-africas. Numa conversa nova, se o GitHub não responder, usar add_repo (owner=portalafricas-jpg, repo=automacao-africas, access=push) e clonar. Não perguntar ao Washington.
- Segundo repositório: portalafricas-jpg/aplicativo-africasplay (landing pages em aplicativo.africas.com.br, GitHub Pages).
- Rodar um robô: gh api -X POST repos/portalafricas-jpg/automacao-africas/actions/workflows/ARQUIVO.yml/dispatches -f ref=main
- Regra de ouro: se existe API ou robô, usar a API ou o robô. Chrome só quando não houver outro caminho. Não gastar (teto da API do Claude: US$ 10 por dia).
- Nunca pedir chave nem print de chave ao Washington: as chaves ficam nos Secrets do GitHub.
- VÍDEOS (.mp4) NUNCA vão para o galho main (o histórico engorda para sempre). Guardar com `bash guardar_midia.sh "mensagem" caminho/do/video.mp4` (vai para o galho "midia"); os robôs leem com midia.arquivo(). O robô limpa-midia.yml apaga o que tem mais de 7 dias. O .gitignore já barra .mp4 no main.
- Gastos: o robô vigia-gastos.yml confere todo dia útil às 9h espaço do repositório, gasto do Claude e saúde dos robôs; relatório às segundas e alerta vermelho na hora, por e-mail (aviso do GitHub).

## Já conectado
- Meta: Instagram @africasplay e Facebook da página Africas Play (publicar carrossel, story, Reels; ler comentários e métricas).
- Meta, Instagram pessoal @washington_andrade1 (página "Washington Lúcio Andrade"): desde 28/11/2026 a chave META_USER_TOKEN (app AutoShareAfricas, id 3283028915244924) alcança essa página e esse Instagram, com permissão de publicar. As chaves de usuário e de página não vencem; o acesso aos dados vence em 20/02/2027 e se renova com o uso. Desde 28/11/2026 o robô copia carrossel e story no Instagram pessoal, com legenda em primeira pessoa (pessoal.py).
- YouTube: canal @Africasplay (subir vídeos e Shorts, trocar capas, editar textos, playlists, privar).
- API do Claude (robôs do portal, redes, comentários, grupos, assessorias).
- Gmail dos robôs (envio e leitura dos e-mails das assessorias).
- Cloudflare: ATENÇÃO, em 28/11/2026 o robô achou a chave CLOUDFLARE_API_TOKEN vazia no cofre (o formulário das assessorias nunca chegou a ser publicado: não existe assessorias/formulario.json). Falta guardar a chave de novo.
- Unsplash (fotos de reserva).
- Voz gratuita (narração): VoxCPM2, motor de licença Apache-2.0 do VoiceStudio, roda no próprio GitHub sem chave e sem custo (workflow teste-voz.yml). Duas vozes aprovadas por Washington em 27/11/2026: masculina de locutor e feminina de apresentadora. Ainda não ligada aos robôs de vídeo.
- Site africas.com.br: lê os 6 RSS do robô em feeds/ (politica, mundo, cotidiano, cultura, ancestralidade, protagonista). Publicar matéria = gravar no RSS da categoria.
- cron-job.org (conta do Washington): aciona robô do portal (:02, :17, :32, :47), robô das redes e Comente APP.
- Conectores do Claude na conta: Gmail, Google Agenda, Google Drive, Docs, Planilhas, Slides, Canva, Cloudflare, Claude Docs, memória. Claude in Chrome só com o computador do Washington ligado.

## Mutirão de chaves e páginas: segunda, 30/11/2026 (pedido do Washington)
1. Cloudflare: guardar CLOUDFLARE_API_TOKEN em Settings > Secrets and variables > Actions > aba Secrets (o robô conferiu em 29/11 e a chave chegou vazia). Destrava o formulário e as páginas das assessorias.
2. TikTok: verificar o domínio africas.com.br (registro TXT no DNS), ícone 1024x1024, produtos (Login Kit + Content Posting API), guardar Client key e Client secret nos Secrets, enviar para auditoria.
3. Threads: ligar o produto Threads API no app da Meta, gravar app_id e app_secret, autorizar.
4. Instagram pessoal (@washington_andrade1): guardar a chave nos Secrets (autorização da Meta já feita).
5. Flickr do Ministério da Igualdade Racial: criar a chave gratuita e guardar nos Secrets.
6. LinkedIn (pessoal e do Áfricas): pedir a aprovação da Community Management API.
7. Páginas das assessorias (aprovadas em 29/11): depois da chave do Cloudflare, publicar as 4 páginas e fazer o teste com portalafricas@gmail.com.

## Falta conectar (foco atual: TikTok, Instagram pessoal, LinkedIn pessoal e LinkedIn da empresa)
- TikTok @africasplay: (30/11: Portal Administrável respondeu o pedido do TXT pelo WhatsApp; falta confirmar com o Washington se o registro entrou) conta de desenvolvedor criada (portalafricas@gmail.com), organização "Áfricas Play" e app "Áfricas Play" (tipo Outro, categoria News, plataforma Web) em rascunho. Falta: verificar o domínio africas.com.br (registro TXT no DNS), ícone 1024x1024, produtos (Login Kit + Content Posting API/Direct Post), guardar Client key/secret nos Secrets e enviar para auditoria. Antes: pedir permissão de postagem e passar pela auditoria (antes dela, posts saem privados). Hoje o dlvr.it posta.
- Instagram pessoal do Washington (@washington_andrade1): autorização da Meta FEITA em 28/11/2026 (página e Instagram incluídos no app AutoShareAfricas, no perfil pessoal do Facebook). Esta sessão não grava Secrets (o GitHub bloqueia esse caminho), por isso a proposta é o robô tirar a chave da página nova na hora, a partir da META_USER_TOKEN, sem chave nova no cofre. Decidido em 28/11/2026: cópia automática (carrossel e story) com legenda em primeira pessoa. Pronto em pessoal.py e ligado ao redes.py, LIGADO em 28/11/2026 às 17h06 com o sim do Washington (pessoal-config.json). Prévia: robô pessoal-previa.yml (não publica). Reels no pessoal: fase 2.
- LinkedIn pessoal e LinkedIn do Áfricas: publicação por API exige aprovação da LinkedIn (Community Management API). Hoje: manual ou pelo Chrome.
- Threads (@africasplay): parte do robô pronta em 28/11/2026 (threads.py, threads.yml, threads-config.json desligado, gancho no redes.py depois de cada carrossel: frase curta com opinião + link). Chave guardada TRANCADA em estado/threads-chave.json, com par de chaves derivado da GMAIL_SENHA_APP (se ela mudar, autorizar de novo); renovação automática toda segunda. Página de retorno: https://aplicativo.africas.com.br/threads-retorno/. Falta (precisa do Chrome dele): ligar o produto Threads API no app da Meta, gravar app_id e app_secret (trancado) em estado/threads-chave.json, autorizar e rodar threads.yml (trocar-codigo), prévia, sim do Washington, ligar. Bio: ajustar.
- Flickr do Ministério da Igualdade Racial: falta a chave gratuita.
- ElevenLabs: substituída pelo VoxCPM2 gratuito (voz clonada do Washington ainda não testada). OneSignal (push do app), Google Analytics e AdSense: não ligados aos robôs.
- X (Twitter): não será pago.

## Histórico de mudanças (a mais nova em cima)
- 01/12/2026 (noite): PADRÃO VISUAL das campanhas gravado em campanhas/PADRAO-VISUAL.md (foto na peça inteira, letra grande, story e vídeo montados na vertical, nunca card ampliado no vídeo). Campanha da Expo de 2, 3 e 4/12 publicada nesse padrão, com o sim do Washington (substitui a prévia de 02/12 de outra conversa). Short de 01/12 com texto cortado (oFPasPzjl_o) trocado pela versão corrigida (campanhas/expo-correcao); o antigo fica privado. Reels e carrossel de 01/12 no Instagram ficam como estão (decisão do Washington). Atenção: prévia NUNCA vai para campanhas/, porque o robô publica tudo o que estiver lá.
- 01/12/2026: CORREÇÃO (Resumo da manhã): o Radar do meio-dia "só YouTube" (tipo reels_youtube) entrava na lista de candidatas do Short de matéria e do Radar como se fosse uma matéria (video.py só excluía o tipo reels). Agora qualquer vídeo de resumo fica fora da escolha. Nada mudou no que nem no quando se publica.
- 01/12/2026: CORREÇÃO (Resumo da manhã): o robô ajuste-buscas.yml falhava quando ainda não havia 14 dias de relatórios (não gerava estado/buscas-ajuste.json e o passo de gravar quebrava). Agora ele só pula a gravação nessas semanas. Também: o agendador do GitHub não rodou metricas, alarme-repetidas, limpa-midia, grupos e vigia-gastos em 1/12; foram rodados à mão pela API.
- 30/11/2026 (tarefa agendada "Conectar as redes que faltam"): plano enviado ao Washington por mensagem e e-mail (ordem: TikTok, Instagram pessoal, LinkedIn, Threads; uma rede por vez, só com o sim dele). TikTok: a Portal Administrável respondeu o ticket 300791 (registro TXT do DNS) hoje às 8h15 "via WhatsApp"; esta rodada não conseguiu conferir se o registro já está no DNS (consulta de DNS bloqueada na nuvem). Instagram pessoal: conexão por API já está feita desde 28/11 (só a cópia automática segue desligada por decisão dele). Esta rodada foi na nuvem, sem o Chrome dele: nenhum pedido novo foi enviado às redes hoje.
- 30/11/2026: CORREÇÃO (Resumo da manhã): o Short das 21h de 29/11 não saiu porque o agendador do GitHub atrasou a rodada das 19h45 em 5 horas. Agora o robô das redes (que roda a cada 15 min pelo cron-job.org) confere entre 35 e 75 min antes de 9h, 15h e 21h e, se o robô do Short não rodou, aciona o short-materia.yml (ferramentas/garantir_short.py; redes.yml ganhou permissão actions: write). Horários e conteúdo não mudam.
- 29/11/2026: REGRA DE ESTOQUE (Washington): depósito de mídia (galho midia) guarda fotos e vídeos por no máximo 15 dias (antes 7); o que já subiu e não vai ser usado de novo é apagado logo. Fica PARA SEMPRE: banco de fotos de pessoas já conferidas (pasta banco-fotos/ no galho midia, nunca apagada pelo limpador) e a tabela de arrobas/collab (assessorias/arrobas.json). Textos: até 6 meses. Calendário Afro: episódios guardados no YouTube como PRIVADOS e agendados depois da aprovação; produção de 3 episódios por noite a partir de 1/12 até ficar 10 dias adiantado, depois 1 por noite; estreia em 10/12. Fotos que sobraram de um episódio (não usadas no vídeo) são apagadas logo depois da montagem.
- 29/11/2026: Faxina aprovada pelo Washington: 7 robôs de teste antigos foram ARQUIVADOS (desligados, não apagados; dá para religar): diagnostico-bing, legenda-teste, teste-direct, teste-meta, teste-reels, teste-youtube, teste-repetidas. Os testes usados nos últimos 3 dias continuam ligados até depois da Expo. Painel: cartões da página inicial lidos da planilha (campo resumo_abas), atualizados pelo Resumo da manhã; alerta urgente no celular pelo lembrete do Google Agenda (testado e funcionando).
- 29/11/2026: PAINEL do Washington (página privada do Claude): https://claude.ai/artifact/QPjUM2rGmoMx2c8hexoTGu . Parte 1 ligada: a aba Hoje lê a planilha "Painel Áfricas Play — dados (não apagar)" (Google Drive do portalafricas@gmail.com, id 1kJKg0xpGvQYQnnn64eLoNfUz1V2NEOGJXJ5e9mpeJdE; aba dados, célula A1 = JSON do dia) a cada 3 minutos; os botões Aprovar, Pausar e Corrigir gravam na aba acoes. O "Resumo da manhã" (7h29, todo dia) preenche a planilha e lê as escolhas. A fila de aprovação de verdade liga depois da Expo. Alerta urgente no celular: notificação do app do Claude (tarefas agendadas com push).
- 29/11/2026: Assessorias: "novo" no cadastro passa a significar assessoria que se cadastrou recentemente (como na lista do Drive do Washington). Não existe pedido de pauta: as assessorias sempre mandam a pauta pronta. Só mudou a regra escrita em assessorias/PROTOCOLO.md; nenhum e-mail foi enviado.
- 29/11/2026: CORREÇÃO (autorização permanente de arrumar erros): o Radar do meio-dia subiu duas vezes no YouTube (_MsioI-ZIGQ e nbZhs-04SO0). Causa: a rodada seguinte do robô das redes leu o repositório segundos antes de o registro "já publiquei" aparecer. Correção em youtube.py: antes de enviar, enviar_video confere no próprio canal se um vídeo com o mesmo título subiu nas últimas 3 horas e, se sim, não envia de novo (vale para Radar, Short de matéria e campanhas). A cópia com 0 visualizações (_MsioI-ZIGQ) ficou privada. Também: robô de resultados (metricas.yml) não rodava desde 27/11 por falha do agendamento do GitHub; rodado de novo, e o Resumo da manhã agora confere todos os robôs agendados. Diagnóstico do YouTube rodado (ensaio/yt-diagnostico.json) para o painel.
- 29/11/2026: Fábrica de conteúdo (aba nova). Autorização permanente do Washington: o Claude arruma sozinho os erros dos robôs e só avisa uma vez por dia. A tarefa agendada "Relatório da manhã" virou "Resumo da manhã do Áfricas (erros arrumados + o dia)", todo dia às 7h29, com um único e-mail: erros de ontem e o que foi feito, o que precisa dele, hoje, ontem e próximos dias. Apagada a revisão mensal repetida (fica só a que manda e-mail, dia 1 às 9h23). Cobranças de evento corrigidas para só 3 e 4/12. Calendário Afro: lançamento adiado para depois da Expo (por volta de 10/12), com campanha de expectativa nos dias antes; nada sai em 1/12. Pendente: desligar os e-mails "Run failed" do GitHub nas configurações da conta (não tem API).
- 29/11/2026: Radar narrado ligado (narracao.py; chave radar_narracao): locutor masculino lê as manchetes por extenso, palavra falada em amarelo, música abaixa na fala; o robô começa 30 min antes e publica no horário; voz com limite de 25 min (senão sai sem narração e avisa por e-mail). Radar do meio-dia saiu do Instagram e do Facebook (alcance médio 11) e ficou só no YouTube, narrado (média de 132 visualizações); o das 19h segue em todas as redes e volta a usar as melhores matérias do dia. Robô redes.yml agora em Python 3.11, limite de 75 min, motor de voz instalado só na hora do Radar.
- 29/11/2026 (tarde): Short de matéria única LIGADO (chave short_materia = true), agendador do GitHub às 7h45, 13h45 e 19h45 para publicar às 9h, 15h e 21h, só no YouTube. Travas de foto nos vídeos (Radar e Short): sem foto ilustrativa de banco, sem foto de pessoa tirada de outro site (caso Celo Dut) e conferência da foto pelo Claude (card/print fora, foto sem pessoa negra fora, recorte centrado na pessoa negra). Tela final do Radar no YouTube: APP grande (link na descrição do Shorts não é clicável).
- 29/11/2026: plano B das fotos (fotos.py): toda foto de matéria baixada pelos robôs ganha cópia no galho midia (fotos/AAAA-MM-DD/, apagada após 7 dias pelo limpa-midia.yml); se o site bloquear, os robôs usam a cópia ou a foto da fonte original da mesma matéria (estado/publicadas.json). Gravação pela API do GitHub (GITHUB_TOKEN no redes.yml). Short de matéria única: short_materia.py, robô próprio short-materia.yml (desligado, chave short_materia em video-config.json; 9h, 15h e 21h só no YouTube, acionado 1 hora antes pelo cron-job.org quando ligado) e teste teste-short-materia.yml. O Radar das 19h não repete matéria que ganhou Short.
- 28/11/2026, 23h: o site voltou a entregar as fotos aos robôs (diagnóstico: ferramentas/diagnostico_site.py, robô diagnostico-site.yml). O bloqueio (erro 415) durou de ~18h a ~23h e fez o Radar das 19h não sair. Teste da narração do Radar (teste-narracao-radar.yml) funcionando: voz do locutor ~6 min no GitHub, vídeo de 33 s, -14 LUFS.
- 28/11/2026 19h: LinkedIn adiado (pedido do Washington). Plano aprovado em ideia: app "Áfricas Play – Perfil" com o produto Share on LinkedIn (liberado na hora, posta no perfil pessoal) e app separado "Áfricas Play – Página" só com a Community Management API (pedido de análise; nível de testes = 500 chamadas/dia). Precisa do Chrome dele com a extensão do Claude conectada (o navegador de nuvem bloqueia o LinkedIn). Expo: pasta do Drive "Washington — Expo" (id 1q4mqFt8CdwrE8YZhdWFjVkk3CqUbM3Pe) e 6 tarefas agendadas (1/12, 3/12, 4/12, 5/12) que mandam prévias e lembretes por e-mail para os posts pessoais; nada é publicado sem o sim dele.
- 28/11/2026: tratamento de foto (tratamento_foto.py: rosto centralizado com YuNet/MIT, ampliação por IA FSRCNN/Apache 2.0, qualidade sem mudar o tom de pele, melhor foto da própria matéria) e Radar no HyperFrames (hyperframes_radar.py) prontos, atrás das chaves em video-config.json (desligadas até o sim do Washington). Prévia: robô previa-tratamento.yml. Modelos em modelos/. OpenCV fixado na versão 4. Troca de foto por nome na Wikipédia desligada (risco de homônimo). Volume -14 LUFS em todos os vídeos do Radar. ATENÇÃO: desde ~18h de 28/11 o site africas.com.br às vezes devolve página HTML (erro 415) no lugar das fotos para os robôs do GitHub (proteção do servidor); falar com a Portal Administrável.
- 28/11/2026 18h30: cópia automática do @africasplay no Instagram pessoal DESLIGADA (pessoal-config.json). Decisão do Washington: Instagram e LinkedIn pessoais só com conteúdo próprio, em primeira pessoa (CEO, palestrante, eventos e reuniões de que ele participa com o Áfricas). Em cada evento, duas linhas de conteúdo: a do Áfricas (redes, app, site, YouTube) e a pessoal.
- 28/11/2026: HyperFrames (gratuito, Apache 2.0) testado e funcionando no GitHub: robô teste-hyperframes.yml (só gera, não publica), com script em video-hyperframes/teste_hyperframes.py. Renderiza 24 s de Reels em cerca de 45 s, com Node 22 e o Chrome do próprio GitHub, sem chave. Prévia (atual × novo, -14 LUFS) enviada por e-mail para aprovação; vídeos no galho midia (ensaio/hyperframes).
- 28/11/2026: no perfil pessoal do Facebook, em Integrações comerciais > AutoShareAfricas, incluídos a página "Washington Lúcio Andrade" e o Instagram @washington_andrade1 (ver perfil, publicar, ler conteúdo e lista de páginas). Confirmado pelo robô teste-contas-meta.yml: a chave alcança 2 páginas. Esse robô agora também mostra o app que gerou a chave e a validade.
- 28/11/2026: criada a página do Facebook "Washington Lúcio Andrade" e ligada ao Instagram @washington_andrade1. Comente APP: avisos agora só por e-mail (não abre mais issue pública). Ícone do app em assets/marca/icone-app-1024.png. Termos também em https://aplicativo.africas.com.br/termos-de-uso-e-privacidade/.
- 28/11/2026: TikTok: verificação do domínio pedida por Washington à Portal Administrável (DNS de africas.com.br: ns1/ns2.portaladministravel.com.br), resposta só na segunda. Valor TXT: tiktok-developers-site-verification=I8IyaG4rZ0NlhzkbqyAtCrCxSvp5ThZe. Alternativa testada: arquivo de assinatura e página de termos em aplicativo.africas.com.br (repositório aplicativo-africasplay); o TikTok recusou 3 vezes (não achou a assinatura). Rascunho do app ainda não salvo: preencher de novo categoria News, descrição, links dos termos e plataforma Web depois da verificação.
- 28/11/2026: TikTok: conta de desenvolvedor, organização e app "Áfricas Play" criados (rascunho). O TikTok exige verificar o domínio dos termos: registro TXT pendente no DNS de africas.com.br.
- 28/11/2026: política de privacidade e termos para as redes (TikTok, Meta, LinkedIn, Threads): usar https://www.africas.com.br/termos-de-uso-e-privacidade (item 17 novo, contato redacao@africas.com.br). As páginas no Cloudflare (cloudflare/paginas.js) ficam descartadas.
- 28/11/2026: TikTok: decidido seguir só pela postagem direta (robô 100% automático, depois da auditoria). Páginas de privacidade e termos prontas em cloudflare/paginas.js (robô paginas-publicar.yml), mas a publicação falhou porque a chave do Cloudflare está vazia no cofre. Alternativa: publicar em aplicativo.africas.com.br/privacidade/ e /termos/ (repositório aplicativo-africasplay).
- 28/11/2026: voz padrão fixa: os robôs copiam a voz dos arquivos vozes-padrao/masculina.wav e feminina.wav (VoxCPM2 com prompt_wav_path + prompt_text + reference_wav_path). Sem isso, cada frase sai com uma voz diferente. Robôs do Calendário Afro: calendario-imagens, calendario-voz, calendario-voz-teste, calendario-voz-salvar. Artefatos do GitHub não baixam nesta sessão: guardar áudios em ramo (calendario-voz-teste, calendario-audio).
- 28/11/2026: histórico do galho main limpo de todos os vídeos .mp4 (cerca de 124 MB); o main caiu para uns 70 MB. Robô do portal passou a tentar de novo ao gravar.
- 28/11/2026: vídeos saem do galho main e vão para o galho "midia" (apagados após 7 dias pelo limpa-midia.yml); vigia de gastos (vigia-gastos.yml) ligado, com relatório semanal e alerta vermelho por e-mail.
- 27/11/2026: voz gratuita VoxCPM2 (do VoiceStudio) testada no GitHub e aprovada; substitui a ElevenLabs.
- 27/11/2026: arquivo criado a partir da conversa de automação.

<!-- AUTOMATICO:INICIO -->

### Robôs (gerado automaticamente a partir de .github/workflows)
- ajuste-buscas.yml: Ajuste semanal das buscas (agendado (UTC): 0 12 * * 1). Chaves: GITHUB_TOKEN
- alarme-repetidas.yml: Alarme de matérias repetidas (agendado (UTC): 30 10 * * *). Chaves: ANTHROPIC_API_KEY, GITHUB_TOKEN
- assessorias-envio.yml: Assessorias - envio de e-mails (acionado sob demanda ou pelo cron-job.org). Chaves: GMAIL_SENHA_APP
- calendario-imagens.yml: Calendário Afro - pesquisar imagens (acionado sob demanda ou pelo cron-job.org)
- calendario-voz-opcoes.yml: Calendário Afro - opções de voz (acionado sob demanda ou pelo cron-job.org)
- calendario-voz-salvar.yml: Calendário Afro - guardar áudios de um teste (acionado sob demanda ou pelo cron-job.org). Chaves: GITHUB_TOKEN
- calendario-voz-teste.yml: Calendário Afro - teste da voz padrão (acionado sob demanda ou pelo cron-job.org)
- calendario-voz.yml: Calendário Afro - gravar narração (acionado sob demanda ou pelo cron-job.org)
- comentarios.yml: Comente APP (acionado sob demanda ou pelo cron-job.org). Chaves: ANTHROPIC_API_KEY, FB_PAGE_ID, GMAIL_SENHA_APP, IG_USER_ID, META_PAGE_TOKEN
- conexoes.yml: Atualizar conexões (agendado (UTC): 17 11 * * 1)
- diagnostico-bing.yml: Diagnóstico do Bing (acionado sob demanda ou pelo cron-job.org)
- diagnostico-site.yml: Diagnóstico do site (fotos para os robôs) (acionado sob demanda ou pelo cron-job.org)
- expo-reels.yml: Expo - Reels no padrão HyperFrames (só gera, não publica) (acionado sob demanda ou pelo cron-job.org). Chaves: GITHUB_TOKEN
- fb-apagar.yml: Facebook - apagar posts (só com autorização do Washington) (acionado sob demanda ou pelo cron-job.org). Chaves: META_PAGE_TOKEN
- ferramentas-video.yml: Ferramentas de vídeo (transcrição e máscara) (acionado sob demanda ou pelo cron-job.org). Chaves: GITHUB_TOKEN
- formulario-publicar.yml: Assessorias - publicar formulário (acionado sob demanda ou pelo cron-job.org). Chaves: CLOUDFLARE_API_TOKEN
- grupos.yml: Links para os grupos do Facebook (agendado (UTC): 0 11 * * 1-5). Chaves: ANTHROPIC_API_KEY, GITHUB_TOKEN
- instagram-antigos.yml: Ligar posts antigos do Instagram às matérias (acionado sob demanda ou pelo cron-job.org). Chaves: IG_USER_ID, META_PAGE_TOKEN
- legenda-teste.yml: Legenda (transcrever) (acionado sob demanda ou pelo cron-job.org)
- limpa-midia.yml: Limpar depósito de mídia (agendado (UTC): 0 6 * * *). Chaves: GITHUB_TOKEN
- metricas.yml: Resultados das redes (agendado (UTC): 0 10 * * *). Chaves: FB_PAGE_ID, IG_USER_ID, META_PAGE_TOKEN
- paginas-publicar.yml: Publicar páginas de privacidade e termos (acionado sob demanda ou pelo cron-job.org). Chaves: CLOUDFLARE_API_TOKEN
- pessoal-previa.yml: Instagram pessoal - prévia (não publica) (acionado sob demanda ou pelo cron-job.org). Chaves: ANTHROPIC_API_KEY, META_USER_TOKEN
- piloto-calendario-deitado.yml: Calendário Afro - piloto deitado para o YouTube (só gera vídeo, não publica) (acionado sob demanda ou pelo cron-job.org). Chaves: GITHUB_TOKEN
- piloto-calendario.yml: Calendário Afro - piloto completo em Reels (só gera vídeo, não publica) (acionado sob demanda ou pelo cron-job.org). Chaves: GITHUB_TOKEN
- previa-tratamento.yml: Prévia do tratamento de foto e do Radar novo (não publica) (acionado sob demanda ou pelo cron-job.org). Chaves: ANTHROPIC_API_KEY, GITHUB_TOKEN, GMAIL_SENHA_APP
- redes.yml: Robô das redes (acionado sob demanda ou pelo cron-job.org). Chaves: ANTHROPIC_API_KEY, FB_PAGE_ID, GITHUB_TOKEN, GMAIL_SENHA_APP, IG_USER_ID, META_PAGE_TOKEN, META_USER_TOKEN, YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN
- reels-agora.yml: Publicar Reels agora (teste) (acionado sob demanda ou pelo cron-job.org). Chaves: ANTHROPIC_API_KEY, FB_PAGE_ID, IG_USER_ID, META_PAGE_TOKEN
- robo.yml: Robô Áfricas (acionado sob demanda ou pelo cron-job.org). Chaves: ANTHROPIC_API_KEY, UNSPLASH_ACCESS_KEY
- short-materia.yml: Short de matéria única (YouTube) (agendado (UTC): 45 10,16,22 * * *). Chaves: ANTHROPIC_API_KEY, GITHUB_TOKEN, YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN
- testar-fontes.yml: Testar fontes (acionado sob demanda ou pelo cron-job.org)
- teste-contas-meta.yml: Teste das contas da Meta (só leitura) (acionado sob demanda ou pelo cron-job.org). Chaves: META_PAGE_TOKEN, META_USER_TOKEN
- teste-direct.yml: Teste do direct com botões (acionado sob demanda ou pelo cron-job.org). Chaves: FB_PAGE_ID, IG_USER_ID, META_PAGE_TOKEN
- teste-efeitos.yml: Teste de efeitos (zoom e transições, só gera vídeo, não publica) (acionado sob demanda ou pelo cron-job.org). Chaves: GITHUB_TOKEN
- teste-hyperframes.yml: Teste do HyperFrames (só gera vídeo, não publica) (acionado sob demanda ou pelo cron-job.org). Chaves: GITHUB_TOKEN, GMAIL_SENHA_APP
- teste-meta.yml: Teste da chave da Meta (acionado sob demanda ou pelo cron-job.org). Chaves: FB_PAGE_ID, IG_USER_ID, META_PAGE_TOKEN, META_USER_TOKEN
- teste-narracao-radar.yml: Teste do Radar com narração e legenda (não publica) (acionado sob demanda ou pelo cron-job.org). Chaves: ANTHROPIC_API_KEY, GITHUB_TOKEN
- teste-radar-hyperframes.yml: Teste do Radar com HyperFrames (só gera vídeo, não publica) (acionado sob demanda ou pelo cron-job.org). Chaves: ANTHROPIC_API_KEY, GITHUB_TOKEN, GMAIL_SENHA_APP
- teste-reels.yml: Teste do Reels (acionado sob demanda ou pelo cron-job.org). Chaves: ANTHROPIC_API_KEY, GITHUB_TOKEN
- teste-repetidas.yml: Teste do protocolo anti-repetição (só leitura) (acionado sob demanda ou pelo cron-job.org). Chaves: ANTHROPIC_API_KEY
- teste-short-materia.yml: Teste do Short de matéria única (não publica) (acionado sob demanda ou pelo cron-job.org). Chaves: ANTHROPIC_API_KEY, GITHUB_TOKEN
- teste-voz.yml: Teste de vozes gratuitas (só gera áudio) (acionado sob demanda ou pelo cron-job.org)
- teste-youtube.yml: Teste do Radar no YouTube (acionado sob demanda ou pelo cron-job.org). Chaves: ANTHROPIC_API_KEY, YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN
- threads.yml: Threads do Áfricas (agendado (UTC): 17 13 * * 1). Chaves: ANTHROPIC_API_KEY, GMAIL_SENHA_APP
- ver-post-instagram.yml: Ver post do Instagram (só leitura) (acionado sob demanda ou pelo cron-job.org). Chaves: IG_USER_ID, META_PAGE_TOKEN, META_USER_TOKEN
- vigia-gastos.yml: Vigia de gastos (agendado (UTC): 0 12 * * 1-5). Chaves: GITHUB_TOKEN
- yt-canal.yml: Atualizar texto do canal do YouTube (acionado sob demanda ou pelo cron-job.org). Chaves: YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN
- yt-capas.yml: Trocar capas de vídeos no YouTube (acionado sob demanda ou pelo cron-job.org). Chaves: YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN
- yt-criar-playlist.yml: Criar playlist no YouTube (acionado sob demanda ou pelo cron-job.org). Chaves: YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN
- yt-dados.yml: Baixar dados de vídeos do YouTube (preparo de ajustes) (acionado sob demanda ou pelo cron-job.org). Chaves: YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN
- yt-diagnostico.yml: Diagnóstico do YouTube (acionado sob demanda ou pelo cron-job.org). Chaves: YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN
- yt-editar.yml: Editar descrição e tags de vídeos do YouTube (acionado sob demanda ou pelo cron-job.org). Chaves: YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN
- yt-numeros.yml: YouTube - números dos vídeos (só leitura) (acionado sob demanda ou pelo cron-job.org). Chaves: YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN
- yt-playlist.yml: Pôr vídeo na playlist Radar (avulso) (acionado sob demanda ou pelo cron-job.org). Chaves: YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN
- yt-privar.yml: Deixar vídeos privados no YouTube (acionado sob demanda ou pelo cron-job.org). Chaves: YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN

### Chaves guardadas nos Secrets do GitHub (só os nomes) e quem usa
- ANTHROPIC_API_KEY: alarme-repetidas.yml, comentarios.yml, grupos.yml, pessoal-previa.yml, previa-tratamento.yml, redes.yml, reels-agora.yml, robo.yml, short-materia.yml, teste-narracao-radar.yml, teste-radar-hyperframes.yml, teste-reels.yml, teste-repetidas.yml, teste-short-materia.yml, teste-youtube.yml, threads.yml
- CLOUDFLARE_API_TOKEN: formulario-publicar.yml, paginas-publicar.yml
- FB_PAGE_ID: comentarios.yml, metricas.yml, redes.yml, reels-agora.yml, teste-direct.yml, teste-meta.yml
- GITHUB_TOKEN: ajuste-buscas.yml, alarme-repetidas.yml, calendario-voz-salvar.yml, expo-reels.yml, ferramentas-video.yml, grupos.yml, limpa-midia.yml, piloto-calendario-deitado.yml, piloto-calendario.yml, previa-tratamento.yml, redes.yml, short-materia.yml, teste-efeitos.yml, teste-hyperframes.yml, teste-narracao-radar.yml, teste-radar-hyperframes.yml, teste-reels.yml, teste-short-materia.yml, vigia-gastos.yml
- GMAIL_SENHA_APP: assessorias-envio.yml, comentarios.yml, previa-tratamento.yml, redes.yml, teste-hyperframes.yml, teste-radar-hyperframes.yml, threads.yml
- IG_USER_ID: comentarios.yml, instagram-antigos.yml, metricas.yml, redes.yml, reels-agora.yml, teste-direct.yml, teste-meta.yml, ver-post-instagram.yml
- META_PAGE_TOKEN: comentarios.yml, fb-apagar.yml, instagram-antigos.yml, metricas.yml, redes.yml, reels-agora.yml, teste-contas-meta.yml, teste-direct.yml, teste-meta.yml, ver-post-instagram.yml
- META_USER_TOKEN: pessoal-previa.yml, redes.yml, teste-contas-meta.yml, teste-meta.yml, ver-post-instagram.yml
- UNSPLASH_ACCESS_KEY: robo.yml
- YT_CLIENT_ID: redes.yml, short-materia.yml, teste-youtube.yml, yt-canal.yml, yt-capas.yml, yt-criar-playlist.yml, yt-dados.yml, yt-diagnostico.yml, yt-editar.yml, yt-numeros.yml, yt-playlist.yml, yt-privar.yml
- YT_CLIENT_SECRET: redes.yml, short-materia.yml, teste-youtube.yml, yt-canal.yml, yt-capas.yml, yt-criar-playlist.yml, yt-dados.yml, yt-diagnostico.yml, yt-editar.yml, yt-numeros.yml, yt-playlist.yml, yt-privar.yml
- YT_REFRESH_TOKEN: redes.yml, short-materia.yml, teste-youtube.yml, yt-canal.yml, yt-capas.yml, yt-criar-playlist.yml, yt-dados.yml, yt-diagnostico.yml, yt-editar.yml, yt-numeros.yml, yt-playlist.yml, yt-privar.yml

<!-- AUTOMATICO:FIM -->
