<!-- Cópia automática do COMECE-AQUI.md. Mude lá, não aqui. -->
# COMECE AQUI (toda conversa nova lê este arquivo e só o tema do assunto)

Vale para tudo: Áfricas, Araraquara News, Portal Cidade, Acontece, Seicho-No-Ie, Hora Bus, apps e páginas pessoais do Washington.
**Está tudo conectado.** Proibido responder "não tenho acesso", "não está conectado" ou "preciso de chave" sem ter lido esta página e tentado pelo robô.

## Registro de acesso (24/12/2026, regra do Washington)
- O Claude tem acesso de leitura e de escrita ao repositório `portalafricas-jpg/automacao-africas` (anexado com add_repo, access=push). Clonar em `/home/claude/automacao-africas` e gravar direto. Nada de "não consigo gravar".
- Fontes de esporte do Araraquara News ficam em `araraquara/fontes.json`: RSS da Ferroviária (site oficial), Futebol Interior (Ferroviária e os quatro grandes), iG Esporte (RSS, filtro de times), página de notícias do iG Esporte (`https://esporte.ig.com.br/noticias/`, tipo página) e busca da Ferroviária.
- Regra de times do esporte: Ferroviária, Guerreiras Grenás, Corinthians, Santos, São Paulo e Palmeiras, masculino e feminino. Esse filtro não descarta matéria da Ferroviária.
- Quando algo falhar: consultar o robô e o registro da rodada antes de responder. Só dizer que não dá se o robô também falhar, e dizer qual erro apareceu.
- Resultado, não justificativa: o Claude faz, grava, testa e entrega. Pergunta só o que depende de decisão do Washington.

## Por que parece que não tem acesso
A conversa não enxerga as chaves, e isso é normal: elas ficam no cofre do GitHub e **só os robôs usam**. Para ler ou publicar em qualquer rede, a conversa manda o robô rodar e lê o resultado no registro da rodada:
`gh api -X POST repos/portalafricas-jpg/automacao-africas/actions/workflows/ARQUIVO.yml/dispatches -f ref=main` e depois `gh api .../actions/runs/ID/logs`.

## Ordem dos caminhos
1. Robô ou API pelo GitHub. 2. Conector do Claude (Gmail, Agenda, Drive, Docs, Planilhas, Slides, Canva). 3. Chrome **só** se não existir outro caminho, dizendo o motivo antes. O Instagram aberto pelo navegador não mostra nada sem login: não usar.

## O que cada caminho faz
| Preciso de | Caminho |
|---|---|
| Publicar matéria no Áfricas | gravar no RSS da categoria, em `feeds/` (robô `robo.yml`). Nunca pelo painel |
| Publicar matéria no Araraquara News | gravar no RSS, em `araraquara/feeds/` (`araraquara.yml`; matéria avulsa: `an-publicar-materia.yml`). Nunca pelo painel, que pede captcha |
| Revisão das notícias recusadas (Áfricas e Araraquara News) | `ferramentas/revisao_recusadas.py`, dentro de `robo.yml` e `araraquara.yml`, das 6h às 23h59, a cada duas horas |
| Fontes do Araraquara News | `araraquara/fontes.json` (sites, Instagram e XML das prefeituras, tudo no mesmo arquivo) |
| Redes do Áfricas (Instagram, Facebook, TikTok, LinkedIn, Threads, YouTube) | `redes.yml`, `tiktok.yml`, `linkedin.yml`, `linkedin-pagina.yml`, `threads.yml`, robôs `yt-*.yml` |
| Redes do Araraquara News e Portal Cidade | `an-redes.yml` |
| Esporte do Araraquara News no Instagram @narradordiegosouza (Story e Reels, mesmo texto do AN, sem feed) | `araraquara/narrador_esporte.py`, workflow `narrador-esporte.yml` (a cada 15 min, Python 3.12); liga e desliga em `araraquara/narrador-esporte-config.json` (31/12/2026) |
| Seicho-No-Ie Araraquara (copia o perfil oficial) | `seicho.yml`, pasta `seicho/` |
| Ler posts e números de qualquer Instagram profissional | consulta oficial da Meta dentro de um robô (exemplo: `ferramentas/teste_fotosclientes.py` com `teste-legendas.yml`) |
| Comente APP e respostas | `comentarios.yml` (Instagram e Facebook, a cada 2 minutos) |
| Páginas pessoais do Washington | `ao-vivo.yml`, com conta "pessoal" |
| E-mails: africas, contato e redacao do Áfricas, e os do Araraquara News | conector Gmail da conta principal; leitura automática em `triagem.yml` |
| Resultados das redes e painel | `metricas.yml` (7h), `painel-numeros.yml` |
| Links prontos para os grupos do Facebook | `grupos.yml` (dias úteis, 8h) |
| Narração grátis (voz masculina e feminina aprovadas) | `narracao.py`, `teste-voz.yml` |
| Fotos | Drive (Biblioteca Araraquara News e pastas do Áfricas) e banco de fotos dos robôs |
| Biblioteca de fotos de pessoas do Áfricas (guarda e confere sozinha) | `biblioteca/indice.json`, `ferramentas/biblioteca_pessoas.py`, dentro de `robo.yml` |
| Rodízio de clientes no site do Araraquara News | `araraquara/clientes.json` e, no repositório aplicativo-africasplay, `an/clientes.js` |
| Aviso por e-mail a cada clique no WhatsApp do rodízio (Galpão) | worker `cloudflare/clique.js` (clique-an) e `araraquara/cliques_an.py`, workflow `an-clique-avisos.yml` (a cada 5 min) |
| Apps e lojas (Google Play, App Store, Expo, Firebase, AdMob) | conectados; `app-an/PLANO.md` e `app-an/RECEITA-DOS-APPS.md` |
| Publicar app nas lojas (Android, Apple, app novo: Áfricas, Hora Bus) | ler antes `lojas/RELATORIO-LOJAS-LICOES.md`; registrar cada etapa nele (dificuldade, ajuste, acerto) |
| Hora Bus | `bus/RELATORIO-ONIBUS.md` |
| Páginas e formulários (Cloudflare e aplicativo.africas.com.br) | `formulario-publicar.yml`, `paginas-publicar.yml`, repositório aplicativo-africasplay |

## Links que ele usa
- **Washington — Enviar material** (página manual, serve a todos os sites: Áfricas Play, Araraquara News e as próximas, como A Grande Travessia): https://claude.ai/artifact/6jLYBJTzLgvwpZmQJ3ehc8. É para o que ele recebe na rua ou no WhatsApp. Destinos: Áfricas, Araraquara News e eventos. Vídeo: a página envia pelo mesmo caminho das fotos (base64, até 20 MB). Araraquara News: Aprovar post no feed e Reels publicam no Facebook e Instagram do Araraquara News pelo ao_vivo.py (conta "araraquara"); story ainda não (falta arte própria). Não é o caminho do que o robô pega dos sites ou do e-mail (esses já são automáticos: RSS e triagem).
- **Painel Áfricas Play:** https://claude.ai/artifact/QPjUM2rGmoMx2c8hexoTGu
- Mesa do TikTok: https://aplicativo.africas.com.br/tiktok/
- Formulário das assessorias: https://formulario-africas.africasplay.workers.dev
- Prévia do app Araraquara News: https://app-araraquara.africasplay.workers.dev

## O que NÃO está ligado (só isto)
Notificação do app pelo OneSignal, Google Analytics, AdSense e Ad Manager nos robôs; Flickr do Ministério da Igualdade Racial; X (não será pago). TikTok publica como rascunho até sair a auditoria. Facebook do Araraquara News com limite temporário da Meta (22/12/2026). Áudio e vídeo do WhatsApp só com ele mandando o arquivo.

## Temas: abrir SÓ o do assunto pedido
Cada tema tem o que está pronto, como se faz, as decisões do Washington e o que falta. Se ele falar de algo feito em outra aba, a resposta está no tema. Se uma skill disser diferente do tema, **vale o tema**, que é atualizado todo dia.
<!-- TEMAS -->
| Abrir | Quando o assunto for |
|---|---|
| `temas/araraquara-news-site.md` | matéria, fonte, prefeitura, RSS, categoria, vagas de emprego, agenda, cinema, previsão do tempo, foto de matéria |
| `temas/araraquara-news-redes.md` | post, carrossel, Reels, legenda, repetido, Instagram, Facebook, Comente APP do Araraquara News |
| `temas/clientes-publicidade.md` | rodízio de clientes, Galpão, Unimed, Skinão, banner, Divulgue sua loja, venda, Base de Clientes, Pix |
| `temas/africas-site.md` | matéria do Áfricas, categoria, linha editorial, foto, fontes do portal |
| `temas/africas-redes.md` | Instagram, Facebook, TikTok, LinkedIn, Threads, Comente APP, carrossel e legenda do Áfricas |
| `temas/videos-youtube.md` | vídeo, Reels, Short, YouTube, voz, narração, música, Calendário Afro, Radar |
| `temas/app-araraquara-news.md` | app do Araraquara News, lojas, prévia, notificação, trailers, rádio, áudio das matérias |
| `temas/app-africas.md` | app Áfricas, nova versão do app, lojas, notificação do Áfricas |
| `temas/hora-bus.md` | Hora Bus, ônibus, linhas, horários, CTA, NovoCard, passageiro |
| `temas/assessorias-emails.md` | assessoria, e-mail, pauta recebida, formulário, convite, resposta de e-mail |
| `temas/eventos.md` | feira, evento, Expo, CASE, palestra, cobertura, Enviar material |
| `temas/painel-e-robos.md` | painel, gasto, crédito, erro de robô, alerta, espaço do GitHub |
| `temas/seicho.md` | Seicho, replicar post do perfil oficial |
| `temas/paginas-pessoais.md` | Instagram, Facebook e LinkedIn pessoais, conteúdo como CEO |
<!-- /TEMAS -->
- **Site: RSS até a API.** Hoje o site recebe matéria só pelo RSS. Quando o site liberar a API que está em desenvolvimento, o Claude migra do RSS para a API sem pedir autorização e avisa o Washington depois.
- Antes de produzir qualquer peça: `PADROES.md` e a linha editorial.
- `CONEXOES.md` e `estado/ESTADO.md` são históricos grandes: nunca ler inteiros, procurar com `grep`.

## Regras de trabalho
- **Resultado, não narração (regra do Washington):** antes de qualquer ação, faça sem narrar. Não conte o passo a passo, não explique o que está tentando, não avise erro intermediário nem tentativa. Entregue só o resultado (o que ficou pronto e funcionando) e, se precisar dele, a pergunta curta. Não gaste crédito explicando trajetória.
- Uma etapa por vez; termina, ele valida e não volta. Prévia antes de publicar. Responder em português, resultado primeiro, sem gastar crédito à toa.
- **Nome das abas:** mesma linha de assunto, mesmo nome com número: "Hora Bus", "Hora Bus 1", "Hora Bus 2". Só muda o nome se o assunto for outro, e o Claude avisa.
- **Quando ele validar uma etapa** ("finalizado", "sim", "ok"): na mesma hora, sem perguntar, atualizar o tema: a etapa sai de Falta e o jeito aprovado entra em Como está hoje (trocar o que ficou velho, não acumular; até 6 mil caracteres). Conexão, robô ou link novo entra também nesta página. Assunto novo: criar o tema em `temas/temas.json`.
- **Garantia:** o robô `temas.yml` renova a cópia CLAUDE.md a cada mudança deste arquivo e relê todo dia, às 5h20, o que as conversas mudaram e atualiza os temas que alguém esqueceu.
- **Ao trocar de aba:** o texto de passagem tem só nome da aba, "leia COMECE-AQUI.md", o que ficou pronto e o próximo passo.
- Repositório público: nada de chave, senha, e-mail pessoal, telefone ou conversa.

## Natal (registrado em 25/12/2026, pedido do Washington)
- Todo dia 25 de dezembro, às 06h (Brasília), o robô `natal-post.yml` publica o post de Feliz Natal no Instagram do Áfricas Play e do Araraquara News (`ferramentas/natal_post.py`, imagens em `natal-stories/`). Os stories de Natal não se repetem sozinhos (só o post).
- Em 2026 o Facebook do Araraquara News ficou bloqueado pela Meta (erro 368); o post do Facebook fica para quando a limitação passar.
- Android do Araraquara News (Google Play): `app-an/RELATORIO-ANDROID.md`.

## Regras de texto (registrado em 31/12/2026, pedido do Washington)
- Toda matéria: sem rodapé de "mais informações", "site oficial" ou "leia mais" no fim; fonte só no texto, quando indispensável (link de inscrição ou ingresso). Regra completa em `PADROES.md` (seção "Matéria sem rodapé"). Aplicada em `robo.py`, `araraquara/robo_an.py` e `ferramentas/triagem_auto.py`.
- Memória do Claude: a regra também está em `/topics/redacao-regras.md` (arquivo mais recente). `/preferences.md` está lotado e não aceita mais linhas.
