# Aplicativo Araraquara News
Atualizado em 01/01/2027

## Como está hoje
- App em Expo na pasta app-an/. Prévia web: https://app-araraquara.africasplay.workers.dev (com ?abertura, mostra a abertura de novo).
- Fases 1 a 5 fechadas. O ônibus saiu do app e vai para o app Bus. Fase 6 em andamento. Fase 7 (publicidade e números) não começou.
- iOS: 71.0.0 (build 2) no ar. A 71.0.1 (build 5f8aff70) foi enviada à Apple em 28/12 e aguarda revisão.
- Telas iOS: cinco tamanhos, todas COMPLETE.
- Certificado iOS de distribuição: um ativo, vence em 28/12/2027. Dois foram revogados em 28/12, com ok do Washington.
- Push no iPhone NÃO validado. Sem chave APNs, o aviso não chega (o Expo recusou o envio em 26/12).
- Android: publicado na Google Play. Versão 5 em produção, em revisão (29/12). Próximo versionCode: 6 (app.json).
- Android de produção: chave própria e local (eas.json, credentialsSource "local"). A chave fica só no Cloudflare (KV segredos-robo). Vale desde 27/12.
- Android 16: targetSdk 36 e compileSdk 37 em app-an/app.json.
- Permissões de localização bloqueadas no código. O aviso no console só some com build novo.
- Abertura: fotos de boas-vindas em 50%; urgente, Ferroviária e Agenda em 40%. Validada pelo Washington na prévia web (29/12).
- Urgente no topo, padrão aprovado em 30/12 (PADRAO-URGENTE.md): 0 a 3 horas, cartão grande vermelho; 3 a 5 horas, compacto cinza; depois sai. Ícone de linha, sem emoji.
- Toque no aviso abre a matéria, também com o app fechado. Se a matéria não estiver na lista, abre o link do site. O aviso de Urgente leva a foto da matéria.
- Matéria: foto de ponta a ponta, áudio, "Mais de {assunto}", vídeo do YouTube quando o trailer vem solto no texto, e linha de autor com foto e data curta.
- Autor por categoria: Cotidiano, Thays; Esporte e Policial, Washington Andrade; Cultura, Larissa; Política, Maria José. Só o nome.
- Home por assuntos em blocos cinza, com uma categoria grande e três pequenas. Últimas notícias com até 15 matérias no fim. Destaque só com nota 5 ou mais e fora de rotina. Aba Cidade virou Cotidiano. O servidor refaz a Home a cada 1 minuto.
- Anúncio do cliente ocupa a largura do cartão e mede a imagem real (sem corte).
- Fale conosco no app (contatos, site, termos). Contato e site também na ficha da Play.
- Matérias que saíram do site somem do app, dentro da janela do RSS. Araraquara Agora saiu da semana (26/12).
- Ícone do app: app-an/assets/icon.png (versão preta, sem o endereço). Ícone de notificação: app-an/assets/notif-icon.png (logo branca).

## Como se faz
Arquivos:
- app-an/PLANO.md (fases), RECEITA-DOS-APPS.md (ler antes de qualquer aba de app), RECEITA-PUBLICAR-NAS-LOJAS.md, RELATORIO-ANDROID.md, RELATORIO-AVISO-ABRE-MATERIA.md, PADRAO-URGENTE.md
- lojas/PASSO-A-PASSO-LOJAS.md (roteiro de publicação)
- app-an/App.js (telas e Home), marca.js (roupa do Araraquara News), servidor/worker.js (servidor Cloudflare)
- app-an/assets/autores/ (fotos da linha de autor)
- app-an/app.json (projectId EAS, version, versionCode, ícone de notificação), app-an/eas.json (perfis 'teste' e 'producao')
- lojas/play_publicar.py (ficha da Play, contato da loja)
- lojas/chaveiro_an.py (cria a chave Android, só se não existir)

Robôs (.github/workflows), com o nome exato:
- app-an-previa.yml: prévia a cada envio em app-an/.
- app-an-montar.yml (build de teste ou produção). Para iOS de produção, confira antes o `version` em app-an/app.json.
- app-an-play.yml: publica na Google Play. Só com ok do Washington e leitura de volta.
- play-telas.yml: envia só as capturas da Play (proporção máxima 2:1). Não publica nada.
- app-an-enviar-71-0-1.yml e app-an-versao-apple.yml: já executados.
- app-an-ver-versoes, app-an-ver-credenciais, app-an-ler-apple, app-an-ler-capacidades, app-an-erro-build: só leitura.
- app-an-telas-71.yml e ler-telas-71.yml: telas da App Store.
- app-an-revogar-certificado, app-an-cancelar-envio, app-an-reverter-builds: ações na Apple, só com ok do Washington.
- app-an-textos-apple.yml (subtítulo e Novidades).
- app-an-certificado-play.yml.
- app-an-push-ultima.yml: aviso manual com a última notícia.
- Outros: app-an-audios, app-an-politicos, app-an-aviso-teste, app-an-firebase, vigia-alertas, admob-link, admob-codigo, araraquara.yml.

Rotas: /api/home, /api/avisos, /api/filmes (com ?novo=1 relê na hora). Cron: Moviecom às 6h; avisos a cada 10 min.

Antes de montar: corrigir o código, testar a abertura num celular real e conferir a ficha da loja. Conferir `version` no app.json. Anexar build só depois de VALID.

## Regras e decisões do Washington (com a data)
- [30/12] Padrão do Urgente aprovado: cartão grande, depois compacto, depois sai. Ícone de linha, sem emoji. Serve de modelo para o Áfricas.
- [30/12] Toque no aviso de urgente abre a matéria; sem ela na lista, abre o link do site.
- [30/12] Áfricas é adaptação do Araraquara News: mesma receita e mesmo código, só trocando RSS, fotos, textos, cor, logo e passos extras.
- [29/12] Declaração de saúde da Google Play: "Meu app não tem recursos de saúde".
- [28/12] Alertas por categoria: quem escolhe Esporte recebe alerta de esporte; quem escolhe Cultura, de cultura.
- [28/12] Alerta de jogo só ao começar ou pouco antes, e só de jogos que a gente transmite ou futebol principal. Pós-jogo NÃO manda alerta.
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
- [30/12] Subir a 71.0.2 com o toque no aviso corrigido. O versionCode 6 já está no app.json (o 5 já foi usado na Play); o build iOS também precisa ficar acima dos publicados. Enviar às lojas só com ok do Washington.
- [29/12] Conferir no Play Console se o aviso de política (Android 16) sumiu.
- Testar a abertura no celular Vivo MG 35.
- Chave Android: só uma cópia (Cloudflare). Falta cópia cifrada em lojas/backup/ e o segredo da senha no GitHub.
- Google Play: falta declaração de notícias e revistas (atrasada desde 27/8/2025). Ajustar a captura de Esporte nas telas da loja.
- Chave do certificado iOS: guardar como segredo do GitHub. Sem isso, o próximo build pode criar certificado novo e dar 409.
- Push no iPhone: criar chave APNs na conta Apple e ligar ao Expo. Exige login e ok do Washington.
- Antes da próxima subida: alerta por categoria, com agendas, pré-jogos e aviso de jogo. Falta segmentação no Expo e chave APNs. Hoje existe só aviso manual.
- Com o build iOS no ar: ver se a Home abre com notícia, se Cotidiano está certa e se Cultura atualiza.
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
- app-an/PADRAO-URGENTE.md
- lojas/PASSO-A-PASSO-LOJAS.md
- lojas/RELATORIO-LOJAS-LICOES.md
- lojas/estado/ultima-montagem.json
- CONEXOES.md
- Vídeo pedido para subir no topo (regra do Washington, 01/01/2027): fica somente até 3h da manhã do dia seguinte (Brasília). Depois volta às regras já criadas para vídeos do topo. Campo `ate` em `app-an/public/conteudo.json` (UTC; 3h da manhã de Brasília = 06h UTC); o worker zera o vídeo depois desse horário. Não fixar (sem `fixo`).
- Nacional ou internacional (regra do Washington, 02/01/2027, corrigida): decidido na hora de reescrever, pelo enfoque do texto, não pelo lugar do fato. Se o texto tem orientação internacional, vai para internacional (app: Brasil e Mundo; site: segue em Cotidiano). Se o fato é no exterior mas o impacto é brasileiro (ex.: viagem internacional mais cara), é nacional. Exemplos: ataque em Israel = internacional; Paris pega fogo = internacional; viagem internacional mais cara = nacional. Hoje a marcação é manual (app-an/public/conteudo.json, campo internacional); a automática ainda não está pronta.
