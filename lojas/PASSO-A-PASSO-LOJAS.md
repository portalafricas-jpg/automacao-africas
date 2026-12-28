# Passo a passo para publicar um app nas lojas (roteiro cirúrgico)

Use este roteiro do início ao fim. Cada passo diz o que rodar, o que conferir antes e o que já funciona. Os nomes de workflow são os do repositório `portalafricas-jpg/automacao-africas`. Para rodar um workflow daqui: `gh api -X POST repos/portalafricas-jpg/automacao-africas/actions/workflows/NOME.yml/dispatches -f ref=main` (com `-f inputs[campo]=valor` quando tiver entrada). Para ver o resultado: `gh run view ID --log`.

Dados fixos do Araraquara News: App Store ID 6476938050, bundle br.com.araraquaranews.app, projeto Expo araraquara-news (conta africasplay), chave da Apple TLWVT7GWDT. Para o Áfricas, trocar esses dados pelos do app dele antes de usar qualquer script.

## Regra de ouro
Nunca envie para análise sem conferir, nesta ordem: a versão que vai, o build dessa versão, e que a versão que está no ar não muda. Sem o "sim" do Washington, não envia.

## 0. Ver o estado atual (só leitura, sempre primeiro)
- Rodar `app-an-ver-versoes.yml`. Mostra cada versão da loja, o estado (PREPARE_FOR_SUBMISSION, WAITING_FOR_REVIEW, READY_FOR_SALE etc.) e o build anexado.
- Esperado hoje (28/12/2026): 71.0.1 em WAITING_FOR_REVIEW com build 5f8aff70; 71.0.0 READY_FOR_SALE com build 0a3e89c9 (build 2 de 24/12).
- Se houver envio pendente errado, ver o passo 6.

## 1. Telas da loja (já feito para o Araraquara News 71.0.1)
- Pastas: `lojas/ficha/telas` (iPhone 6,7), `telas65` (6,5), `telas55` (5,5), `telasipad` (iPad 13 e 12,9). Cada pasta tem tela1 a tela5, PNG no tamanho exato da Apple.
- Tamanhos: 6,7 = 1290×2796; 6,5 = 1284×2778; 5,5 = 1242×2208; iPad = 2048×2732.
- Subir: `app-an-telas-71.yml` roda `lojas/telas_apple_71_0_1.py`. Esse script tem a versão 71.0.1 fixa (`VERSAO`) e apaga e recria as telas de cada tamanho. Para outra versão, trocar `VERSAO` no script. Para subir só alguns tamanhos, a variável `SO_TIPOS` (ex.: `substituir_antigas` = 5,5 e iPad 12,9) ou `SO_IPAD` (só iPad 13) limitam a subida; hoje o workflow está com `SO_TIPOS: substituir_antigas`, então ele só mexe em 5,5 e 12,9. Para subir tudo, tirar essa variável.
- Conferir: `ler-telas-71.yml` (só leitura). Esperado: cinco telas COMPLETE em cada tamanho.
- Falha conhecida: nenhuma nessa etapa (funcionou de primeira na 2ª rodada).

## 2. Build iOS
- Antes: conferir `version` em `app-an/app.json` (é a versão que vai para a loja). Errei uma vez (71.0.0 em vez de 71.0.1). A versão e o número do build vêm daí.
- Rodar `app-an-montar.yml` com `plataforma=ios` e `perfil=producao`. Leva de 10 a 20 min. Resultado em `lojas/estado/ultima-montagem.json` (versao, id do build).
- Falha conhecida 1 (409 no certificado): `lojas/credenciais_ios.py` cria um certificado de distribuição novo em cada execução, e a chave fica só nessa execução. A conta Apple tem limite. Sintoma: "certificado: 409 ... already have a current iOS Distribution certificate". Solução de hoje: revogar o mais antigo (passo 5, só com o sim) e rodar de novo. A solução definitiva (guardar a chave como segredo do GitHub e reusar o certificado) ainda não foi feita, e não dá para fazer pelo acesso daqui.
- Falha conhecida 2 (assinatura remota): `credentialsSource: remote` no eas.json não funciona, porque o Expo não tem credencial iOS guardada para o app. Está em local, que é o correto hoje.

## 3. Subir o build para a App Store Connect e enviar para análise
- Opção A (tudo de uma vez): `app-an-enviar.yml` com `build_id=<id do passo 2>`. Faz `eas submit` e depois `enviar_apple.py`.
- Opção B (quando o build já está na App Store Connect): `app-an-analise.yml`, que só roda `enviar_apple.py`.
- `enviar_apple.py` (corrigido em 28/12): usa a variável `VERSAO` (nos dois workflows está 71.0.1; trocar a cada versão nova). Só anexa build cuja versão é igual a `VERSAO` e com processamento VALID; recusa enviar se a versão não está em PREPARE_FOR_SUBMISSION. Espera até ~25 min o build processar.
- Falha conhecida 3: com build recém-subido, o anexo dá 409 "pre-release build could not be added". Esperar o build ficar VALID e rodar de novo (opção B).
- Falha conhecida 4 (o erro de 28/12): versão errada. Antes da correção, o script tinha 71.0.0 fixa e enviou essa versão. Por isso a regra de conferir a versão antes.
- Novidades (pt-BR): o script preenche sozinho se estiver vazio.
- Depois: rodar `app-an-ver-versoes.yml`. Esperado: a versão enviada em WAITING_FOR_REVIEW.
- Conferir que há mais de um rascunho antigo (READY_FOR_REVIEW) na App Store Connect: são de envios que não foram concluídos. Não atrapalharam, mas não são o que está em análise.

## 4. Google Play (Android)
- A chave de envio do Play foi pedida para redefinição em 25/12/2026 e ficou válida em 27/12 às 11h25 (ver seção 15 da receita). Antes de publicar, conferir se a chave nova está ativa no Play Console.
- Build Android: `app-an-montar.yml` com `plataforma=android` (perfil de produção, credenciais locais, `credentialsSource: local`).
- Envio: `app-an-play.yml` (ficha, imagens, AAB e faixa de produção).
- A chave de assinatura do Android também precisa ser guardada com segurança (pendente, depende do acesso ao computador do Washington).

## 5. Revogar certificado iOS (só com o "sim" do Washington)
- `app-an-revogar-certificado.yml` revoga o certificado de distribuição iOS que vence primeiro. Lista os que sobram antes. Não tem volta.
- Efeito: o app no ar continua. Só builds assinados com esse certificado deixam de ser aceitos para atualização.
- Conta Apple hoje: um certificado de distribuição (vence em 28/12/2027).

## 6. Desfazer um envio por engano
- `app-an-cancelar-envio.yml` cancela envios em WAITING_FOR_REVIEW, IN_REVIEW ou READY_FOR_REVIEW. Envios em READY_FOR_REVIEW podem dar 409; nesse caso o envio não estava concluído.
- `app-an-reverter-builds.yml` devolve o build antigo à 71.0.0 e põe o build novo na 71.0.1. Só usar se a versão no ar tiver recebido build errado. Conferir antes com `app-an-ver-versoes.yml`.

## 7. Depois da aprovação
- Ler a loja de novo com `app-an-ver-versoes.yml` e a prévia do app no celular.
- Conferir o que o app mostra (Home, Cotidiano, Cultura, faixa urgente, vídeo do dia).
- Registrar o resultado no tema do app (`temas/app-araraquara-news.md`).

## O que já funciona (não refazer)
- Telas nos quatro tamanhos (passo 1).
- Build iOS de produção com versão correta (passo 2), desde que o certificado esteja disponível.
- Envio para análise pelo `enviar_apple.py` com `VERSAO` (passo 3).
- Consultas de leitura: `app-an-ver-versoes.yml`, `ler-telas-71.yml`.
- Servidor do app (cópia da Home a cada minuto e limpeza de matérias) está no ar; não depende da loja.

## Pendências
1. Guardar a chave do certificado iOS como segredo do GitHub, ou reusar certificado existente (sem isso, cada build pede certificado novo).
2. Guardar a chave de assinatura do Android.
3. Confirmar a chave nova do Google Play.
