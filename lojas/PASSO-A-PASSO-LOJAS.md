# Roteiro para publicar nas lojas (faça na ordem)

Este roteiro é para o Claude seguir. Cada passo diz o comando exato, o que conferir e o que pedir ao Washington. Não pule passo. Se um passo der diferente do esperado, pare e leia a seção "Se falhar" do próprio passo.

Comando-base para rodar um workflow:
`gh api -X POST repos/portalafricas-jpg/automacao-africas/actions/workflows/NOME.yml/dispatches -f ref=main`
(com entradas, acrescentar `-f inputs[campo]=valor`)

Ver o resultado de uma execução:
`gh run list -R portalafricas-jpg/automacao-africas --workflow NOME.yml -L 1` e depois `gh run view ID -R portalafricas-jpg/automacao-africas --log`

Dados fixos do Araraquara News: App Store ID 6476938050, bundle br.com.araraquaranews.app, projeto Expo araraquara-news. Para o Áfricas, trocar esses dados antes de usar qualquer script.

---

## Passo 1. Ver o estado atual
1. Rode `app-an-ver-versoes.yml`.
2. Leia o log. Cada linha `VERSAO` mostra versão, estado e build.
3. Confira: a versão no ar é READY_FOR_SALE. A versão nova está em PREPARE_FOR_SUBMISSION (antes do envio) ou WAITING_FOR_REVIEW (depois).
4. Se aparecer um envio que você não esperava, vá ao Passo 7 antes de continuar.

## Passo 2. Conferir as telas
1. As telas ficam em `lojas/ficha/`: `telas` (iPhone 6,7), `telas65` (6,5), `telas55` (5,5), `telasipad` (iPad 13 e 12,9). Cada pasta tem tela1 a tela5.
2. Confira o tamanho: 1290×2796, 1284×2778, 1242×2208 e 2048×2732.
3. Se as telas são novas, rode `app-an-telas-71.yml`. Ele roda `lojas/telas_apple_71_0_1.py`.
4. Para mudar só alguns tamanhos, a variável `SO_TIPOS` no workflow decide. Hoje está `substituir_antigas` (só 5,5 e iPad 12,9). Para subir os quatro, apague essa variável.
5. Para outra versão, troque `VERSAO = "71.0.1"` no script.
6. Conferir: rode `ler-telas-71.yml`. Esperado: cinco COMPLETE em cada tamanho.

## Passo 3. Montar o build iOS
1. Abra `app-an/app.json`. Confira o campo `"version"`. Tem que ser a versão nova (ex.: 71.0.1). Se estiver errado, corrija, faça commit e push antes de montar.
2. Rode `app-an-montar.yml` com `plataforma=ios` e `perfil=producao`:
   `gh api -X POST repos/portalafricas-jpg/automacao-africas/actions/workflows/app-an-montar.yml/dispatches -f ref=main -f inputs[plataforma]=ios -f inputs[perfil]=producao`
3. Espere 10 a 20 minutos. Confira o resultado em `lojas/estado/ultima-montagem.json`: `"status": "FINISHED"` e `"versao"` igual à do app.json. Guarde o `"id"`.

**Se falhar com 409 no certificado** ("already have a current iOS Distribution certificate"):
- O robô cria um certificado novo a cada build, e a conta Apple tem limite.
- Peça ao Washington o sim para revogar o certificado mais antigo (Passo 6).
- Depois do sim, rode o Passo 6 e volte para o Passo 3.
- Isso ainda vai acontecer no próximo build. A solução definitiva está em "Pendências".

**Não faça:** não troque `credentialsSource` para `remote` no `eas.json`. Já testamos. O Expo não tem credencial iOS guardada, e falha.

## Passo 4. Subir o build e enviar para análise
Escolha uma opção:

**Opção A (sobe e envia de uma vez):** rode `app-an-enviar.yml` com `build_id=ID_DO_PASSO_3`.
`gh api -X POST repos/portalafricas-jpg/automacao-africas/actions/workflows/app-an-enviar.yml/dispatches -f ref=main -f inputs[build_id]=ID`

**Opção B (o build já está na App Store Connect):** rode `app-an-analise.yml`.

Antes de rodar qualquer uma das duas:
1. Confirme que `VERSAO` nos dois workflows é a versão que você quer enviar. Hoje é `71.0.1`. Se for outra versão, troque nos dois arquivos e faça commit antes.
2. Confirme que a versão está em PREPARE_FOR_SUBMISSION (Passo 1).
3. Peça o "sim" do Washington. Diga a versão, o build e que a versão no ar não muda.

O script só envia se: a versão existe, está em PREPARE_FOR_SUBMISSION, o build tem a mesma versão, e o build está VALID. Espera até 25 minutos pelo processamento.

**Se falhar com 409 em "pre-release build could not be added":** o build ainda está processando. Espere 5 minutos e rode a Opção B de novo.

**Se o log mostrar outra versão do que você esperava:** pare. Não rode de novo. Vá ao Passo 7.

## Passo 5. Conferir o envio
1. Rode `app-an-ver-versoes.yml`.
2. Esperado: a versão enviada aparece como WAITING_FOR_REVIEW, com o build certo.
3. Avise o Washington: "Versão X com build Y foi para análise."

## Passo 6. Revogar certificado iOS (só com o sim do Washington)
1. Rode `app-an-revogar-certificado.yml`. Ele revoga o que vence primeiro e mostra os que sobram no log.
2. Confira o log: a linha `revogado ID status 204` é sucesso.
3. Volte ao Passo 3.
4. Efeito: o app no ar continua igual. Só builds assinados com o certificado revogado deixam de ser aceitos para atualização.

## Passo 7. Desfazer um envio por engano
1. Rode `app-an-ver-versoes.yml` e confirme qual versão está errada e em que estado.
2. Se a versão enviada está em WAITING_FOR_REVIEW ou IN_REVIEW, rode `app-an-cancelar-envio.yml`. Ele cancela o envio.
3. Se o build errado foi anexado a uma versão no ar, rode `app-an-reverter-builds.yml`. Ele devolve o build antigo à versão no ar e põe o novo na versão em preparação.
4. Rode `app-an-ver-versoes.yml` de novo. Confirme que a versão no ar tem o build antigo.
5. Peça o sim do Washington antes de cada uma dessas ações.

## Passo 8. Depois da aprovação da Apple
1. Rode `app-an-ver-versoes.yml`. Esperado: a versão nova em READY_FOR_SALE.
2. Abra o app no celular e confira: Home, aba Cotidiano, faixa urgente, vídeo do dia.
3. Registre o resultado em `temas/app-araraquara-news.md`.

---

## Android (Google Play)
1. Confirme que a chave de envio do Play está ativa (pedida para redefinição em 25/12/2026; ver a seção 15 de `app-an/RECEITA-PUBLICAR-NAS-LOJAS.md`).
2. Monte: `app-an-montar.yml` com `plataforma=android`, `perfil=producao`. Esse usa credenciais locais.
3. Envie: `app-an-play.yml`.
4. Pendência: a chave de assinatura do Android precisa ser guardada de forma segura. Depende do acesso ao computador do Washington.

## Já funciona (não refaça)
- Telas nos quatro tamanhos (Passo 2).
- Envio para análise com versão e build conferidos (Passo 4).
- Consultas de leitura: `app-an-ver-versoes.yml`, `ler-telas-71.yml`.
- Servidor do app: cópia da Home a cada minuto e limpeza de matérias. Está no ar e não depende da loja.

## Pendências
1. Guardar a chave do certificado iOS como segredo do GitHub, ou reusar um certificado existente. Sem isso, cada build pede certificado novo e pode travar no limite da Apple. Só dá para fazer com acesso direto ao GitHub pelo computador do Washington.
2. Guardar a chave de assinatura do Android, pelo mesmo motivo.
3. Confirmar a chave nova do Google Play.
