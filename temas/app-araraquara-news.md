# Aplicativo Araraquara News
Atualizado em 29/12/2026

## Como está hoje
- App em Expo na pasta app-an/. Prévia web: https://app-araraquara.africasplay.workers.dev (com ?abertura, mostra a abertura de novo).
- Fases 1 a 5 fechadas. O ônibus saiu do app e vai para o app Bus. Fase 6 (build, lojas, teste) em andamento. Fase 7 (publicidade e números) não começou.
- iOS: 71.0.0 (build 2) no ar, como READY_FOR_SALE. A 71.0.1 (build 5f8aff70) foi enviada para análise da Apple em 28/12, às 19h56. Aguarda revisão.
- Telas iOS: cinco por tamanho (6,7; 6,5; 5,5; iPad 13 e 12,9), todas COMPLETE.
- Certificado iOS de distribuição: a conta tem um. Dois foram revogados em 28/12, com o ok do Washington. Vence em 28/12/2027.
- Push no iPhone NÃO validado. Sem chave APNs, o aviso não chega ao iPhone (o Expo recusou o envio em 26/12).
- Android: APK de teste 2 (versionCode 2). O aviso de teste chegou ao celular do Washington. Ainda não há versão publicada no Google Play.
- Android de produção: chave própria, local (eas.json, credentialsSource "local"). A chave fica só no Cloudflare (KV segredos-robo). Vale desde 27/12, 11h25 (Brasília).
- Abertura: fotos de boas-vindas em 50% e urgente, Ferroviária e Agenda em 40%. Validada na prévia web.
- Home por assuntos em blocos cinza, título branco com risco vermelho. Destaque só com nota 5 ou mais e fora de rotina.
- Matéria com foto de ponta a ponta, áudio e "Mais de {assunto}". Avisos de notícias funcionando.
- Aba Cidade virou Cotidiano. O servidor refaz a Home a cada 1 minuto.
- Matérias que saíram do site somem do app, dentro da janela do RSS. Araraquara Agora saiu da semana (26/12).
- Ícone: versão preta sem o endereço (app-an/assets/icon.png).

## Como se faz
Arquivos:
- app-an/PLANO.md (fases), RECEITA-DOS-APPS.md (ler antes de qualquer aba de app), RECEITA-PUBLICAR-NAS-LOJAS.md (publicação, chaves, conferência), RELATORIO-ANDROID.md (Google Play), RELATORIO-AVISO-ABRE-MATERIA.md
- lojas/PASSO-A-PASSO-LOJAS.md (roteiro de publicação)
- app-an/App.js (telas e Home), marca.js, servidor/worker.js (servidor Cloudflare)
- app-an/app.json (projectId EAS e version), app-an/eas.json (perfis 'teste' e 'producao')
- lojas/chaveiro_an.py (cria a chave Android, só se não existir)
- lojas/ficha/play/upload_certificate.pem (certificado público da chave de envio)

Robôs (.github/workflows), com o nome exato:
- app-an-previa.yml: prévia a cada envio em app-an/.
- app-an-montar.yml (build de teste ou produção). Para iOS de produção, confira antes o `version` em app-an/app.json.
- app-an-enviar-71-0-1.yml: anexa o build 5f8aff70 à 71.0.1 e envia para análise (já executado).
- app-an-ver-versoes.yml, app-an-ver-credenciais.yml, app-an-ler-apple.yml, app-an-ler-capacidades.yml, app-an-erro-build.yml: só leitura.
- app-an-telas-71.yml e ler-telas-71.yml: telas da App Store.
- app-an-revogar-certificado.yml, app-an-cancelar-envio.yml, app-an-reverter-builds.yml: ações na Apple, só com ok do Washington.
- app-an-textos-apple.yml (subtítulo e Novidades), app-an-versao-apple.yml (cria 71.0.1, já executado).
- app-an-certificado-play.yml, app-an-play.yml (AAB e ficha à Google Play; a rodada de 27/12 falhou).
- app-an-push-ultima.yml: aviso manual com a última notícia.
- Outros: app-an-audios, app-an-politicos, app-an-aviso-teste, app-an-firebase, vigia-alertas, admob-link, admob-codigo, araraquara.yml.

Rotas: /api/home, /api/avisos, /api/filmes (com ?novo=1 relê na hora). Cron: Moviecom às 6h; avisos a cada 10 min.

Erros de 28/12 para evitar: versão errada no app.json; envio que pega versão errada (agora a versão vem de VERSAO); anexar build antes de ficar VALID.

## Regras e decisões do Washington (com a data)
- [29/12] Declaração de saúde da Google Play: "Meu app não tem recursos de saúde". Validada e gravada.
- [28/12] Alertas por categoria: quem escolhe Esporte recebe alerta de esporte; quem escolhe Cultura, de cultura.
- [28/12] Alerta de jogo: só ao começar ou pouco antes, e só de jogos que a gente transmite ou futebol principal. Pós-jogo NÃO manda alerta.
- [26/12] Matéria e pauta nunca entram sem foto. Se o RSS não traz, usa a og:image.
- [26/12] Nada é dado como enviado sem ler de volta na loja. Push só é "entregue" com recibo "ok". Teste de push só para o celular do Washington.
- [25/12] OTA só para JavaScript, telas e API. Mudança nativa exige build e loja.
- [25/12] Nada vai para análise sem o Washington ver cada campo.
- [25/12] Notificações só por Expo com Firebase. OneSignal não se usa.
- [24/12] iOS declara que não usa criptografia própria.
- [18/12] Joinha retirado; fica "Ler depois". Transporte vai para o app Bus. AdMob só leitura até a fase 7.
- [17/12] Educação não vira assunto. Nunca sair do app, salvo compra ou reserva. Localização tirada.
- [16/12] Uma fase por vez. Abertura sem pedido de permissão. Mínimo de 4 assuntos, sem máximo.
- Sempre: ícones de traço numa cor só. Sem emoji, sem "Bom dia", sem cara de "feito por IA". Fotos só da biblioteca ou dele.

## Falta
- [29/12] Aviso que abria a última tela, não a matéria: corrigido no App.js (guarda o toque, baixa a lista se preciso). Falta subir a 71.0.2 (versionCode e build acima dos publicados) e enviar às lojas, só com ok do Washington.
- [28/12] Com o build no ar: ver na loja e no app se a Home abre com notícia, se Cotidiano está certa e se Cultura atualiza.
- [28/12] Antes da próxima subida: alerta por categoria (esporte e cultura), com agendas, pré-jogos e aviso de jogo. Falta segmentação no Expo e chave APNs. Hoje existe só aviso manual.
- Push no iPhone: criar chave APNs na conta Apple e ligar ao Expo. Exige login e ok do Washington.
- Chave do certificado iOS: guardar como segredo do GitHub. Sem isso, o próximo build pode criar certificado novo e dar 409.
- Risco da chave Android: só uma cópia (Cloudflare). Falta cópia cifrada em lojas/backup/ e o secret da senha no GitHub.
- Google Play: faltam declaração de notícias e revistas (atrasada desde 27/8/2025), permissões de localização, conferir Android 16 (API 36) e o build AAB (só com ok). A publicação de 27/12 parou na declaração de saúde.
- Telas da loja: ajustar a captura de Esporte.
- Abertura: confirmar no Vivo MG 35.
- Lojas, pelo Washington no site: contratos, declaração de comerciante no Google (até fev/2027), questionários de privacidade.
- Fase 7: ligar Ad Manager, cadastrar iOS no AdMob, definir conta dona, ler números.
- Depois da abertura: vídeos, favoritos, teste interno, publicação.
- Alerta "sessão da Câmara começando": fica para a fase de notificações.
- Fonte do podcast e canal do YouTube. Deputados: fotos e lista pendentes.
- Moviecom: Washington aprova o texto do e-mail semanal antes do primeiro envio.
- Sesc: o site bloqueia leitura vinda do Cloudflare.

## Onde abrir mais
- app-an/PLANO.md
- app-an/RECEITA-DOS-APPS.md
- app-an/RECEITA-PUBLICAR-NAS-LOJAS.md
- app-an/RELATORIO-ANDROID.md
- app-an/RELATORIO-AVISO-ABRE-MATERIA.md
- lojas/PASSO-A-PASSO-LOJAS.md
- lojas/estado/ultima-montagem.json
- CONEXOES.md
