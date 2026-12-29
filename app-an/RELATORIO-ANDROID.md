# Relatório cirúrgico: Araraquara News no Android (Google Play)

Gerado em 29/12/2026, manhã. Use este arquivo como ponto de partida na aba nova "App nas lojas (Android)". Não há nada a criar: é uma atualização do app Araraquara News que já existe.

## 1. O que já está pronto (verificado)
- Projeto Expo: `app-an/` (app.json: version 71.0.1; versionCode 2 no arquivo, o EAS incrementa sozinho no build).
- Pacote Android: `br.com.app.gpu1790768.gpua94bcb5dbc4a88328419089403ed4821`. Conta Play: "WL Andrade ME". App já criado no Play Console.
- Telas e textos: `lojas/ficha/telas/tela1.png` a `tela8.png`; ícone 512: `lojas/ficha/play/icone-512.png`; faixa 1024 x 500: `lojas/ficha/play/faixa-1024x500.png`; textos: `lojas/ficha/textos.json`.
- Chave de envio: redefinição pedida em 25/12/2026. Válida a partir de 27/12/2026, 11h25 (Brasília). Certificado público em `lojas/ficha/play/upload_certificate.pem` (robô `app-an-certificado-play.yml`, verde em 25/12).
- Chave guardada só no Cloudflare: KV `segredos-robo`, chave `keystore-an`. Não fica no GitHub. Hoje existe uma cópia só.
- Credencial de serviço Google Play: secret `PLAY_SERVICE_ACCOUNT_JSON` (GitHub).
- Publicador: `lojas/play_publicar.py`, workflow `app-an-play.yml`.

## 2. Estado da última tentativa (27/12/2026, 11h35 Brasília)
Run 52123750949 de `app-an-play`: falhou no fim.
- Passou: ficha pt-BR, imagens, envio do AAB (50.761.768 bytes, versionCode 3), faixa de produção.
- Parou no commit: HTTP 403, "You must complete the health declaration." (declaração de saúde do app não preenchida no Play Console).
- A edição 17828676975020639182 ficou sem publicar (rascunho).
- Tentativa de 25/12 (00:42 UTC) falhou antes, por chave de envio errada. Chave nova já aceita.

## 3. O que trava agora
1. **Declaração de saúde no Play Console** (exige login do Washington, o agente não entra na conta dele). Caminho: Play Console do app Araraquara News > Política do app > Declaração de saúde. Responder conforme a tela (app de notícias e cultura, sem função de saúde) e enviar. Confirmar na tela as demais pendências de "Política do app" (classificação, segurança dos dados), que aparecem na mesma lista (confirmar).
2. **O AAB não está mais no registro.** `lojas/estado/ultima-montagem.json` agora aponta para o build iOS 71.0.1 (1c329606). O `app-an-play` baixa o arquivo desse registro, então vai falhar se rodar agora. Precisa de um build Android novo.
3. **Build Android: gasta crédito do Expo, precisa do "sim" do Washington.** Comando, depois do sim: `gh api -X POST repos/portalafricas-jpg/automacao-africas/actions/workflows/app-an-montar.yml/dispatches -f ref=main -f inputs[plataforma]=android -f inputs[perfil]=producao` (se o formato dos inputs não aceitar, usar `-F` com os campos `plataforma=android` e `perfil=producao`). Conferir o log até "FINISHED" e o registro em `lojas/estado/ultima-montagem.json` com plataforma ANDROID.

## 4. Sequência para terminar (na ordem)
1. Washington: completar a declaração de saúde (item 3.1). Sem isso a publicação não sai.
2. Com o "sim" dele: montar o AAB Android (item 3.3). Esperar FINISHED.
3. Conferir `ultima-montagem.json`: plataforma ANDROID e versão 71.0.1.
4. Disparar a publicação: `gh api -X POST repos/portalafricas-jpg/automacao-africas/actions/workflows/app-an-play.yml/dispatches -f ref=main`. Ler o log: `gh run view <id> -R portalafricas-jpg/automacao-africas --log`. Sucesso = linha "PUBLICADO NA GOOGLE PLAY".
5. Se der 403 de novo: o texto do erro diz o que falta. Corrigir só esse ponto.
6. Resultado vai para o painel do Áfricas (sem aviso no celular).

## 5. Pendências antes de publicar
- [29/12] Texto cortado na abertura: CORRIGIDO e VALIDADO pelo Washington na prévia web (https://app-araraquara.africasplay.workers.dev?abertura). Fotos de boas-vindas em 50% da tela e de urgente, Jogo da Ferroviária e Agenda Cultural em 40%, para o último item caber sem ser cortado (commits 0ff966a84 e ad421a77e). Falta confirmar no aparelho Android real (Vivo MG 35) antes da próxima montagem.
- Cópia da chave: guardar cópia cifrada em `lojas/backup/` e o secret da senha no GitHub (não feito). Sem a chave, a redefinição leva dias.
- Testar o APK/AAB em aparelho real antes de liberar, para não repetir o texto cortado.

## 6. Regras de trabalho (valem nesta aba)
- Resultado, não narração. Fazer, testar, entregar. Perguntar só o que depende do Washington.
- Gasto: montar build e disparar robô só com o "sim" dele. Ler log com `--log`, sem baixar arquivos grandes.
- Nunca ler nem imprimir secrets, chaves ou senhas. Nunca pedir chave a ele.
- Não mexer no app do Áfricas nesta aba (pacote gpu2633271..., pedido de redefinição separado, com o suporte do Google).
- Alterações de robô: mudar só o ponto necessário, sem refazer.
- Repositório público: sem chave, senha, e-mail pessoal, telefone ou conversa.

## 7. Arquivos de referência
- `app-an/RECEITA-PUBLICAR-NAS-LOJAS.md`, seção 9 (Android), seção 14 (erros) e seção 15 (chaves).
- `lojas/PASSO-A-PASSO-LOJAS.md`, seção Android.
- `temas/app-araraquara-news.md`.
- `lojas/play_publicar.py`, `.github/workflows/app-an-play.yml`, `app-an-montar.yml`, `app-an-certificado-play.yml`.

## 8. Passos exatos para a aba nova (ordem, com quem faz)
Regra desta aba: o Claude faz o que é dele (abrir a página, ler, preencher, conferir); o Washington só troca de aba quando o Claude pedir e aperta "sim" no que for enviar. Nada de página aberta sem o Washington estar na aba certa, para não gastar crédito à toa.

Estado observado em 29/12/2026, 9h20 (Brasília): Play Console aberto e logado na conta "WL Andrade ME" (portalafricas@gmail.com). Na página inicial há duas pendências extras que não bloqueiam a publicação do Araraquara News: "Declare seu status de comerciante" (prazo fevereiro de 2027) e "Tarefas da política" (4 apps).

Passo A: Claude abre o app Araraquara News no Play Console (ícone "a" da barra da esquerda, ou o caminho do app). Lê a lista de tarefas de "Política do app".
Passo B: Claude abre "Declaração de saúde" dentro de "Política do app". Lê as perguntas da tela e copia o texto exato de cada uma.
Passo C: Claude responde: app de notícias e cultura, sem função de saúde, sem recurso médico. Confere a tela antes de enviar.
Passo D: Washington diz "sim" para enviar a declaração. Claude envia e confere que a tarefa ficou concluída.
Passo E: Washington diz "sim" para montar o AAB Android (gasta crédito do Expo). Claude dispara `app-an-montar.yml` com plataforma android e perfil producao, e lê o log até FINISHED.
Passo F: Claude confere `lojas/estado/ultima-montagem.json` (plataforma ANDROID, versão 71.0.1).
Passo G: Claude dispara `app-an-play.yml` e lê o log. Se sair "PUBLICADO NA GOOGLE PLAY", entrega. Se sair outro erro 403, corrige só esse ponto.
Passo H: Claude manda o resultado ao painel do Áfricas e atualiza `temas/app-araraquara-news.md`.
