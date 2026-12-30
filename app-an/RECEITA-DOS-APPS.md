# Receita dos apps (Araraquara News → Áfricas Play e os próximos)

Pedido do Washington em 17/12/2026: guardar tudo o que aprendemos construindo o app do Araraquara News para usar na
construção do app do Áfricas Play e de outros apps. Este arquivo junta as abas de construção; o histórico dia a dia
fica em app-an/PLANO.md. Toda aba nova de app deve ler este arquivo antes de começar.

## 1. Como trabalhamos (regras do Washington)
- Básico bem feito, rápido e com o mínimo de crédito. Uma fase de cada vez; ele valida e a fase fecha. Não se volta a uma
  fase fechada, salvo se for extremamente necessário.
- Quem faz é o Claude; ele só autoriza. O Claude constrói direto no app, testa antes de publicar e manda fotos das telas
  na conversa (não manda maquete separada).
- O Claude atua como especialista em layout de app e traz as tendências do mercado, sem viajar em ideias.
- Ícones de traço numa cor só. Nada de emoji, nada de saudação ("Bom dia"), nada com cara de "feito por IA"
  (caixas cinzas em tudo, degradês gratuitos, textos genéricos de venda).
- Fotos só da nossa biblioteca (Drive) ou dele, sempre conferindo se a foto bate com o nome ou o assunto. Nada de banco
  de imagens genérico.
- Vídeo abre dentro do app. Só sai do app link de compra ou de reserva (ingresso, por exemplo).
- Nunca pedir chave: as chaves ficam no cofre do GitHub (e o robô copia para o cofre do Cloudflare quando precisa).
- Quando a conversa fica grande: propor aba nova com nome e texto de passagem prontos.

## 2. Estrutura técnica
- Um código só, várias "roupas": app-an/ é o Expo (React Native) e marca.js é a roupa do Araraquara News
  (cores, logo, categorias, blocos, políticos, passos extras da abertura, AdMob). O app do Áfricas Play é outra roupa.
- Prévia web publicada no Cloudflare Workers (grátis): app-an/servidor/worker.js + wrangler.toml. Cada envio para
  app-an/ republica pelo robô .github/workflows/app-an-previa.yml. Rotas /api/* passam primeiro pelo worker
  (run_worker_first), o resto é o app.
- /api/home junta: RSS geral do site (só 15 itens) + matérias da semana do nosso robô (publicadas.json do repositório) +
  arquivo próprio no KV do Cloudflare (150 matérias; falecimentos 30 dias) + Instagram (API da Meta) + YouTube por
  RSS público, sem chave (canal de jogos, TV Câmara) + filmes do cinema + tempo (Open-Meteo).
- Fotos leves pelo wsrv.nl: nos cartões, recorte mirando o rosto/pessoa (a=attention) para não cortar cabeça; dentro
  da matéria, foto inteira no formato original.
- Áudio das matérias: robô app-an-audios.yml grava com a voz do Radar (VoxCPM2, grátis, torch 2.8.0 fixo) e guarda no R2.
- Joinha (curtida): RETIRADO em 18/12/2026 (Washington: básico bem feito; enfeite que dá trabalho fica para depois). Ler depois: salvo no aparelho.
- KV do Cloudflare (grátis: 1.000 gravações/apagamentos/listagens por dia, 100 mil leituras): gravar só quando algo mudou; nada de contador por toque; dados dos inscritos nos avisos vão como metadados da chave (uma listagem traz todos, sem uma leitura por celular).
- Leitura diária de site de terceiros (ex.: Moviecom) é feita pelo próprio servidor do app no Cloudflare, uma vez por
  dia às 6h (gatilho cron), guardada no KV; se o site cair, fica a última lista conferida.
- Teste local antes de cada envio: exportar a versão web e abrir num navegador de teste procurando erro de página.
  (Em 17/12 a Home ficou em branco por uma função apagada sem querer; desde então nada vai ao ar sem esse teste.)

- Navegação: pilha de telas montadas (as anteriores ficam escondidas por baixo); voltar do app, do celular (BackHandler) e do
  navegador (history) fazem o mesmo e devolvem a pessoa ao ponto onde estava. Nunca voltar para a Home no topo.

## 3. Telas e padrões aprovados
Abertura (onboarding)
- Fotos reais da cidade; selo em pílula vermelha (NOVIDADE, URGENTE, EXCLUSIVO, AGENDA CULTURAL); palavras-chave do
  texto em negrito vermelho; lista de vantagens com "v" animado.
- Gatilho forte e verdadeiro (ex.: "Ônibus com atualização em tempo real", não "Nunca mais perca o ônibus").
- Último passo: "Monte seu app" — "Ele vai ficar com a sua cara". Mínimo de 4 assuntos no topo, na ordem que a pessoa
  quiser; o olho esconde um assunto; alertas urgentes aparecem sempre.

Home
- Faixa fina do vídeo no topo (miniatura, rótulo curto, "Expandir"), com escolha automática: sessão da Câmara na terça,
  jogo do dia, estreia da semana de quinta a domingo, senão o vídeo do dia; o admin poderá fixar um.
- Abas de assunto com risquinho vermelho embaixo (padrão do Áfricas), sem pílula.
- Destaques do dia por peso editorial (nota do robô, assunto local, menos rotina), não pela ordem do RSS; ponta do
  próximo cartão, sem seta. Matéria repetida some no servidor.
- Blocos por assunto: foto grande com selo do assunto + 3 a 5 linhas (assunto em vermelho pequeno, título, hora,
  marcador de salvar). Cada bloco tem o que é dele: Cidade com Falecimentos (com "Ver todos"), Esporte com o canal de
  jogos, Cultura com Agenda (Agenda / Sextou / Fim de semana) e Filmes da semana (sobem na quinta e de sexta a
  domingo), Política com a fileira de fotos dos políticos e a TV Câmara.
- Instagram em carrossel com altura fixa e a arte inteira (nada de cortar título).
- Publicidade no meio e "Últimas postagens" no fim. Nada de "Atualizado há... puxe para atualizar".

Matéria
- Foto de ponta a ponta no topo e crédito; categoria no topo da tela; "Aa", compartilhar e salvar discretos no topo.
- Título, linha fina, autor (ou Redação), data e hora; "Ouvir a matéria".
- Texto com intertítulos (H2/H3), negrito, links, listas e vídeos do YouTube dentro.
- Fim: "Gostou da matéria?" (Ler depois, Compartilhar), publicidade e "Mais de {assunto}".

## 4. O que ficou para as próximas fases
- Ônibus: dados reais da empresa (pontos, ruas, GPS, painel de avisos); a promessa de "tempo real" depende disso.
- Notificações: urgente, ônibus, sessão da Câmara começando.
- Publicidade e números (AdMob conectado só leitura; Ad Manager depois).
- Tocador de áudio nativo e AdMob real no app instalado (fase de publicação).

## 5. Para o app do Áfricas Play
- Começar por uma roupa nova (marca do Áfricas) no mesmo código; reaproveitar abertura, Home por blocos, matéria,
  áudio e o servidor do Cloudflare.
- Trocar as fontes: RSS por categoria do portal africas.com.br, canal do YouTube do Áfricas, Calendário Afro, eventos.
- Seguir as regras editoriais do Áfricas (PADROES.md e regras fixas): foco na pessoa negra nas fotos, nada de foto de
  banco genérico, conferência foto × nome.

## Lição: toque no aviso tem de abrir a matéria (29/12/2026, Araraquara News)
Todo app novo (Áfricas, Hora Bus e os próximos) já nasce com isto, para não repetir o erro:
- Ler o aviso que abriu o app fechado (`Notifications.getLastNotificationResponseAsync()`), além de escutar os toques com o app aberto.
- Guardar o toque como pedido pendente e só abrir a tela quando o app estiver pronto (dados carregados e abertura vista).
- Procurar a matéria pelo id; se não estiver na lista do celular, baixar a lista nova uma vez antes de desistir.
- Testar no celular nos três jeitos: app fechado, em segundo plano e aberto.
- Detalhe: app-an/RELATORIO-AVISO-ABRE-MATERIA.md

## Publicação nas lojas (Android, 29/12/2026)
- Passo a passo completo e links: `lojas/RELATORIO-LOJAS-LICOES.md` (seções 1 a 6) e o relatório em PDF da aba de 29/12.
- compileSdk e targetSdk: as bibliotecas do Expo exigem compileSdk 37 ou mais; a Google exige targetSdk 36. Em `app-an/app.json`, no `expo-build-properties`: compileSdkVersion 37, targetSdkVersion 36.
- Antes de montar o build: corrigir o código, testar a abertura num celular real e conferir a ficha da loja. Só então montar, uma vez, com o sim do Washington.
- Telas da Google Play: proporção máxima de 2:1 (ex.: 1080 × 1920). Enviar só as capturas com `play-telas.yml`, que não publica nada.
- Declaração de notícias: com agregador "Sim", as perguntas de tópicos e canal do YouTube não aparecem.
- Publicar só com o sim do Washington (workflow `app-an-play.yml`) e ler de volta o resultado na loja antes de dizer que foi enviado.
- Pendente: chave de assinatura Android ainda sem cópia guardada.

## Regra de adaptação (30/12/2026, pedido do Washington)
- O Áfricas é a mesma receita do Araraquara News, com roupa própria no mesmo código (`app-an/`).
- Copiar tudo do Araraquara News: abertura, Home, categorias, avisos de alerta, botões de atualização e a lógica de cada tela. Só trocar o que é do Áfricas: RSS, fotos, textos, cor, logo e passos extras da abertura.
- Não inventar. Se a lógica está no código ou na receita, usar como está. Não perguntar ao Washington o que está no código ou no protocolo.
- A faixa Urgente fica (é a mesma do Araraquara News).
- Home do Áfricas: curada à mão pelo Claude (destaques e autor de cada matéria), como decidido em 30/12.
