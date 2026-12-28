# Aplicativo Araraquara News
Atualizado em 27/12/2026

## Como está hoje
- App em Expo na pasta app-an/. Prévia web: https://app-araraquara.africasplay.workers.dev (com ?abertura, mostra a abertura de novo).
- Fases 1 a 5 fechadas: abertura, Home, matérias, permissões no momento certo. O ônibus saiu do Araraquara News e vai para o app Bus.
- Fase 6 (build, lojas, teste) em andamento. Fase 7 (publicidade e números) ainda não começou.
- Android: APK de teste 2 (versionCode 2) com margens seguras. O aviso de teste chegou ao celular do Washington.
- Android de produção: assinado pela chave própria, local (eas.json, credentialsSource "local"). A chave fica só no Cloudflare (KV segredos-robo). O pedido de redefinição da chave na Google Play foi feito em 25/12. A chave nova vale a partir de 27/12, às 11h25 (Brasília). Ainda não há versão publicada no Google Play.
- iOS: a versão 71.0.0 (build 2) aparece como "no ar" desde 24/12 no tema. A receita de 25/12 diz "enviada, aguardando análise". Confirmar na App Store Connect.
- Push no iPhone NÃO validado. Em 26/12 o Expo recusou o envio ("Could not find APNs credentials", InvalidCredentials). Falta a chave APNs na conta Apple e no Expo. Sem ela, o aviso não chega ao iPhone.
- Ficha da App Store (lida em 25/12): textos principais preenchidos. Capturas são antigas. Subtítulo vazio. Novidades é o texto curto antigo.
- Abertura: foto do topo menor. Falta confirmar no Vivo MG 35.
- Home por assuntos em blocos cinza, título branco com risco vermelho. Destaque só com nota 5 ou mais e fora de rotina.
- Matéria com foto de ponta a ponta, áudio e "Mais de {assunto}". Avisos de notícias funcionando.
- Matérias que saíram do site somem do app, dentro da janela do RSS. Araraquara Agora saiu da semana (26/12).
- Ícone com bloco vermelho e nome Araraquara News.
- Telas reais para a loja: robôs geram as telas da Home e das categorias em app-an/lojas/telas-home e app-an/lojas/telas-categorias. Esporte ainda em ajuste.

## Como se faz
Arquivos:
- app-an/PLANO.md (fases e histórico)
- app-an/RECEITA-DOS-APPS.md (ler antes de qualquer aba de app)
- app-an/RECEITA-PUBLICAR-NAS-LOJAS.md (publicação, chaves, protocolo de conferência)
- app-an/App.js (telas e Home)
- app-an/marca.js (roupa do Araraquara News)
- app-an/servidor/worker.js (servidor do Cloudflare)
- app-an/servidor/montar_filmes.py
- app-an/lojas/capturar_home.mjs e capturar_categorias.mjs (telas da loja)
- app-an/app.json (projectId do EAS; criptografia declarada)
- app-an/eas.json (perfis 'teste' e 'producao')
- lojas/chaveiro_an.py (cria a chave Android, só se não existir)
- lojas/ler_apple.py, ler_capacidades_apple.py, atualizar_textos_apple.py, push_ultima_noticia.py
- lojas/ficha/play/upload_certificate.pem (certificado público da chave de envio)

Robôs (.github/workflows):
- app-an-previa.yml: publica a prévia a cada envio em app-an/
- app-an-audios.yml, app-an-politicos.yml, app-an-montar.yml (build de teste ou produção), app-an-erro-build.yml (só leitura)
- app-an-certificado.yml (certificado do iPhone), app-an-revogar.yml
- app-an-certificado-play.yml: exporta o certificado público da chave Android para o repositório
- app-an-ler-apple.yml e app-an-ler-capacidades.yml: só leitura da ficha e das capacidades (Push)
- app-an-textos-apple.yml: grava subtítulo e Novidades. O registro de 25/12 diz que só Novidades foi enviada, sem conferência.
- app-an-versao.yml, app-an-ficha.yml, app-an-enviar.yml: sem execução registrada
- app-an-play.yml: envia o AAB e a ficha à Google Play. Agendado para 27/12, às 11h35 (Brasília).
- app-an-push-ultima.yml: aviso manual com a última notícia. Opção de incluir previsão do tempo (padrão não).
- app-an-aviso-teste.yml, app-an-firebase.yml, app-an-firebase-link.yml
- app-an-lojas-telas.yml (manual; campo "so" aceita uma aba)
- vigia-alertas.yml (silencioso), admob-link.yml, admob-codigo.yml
- araraquara.yml (passo cinema_semana.py)

Rotas do servidor: /api/home, /api/avisos, /api/filmes (com ?novo=1 relê na hora).
Cron: leitura do Moviecom às 6h; avisos a cada 10 min.

## Regras e decisões do Washington (com a data)
- [28/12/2026] Abertura do app e feed: o servidor refaz a cópia da Home sozinho a cada 1 minuto (cache do Cloudflare, sem gastar o limite do KV) e responde na hora. O app mostra o que já está guardado e, se a cópia tiver mais de 30 segundos, atualiza por trás. Falta subir o build para a abertura instantânea no app (parte do app). Aba Cidade passa a se chamar Cotidiano e segue a categoria cotidiano do site, com saúde, funerais, tempo e a notícia de Cuba. Washington pediu esta regra.
- 28/12: alertas por categoria. Quem escolhe Esporte no app recebe alerta de esporte; quem escolhe Cultura recebe alerta de cultura. Todas as agendas e pré-jogos disparam alerta para a categoria certa (agenda cultural da semana, Sextou, Sábado e Domingo cultural, pré-jogo, agenda esportiva).
- 28/12: alerta de jogo: só ao começar o jogo ou pouco antes (ex.: "daqui a pouco começa Corinthians e Palmeiras"), e só dos jogos que a gente transmite ou dos jogos de futebol principais. Pós-jogo NÃO manda alerta.
- 28/12: alerta por categoria ainda não existe no app (hoje só há aviso manual com a última notícia). Antes de disparar, falta: segmentação por categoria no Expo e a chave APNs para iPhone.
- 16/12: uma fase por vez. Validar, fechar e não voltar.
- 16/12: abertura com boas-vindas. Sem pedido de permissão na abertura.
- 16/12: a pessoa escolhe no mínimo 4 assuntos, sem máximo.
- 17/12: Educação não vira assunto.
- 17/12: nunca sair do app, salvo link de compra ou reserva. Vídeo abre dentro do app.
- 17/12: nunca a pergunta do sistema direto. Antes, um cartão nosso.
- 17/12: localização e "Perto de você" tirados.
- 18/12: joinha retirado. Fica só "Ler depois".
- 18/12: transporte público vai para o app Bus.
- 18/12: AdMob fica só leitura. A fase 7 decide se libera edição.
- 18/12: alertas das contas são resolvidos pelo Claude. Só o que pede decisão chega ao Washington.
- 24/12: o iOS declara que não usa criptografia própria.
- 25/12: OTA (Expo Updates) só para JavaScript, telas e API. Mudança nativa exige build e loja. Ainda não ativada.
- 25/12: nada vai para análise sem o Washington ver cada campo. Versão 71.0.1 fica para segunda-feira, uma etapa por vez.
- 25/12: notificações só por Expo com Firebase. OneSignal não se usa.
- 26/12: matéria e pauta nunca entram sem foto. Se o RSS não traz, usa a foto original (og:image).
- 26/12: Favoritos e Monte seu app sem ônibus.
- 26/12: protocolo de conferência. Nada é dado como enviado sem ler de volta na loja. Push só é "entregue" com recibo "ok". Teste de push vai só para o celular do Washington.
- Sempre: ícones de traço numa cor só. Sem emoji, sem "Bom dia", sem cara de "feito por IA". Fotos só da biblioteca ou dele.

## Falta
- [28/12/2026] Depois que o build subir e o Washington aprovar: conferir na loja e no app se a Home abre com notícia, se a aba Cotidiano está certa e se a Cultura atualiza. Pode ser no dia seguinte, mas tem que ser feito.
- LEMBRAR O WASHINGTON (28/12): antes da próxima subida de ajustes, incluir a programação de alerta por categoria (esporte e cultura), com os disparos de agendas, pré-jogos e aviso de jogo. Pós-jogo sem alerta. Falta a segmentação por categoria no Expo e a chave APNs para iPhone.
- Push no iPhone: criar a chave APNs na conta Apple e ligar ao Expo. Exige login e ok do Washington.
- Confirmar o status da 71.0.0 na App Store Connect.
- Google Play: a chave nova vale em 27/12 (11h25). Depois, o robô app-an-play.yml (11h35). Não há resultado registrado.
- Risco da chave Android: existe uma única cópia (Cloudflare). Falta uma cópia cifrada em lojas/backup/. O Washington precisa criar o secret da senha no GitHub.
- Abertura: confirmar no Vivo MG 35.
- Telas da loja: ajustar a captura de Esporte.
- Versão 71.0.1 (subtítulo, Novidades, capturas): só com ok do Washington sobre cada campo.
- Lojas, pelo Washington no site: contratos e termos, declaração de comerciante no Google (até fev/2027) e questionários de privacidade.
- Fase 7: ligar o Ad Manager, cadastrar o iOS no AdMob, definir a conta dona e ler os números.
- Depois da abertura: vídeos, favoritos, teste interno, publicação.
- Alerta "sessão da Câmara começando": fica para a fase de notificações.
- Fonte do podcast e canal do YouTube do Araraquara News.
- Deputados: fotos e lista pendentes.
- Moviecom: o Washington aprova o texto do e-mail semanal antes do primeiro envio.
- Sesc: o site bloqueia leitura vinda do Cloudflare.

## Onde abrir mais
- app-an/PLANO.md
- app-an/RECEITA-DOS-APPS.md
- app-an/RECEITA-PUBLICAR-NAS-LOJAS.md
- app-an/lojas/capturar_categorias.mjs
- bus/RELATORIO-ONIBUS.md
- CONEXOES.md
- lojas/estado/ultima-montagem.json
- anuncios/estado/admob.json
