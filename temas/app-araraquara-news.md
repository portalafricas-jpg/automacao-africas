# Aplicativo Araraquara News

Atualizado em 25/12/2026

## Como está hoje
- App em Expo na pasta app-an/. Prévia web: https://app-araraquara.africasplay.workers.dev (com ?abertura, mostra a abertura de novo).
- Fases 1 a 5 fechadas: abertura, Home, matérias, permissões no momento certo. O ônibus saiu do Araraquara News e vai para o app Bus.
- Fase 6 (build, lojas, teste) em andamento. Fase 7 (publicidade e números) ainda não começou.
- Android: APK de teste 2 (versionCode 2) com margens seguras. O aviso de teste chegou ao celular do Washington.
- Abertura: foto do topo menor, para as vantagens caberem sem rolar. Falta confirmar no celular Vivo MG 35.
- Home por assuntos em blocos, separados por faixa cinza. Cada assunto fica dentro de um bloco cinza. Título branco com risquinho vermelho embaixo. Cabeçalho do Instagram menor. Data da agenda menor, no canto inferior.
- Matéria com foto de ponta a ponta, áudio e "Mais de {assunto}". Avisos de notícias funcionando.
- Ícone com bloco vermelho e nome Araraquara News.
- Telas reais para a loja: robôs tiram as telas da Home e de cada categoria da prévia web, nas medidas da loja. Salvas em app-an/lojas/telas-home e app-an/lojas/telas-categorias. Esporte ainda em ajuste.
- iOS: versão 71.0.0 (build 2) aprovada pela Apple e no ar (24/12/2026). Aviso no iPhone NÃO chegou: em 26/12 o Expo recusou o envio para o iPhone (erro "Could not find APNs credentials", InvalidCredentials). Falta a chave de notificação da Apple (APNs) no Expo para o app br.com.araraquaranews.app. O teste de 25/12 não se sabe em qual aparelho chegou. Pendente: subtítulo, Novidades e capturas da loja só podem ser trocados numa versão nova (71.0.1), que a Apple exige para editar app no ar. Decisão do Washington (25/12): nada vai para análise sem ele ver cada campo na tela; a versão 71.0.1 fica para segunda-feira, uma etapa por vez.
- Ficha da App Store (lida em 25/12 pelo robô app-an-ler-apple): descrição, texto promocional, palavras-chave, privacidade e suporte preenchidos; capturas de iPhone e iPad existem, mas são antigas (print do site). Subtítulo vazio. Novidades ainda é o texto curto antigo.

## Como se faz
Arquivos:
- app-an/PLANO.md (fases e histórico)
- app-an/RECEITA-DOS-APPS.md (ler antes de qualquer aba de app)
- app-an/App.js (telas e Home)
- app-an/marca.js (roupa do Araraquara News)
- app-an/servidor/worker.js (servidor do Cloudflare)
- app-an/servidor/montar_filmes.py
- app-an/lojas/capturar_home.mjs e capturar_categorias.mjs (telas da loja)
- app-an/lojas/listar_apps.py (confere também o app no Google Play, gpu1790768)
- app-an/app.json (projectId do EAS; criptografia declarada)
- eas.json (perfis 'teste' e 'producao'; Android em app-bundle no produção)
- lojas/chave_apple_eas.py, certificado_apple.py, credenciais_ios.py, lojas_chave_listar.py (chave e certificado da Apple)
- lojas/versao_apple.py, ficha_apple.py, enviar_apple.py, revogar_certificado.py (App Store)

Robôs (.github/workflows):
- app-an-previa.yml: publica a prévia a cada envio em app-an/
- app-an-audios.yml: áudio das matérias
- app-an-politicos.yml: fotos dos vereadores
- app-an-montar.yml: build de teste ou de produção (campo plataforma)
- app-an-certificado.yml: lista ou cria o certificado do iPhone
- app-an-erro-build.yml: lê o motivo do erro de um build (só leitura)
- app-an-revogar.yml: revoga o certificado criado nas tentativas
- app-an-versao.yml, app-an-ficha.yml, app-an-enviar.yml: versão 71.0.0, ficha e envio para análise (pede o id do build; ainda sem execução registrada)
- app-an-aviso-teste.yml: aviso de teste
- app-an-firebase.yml e app-an-firebase-link.yml
- app-an-lojas-telas.yml: telas da loja (manual; campo "so" aceita uma aba, vazio = todas)
- vigia-alertas.yml: alertas das contas (silencioso)
- admob-link.yml e admob-codigo.yml
- araraquara.yml: passo cinema_semana.py (matérias de cinema)

Rotas do servidor: /api/home, /api/avisos, /api/filmes (com ?novo=1 relê na hora).
Cron: leitura do Moviecom às 6h; avisos a cada 10 min.

## Regras e decisões do Washington (com a data)
- 16/12: uma fase por vez. Validar, fechar e não voltar.
- 16/12: abertura com boas-vindas e passos extras. Sem pedido de permissão na abertura.
- 16/12 à noite: a pessoa escolhe no mínimo 4 assuntos, sem máximo. Os não escolhidos vêm depois.
- 17/12: Educação não vira assunto ("esqueça educação").
- 17/12: nunca sair do app, salvo link de compra ou reserva. Vídeo abre dentro do app.
- 17/12: nunca a pergunta do sistema direto. Antes, um cartão nosso ("Permitir" / "Agora não").
- 17/12 (18h41): localização e "Perto de você" tirados. expo-location desinstalado.
- 17/12: vídeo na faixa de cima, com miniatura pequena. Nada de cartão de vídeo no meio da Home.
- 17/12: fotos nos cartões recortadas para não cortar a cabeça. Dentro da matéria, foto inteira.
- 18/12: joinha retirado. Fica só "Ler depois".
- 18/12: transporte público sai do Araraquara News e vai para o app Bus.
- 18/12: AdMob fica só leitura. A fase 7 decide se libera edição.
- 18/12: alertas das contas são resolvidos pelo Claude sem avisar. Só o que precisa de decisão humana chega ao Washington.
- 24/12: o iOS declara que não usa criptografia própria (app.json).
- 24/12: só o certificado criado nas tentativas do dia foi revogado.
- 24/12: atalho ?aba= foi criado para as telas e desfeito.
- 26/12: matéria e pauta nunca entram sem foto, no app e no site do Araraquara News. Se o RSS não traz foto, usa a foto original da matéria passando pelo sistema leve (og:image). Não existe filtro que deixe a matéria de fora por falta de foto.
- 26/12: Favoritos e Monte seu app sem ônibus (o ônibus fica só no Hora Bus).
- Sempre: ícones de traço numa cor só. Sem emoji, sem "Bom dia", sem cara de "feito por IA". Fotos só da biblioteca ou dele.

## Falta
- Abertura: confirmar no Vivo MG 35 que todo o texto de cada passo cabe sem rolar.
- Telas da loja: ajustar a captura de Esporte.
- Build iOS: ler o motivo do erro (app-an-erro-build) e corrigir. Depois, build de produção.
- Enviar a 71.0.0 para análise: robô criado, sem execução registrada.
- Depois da abertura: vídeos, favoritos, lojas (imagens e textos), teste interno, publicação.
- Google Play: pedir a troca da chave de envio pela nova (Play App Signing).
- Lojas, feito pelo Washington no site: aceitar contratos e termos, declaração de comerciante no Google (até fev/2027) e questionários de privacidade e segurança de dados.
- Fase 7: ligar o Ad Manager (API e cadastro do robô), cadastrar o iOS no AdMob, definir a conta dona e os sites atendidos, e ler os números.
- Alerta "sessão da Câmara começando" (fica para a fase de notificações).
- Fonte do podcast e canal do YouTube do Araraquara News. Hoje o vídeo do dia é do De Bate e Pronto.
- Deputados: fotos e lista pendentes (não há registro de conclusão).
- Moviecom: o Washington precisa aprovar o texto do e-mail semanal antes do primeiro envio.
- Sesc: o site bloqueia leitura vinda do Cloudflare. Continua o guia mensal por e-mail.
- Admin para fixar vídeo à mão: depois.

## Onde abrir mais
- app-an/PLANO.md
- app-an/RECEITA-DOS-APPS.md
- app-an/lojas/capturar_categorias.mjs
- bus/RELATORIO-ONIBUS.md
- CONEXOES.md
- lojas/estado/ultima-montagem.json
- anuncios/estado/admob.json
