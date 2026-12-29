# Roteiro para publicar nas lojas (faça na ordem)

## Modelo aprovado das telas da loja (leia antes de qualquer tela)

- Modelo aprovado: `lojas/ficha/modelo-aprovado/modelo-titulo-no-topo-vermelho.png`. Fundo vermelho, título em branco com destaque em amarelo no topo, celular dentro de moldura. Foi feito no Canva pelo Washington.
- As telas que estão na versão 71.0.1 (em análise na Apple, `lojas/ficha/telas`) têm fundo preto. Não seguem o modelo aprovado. Antes de subir qualquer tela nova, comparar com o modelo e pedir o ok do Washington.
- Não gerar telas de Android a partir de telas antigas da Apple. Conferir o modelo primeiro. (Erro de 29/12/2026: as telas em `lojas/ficha/play-telas` foram feitas assim e estão erradas.)
- Conjuntos da 71.0.1 (além do iPhone 6.7): iPhone 6.5 em `lojas/ficha/telas65`, com fundo preto, fora do modelo. iPad em `lojas/ficha/telasipad`, com fundo vermelho, mas sem o título no topo, também fora do modelo.
- Telas do Canva: o Washington manda o arquivo exportado; o robô não busca no Canva sozinho.


Este roteiro é para o Claude seguir. Cada passo diz o comando exato, o que conferir e o que pedir ao Washington. Não pule passo. Se um passo der diferente do esperado, pare e leia a seção "Se falhar" do próprio passo.

Comando-base para rodar um workflow:
`gh api -X POST repos/portalafricas-jpg/automacao-africas/actions/workflows/NOME.yml/dispatches -f ref=main`
(com entradas, acrescentar `-f inputs[campo]=valor`)

Ver o resultado de uma execução:
`gh run list -R portalafricas-jpg/automacao-africas --workflow NOME.yml -L 1` e depois `gh run view ID -R portalafricas-jpg/automacao-africas --log`

Dados fixos do Araraquara News: App Store ID 6476938050, bundle br.com.araraquaranews.app, projeto Expo araraquara-news. Para o Áfricas, trocar esses dados antes de usar qualquer script.

---

## Acesso que já existe (não pedir ao Washington)
Tudo abaixo já está ligado. Não pergunte ao Washington por chave, senha ou login. Ele só dá o "sim" nas ações que mexem na loja ou gastam crédito.

| O que | Como acessar | Quem usa |
|---|---|---|
| Repositório | `portalafricas-jpg/automacao-africas` (anexado com access=push). Clone em `/home/claude/automacao-africas` | Claude, direto |
| Robôs (GitHub Actions) | `gh api -X POST .../actions/workflows/NOME.yml/dispatches -f ref=main`. Ver resultado com `gh run view ID --log` | Claude, direto |
| Chaves (App Store Connect, Expo, Cloudflare) | Ficam nos segredos do GitHub. Nenhuma conversa lê o valor. Só os robôs usam, dentro de um workflow | Só os robôs |
| Apple App Store Connect | Só por workflow (ex.: `app-an-ver-versoes.yml`). Dados: app 6476938050, chave TLWVT7GWDT, emissor a7095f27-98a1-4d57-9d36-74e4e3d958ba | Robôs |
| Expo / EAS (builds) | Só por workflow (`app-an-montar.yml`). Projeto `@africasplay/araraquara-news`. Páginas dos builds: https://expo.dev/accounts/africasplay/projects/araraquara-news/builds | Robôs |
| Site da App Store Connect (visual, só se precisar) | https://appstoreconnect.apple.com | Washington, se for preciso |
| Servidor do app (Cloudflare) | `app-an/servidor/wrangler.toml`; prévia do app: https://app-araraquara.africasplay.workers.dev | Robô `app-an-previa.yml` |
| Telas e textos da loja | `lojas/ficha/` (telas), `lojas/` (scripts) | Claude, direto |
| Modelo de iPad aprovado (Canva) | https://www.canva.com/design/DAF6FP73y-4/d9gY6HVsfnilB4Uept2t2g/edit (modelo do Seicho, usado só como referência) | Referência |

Regras de acesso:
- Leitura (ver versões, ver telas, ver logs): faça sem perguntar.
- Escrita na loja, revogar certificado, enviar para análise, gastar crédito de build: só com o "sim" do Washington, dito na hora, dizendo o que vai acontecer.
- Não tente ler segredo do GitHub: o valor nunca aparece. Listar nomes também é bloqueado pelo proxy daqui (403).
- Não tente chamar a Apple ou o Expo direto da conversa. O caminho que funciona é o workflow.
- Se um workflow falhar com 403 de proxy, leia `~/.ccr/README.md` antes de tentar outra coisa.


## Acesso para ler sites, ler fotos e postar (já existe)
Fonte: a tabela "O que cada caminho faz" do `CLAUDE.md` do repositório. Antes de mexer em qualquer um, confira o arquivo.

**Ler sites e notícias**
- Pesquisa e leitura de página pública: ferramentas de busca e leitura (WebSearch e WebFetch). Use primeiro.
- Fontes do Araraquara News (prefeituras, sites, Instagram, esporte): `araraquara/fontes.json`. Feeds RSS são gravados pelo `robo.yml` (Áfricas) e pelo `araraquara.yml` (Araraquara News).
- Instagram profissional (ler posts e números): consulta oficial da Meta dentro de um robô. Exemplo: `ferramentas/teste_fotosclientes.py` com o workflow `teste-legendas.yml`. Nunca pelo navegador: sem login, a página do Instagram não mostra nada.
- E-mails (africas, contato, redação e os do Araraquara News): conector Gmail. Triagem automática em `triagem.yml`.

**Ler e buscar fotos**
- Google Drive: Biblioteca Araraquara News e as pastas do Áfricas. Conector Google Drive (busca e leitura).
- Banco de fotos dos robôs: usado pelos workflows de vídeo e carrossel.
- Regra das fotos: foto com nome da pessoa, conferida pela pasta de origem. Foto sem relação com a matéria não entra.

**Postar**
- Site do Áfricas: gravar no RSS da categoria, em `feeds/`, pelo `robo.yml`. Nunca pelo painel do site.
- Site do Araraquara News: gravar no RSS, em `araraquara/feeds/`, pelo `araraquara.yml`. Matéria avulsa: `an-publicar-materia.yml`. Nunca pelo painel (pede captcha).
- Redes do Áfricas: `redes.yml` (Instagram e Facebook), `tiktok.yml` (TikTok, como rascunho até a auditoria), `linkedin.yml` e `linkedin-pagina.yml`, `threads.yml`, e os workflows `yt-*.yml` (YouTube).
- Redes do Araraquara News e do Portal Cidade: `an-redes.yml`.
- Seicho-No-Ie Araraquara: `seicho.yml`, pasta `seicho/`.
- Páginas pessoais do Washington: `ao-vivo.yml`, com a conta pessoal.
- Comentário APP (Instagram e Facebook, a cada 2 minutos): `comentarios.yml`.
- Página de envio de material (fotos, vídeos e matéria da rua ou do WhatsApp): https://claude.ai/artifact/6jLYBJTzLgvwpZmQJ3ehc8. Não é caminho dos sites: os sites já são automáticos, pelo RSS e pela triagem de e-mail.

**Regras de postagem**
- Prévia antes de publicar, exceto matéria de assessoria, que entra direto no site pelo fluxo.
- Ação que mexe em conta de rede ou na loja: só com o "sim" do Washington (ver a regra de acesso acima).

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
