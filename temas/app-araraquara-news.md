# Aplicativo Araraquara News
Atualizado em 28/12/2026

## Como está hoje
- App em Expo na pasta app-an/. Prévia web: https://app-araraquara.africasplay.workers.dev (com ?abertura, mostra a abertura de novo).
- Fases 1 a 5 fechadas. O ônibus saiu do Araraquara News e vai para o app Bus.
- Fase 6 (build, lojas, teste) em andamento. Fase 7 (publicidade e números) não começou.
- Android: APK de teste 2 (versionCode 2). O aviso de teste chegou ao celular do Washington.
- Android de produção: chave própria, local (eas.json, credentialsSource "local"). A chave fica só no Cloudflare (KV segredos-robo). Redefinição pedida na Google Play em 25/12; chave nova vale a partir de 27/12, 11h25 (Brasília). Ainda não há versão publicada no Google Play.
- iOS: 71.0.0 (build 2) aparece como "no ar" desde 24/12 no tema. A receita de 25/12 diz "enviada, aguardando análise". Confirmar na App Store Connect.
- Push no iPhone NÃO validado. Em 26/12 o Expo recusou o envio ("Could not find APNs credentials"). Sem chave APNs, o aviso não chega ao iPhone.
- Ficha da App Store (lida em 25/12): textos principais preenchidos. Subtítulo vazio. Novidades é o texto curto antigo. Há 5 capturas novas do iPhone 6.7 em lojas/ficha/telas, ainda não enviadas.
- [29/12] Abertura: fotos de boas-vindas em 50% e urgente, Ferroviária e Agenda em 40%; validado pelo Washington na prévia web. Falta confirmar no Vivo MG 35.
- Home por assuntos em blocos cinza, título branco com risco vermelho. Destaque só com nota 5 ou mais e fora de rotina.
- Matéria com foto de ponta a ponta, áudio e "Mais de {assunto}". Avisos de notícias funcionando.
- Matérias que saíram do site somem do app, dentro da janela do RSS. Araraquara Agora saiu da semana (26/12).
- Ícone: versão preta sem o endereço (app-an/assets/icon.png).
- Telas para a loja: robôs geram as telas em app-an/lojas/telas-home e telas-categorias. Esporte ainda em ajuste.

## Como se faz
Arquivos:
- app-an/PLANO.md (fases), RECEITA-DOS-APPS.md (ler antes de qualquer aba de app), RECEITA-PUBLICAR-NAS-LOJAS.md (publicação, chaves, conferência)
- app-an/App.js (telas e Home), marca.js (roupa do Araraquara News), servidor/worker.js (servidor Cloudflare), servidor/montar_filmes.py
- app-an/lojas/capturar_home.mjs e capturar_categorias.mjs (telas da loja)
- app-an/app.json (projectId EAS), app-an/eas.json (perfis 'teste' e 'producao')
- lojas/chaveiro_an.py (cria a chave Android, só se não existir)
- lojas/ler_apple.py, ler_capacidades_apple.py, atualizar_textos_apple.py, push_ultima_noticia.py, criar_versao_apple.py (cria a 71.0.1 sem build)
- lojas/ficha/play/upload_certificate.pem (certificado público da chave de envio)

Robôs (.github/workflows):
- app-an-previa.yml: prévia a cada envio em app-an/.
- app-an-montar.yml (build de teste ou produção), app-an-erro-build.yml (só leitura), app-an-certificado.yml, app-an-revogar.yml.
- app-an-certificado-play.yml: exporta o certificado público da chave Android.
- app-an-ler-apple.yml e app-an-ler-capacidades.yml: só leitura.
- app-an-textos-apple.yml: grava subtítulo e Novidades. Em 25/12 só Novidades foi enviada, sem conferência.
- app-an-versao-apple.yml: cria a 71.0.1 na App Store pela API. Sem execução registrada.
- app-an-play.yml: envia AAB e ficha à Google Play. Agendado para 27/12, 11h35.
- app-an-push-ultima.yml: aviso manual com a última notícia (previsão do tempo só se marcar).
- app-an-lojas-telas.yml (manual; campo "so" aceita uma aba).
- app-an-versao.yml, app-an-ficha.yml, app-an-enviar.yml: sem execução registrada.
- Outros: app-an-audios, app-an-politicos, app-an-aviso-teste, app-an-firebase, app-an-firebase-link, vigia-alertas (silencioso), admob-link, admob-codigo, araraquara.yml.

Rotas: /api/home, /api/avisos, /api/filmes (com ?novo=1 relê na hora).
Cron: leitura do Moviecom às 6h; avisos a cada 10 min.

## Regras e decisões do Washington (com a data)
- [28/12] Abertura e feed: o servidor refaz a cópia da Home a cada 1 minuto (cache do Cloudflare, sem gastar o KV). O app mostra o guardado e, se tiver mais de 30 segundos, atualiza por trás. Aba Cidade vira Cotidiano, seguindo a categoria cotidiano do site.
- [28/12] Alertas por categoria: quem escolhe Esporte recebe alerta de esporte; quem escolhe Cultura, de cultura. Agendas e pré-jogos disparam para a categoria certa.
- [28/12] Alerta de jogo: só ao começar ou pouco antes, e só de jogos que a gente transmite ou futebol principal. Pós-jogo NÃO manda alerta.
- [28/12] Alerta por categoria ainda não existe no app (hoje só aviso manual).
- [26/12] Matéria e pauta nunca entram sem foto. Se o RSS não traz, usa a og:image.
- [26/12] Favoritos e Monte seu app sem ônibus.
- [26/12] Nada é dado como enviado sem ler de volta na loja. Push só é "entregue" com recibo "ok". Teste de push só para o celular do Washington.
- [25/12] OTA só para JavaScript, telas e API. Mudança nativa exige build e loja. Ainda não ativada.
- [25/12] Nada vai para análise sem o Washington ver cada campo. Versão 71.0.1 fica para depois, uma etapa por vez.
- [25/12] Notificações só por Expo com Firebase. OneSignal não se usa.
- [24/12] iOS declara que não usa criptografia própria.
- [18/12] Joinha retirado; fica "Ler depois". Transporte vai para o app Bus. AdMob só leitura até a fase 7.
- [17/12] Educação não vira assunto. Nunca sair do app, salvo compra ou reserva. Nunca a pergunta do sistema direto; antes, cartão nosso. Localização tirada.
- [16/12] Uma fase por vez. Abertura sem pedido de permissão. Mínimo de 4 assuntos, sem máximo.
- Sempre: ícones de traço numa cor só. Sem emoji, sem "Bom dia", sem cara de "feito por IA". Fotos só da biblioteca ou dele.

## Falta
- [29/12] Toque no aviso não abria a matéria (abria a última tela usada). Corrigido no App.js: o app guarda o toque (também com o app fechado), espera abrir, procura a matéria e, se ela ainda não está na lista, baixa a lista nova uma vez e abre. Teste da montagem web ok. Relatório em app-an/RELATORIO-AVISO-ABRE-MATERIA.md; lição gravada na receita dos apps. Falta: subir versão (71.0.2, versionCode e build acima dos publicados) e enviar às lojas, só com o ok do Washington.
- [28/12] Com o build no ar e ok do Washington: ver na loja e no app se a Home abre com notícia, se Cotidiano está certa e se Cultura atualiza.
- [28/12] Antes da próxima subida: programar alerta por categoria (esporte e cultura), com agendas, pré-jogos e aviso de jogo. Falta segmentação no Expo e chave APNs.
- Push no iPhone: criar chave APNs na conta Apple e ligar ao Expo. Exige login e ok do Washington.
- Confirmar o status da 71.0.0 na App Store Connect.
- Google Play: declaração de saúde feita e validada pelo Washington em 29/12 ("Meu app não tem recursos de saúde"; gravada e conferida). Faltam: declaração de notícias e revistas (atrasada desde 27/8/2025), permissões de localização, conferir Android 16 (API 36) e o build AAB (só com ok).
- Risco da chave Android: só uma cópia (Cloudflare). Falta cópia cifrada em lojas/backup/ e o secret da senha no GitHub.
- Versão 71.0.1 (subtítulo, Novidades, capturas): só com ok do Washington sobre cada campo.
- Telas da loja: ajustar a captura de Esporte.
- Abertura: validada na prévia pelo Washington (29/12); falta só confirmar no Vivo MG 35.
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
- app-an/lojas/capturar_categorias.mjs
- bus/RELATORIO-ONIBUS.md
- CONEXOES.md
- lojas/estado/ultima-montagem.json
- anuncios/estado/admob.json

## Build iOS 71.0.1 travado no certificado (28/12/2026)
- Telas: 5 telas novas COMPLETE nos tamanhos 6,7, 6,5, 5,5 e iPad 13 e 12,9 (lidas na loja). A versão 71.0.1 continua em preparação.
- Build: o `app-an-montar.yml` (ios, producao) cria um certificado de distribuição novo a cada execução (`lojas/credenciais_ios.py`). A chave privada desse certificado só existe na pasta temporária da execução e não é guardada em lugar nenhum (nem no repositório, nem no Expo, nem nos segredos: o proxy não deixa listar os nomes dos segredos, e os valores nunca são lidos).
- Por isso o build do dia 25 funcionou (certificado criado naquela execução), e os seguintes travam com 409: a conta Apple já tem o certificado de distribuição do limite.
- Tentativas: (1) build com versão 71.0.0 por engano (corrigido para 71.0.1 no app.json); (2) assinatura remota do Expo (`credentialsSource: remote`): travou, o Expo não tem credencial iOS guardada; revertido.
- Caminho para destravar: revogar um certificado de distribuição antigo na conta Apple (só com o "sim" do Washington), rodar o build, e guardar a chave do certificado novo como segredo do GitHub, para os próximos builds reusarem o mesmo certificado em vez de criar outro.
- Consulta de leitura ao Expo: `app-an-ver-credenciais.yml` (já no repositório; o campo `iosAppCredentials` do projeto mostra se há credencial iOS guardada).

## Estado e erros de 28/12/2026 (resumo; detalhe em app-an/RECEITA-PUBLICAR-NAS-LOJAS.md, seção 16)
- 71.0.1 (build 5f8aff70) enviada para análise da Apple às 19h56. Aguardando a revisão.
- Erros: versão errada no app.json; certificado iOS novo a cada build (limite da Apple, 409); envio mandou a versão errada (corrigido: VERSAO nos workflows); build em processamento não aceita anexo.
- Pendente: guardar a chave do certificado como segredo do GitHub (não dá daqui, pelo proxy); chave do Android.
