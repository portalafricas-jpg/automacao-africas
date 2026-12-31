# Aplicativo Áfricas Play
Atualizado em 31/12/2026

## Como está hoje
- O app do Áfricas Play ainda não tem roupa nova registrada. Nada foi registrado sobre o início da construção.
- Lojas: o Áfricas Play está no Android (br.com.app.gpu2633271.gpuc8cfd42c63ec76c640904e227254c57c) e no iOS, versão 17.0.0. A conexão com as lojas foi feita em 16/12/2026.
- Como o app já está publicado, o pacote e o bundle precisam ser exatamente os publicados (confirmar).
- Push no iPhone: não validado. Em 26/12 o Expo recusou o envio por falta de chave APNs. Nada registrado sobre APNs do Áfricas.
- Firebase: ligado só ao app do Araraquara News. Nada registrado para o Áfricas.
- AdMob: não há registro de que o app do Áfricas esteja ligado.
- Notificações: pelo Expo com Firebase (FCM V1). Se o Áfricas ainda usa OneSignal, deve migrar.
- Atualização OTA: nada registrado sobre ativação no Áfricas.
- Toque no aviso: o problema de o aviso não abrir a matéria foi corrigido no código base (`app-an/App.js`) em 29/12. Nada registrado sobre o Áfricas já ter essa correção.

## Como se faz (arquivos, robôs e comandos, com o nome exato)
- Base: `app-an/` (Expo, React Native), o mesmo código do Araraquara News. A roupa de cada app fica em `marca.js`. O Áfricas terá roupa nova.
- Reaproveitar: abertura, Home por blocos, matéria, áudio e o servidor (`app-an/servidor/worker.js` e `wrangler.toml`).
- Dados fixos do Araraquara News (App Store ID, bundle, projeto Expo, chave Apple) não valem para o Áfricas. Trocar pelos do app dele antes de usar qualquer script.
- Aviso: o app novo já nasce com a lição de toque no aviso (ver Regras). Código em `app-an/App.js`.
- Build Android da base: em `app-an/app.json`, no `expo-build-properties`, compileSdkVersion 37 e targetSdkVersion 36 (as bibliotecas do Expo exigem 37 ou mais; a Google exige 36).
- Telas da Google Play: proporção máxima de 2:1 (ex.: 1080 × 1920). Enviar capturas só com `play-telas.yml`, que não publica nada.
- Declaração de notícias: com agregador "Sim", as perguntas de tópicos e canal do YouTube não aparecem.
- Prévia web: `.github/workflows/app-an-previa.yml`, a cada envio para `app-an/`.
- Áudio das matérias: `app-an-audios.yml`.
- Firebase: `app-an-firebase-link.yml` e `app-an-firebase.yml` (`lojas/firebase_montar.py`).
- Chaves do GitHub: `EXPO_TOKEN`, `ASC_API_KEY_P8`, `PLAY_SERVICE_ACCOUNT_JSON`. Também no cofre do Cloudflare, KV `segredos-robo`.
- Chave Android: só no Cloudflare, KV `segredos-robo`, chave `keystore-an`. Criada por `lojas/chaveiro_an.py`. Lida pelo `app-an-certificado-play.yml`. Hoje há uma única cópia (risco aberto).
- Versão nova de app publicado: conferir `version` em `app-an/app.json` antes do build (é a versão que vai para a loja). Subir o número da versão e o build (iOS) antes de enviar.
- Envio para análise: só a versão pedida, informada em VERSAO no workflow (`app-an-enviar.yml`). Esperar o build ficar VALID antes de anexar (o anexo dá 409 antes disso).
- Teste obrigatório antes de cada envio: exportar a versão web e abrir num navegador de teste, procurando erro de página.
- Passo a passo do APNs: (1) na conta Apple, criar a chave de notificação e baixar o .p8, guardando o ID da chave e o ID da equipe; (2) no Expo, projeto do app, Credentials, iOS, Push Notifications, enviar a chave; (3) testar com envio ao iPhone e ler o recibo na rodada. O passo 1 exige login do Washington.
- Fontes a trocar: RSS por categoria do portal africas.com.br, canal do YouTube do Áfricas, Calendário Afro e eventos.

## Regras e decisões do Washington (com a data)
- 30/12/2026: Áfricas é adaptação do Araraquara News, no mesmo código (`app-an/`) e com roupa própria. Copiar tudo: abertura, Home, categorias, avisos de alerta, botões de atualização e a lógica de cada tela. Trocar só RSS, fotos, textos, cor, logo e passos extras da abertura. A faixa Urgente fica. Não inventar: se a lógica está no código ou na receita, usar como está. Não perguntar ao Washington o que está no código ou no protocolo. Regra gravada em `app-an/RECEITA-DOS-APPS.md`.
- 30/12/2026: a Home do Áfricas é igual à do Araraquara News (faixa de vídeo no topo, urgência, blocos por assunto), com as categorias do Áfricas, que podem ser ampliadas um pouco. A curadoria é manual: quem escolhe os destaques, os assuntos e o autor de cada matéria é o Claude, e a Home não recebe o RSS do site como fonte. Frequência de atualização ainda a definir com o Washington.
- 30/12/2026: página Grande Travessia (abertura de cadastro pelo app, 2.000 pessoas negras de graça de navio para Luanda): prévia pronta, privada. Falta foto real (Washington manda na segunda, 4/1/2027 conforme dele) e a parte de cadastro, para depois.
- 17/12/2026: guardar a receita do Araraquara News para o Áfricas Play e outros apps.
- Básico bem feito e com o mínimo de crédito. Uma fase por vez; a fase fecha quando ele valida.
- O Claude constrói direto no app, testa antes de publicar e manda fotos das telas na conversa.
- Ícones de traço numa cor só. Nada de emoji, nada de "Bom dia", nada com cara de feito por IA.
- Fotos só da biblioteca (Drive) ou dele. Conferir se a foto bate com o nome ou o assunto. Sem banco de imagens genérico. Foco na pessoa negra.
- Vídeo abre dentro do app. Só sai do app link de compra ou de reserva.
- Nunca pedir chave ao Washington.
- Conversa grande: propor aba nova com nome e texto de passagem.
- 18/12/2026: joinha retirado. Fica o "Ler depois", salvo no aparelho.
- 22/12/2026: vida pessoal de atleta ou de qualquer pessoa não interessa. A foto tem de mostrar o fato (competição, prêmio, trabalho).
- 25/12/2026: OneSignal não se usa mais. Notificações pelo Expo com Firebase (FCM V1). Regra definitiva.
- 25/12/2026: a chave Android fica só no Cloudflare. Backup criptografado em `lojas/backup/` é proposta, ainda sem o secret da senha.
- 25/12/2026: atualização OTA só para JavaScript, ajuste de tela, lógica e API. Mudança nativa exige build e envio às lojas.
- 26/12/2026: nada é dado como enviado, pronto ou no ar sem prova na própria loja (valor lido de volta pela API, campo por campo).
- 26/12/2026: push de teste vai só para o celular do Washington, com o número conferido antes.
- 26/12/2026: Apple não troca subtítulo, Novidades nem capturas de versão no ar. Planejar a versão nova antes de publicar a primeira.
- 29/12/2026: todo app novo (Áfricas, Hora Bus e os próximos) nasce com o toque no aviso abrindo a matéria: ler o aviso que abriu o app fechado, guardar o toque como pedido pendente, abrir só com o app pronto, baixar a lista nova se a matéria não estiver no celular. Testar com app fechado, em segundo plano e aberto.
- 29/12/2026: publicar só com o sim do Washington (workflow `app-an-play.yml`) e ler de volta o resultado na loja antes de dizer que foi enviado.

## Falta
- Começar a roupa nova do Áfricas Play no mesmo código (abertura: 4 passos, sem futebol; Grande Travessia no lugar do futebol).
- Home do Áfricas com curadoria manual (ver decisão de 30/12): definir frequência e como o app recebe a lista escolhida.
- Trocar as fontes: RSS por categoria, canal do YouTube, Calendário Afro e eventos.
- Incluir as fontes indicadas pelo Washington na lista do Áfricas: Jornal do Rap, Lista Preta e iG Carnaval.
- Conferir a relação foto x fato antes de publicar. Trocar a foto da matéria de 20/12 sobre o tricampeonato mundial de salto.
- Apagar as fotos de vida pessoal da biblioteca. Mostrar a lista ao Washington antes de apagar.
- Campanha no Instagram em janeiro, com vídeo, junto com o app novo.
- Criar a chave APNs e cadastrar no Expo para o Áfricas, antes de testar push no iPhone (confirmar se o bundle iOS tem Push Notifications ligado).
- Ligar Firebase e AdMob ao Áfricas, se o Washington autorizar.
- Migrar de OneSignal para Expo com Firebase, se o Áfricas ainda usa OneSignal (confirmar).
- Testar o toque no aviso no Áfricas quando o app novo for montado.
- Guardar cópia da chave de assinatura Android (pendência da base app-an).

## Onde abrir mais
- app-an/RECEITA-DOS-APPS.md
- app-an/RECEITA-PUBLICAR-NAS-LOJAS.md
- app-an/RELATORIO-AVISO-ABRE-MATERIA.md
- app-an/PLANO.md
- lojas/PASSO-A-PASSO-LOJAS.md
- lojas/RELATORIO-LOJAS-LICOES.md
- estado/pendencias/africas-lista-22-12.md
- PADROES.md
- marca.js
