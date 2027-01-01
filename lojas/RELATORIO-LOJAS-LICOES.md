# Relatório de lojas: dificuldades, ajustes e acertos (Android e Apple)

Vale para o Araraquara News, o Áfricas, o Hora Bus e qualquer app novo. Leia esta página antes de começar qualquer publicação. A cada etapa concluída, registre aqui as dificuldades, os ajustes e os acertos, no bloco do app (seção 2 ou 3). Atualizado em 29/12/2026.

## 1. Situação do Araraquara News em 29/12/2026

- Android: publicado. Versão 5 em produção na Google Play, em revisão. Execução: https://github.com/portalafricas-jpg/automacao-africas/actions/runs/52627580112
- Build que gerou o pacote: cbf3ffb7-827f-4597-9bf8-042c938e65f0 (FINISHED, versão 71.0.1). O build anterior c7d6aaa2 falhou por compileSdk 36; corrigido para compileSdk 37 e targetSdk 36 em `app-an/app.json`.
- Pendente: conferir no Play Console se o aviso de política (Android 16) sumiu; testar a abertura no Vivo MG 35; guardar a cópia da chave de assinatura Android.

## 2. Android (Google Play): registro por etapa

### Etapa A. Ler as tarefas da política (Play Console)
- Acerto: a lista de tarefas foi lida na página de status da política antes de preencher qualquer coisa.

### Etapa B e C. Declaração de apps de saúde
- Dificuldade: o primeiro "Salvar" não gravou. Ao reabrir, todas as opções estavam desmarcadas.
- Ajuste: marcar de novo "Meu app não tem recursos de saúde", clicar em Avançar e depois em Salvar. Depois, recarregar a página e conferir que a marcação permaneceu.
- Acerto: validada pelo Washington em 29/12. A pendência caiu de 3 para 2.

### Etapa D. Declaração de apps de notícias e revistas
- Dificuldade: um comando de digitação rodou sem campo com foco, depois que a página rolou. Ele trocou a categoria "Comercial / particular" por "Comunitário / sem fins lucrativos".
- Ajuste: clicar de novo em "Comercial / particular" e conferir pela leitura da página (checked = true). Também conferir o agregador "Sim" pela leitura.
- Dificuldade: com o agregador em "Sim", a página esconde as perguntas de tópicos e de canal do YouTube. Elas só aparecem com "Não".
- Decisão do Washington: manter "Sim". Por isso tópicos e canal do YouTube não foram preenchidos.
- Acertos: contato no site `https://www.araraquaranews.com.br`; resposta "Você não precisa divulgar nenhuma credencial"; salva. Falta o ok do Washington para marcar como validada.

### Etapa E. Permissões de localização ("Precisa de atenção")
- Dificuldade: o app não usa localização em nenhum código, mas a permissão vinha de uma dependência.
- Ajuste: `android.blockedPermissions` no `app.json` com ACCESS_FINE_LOCATION, ACCESS_COARSE_LOCATION e ACCESS_BACKGROUND_LOCATION. Vale só com build novo.
- Acerto: alteração feita e enviada ao repositório, sem build.

### Etapa F. Build Android (AAB)
- Dificuldade: a montagem foi autorizada antes de corrigir o código. Saiu com o texto cortado na abertura e gastou crédito do Expo.
- Lição: antes de autorizar o build, perguntar se a correção de código já foi feita. Se não foi, corrigir e só depois montar.
- Acerto: o build terminou com status FINISHED em 29/12, na versão 71.0.1.

### Imagens da loja (Android)
- Dificuldade: as telas da Apple (1290 × 2796) têm proporção de 2,17:1. A Google Play aceita no máximo 2:1, então as telas seriam recusadas.
- Ajuste: redimensionar para 1080 × 1920, sem cortar nada, com faixa de fundo na cor vermelha da borda (#C62828). Feito para as 8 telas em `lojas/ficha/play-telas/`.
- Acerto: ícone 512 × 512 e imagem de destaque 1024 × 500 já existem em `lojas/ficha/play/`.
- Pendente (tablet, opcional): `lojas/ficha/telasipad/` tem 2048 × 2732, que a Google Play aceita pela proporção. Mas são telas de celular centralizadas, não capturas reais de tablet. O Washington confere antes de subir.

## 3. Apple (App Store): registro de lições

Detalhes completos em `app-an/RECEITA-PUBLICAR-NAS-LOJAS.md`, seções 11, 16, 17, 22 e 24. Resumo:

- Secret da Apple quebrado (erro pkcs8): refazer o secret com o arquivo .p8 inteiro.
- "Novidades desta versão" obrigatório (erro 409): `enviar_apple.py` preenche em pt-BR quando está vazio.
- Game Center marcado sem recurso no build (erro 409): desmarcar na versão.
- Assinatura remota do Expo não funcionou: voltou para local.
- Certificado de distribuição criado a cada build: a conta tem limite e, ao estourar, o build dá 409. Pendente: guardar o certificado como segredo e reutilizar.
- Versão fixa errada no envio: `enviar_apple.py` mandou a 71.0.0 para análise. Correção: a versão vem de VERSAO nos workflows, o envio só pega build com a mesma versão e recusa se a versão não estiver em PREPARE_FOR_SUBMISSION.
- Build recém-enviado não aceita anexo (409): esperar o build ficar VALID (o script espera até cerca de 25 minutos).
- Subtítulo, Novidades e capturas não mudam em uma versão que já está no ar: é preciso uma versão nova. Planejar a versão nova antes de publicar a primeira.
- Telas de iPad: geradas por centralização de telas de celular em fundo. Não são capturas reais. Confirmar com o Washington antes de subir.
- Dizer "enviado" sem ler de volta na loja foi falha. Regra: ler a loja antes de responder.

## 4. Erros de processo (valem para qualquer app)

- Digitação sem campo com foco: nunca digitar depois de rolar a página sem clicar antes no campo. Depois de cada marcação, ler o estado da página.
- Pergunta de método não é aprovação de execução: "montar o build agora?" precisa de um sim para a execução, e a sequência precisa estar certa antes (código corrigido primeiro).
- Respostas de voz: o que foi dito por voz e não confirmado no texto não é aprovação. Antes de gastar crédito, repetir a ação exata e esperar o sim.
- Cópia da chave de assinatura Android: guardar logo na criação. Sem ela, a redefinição levou dias.
- Registrar dor no momento em que ela aparece, e não só no fim.

## 5. Checklist para o próximo app (Áfricas, Hora Bus, novos)

1. Ler este relatório e a seção do app na `RECEITA-PUBLICAR-NAS-LOJAS.md`.
2. Confirmar o package, a versão e o perfil de build no `app.json` e no `eas.json`.
3. Corrigir o código e testar a abertura num aparelho real antes de qualquer build.
4. Conferir a ficha da loja (textos e imagens) com o Washington na tela. Não precisa de build.
5. Conferir a proporção das imagens: Google Play no máximo 2:1; Apple nos tamanhos da lista.
6. Permissões que o app não usa: bloquear no código (`blockedPermissions` no Android; Info.plist no iOS).
7. Declarações (saúde, notícias, dados): registrar a resposta exata dada, para repetir no app novo.
8. Depois de cada envio, ler de volta na loja antes de dizer que foi enviado.
9. Chave de assinatura: cópia guardada em lugar seguro na criação.
10. Build uma vez só, com sim do Washington, depois de tudo conferido.

## 6. Modelo de registro por etapa

Copie este bloco para a seção do app a cada etapa concluída:

```
### Etapa (nome) — data
- Dificuldade:
- Ajuste:
- Acerto:
- Validada pelo Washington: sim/não
```

## 7. Arquivos de referência

- `app-an/RELATORIO-ANDROID.md`: relatório de passos do Android (seção 8).
- `app-an/RECEITA-PUBLICAR-NAS-LOJAS.md`: receita completa, com Android e Apple.
- `lojas/PASSO-A-PASSO-LOJAS.md`: roteiro da Apple.
- `temas/app-araraquara-news.md`: tema com o estado atual de cada item.

## 8. Telas da ficha do Araraquara News na Google Play (29/12/2026)

- Origem: 12 telas da Apple enviadas pelo Washington (5 de iPhone, 7 de iPad). Adaptadas: celular 1080 × 1920 (com faixa preta acima e abaixo, sem cortar), tablet 2048 × 2732 (já cabia). Duplicatas de tablet removidas (4 e 5, 6 e 7 eram iguais).
- Arquivos: `lojas/ficha/android-do-modelo/celular/` e `lojas/ficha/android-do-modelo/tablet/`.
- Envio: workflow `play-telas.yml` (script `lojas/play_telas.py`). Troca só as capturas da ficha pt-BR. Não mexe em versão, faixa nem build, e não publica nada.
- Resultado: executado com sucesso, 5 de celular e 5 de tablet.
- Para o Áfricas: usar o mesmo workflow, trocando o pacote (PKG) e a pasta de telas. Não usar `play_publicar.py` para só trocar telas, porque ele publica o build na produção.

## Lição: toque no aviso tem de abrir a matéria (29/12/2026, Araraquara News)
Todo app novo (Áfricas, Hora Bus e os próximos) já nasce com isto, para não repetir o erro:
- Ler o aviso que abriu o app fechado (`Notifications.getLastNotificationResponseAsync()`), além de escutar os toques com o app aberto.
- Guardar o toque como pedido pendente e só abrir a tela quando o app estiver pronto (dados carregados e abertura vista).
- Procurar a matéria pelo id; se não estiver na lista do celular, baixar a lista nova uma vez antes de desistir.
- Testar no celular nos três jeitos: app fechado, em segundo plano e aberto.
- Detalhe: app-an/RELATORIO-AVISO-ABRE-MATERIA.md

## Avisos (push) e build — lição de 30/12/2026
- Antes de subir qualquer build, conferir o alerta no Android: o aviso chega, o toque abre a matéria certa (não a Home). Só depois, build.
- Teste de aviso só para o celular que o Washington confirmou (os 4 últimos caracteres). O script `lojas/aviso_teste.py` não manda para todos sem esse final.
- O aviso de urgente agora leva o link da matéria (servidor). Se a matéria não estiver na lista do app, o toque abre o link no navegador.
- Erro meu: afirmei que não existia envio de alerta sem procurar onde ele estava (`app-an/servidor/worker.js`, cron de 10 minutos, Expo). Antes de dizer que algo não existe, procurar no servidor e no app.
- Pendentes: autor errado no alerta do iPhone; dois alertas chegando juntos; chave APNs do iPhone.

## 30/12/2026 - Alerta não aparecia no Android: permissão de notificação desligada
- Sintoma: o Google confirmou a entrega ("Envio: ok", "Recibo: ok"), mas nada apareceu no celular.
- Causa: a notificação do app estava desativada nas Configurações do Android (Apps > app > Notificações).
- Correção obrigatória na próxima versão (Áfricas e Araraquara News): o app pede a permissão de notificação na primeira abertura, com aviso claro, e mostra um aviso se ela estiver desligada.
- Antes de publicar qualquer build: testar o alerta no celular, com a permissão ligada, e só então subir.
- Teste de alerta: só para o celular que o Washington confirmar (`lojas/aviso_teste.py` com `SUFIXO`).

## 30/12/2026 - Teste de Urgente com link errado (erro meu, três vezes)
- Erro: o teste mandava o link da matéria no lugar do código (id) que a lista do app usa. Por isso o app não achava a matéria e abria o site.
- Regra: o teste de abertura dentro do app tem que usar o id exatamente igual ao da lista (no RSS do site, o guid é igual ao link da matéria; conferir no noticias.xml antes de mandar).
- Matérias de falecimento (luto) não entram no Urgente, então não servem para o teste.
- Antes de mandar qualquer teste de toque: conferir no noticias.xml que a matéria está lá e que o guid bate com o link.

## Padrão do alerta de Urgente (validado em 30/12/2026, para os próximos apps)
- Aviso: título "Urgente" + título da matéria no corpo + foto da matéria (richContent image) + toque.
- Toque: o data leva o código da matéria (guid do noticias.xml, que é igual ao link) como `id`, mais o `link`. O app abre a matéria dentro do app; se não achar, abre o site.
- Teste: sempre com o código real da matéria, nunca só o link. Conferir o guid no noticias.xml antes.
- Ícone pequeno: silhueta branca da logo (fonte: `assets/adaptive-icon.png`, fundo vermelho), com `color` vermelha no plugin expo-notifications. Não usar logo-branco.png (é a do Áfricas).
- Mudança de ícone e de toque só aparece com APK novo instalado por cima.

## 01/01/2027 - Rodada agendada: montagem Android de produção (Araraquara News)
Pedido do Washington (30/12): montar a versão de loja e subir na Google Play só se o painel mostrar envio liberado.
- Etapa 1, conferência: ok. O ícone de notificação (`app-an/assets/notif-icon.png`) e a foto no alerta (`richContent` em `app-an/servidor/worker.js`) estão no main.
- Etapa 2, montagem Android de produção: ok. Terminou como FINISHED, arquivo .aab, código de versão 5. Arquivo: https://expo.dev/artifacts/eas/5ufsSrxaqyKUXprm0BLSDhwfL_FoJS_0SC090NBXERA.aab
- Dificuldade: a montagem aumentou o código de versão de 4 para 5 sozinha (`app-an/app.json` ainda diz 4). O número 5 já é o da versão que está em revisão desde 29/12. Ajuste: nenhum nesta rodada.
- Etapa 3, conferir liberação no painel da Play: não confirmada. Esta rodada não consegue abrir o painel da Play. A última leitura registrada (29/12) mostra a versão 5 em produção, em revisão do Google.
- Etapa 4, subir na produção: não feita. Motivos: (a) a liberação não foi confirmada; (b) o código 5 coincide com o da versão em revisão, e a Play costuma recusar código repetido; (c) a lição de 30/12 pede teste do alerta num celular Android antes de qualquer build, e esse teste não foi feito.
- Para destravar, o Washington decide: (1) se a versão 5 em revisão já foi aprovada ou rejeitada no painel da Play; (2) se pode subir o código 6 (ajuste em `app-an/app.json` e nova montagem); (3) se o teste do alerta no celular Android foi feito.
- Validada pelo Washington: não.

## 01/01/2027 - Segunda tentativa (rodada agendada, Araraquara News)
- Situação ao começar: a primeira rodada montou o arquivo de versão 5 (71.0.1) e não subiu na Google Play. Então a segunda tentativa seguiu os passos.
- Etapa 1, conferência: ok. O ícone de notificação e a foto no alerta estão no main.
- Etapa 2, nova montagem: não refeita. Já existe uma montagem pronta (FINISHED, arquivo .aab, código 5) em `lojas/estado/ultima-montagem.json`. Nova montagem geraria o código 6, que depende de decisão do Washington (ver abaixo). Crédito do Expo não gasto de novo.
- Etapa 3, conferir liberação no painel da Play: leitura feita com a consulta de listagem (`lojas-listar`, somente leitura). A faixa de produção mostra a versão 71.0.1, código 5, com status "completed". A consulta não mostra se o Google já aprovou essa versão. Então a liberação não ficou confirmada.
- Etapa 4, subir na Google Play: não feita. Motivos: (a) liberação não confirmada; (b) o código 5 já está na faixa de produção, e a Play recusa código repetido; (c) o teste do alerta no celular Android ainda não foi feito, e a lição de 30/12 pede esse teste antes de qualquer build.
- Para destravar, o Washington decide: (1) se a versão 5 já foi aprovada ou rejeitada pelo Google (no painel da Play, aba de versões); (2) se pode subir o código 6 (ajuste em `app-an/app.json` e nova montagem); (3) se o teste do alerta no celular Android foi feito.
- Validada pelo Washington: não.
