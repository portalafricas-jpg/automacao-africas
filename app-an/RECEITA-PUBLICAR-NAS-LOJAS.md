# Receita: como publicar um app nas lojas (base: Araraquara News, revisão de 25/12/2026)

Esta receita junta tudo o que foi feito e aprendido para pôr o app do Araraquara News na App Store e no Google Play. Serve de base para o app do Áfricas Play e os próximos. Onde algo não foi verificado, está marcado como (confirmar).

Estado em 28/12/2026, às 20h25 (Brasília):
- App Store: versão 71.0.0 no ar (build 2, de 24/12). Versão 71.0.1 (build 2, id 5f8aff70, válido) enviada para análise da Apple em 28/12/2026, às 19h56 (Brasília). Aguardando a revisão.
- Telas: cinco por tamanho, para iPhone 6,7, 6,5 e 5,5 polegadas e iPad 13 e 12,9 polegadas, todas COMPLETE na loja.
- Certificado iOS de distribuição: a conta Apple tinha três; dois foram revogados em 28/12 (com o sim do Washington); sobra um (vence em 28/12/2027). Ver a seção 16.
- Estado em 25/12/2026, às 12h (histórico): versão 71.0.0, build 2, enviada para análise, que virou a versão no ar.
- Google Play: pedido de redefinição da chave de envio feito em 25/12/2026. A chave nova fica válida em 27/12/2026, às 11h25 (Brasília). Só depois disso o AAB e a ficha podem subir. Ainda não há versão publicada no Google Play.
- Agendamento: tarefa automática para 27/12/2026, às 11h35 (Brasília), que envia o AAB Android e publica a ficha pelo robô `app-an-play.yml`, sem pedir aprovação ao Washington. O resultado vai para o painel do Áfricas.

---

## 1. Regras de trabalho (do Washington)

- Uma fase por vez. Ele valida, a fase fecha e não se volta, salvo se for extremamente necessário.
- Básico bem feito, rápido e com o mínimo de crédito. Enfeite que dá trabalho fica para depois.
- Quem faz é o Claude. O Washington só autoriza. O Claude faz pela API ou pelo robô primeiro, e usa o navegador só quando não há outro caminho.
- Nunca pedir chave ao Washington. As chaves ficam no cofre do GitHub (Secrets) e, quando precisam, o robô copia para o cofre do Cloudflare.
- Nada vai ao ar sem teste antes.
- Ícones de traço numa cor só. Sem emoji, sem "Bom dia", sem cara de "feito por IA".
- Fotos só da biblioteca (Drive) ou dele, conferindo se a foto bate com o nome ou o assunto. Nada de banco de imagens genérico.
- Vídeo abre dentro do app. Só sai do app link de compra ou de reserva.
- Pedido de resultado, não de narração: fazer, testar e entregar o pronto.

## 2. Mapa do projeto

- `app-an/` é o app em Expo (React Native). É "um código, várias roupas": `marca.js` guarda a roupa do Araraquara News (cores, logo, categorias, blocos, passos extras da abertura, espaço do AdMob). O Áfricas deve ser outra roupa no mesmo código.
- Arquivos principais: `app-an/App.js` (telas e Home), `app-an/marca.js` (roupa), `app-an/app.json` (projectId do EAS), `eas.json` (perfis de build), `app-an/servidor/worker.js` (servidor no Cloudflare), `app-an/servidor/montar_filmes.py`, `app-an/servidor/montar_onibus.py`.
- Telas da loja (Araraquara News): `lojas/ficha/telas/tela1.png` a `tela8.png`. Ícone 512: `lojas/ficha/play/icone-512.png`. Imagem de destaque 1024 x 500: `lojas/ficha/play/faixa-1024x500.png`. Certificado público da chave de envio: `lojas/ficha/play/upload_certificate.pem`.
- Textos da ficha: `lojas/ficha/textos.json` (versão, nome do app, subtítulo, palavras-chave, texto promocional, descrição, endereço da política de privacidade).
- Scripts das lojas (em `lojas/`): `chaveiro_an.py` (cria a chave de assinatura do robô), `chave_apple_eas.py` (entrega a chave da Apple para o EAS), `enviar_apple.py` (anexa o build à versão e envia para análise; preenche "novidades" em pt-BR se estiver vazio), `play_publicar.py` (ficha, imagens, AAB e faixa de produção no Google Play), `cloudflare_publicar.py` (grava no cofre do Cloudflare), `lojas_chave_listar.py`.

## 3. Robôs (workflows do GitHub)

- Prévia web: `app-an-previa.yml` (republica a prévia a cada envio em `app-an/`).
- Build: `app-an-montar.yml` (entradas `plataforma` e `perfil`). Para a loja, perfil `producao`. Resultado em `lojas/estado/ultima-montagem.json` (campo `arquivo`).
- Envio para a Apple: `app-an-enviar.yml` (3 etapas: chave da Apple para o EAS, `eas submit` para o App Store Connect, e `enviar_apple.py` para anexar e enviar para análise).
- Só análise da Apple: `app-an-analise.yml` (roda só `enviar_apple.py`).
- Certificado do Google Play: `app-an-certificado-play.yml` (lê a chave do cofre, exporta o certificado público, mostra a impressão digital e grava o `.pem` no repositório).
- Publicação no Google Play: `app-an-play.yml` (baixa o AAB de `ultima-montagem.json` e roda `play_publicar.py`).
- Áudio das matérias: `app-an-audios.yml`. Fotos dos vereadores: `app-an-politicos.yml`. Aviso de teste: `app-an-aviso-teste.yml`. Firebase: `app-an-firebase.yml` e `app-an-firebase-link.yml`. Telas da loja: `app-an-lojas-telas.yml`. Alertas silenciosos das contas: `vigia-alertas.yml`. AdMob: `admob-link.yml` e `admob-codigo.yml`.
- Revogação de chave: `app-an-revogar.yml`.
- Como o Claude dispara um robô: `gh api -X POST repos/<dono>/<repo>/actions/workflows/<arquivo>.yml/dispatches -f ref=main`, e depois lê o log da execução em `actions/runs/<id>/logs`. Nunca imprimir chave ou senha no log.

## 4. Dados e servidor (Cloudflare)

- Prévia web no Cloudflare Workers (grátis). As rotas `/api/*` passam primeiro pelo worker; o resto é o app.
- `/api/home` junta: RSS geral do site (só 15 itens); matérias da semana do robô (`publicadas.json` do repositório, últimos 7 dias); arquivo próprio no KV (150 matérias; falecimentos ficam 30 dias); Instagram pela API oficial da Meta (token copiado pelo robô para o cofre do Cloudflare); vídeos do YouTube pelo RSS público, sem chave; filmes do cinema; tempo (Open-Meteo).
- Outras rotas: `/api/avisos` (inscrição de celulares), `/api/filmes` (com `?novo=1` relê na hora).
- KV do Cloudflare (grátis: 1.000 gravações, apagamentos e listagens por dia; 100 mil leituras). Gravar só quando algo mudou; nada de contador a cada toque. Dados dos inscritos nos avisos ficam como metadados da chave (uma listagem traz todos).
- Leitura de site de terceiros (ex.: Moviecom): uma vez por dia às 6h (Brasília), guardada por 6 horas no KV. Se o site cair, fica a última lista conferida.
- Fotos nos cartões: servidor de imagens gratuito (wsrv.nl) com recorte mirando o rosto ou a pessoa, para não cortar cabeça. Dentro da matéria, a foto inteira, no formato original.
- Matérias repetidas (mesma pauta com títulos diferentes) somem no servidor: mesmo assunto, até 2 dias, metade ou mais das palavras fortes iguais.
- Teste obrigatório antes de cada envio: exportar a versão web e abrir num navegador de teste procurando erro de página. Em 17/12 a Home ficou em branco por uma função apagada sem querer.

## 5. Layout e telas aprovadas (roupa do Araraquara News)

Abertura (onboarding):
- Fotos reais da cidade (no Áfricas, a definir com o Washington). Selo em pílula colorida (NOVIDADE, URGENTE, EXCLUSIVO, AGENDA CULTURAL). Palavras-chave em negrito na cor da marca. Lista de vantagens com "v" animado.
- Gatilho forte e verdadeiro (ex.: "Ônibus com atualização em tempo real", não "Nunca mais perca o ônibus"). Só prometer o que o app entrega.
- Sem pedido de permissão na abertura.
- Último passo: "Monte seu app" ("Ele vai ficar com a sua cara").
- Correção pendente no Android (confirmar que foi feita antes da versão final): o texto de cada passo era cortado pelo botão Continuar. Regra: tudo de cada passo cabe no box sem rolar (encolher a foto do topo, ajustar espaços ou encurtar a lista). Referência de teste: celular Vivo MG 35.

Home:
- Faixa fina do vídeo no topo (miniatura 96 x 54, rótulo curto, título numa linha, "Expandir"). Escolha automática: terça com sessão da Câmara; jogo do dia quando houver; de quinta a domingo a estreia da semana; senão o vídeo do dia. Depois o admin poderá fixar um.
- Manchetes fixas no topo, com foto. Ordem: urgente e destaque da redação primeiro, depois o maior peso editorial (nota que o robô dá à pauta, assunto local, menos rotina), das últimas 36 horas.
- Abas de assunto com risquinho vermelho embaixo (padrão do Áfricas), sem pílula.
- Blocos por assunto: foto grande com selo + 3 a 5 linhas (assunto em vermelho pequeno, título, hora, marcador de salvar). Cada bloco com o que é dele (ex.: Falecimentos, Agenda, Filmes da semana, Vereadores). Os assuntos do Áfricas são a definir.
- Mínimo de 4 assuntos escolhidos; os não escolhidos vêm depois, na ordem padrão. Três estados por assunto (no topo, normal, oculto pelo olho) e "Não mostrar mais" nos três pontinhos.
- Publicidade no meio (faixa 320 x 100), "Últimas postagens" no fim. Sem "Atualizado há... puxe para atualizar". Modo escuro com cartões e contornos mais claros.
- Instagram em carrossel com altura fixa e a arte inteira (post 4:5 inteiro; reels 9:16).

Matéria:
- Foto de ponta a ponta no topo e crédito da foto. Categoria no topo. "Aa", compartilhar e salvar discretos no topo.
- Título, linha fina, autor (ou Redação), data e hora. Botão "Ouvir a matéria".
- Texto com intertítulos (H2/H3) em negrito, links funcionando, listas e vídeos do YouTube dentro do texto.
- Fim: "Gostou da matéria?" (Ler depois e Compartilhar). Publicidade e "Mais de {assunto}" com 5 matérias.

Navegação:
- Pilha de telas montadas: as anteriores ficam escondidas por baixo. Voltar pelo botão do app, pelo botão de voltar do celular (BackHandler) e pelo navegador (history) devolve ao ponto onde a pessoa estava. Nunca voltar para a Home do topo.
- Páginas de vídeo não ficam tocando escondidas.

## 6. Permissões (no momento certo)

- Nunca a pergunta do sistema direto. Antes, um cartão nosso com "Permitir" e "Agora não". Recusar não trava nada.
- Localização: foi retirada do Araraquara News em 18/12 (pacote expo-location desinstalado). Só voltar se houver um recurso que precise dela (ex.: ponto de ônibus mais perto). Confirmar para o Áfricas.
- Avisos de notícias: convite depois de 3 minutos de uso, citando os assuntos escolhidos. "Agora não" volta em 7 dias, no máximo 2 vezes.

## 7. Push (avisos de notícias)

- Canal (regra definitiva, substitui qualquer referência antiga a OneSignal): notificações do próprio app pelo serviço gratuito do Expo, com a conta Expo da empresa e um projeto EAS. No Android, o Firebase entrega; a chave FCM V1 fica no cofre do Cloudflare e ligada ao EAS.
- Araraquara News: projeto Firebase `robo-africas`, projeto EAS `araraquara-news`, conta Expo `@africasplay`. Para o Áfricas, confirmar se já existem projeto EAS e Firebase próprios (confirmar com o Badu o que existe).
- Cadastro: `/api/avisos` guarda o token do celular no KV (chave `tk:<token>`). Desinstalou, sai da lista.
- Envio: cron a cada 10 minutos. Urgente vai para todos. Notícia comum: no máximo 2 por assunto por dia, as de maior peso.
- Os assuntos escolhidos na Home ligam sozinhos nos avisos (também ao salvar o "Monte seu app"). A pessoa muda em "Avisos no celular".
- Na prévia web, as telas funcionam, mas a notificação só chega no app instalado.
- Alerta "sessão da Câmara começando" ficou para a fase de notificações. Alertas de evento (Expo, CASE) são fase própria no Áfricas.

## 8. Áudio das matérias

- Robô `app-an-audios.yml` grava com voz gratuita (VoxCPM2; torch 2.8.0 fixo) e guarda no R2 em `app-an-audios/m/<slug>.mp3`. Lista em `app-an/estado/audios.json`.
- Texto narrado não usa sigla nem abreviação, e todo número diz o que conta.
- No app instalado, o tocador nativo entra na fase de publicação (confirmar).

## 9. Publicação: Android (Google Play)

Contas e chaves:
- Araraquara News: conta de desenvolvedor "WL Andrade ME"; app já criado no Play Console. Pacote: `br.com.app.gpu1790768.gpua94bcb5dbc4a88328419089403ed4821`.
- Áfricas: pacote `br.com.app.gpu2633271.gpuc8cfd42c63ec76c640904e227254c57c`. Não mexer nele nesta receita. Há um pedido de redefinição da chave desse app aberto pelo Washington com o suporte do Google (separado).
- Chave de assinatura do robô: criada por `lojas/chaveiro_an.py`, guardada no Cloudflare (KV `segredos-robo`, chave `keystore-an` no caso do Araraquara News). Para o Áfricas, criar outra chave com outro nome; nunca reaproveitar a do Araraquara News.
- Credencial de serviço do Google Play: secret `PLAY_SERVICE_ACCOUNT_JSON` no GitHub.
- Declaração de comerciante no Google: prazo fevereiro de 2027.

Passos:
1. No `eas.json`, o perfil `producao`, com Android, precisa ter `"credentialsSource": "local"` e `"buildType": "app-bundle"`. Assim o AAB é assinado pela chave do robô, e não pela chave gerenciada pelo EAS.
2. Montar o AAB: `app-an-montar.yml` com `plataforma` Android e `perfil` producao.
3. Chave de envio: se a chave registrada no Play não for a do robô, pedir a redefinição (ver item 11).
4. Publicar: `app-an-play.yml`. Ele baixa o AAB de `ultima-montagem.json` e roda `play_publicar.py`, que cria uma edição, grava a ficha em pt-BR (título, descrição curta, descrição completa), envia ícone 512, imagem de destaque 1024 x 500 e 8 capturas, envia o AAB, põe a versão na faixa de produção (status completed, notas em pt-BR) e confirma a edição. Ao dar certo imprime "PUBLICADO NA GOOGLE PLAY".
5. Antes de publicar, o Washington confirma os textos e imagens novos (ícone, imagem de destaque, descrição curta, notas de versão). No Araraquara News, a imagem de destaque e a descrição curta ainda não foram aprovadas.

Itens que só o Washington faz no site do Google (sem API): aceitar contratos e termos novos; declaração de comerciante; questionários de privacidade e segurança de dados.

## 10. Publicação: iOS (App Store)

Contas e chaves:
- Araraquara News: app ID na App Store 6476938050; bundle `br.com.araraquaranews.app`.
- Chave da API do App Store Connect: guardada no GitHub como secret `ASC_API_KEY_P8`. O conteúdo precisa ser o arquivo .p8 inteiro, com cabeçalho e rodapé. Erro "pkcs8 must be PKCS#8 formatted string" = secret estragado: refazer o secret com o conteúdo completo, pelo site do GitHub (a API de secrets recusa o agente).
- O ID da chave e o ID do emissor ficam nos secrets. Nunca no chat.

Passos:
1. Montar o build iOS: `app-an-montar.yml` com `plataforma` iOS e `perfil` producao (o perfil de envio iOS existe no `eas.json`).
2. Enviar o build e a análise: `app-an-enviar.yml`. Ele envia o build pelo `eas submit` e, em seguida, roda `enviar_apple.py`, que anexa o build à versão e cria a submissão de revisão.
3. Acompanhar: o e-mail da Apple confirma o processamento e as mudanças de status.
4. Status do Araraquara News: versão 71.0.0, build 2, em análise.

Configurações feitas à mão no App Store Connect:
- Desmarcar "Game Center" na versão, se o app não usa. Sem isso, o envio falha com BUILD_INDICATES_GAME_CENTER_DISABLED.
- Classificação etária: respostas aprovadas para o Araraquara News (app de notícias, sem login, sem conteúdo de usuário, anúncios sim, sem rastreamento de localização para terceiros, sem rede social, sem mensagens, sem jogos de azar; resultado +4). Refazer para o Áfricas com as respostas do próprio app (confirmar).

## 11. Problemas que tivemos e como resolvemos

1. Secret da Apple estragado (erro pkcs8). Solução: refazer o secret com o .p8 inteiro.
2. "Novidades desta versão" obrigatório (erro 409). Solução: `enviar_apple.py` preenche em pt-BR se estiver vazio.
3. Game Center marcado sem recurso no build (erro 409). Solução: desmarcar na versão.
4. Classificação etária pendente. Solução: responder com as respostas aprovadas.
5. AAB rejeitado pelo Google Play: "signed with the wrong key". O AAB foi assinado pela chave gerenciada pelo EAS, e o Google esperava a chave de envio registrada. Solução: (a) `credentialsSource: local` no perfil de produção; (b) redefinição da chave de envio no Play Console com o certificado público da chave do robô.
6. Caminho da redefinição no Play Console (25/12/2026): Protegido com o Google Play > "Gerencie a Assinatura de Apps do Google Play" (endereço terminando em `/keymanagement`) > "Faça upload da chave" > "Solicitar redefinição" > motivo "Perdi a chave de upload" > enviar o .pem > "Solicitar". Depois o Google mostra "Sua nova chave de upload está sendo processada" com a data de validade, e manda um e-mail de confirmação com as impressões digitais novas.
7. Caminhos que não levaram à tela certa: o menu "Configurações" e a URL de assinatura direta (`/app-signing`, `/keymanagement` por link antigo) redirecionavam para a página inicial, e "Integridade do app" só mostra um aviso de mudança. O caminho que funcionou está no item 6.
8. O .pem não pôde ser enviado pelo Claude (proteção contra envio de arquivo com extensão de chave). Solução: o robô `app-an-certificado-play.yml` gravou o certificado público no repositório; o Washington baixou e enviou pelo navegador (no GitHub, pelo botão de download do arquivo; o arquivo caiu na área de trabalho). Para o Áfricas: mesmo caminho.
9. Não dá para baixar artefato do GitHub nem abrir o site do Expo pelo agente (bloqueio de rede da sessão). Solução: o robô grava o arquivo no repositório.
10. Erro com a chave da Apple no EAS. Solução: a etapa "chave da Apple para o EAS" do `app-an-enviar.yml` resolve.
11. Ícone e imagem de destaque da loja: ícone 512 de `app-an/assets/icon.png`; imagem de destaque 1024 x 500 com fundo vermelho, texto branco e subtítulo dourado (fonte Liberation Sans Bold Italic, via Pillow). Para o Áfricas, refazer com a marca do Áfricas e aprovar antes.
12. Textos da loja: tudo em `lojas/ficha/textos.json`.

## 12. Pendências do Araraquara News

- Google Play: a partir de 27/12/2026, às 11h25, o agendamento envia o AAB e publica a ficha. Resultado no painel do Áfricas.
- Abertura no Android: confirmar que o texto de cada passo cabe no box.
- Telas da loja: ajustar a captura da categoria Esporte; depois remover o atalho `?aba=` do `App.js`.
- Confirmar com o Washington a imagem de destaque, a descrição curta e as notas de versão.
- App Store: aguardar a análise da versão 71.0.0 (e-mail da Apple).
- Fase 7 (depois da publicação): Ad Manager (conta de serviço), AdMob do iOS, conta dona e sites atendidos, leitura dos números. AdMob fica só leitura até decisão do Washington.

## 13. O que confirmar antes de começar o Áfricas

- Estado atual do app do Áfricas nas duas lojas: versão, build, dono da conta e quem tem a chave de envio (Badu ou a empresa).
- Se o Áfricas já tem `credentialsSource: local` no perfil de produção do EAS.
- Se existem projeto EAS e projeto Firebase próprios do Áfricas. Se não, criar.
- Bundle ID e app ID do Áfricas na App Store.
- Lista de assuntos (blocos) da Home do Áfricas.
- Fontes: RSS por categoria do portal africas.com.br, canal do YouTube, Calendário Afro e eventos.
- Regras editoriais: `PADROES.md` e regras fixas (foco na pessoa negra nas fotos, sem foto de banco genérico, conferência foto × nome).
- Abertura: fotos, marca e passos aprovados pelo Washington.
- Respostas da classificação etária para o app do Áfricas.

## 14. Revisão

- Primeira passada: conferi fases, regras e robôs em `temas/app-araraquara-news.md`, `app-an/PLANO.md` e `app-an/RECEITA-DOS-APPS.md`, e o que foi feito na Apple e no Google Play nesta conversa.
- Segunda passada: acrescentei o agendamento de 27/12, o caminho exato da redefinição, o pacote e o pedido separado do Áfricas, a regra do .pem, o status real das duas lojas e o que não se aplica ao Áfricas (ônibus, Moviecom, localização).
- Terceira passada: removi afirmações que não foram verificadas (por exemplo, fotos da cidade na abertura do Áfricas, e a "chave de nuvem"), e marquei como (confirmar) o que depende de dados do Áfricas.
- Ainda a confirmar: nomes exatos dos assuntos e dos perfis do Áfricas, e as credenciais que já existem com o Badu.

---

## 15. Itens acrescentados nesta revisão (25/12/2026, 12h)

Vindos da carta de outra aba e conferidos contra o que foi feito aqui. O que não bate com o Araraquara News foi corrigido ou marcado.

### 15.1 Painéis e contas (sem e-mail pessoal)
- GitHub: repositório `automacao-africas`; Actions (workflows listados no item 3) e Secrets (só nomes).
- Expo: conta da empresa (`@africasplay`), projeto `araraquara-news`, projectId em `app-an/app.json`.
- Apple: conta de desenvolvedor da empresa; App Store Connect; app Araraquara News (app ID 6476938050; bundle `br.com.araraquaranews.app`).
- Google Play Console: conta "WL Andrade ME"; app Araraquara News; pacote `br.com.app.gpu1790768...`.
- Firebase: projeto `robo-africas`; apps Android e iOS dentro dele (confirmar se o iOS existe).
- AdMob: conta da empresa; app Araraquara News; blocos já criados (só leitura).
- Cloudflare: worker da prévia; KV `segredos-robo` (chaves do robô) e KV de dados do app; R2 `app-an-audios`.
- Google Cloud: projeto das contas de serviço (confirmar nome).
- OneSignal: NÃO USAR. Era o serviço antigo, pago. Foi substituído por uma solução gratuita e melhor: o envio de notificações agora é pelo serviço do Expo com Firebase (FCM V1), como está no Araraquara News. Se o Áfricas ainda usa OneSignal, a orientação é trocar pelo mesmo caminho do Araraquara News, sem disputar a decisão. Esta é a regra definitiva.

### 15.2 Chaves e certificados (nomes, nunca valores)
- Apple: secret `ASC_API_KEY_P8` (chave da API do App Store Connect). Erro comum: secret colado sem o cabeçalho e rodapé do .p8.
- Apple: certificado de distribuição e perfil de provisionamento são criados pelo EAS. Limite de certificados de distribuição por conta: a conversa citou três certificados (confirmar o limite exato no painel antes de criar outro).
- APNs (notificação no iPhone): NÃO foi criada. Verificado em 26/12: não existe chave APNs no repositório nem nos segredos do GitHub. O identificador do app na Apple já tem Push Notifications ligado (verificado pela API). Falta criar a chave e cadastrar no Expo. Para o Áfricas, fazer isso antes de testar push no iPhone.
- FCM V1 (Android): chave no cofre do Cloudflare, ligada ao EAS.
- Android: chave de assinatura do robô em `segredos-robo` / `keystore-an`. Perdida a chave de envio, o procedimento é a redefinição (item 9.6).
- Conta de serviço do Google Play: secret `PLAY_SERVICE_ACCOUNT_JSON`.
- Onde fica a chave do Android: NÃO fica no GitHub. Fica só no Cloudflare, no KV `segredos-robo`, chave `keystore-an` (um JSON com o arquivo da chave em base64, a senha e o alias). Quem cria é `lojas/chaveiro_an.py`, e só cria se a chave ainda não existe. O GitHub guarda apenas as credenciais que os robôs usam; o workflow `app-an-certificado-play.yml` lê a chave do Cloudflare e grava só o certificado público no repositório.
- Risco: hoje existe UMA cópia da chave (no Cloudflare). Se ela sumir, a redefinição leva dias e o app fica sem atualização enquanto isso.
- Regra proposta para fechar o risco: uma cópia criptografada (arquivo cifrado com senha guardada como secret no GitHub) em `lojas/backup/`, gerada por um workflow. Pendência de decisão: o Washington cria o secret da senha no site do GitHub (ele é o único que pode criar secret por aqui). Até lá, a regra vale como risco aberto, registrado.

### 15.3 Atualização de app já publicado (caso do Áfricas)
- Identificador não muda. O app do Áfricas já está nas lojas: o pacote e o bundle têm de ser exatamente os publicados (confirmar).
- Versão nova: subir o número da versão e o build (iOS) e o `versionCode` (Android) acima do último publicado.
- Mudança só de código, sem nova build nativa: pode ir pela atualização do Expo, se o app usar esse canal (confirmar). Mudança de bibliotecas nativas, ícone, nome do app ou permissões exige build nova.
- Antes de enviar: conferir se o identificador bate com o publicado.
- Volta atrás (rollback): na Play, parar a faixa de produção e publicar a versão anterior; na Apple, não há volta direta, então a correção é nova versão. Registrar isso como risco.
- Erros depois do lançamento: olhar travamentos no Play Console (Android vitals) e no App Store Connect (falhas), e a cada publicação conferir notificações e anúncios.

### 15.4 Textos de permissão (exigidos pela Apple)
- Notificações: a Apple mostra o pedido do sistema. Antes, o cartão nosso ("Permitir" / "Agora não"). Recusar não trava nada.
- Localização: retirada do Araraquara News em 18/12. Se voltar, o texto de permissão precisa dizer para quê.
- Conferir os textos em `app.json` (campos de permissão) antes de cada envio.

### 15.5 Espaços de anúncio
- Faixa 320 x 100 no meio da Home; bloco "Bandeira" nos dois espaços da matéria (marca.js).
- Só leitura no AdMob até a fase 7. Teste de anúncio antes de ligar de verdade (confirmar se foi feito).

### 15.6 Canais e fontes que o app mostra
- Ver item 4 (fontes), e no Araraquara News: YouTube De Bate e Pronto (jogos), TV Câmara (sessões), Instagram @araraquara_news, RSS do site.

---

## 16. Dores de hoje (25/12/2026), até as lojas

1. Chave da Apple recusada pelo Expo por formato (pkcs8). Solução: refazer o secret com o .p8 inteiro, pelo site do GitHub (a API de secrets recusa o agente).
2. Envio para a Apple recusou "novidades desta versão" vazio (409). Solução: preenchido pelo `enviar_apple.py`.
3. Game Center marcado sem recurso no build (409). Solução: desmarcar na versão no App Store Connect.
4. Classificação etária pendente. Solução: respostas aprovadas pelo Washington.
5. Build Android assinado pela chave gerenciada pelo EAS, recusada pelo Google Play. Solução: `credentialsSource: local` e redefinição da chave de envio.
6. Chave de envio do Android perdida (o Washington não tinha cópia). Solução: redefinição no Play Console, 25/12, com motivo "Perdi a chave de upload". Validade: 27/12/2026, 11h25 (Brasília).
7. Caminho do Play Console mudou; menus "Configurações" e "Integridade do app" não levaram à tela. Solução: "Protegido com o Google Play" > "Gerencie a Assinatura de Apps do Google Play".
8. Arquivo .pem não pôde ser enviado pelo Claude (proteção contra arquivo com extensão de chave). Solução: o robô gravou o certificado público no repositório; o Washington baixou e enviou.
9. O Claude abriu a browser em nuvem por engano (não logada no Google) e não entrou com senha. Lição: o Chrome do Washington é o que tem as sessões; confirmar a aba certa antes de navegar.
10. Chrome travava com o computador bloqueado. Solução: aprovar o pedido pelo celular quando aparecer.
11. Aba do Chrome fica muda durante a chamada de voz: o som só volta se o Washington ativar na aba.
12. Agendamento para 27/12, 11h35 (Brasília): envia o AAB e publica a ficha sem aprovação do Washington, com resultado no painel do Áfricas. Se a chave ainda não estiver válida, a tarefa registra e encerra.

---

## 17. O que deveria ter sido feito antes (e vale para o Áfricas)

- Guardar cópia da chave de assinatura do Android em lugar seguro logo na criação. Sem ela, a redefinição levou dias.
- Verificar antes de criar qualquer certificado o limite de certificados da conta Apple.
- Gravar a lista de painéis, contas e nomes de segredos em um só lugar desde o início (esta receita é o começo disso).
- Testar a abertura num aparelho Android real antes da primeira montagem (o texto cortado só apareceu no aparelho).
- Anotar a classificação etária e as declarações de dados do Google Play com a resposta exata dada (para repetir no app novo, sem refazer tudo).
- Registrar cada dor no momento em que aparece, e não só no fim.

---

## 18. Protocolo até as lojas abrirem (este relatório)

- Cada problema novo que aparecer até o app entrar nas duas lojas entra no item 16 com data e solução.
- Cada mudança de processo vira regra no item 17.
- Quando o Google Play publicar e a App Store aprovar, faço a última revisão: passos de hoje até a publicação, o que deu certo, e o que faria diferente. Depois o relatório fecha.

---

## 19. Revisão desta rodada

- Passada 1: conferi a carta de outra aba contra o relatório. Acrescentei o que faltava (painéis, APNs, textos de permissão, espaços de anúncio, canais, atualização de app publicado, rollback, erros pós-lançamento). Corrigi o que não bate com o Araraquara News (OneSignal não é usado aqui).
- Passada 2: acrescentei as dores de hoje (itens 16.1 a 16.12) e o que deveria ter sido feito (item 17).
- Passada 3: marquei como (confirmar) o que veio de conversa e não foi verificado no repositório: limite de certificados Apple, APNs, Firebase iOS, teste de anúncio, rollback do Expo, local da cópia da chave.

---

## 20. Registro: atualização OTA do Expo (25/12/2026, pedido do Washington)

- Decisão registrada: a atualização OTA (Expo Updates) serve só para mudanças de JavaScript, ajustes de tela e lógica, e endpoints de API. Mudança nativa (dependência nativa ou código nativo) continua exigindo build e envio às lojas.
- Ainda não foi ativada no Araraquara News. Só entra quando o app estiver nas duas lojas, na etapa de atualizações, com orientação passo a passo.
- O e-mail da Expo sobre TestFlight não se aplica ao estado atual: o Araraquara News ainda não está no TestFlight, e a App Store está em análise.
- Para o Áfricas: a mesma regra vale. Se a atualização OTA for usada, a orientação do Áfricas segue esta seção.

---

## 21. Protocolo de conferência (26/12/2026, pedido do Washington)

Regra: nada é dado como enviado, pronto ou no ar sem prova na própria loja. Vale para o Araraquara News, o Áfricas e qualquer app novo.

1. Antes de dizer "enviei": ler de volta pela API da loja e colar aqui o valor que a loja devolveu, campo por campo.
2. Ao preencher um campo no computador do Washington: digitar, dizer "digitei, confere na tela e me dá um ok para continuar" e esperar o ok antes do próximo campo.
3. Push: só dizer "entregue" com o recibo de entrega "ok" da rodada. Sem recibo, dizer "enviado, sem confirmação".
4. Versão nova (ex.: 71.0.1): só vai para análise depois do ok do Washington sobre cada campo (capturas, subtítulo, Novidades, descrição, palavras-chave).
5. Erro de loja: colar o texto exato do erro. Não resumir.
6. O que não dá para fotografar daqui (a tela da App Store) é comprovado pela leitura da API, não por print.

---

## 22. Registro de falhas de 25 e 26/12 (para o Áfricas não repetir)

1. Dizer "enviei o pacote todo" sem ler de volta na loja. Na prática: só o texto de Novidades foi enviado; capturas, subtítulo e descrição não foram conferidos. Regra: ver seção 21.
2. Dizer que o push estava sem confirmação quando o recibo "ok" já existia no registro da rodada. Regra: ler o registro antes de responder.
3. Recusar a versão nova quando o Washington pediu para fazer, e parar para pedir aprovação de novo. Regra: pedido claro de execução se executa; só para na decisão que é do Washington.
4. Mandar push de teste para todos os inscritos sem perguntar o destino. Regra: teste vai só para o celular do Washington, com o número dele conferido antes.
5. Apple não permite mudar subtítulo, Novidades e capturas de uma versão no ar. Precisa de versão nova com novo build. Regra: planejar a versão nova antes de publicar a primeira.

---

## 23. Correção do push no iPhone (26/12/2026)

- A seção 22, item 2, e o tema do app diziam que o push no iPhone estava validado. Isso estava errado.
- Em 26/12, com a permissão liberada no iPhone, o Expo recusou o envio: "Could not find APNs credentials for br.com.araraquaranews.app" (InvalidCredentials). O outro aparelho inscrito recebeu o recibo "ok".
- Causa: falta a chave de notificação da Apple (APNs) cadastrada no Expo para o app iOS. Sem ela, nenhum push chega ao iPhone.
- Para corrigir: criar a chave APNs na conta Apple e enviar ao Expo (exige login do Washington na conta Apple e ok dele). Só depois disso o aviso chega ao iPhone.
- Passo a passo para o Áfricas (e para o Araraquara News): (1) na conta Apple, criar uma chave de notificação (APNs) e baixar o arquivo .p8, guardando o ID da chave e o ID da equipe; (2) no Expo, projeto do app, Credentials, iOS, Push Notifications, enviar essa chave; (3) confirmar com um envio de teste para o iPhone, lendo o recibo na rodada. A etapa (1) exige o login do Washington na conta Apple, porque o agente não consegue criar essa chave daqui.

---

## 24. Telas da App Store: o que está feito e o que falta (26/12/2026)

Feito (gerado por redimensionamento das 8 telas de `lojas/ficha/telas`, sem revisão visual pelo agente):
- iPhone 6,7 polegadas: 1290 x 2796 (8 arquivos em `lojas/ficha/telas-iphone`).
- iPhone 6,5 polegadas: 1284 x 2778 (8 arquivos em `lojas/ficha/telas-iphone`).
- iPhone 5,5 polegadas: 1242 x 2208 (8 arquivos em `lojas/ficha/telas-iphone`).

Falta:
- iPhone 6,9 polegadas: 1320 x 2868 (ou 2868 x 1320 na horizontal). Nenhum arquivo ainda.
- iPad (todos os conjuntos que a loja lista para iPad): nenhum arquivo. As telas atuais são de celular, então precisam ser refeitas no tamanho do iPad.
- Conferência visual: o Washington precisa abrir cada imagem e dizer se é a tela atual do app. O agente não consegue confirmar isso pela imagem.
- Envio à App Store: só na versão 71.0.1, depois do ok do Washington em cada imagem. A versão 71.0.0 no ar não aceita troca de capturas.

Estado da loja (lido pela API em 25/12): as capturas antigas estão na 71.0.0 (conjuntos iPhone 6,7 com 8, iPhone 6,5 com 10, iPhone 5,5 com 10, iPad com 10 cada).

Ação para o Washington: o Áfricas precisa do mesmo tipo de conferência. Não aceitar "enviado" sem a leitura da loja.

### 24.1 Onde está cada imagem (conferido em 26/12, contando arquivo por arquivo)

Pasta: `lojas/ficha/telas-iphone` (32 arquivos no total).
- 6,7 polegadas (1290 x 2796): `tela1_6.7.png` a `tela8_6.7.png` (8 arquivos).
- 6,5 polegadas (1284 x 2778): `tela1_6.5.png` a `tela8_6.5.png` (8 arquivos).
- 5,5 polegadas (1242 x 2208): `tela1_5.5.png` a `tela8_5.5.png` (8 arquivos).
- 6,9 polegadas (1320 x 2868): `tela1_6.9.png` a `tela8_6.9.png` (8 arquivos), gerados em 26/12 por redimensionamento das mesmas telas.
- iPad: FALTA. Nenhum arquivo.

Para segunda-feira: subir na versão 71.0.1 os 8 arquivos de cada tamanho que a loja lista. Para o 6,9, primeiro gerar os 8 arquivos e conferir. Cada tamanho entra só depois do ok do Washington.

### 24.2 Telas de iPad (26/12, geradas)
- Pasta `lojas/ficha/telas-ipad`, 8 arquivos `tela1_ipad13.png` a `tela8_ipad13.png`, 2064 x 2752 (13 polegadas).
- Como foram feitas: a tela de celular foi centralizada num fundo da mesma cor, porque as telas são de celular. Não são capturas de um iPad de verdade.
- Antes de subir: o Washington confere se aceita esse formato ou se quer capturas reais do app rodando no iPad. Se o app não rodar no iPad, a alternativa é retirar o iPad da lista de aparelhos suportados.


## 16. Erros de 28/12/2026 (build iOS e envio) e como evitar
1. Versão errada no build: o `app.json` ficou em 71.0.0 e o build saiu com essa versão. Evitar: antes de cada build, conferir `version` em `app-an/app.json` (é a versão que vai para a loja).
2. Certificado iOS a cada build: `lojas/credenciais_ios.py` cria um certificado de distribuição novo em toda execução, e a chave privada fica só na pasta temporária daquela execução. A conta Apple tem limite; com o limite atingido, o build dá 409 ("already have a current iOS Distribution certificate"). Evitar: guardar a chave do certificado como segredo do GitHub (ou reusar o certificado guardado), em vez de criar outro a cada build. Pendente.
3. Assinatura remota do Expo (`credentialsSource: remote`) não funcionou: o Expo não tinha credencial iOS guardada para o app. Revertido para local.
4. Envio para análise pegou a versão errada: `lojas/enviar_apple.py` tinha a versão 71.0.0 fixa e pegava o build mais recente, sem conferir a versão do build. Mandou a 71.0.0 (já no ar) para análise, mas a análise já tinha sido concluída, então nada novo foi revisado. Corrigido: agora a versão vem de VERSAO (nos workflows `app-an-enviar.yml` e `app-an-analise.yml`), só pega build cuja versão é igual a VERSAO e recusa enviar se a versão não estiver em PREPARE_FOR_SUBMISSION. Trocar VERSAO a cada versão nova.
5. Build recém-enviado não aceita anexo: logo após o `eas submit`, o build fica em processamento e o anexo dá 409. Evitar: esperar o build ficar VALID (o `enviar_apple.py` já espera até ~25 min).
6. Leitura da loja é só consulta: `app-an-ver-versoes.yml` mostra as versões, o estado e o build de cada uma. Usar antes de qualquer envio.

Regra para qualquer app: nenhum envio para análise sem conferir (a) a versão que vai, (b) o build dela, (c) que a versão no ar não muda, e (d) o "sim" do Washington.


> Roteiro passo a passo, para seguir em qualquer app: `lojas/PASSO-A-PASSO-LOJAS.md`.
