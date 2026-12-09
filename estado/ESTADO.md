# ESTADO DO ÁFRICAS — Hub Central (fonte única de verdade)

Toda aba/conversa do Claude que trabalha no Áfricas segue duas regras:
1. **Ao começar:** lê este arquivo (e só a seção da sua frente em `estado/pendencias/`).
2. **Ao terminar:** acrescenta UMA linha em "Diário das abas" (data, aba, o que mudou, quem precisa saber).

O que os robôs publicam fica registrado sozinho em `estado/publicadas.json` (portal) e `estado/posts-redes.json` (redes).
Conexões e chaves: `CONEXOES.md`. Painel: https://claude.ai/artifact/QPjUM2rGmoMx2c8hexoTGu (dados na planilha "Painel Áfricas Play — dados (não apagar)").

## Prioridade da semana (definida por Washington em 02/12/2026)
- **Qua 2/12:** só o que protege a Expo (travas de qualidade, Expo no ar, painel conferido).
- **Qui 3 e Sex 4/12:** só o protocolo de eventos (Expo África Brasil e Afro Cubo Day). Todo o resto congelado.
- **Sáb 5 a Seg 7/12:** sem crédito do Claude; robôs rodam sozinhos; aprovação de segunda de manhã.
- **Ter 8/12, 19h (crédito renova às 18h):** bloco pesado (lista em `estado/pendencias/2026-12-01-relatorio-geral.md`, parte "Terça 19h").
- **Economia de crédito:** não colar relatórios longos em várias abas; material do evento em blocos; texto copiado em vez de print; nada de navegador quando há API.

## Ordem das fases (Fase 2 em diante, definida por Washington em 09/12/2026)
1. Painel de verdade: FECHADO em 09/12 (números reais, botões que aplicam, fila com foto, categoria automática).
2. Robô da triagem do redacao@ (lê, responde pelos modelos, segura as redes, manda prévias para a fila do painel). Primeiro teste: todas as pautas não respondidas.
3. DIVULGAÇÃO do que estamos criando (pedido de Washington, 09/12): mostrar que o Áfricas oferece ferramentas exclusivas entre os sites negros, por exemplo o atendimento às assessorias (cadastro, formulário, collab, cobrança automática), como ferramenta do portal criada pelo Áfricas para formar uma comunidade. Onde: Instagram pessoal e LinkedIn pessoal do Washington (primeira pessoa, como CEO) e LinkedIn do Áfricas. Junto: estudar o que sai em cada rede para aproveitar todo o conteúdo diário. Entra logo depois da triagem, ou dentro de uma fase em que se encaixe (ex.: redes).
4. Redes: filtro de repetição, prioridade por engajamento, cortar posts sem apelo.
5. YouTube: grade das 12h e 19h, Shorts e vídeos com várias fotos, capas antigas.
6. Biblioteca: conferir as fotos "a conferir".
7. Por último: Política dentro do Radar e a categoria Carnaval.

## Regras inegociáveis em vigor (02/12/2026)
- Sem foto real e adequada da pessoa ou do fato: **não publica** (portal, redes e matéria manual). Trava no código.
- Foto sem nitidez, pequena, print de tela ou fora do tema: **não sai** nas redes. Trava no código (`redes.py`, `SemFotoBoa`).
- Banco de imagens genérico (Unsplash) **suspenso** (`robo.py`, `BANCO_GENERICO_LIGADO = False`). Reavaliar depois, junto com o Canva.
- Formato narrado sem narração **não publica** (`video.py`, `SemNarracao`); proibido puxar material antigo "da gaveta".
- Conferência foto × nome em toda peça; foco na pessoa negra; sem siglas na narração; nada de data/"hoje" dentro do vídeo.

## Bloqueios e situação por frente
| Frente | Situação em 02/12/2026 |
|---|---|
| Expo | Termina em 4/12 (sem programação a partir de 5/12; o menu Expo sai do site). Afro Cubo Day (4/12): material do Áfricas agendado (campanhas/afro-cubo-day/2026-12-04), Reels pessoal no ar e LinkedIn pessoal postado à mão pelo Washington; LinkedIn do Áfricas ainda não liberado, texto guardado em campanhas/afro-cubo-day/2026-12-04/linkedin-africas.txt para postar quando liberar. Pós-evento pelo protocolo: matéria de fechamento CANCELADA por Washington em 04/12 (o 2º dia saiu como matéria às 19h de 4/12); prévia do balanço pessoal em 5/12 10h07, vídeos da Expo apagados do depósito de mídia a partir de 6/12 (limpar_midia.py). As fotos dos palestrantes ficam (assets/materias/expo) e já estão na biblioteca. Campanha no ar: 1/12 completa; 2/12 rodando (stories, matérias 9h e 15h, carrossel 20h, Reels 21h com vídeo pronto); 3/12 pronto (matéria 9h, Reels 13h); 4/12 completo (campanhas/expo-dia2: story 18h, matéria 19h, carrossel 20h, Reels e Short 21h). |
| Painel | 09/12: PAINEL DE VERDADE (Fase 2, partes A, B e C fechadas). Números reais e gráficos (painel_numeros.py, a cada 30 min), botões que aplicam (painel_acoes.py: rascunho AFRICAS-ACAO no Gmail → robô → etiqueta painel-status) e fila de aprovação com foto (painel_fila.py → etiqueta painel-fila). Qualquer robô ou o Claude põe peça na fila gravando estado/painel/fila/<id>.json (campos no topo do painel_fila.py). Correções pedidas no painel: estado/painel/correcoes.json (a próxima rodada do Claude lê). Planilha do painel aposentada. |
| Calendário Afro | 08/12: fichas, roteiros (curto e completo), fotos conferidas e decupagens dos 7 episódios de 15 a 21/12 prontos em calendario/2026-12/ (aguardam o "sim" do Washington na quarta). Robôs genéricos prontos (calendario-montar.yml: sábado 2h verticais Reels+Shorts, domingo 2h deitados), só montam roteiro com "aprovado": true. Estreia em 15/12 (ou 20/12). |
| Redes | Travas de foto e narração ligadas em 02/12. Repetição e prioridade por engajamento: terça. |
| YouTube | Grade 12h/19h, contador de inscritos e vídeos com várias fotos: terça. Capas antigas PAUSADAS (02/12): os 9 vídeos (pasta ensaio/capas-novas) estão com teste A/B de capas em andamento no YouTube Studio, e o YouTube recusa a troca (erro 403). Só tentar de novo depois que o Washington confirmar que os testes terminaram. |
| Assessorias | Campanha parada: terça. |

## Biblioteca de fotos
- Lista em `biblioteca/indice.json` (montada por `ferramentas/biblioteca_montar.py`, sem usar o Claude): até 15 fotos por pessoa ou lugar.
- Só usar foto com status "conferida". As "a conferir" passam pela conferência foto × nome na terça (robô com visão).

## Tarefas agendadas do Claude (gastam o crédito do plano)
- Atualização do painel 7h29: de segunda a quarta até terça 8/12 (pausada qui e sex). Na terça: virar robô do GitHub sem crédito; Claude só quando houver erro.
- Cobranças de evento (qui e sex 16h59), Groover e vinheta (seg 9h): viraram alarmes no Google Agenda (sem crédito).
- Fábrica (cliques do painel e limpeza do histórico): passou para terça 8/12 18h20.

## Diário das abas (uma linha por mudança, mais nova em cima)
- 09/12/2026 17h40 · Fase 2 · CAMPANHA DE CONVITES (campanha_convites.py, campanha-convites.yml, acionada a cada 7-8 min): grupos 1) publicaram nos últimos 15 dias, 14 (textos curtos: evento futuro = vídeo-convite + entrevista 3 dias depois; senão entrevista; detalhes e áudios 5/6 no bloco 'O pedido para vocês' da página) — LIGADO; 2) escolas de samba, 45 e-mails; 3) paradas, 295 (modelo 1 com frase nova); 4) convidados, 30 (texto a decidir: são instituições). 15 por hora, grupos 2-4 só 9h-18h seg-sex e só com o 'ligar'. Testes sem marca no assunto. Maria Eduarda (Criativos PR) recebeu o modelo 1 a pedido. Lembretes 2 e 3 do modelo 1: a fazer antes de vencerem · todas as abas.
- 09/12/2026 · Fase 2 · Washington: o painel está com informação demais e pouca ação ("frankenstein"). SIMPLIFICAR NA PRÓXIMA TERÇA (crédito renova): menos alerta, mais ação, só o essencial. Até lá, nada de cartão novo de leitura no painel; prioridade é colocar a fábrica em uso e fechar as assessorias por completo hoje · todas as abas.
- 09/12/2026 · Fase 2 · Painel · Washington: categoria do site AUTOMÁTICA (vale a do robô; troca só se quiser) e botão "Aprovar todas" na fila; não aprovar uma por uma. Fase nova 3 (Divulgação das ferramentas exclusivas) na Ordem das fases · todas as abas.
- 09/12/2026 · Fase 2 · Painel e robô da triagem · Painel de verdade FECHADO (A números e gráficos reais; B botões que aplicam em até 15 min; C fila com foto, matéria pronta aprovada com escolha da categoria e publicada 5 min depois, agendadas com Pausar/Liberar, chaves do Automático valendo; matéria pronta nunca no automático). Acionador no redes.yml (cron-job.org) garante painel-numeros, painel-acoes e ao-vivo, que o agendador do GitHub rodava só a cada 12 h. Threads sem permissão de números. Próximo: robô da triagem (põe as prévias em estado/painel/fila) · todas as abas.
- 09/12/2026 · Fase 2 (assessorias) · Regra da espera pelo material (carrossel/story/vídeo esperam a assessoria; texto 3 cobrança; agendados), trava das redes corrigida no modo publicar, carrossel com todas as fotos + biblioteca, casos das assessorias no PROTOCOLO.md, textos 3 e 4 aprovados. Corre dos Crias publicado (redes até a véspera 11/12 12h). Cáren Cruz pronta em materias/prontas. Calendário Afro 15–21/12 APROVADO (robôs montam sáb e dom 2h). Lote de pautas espera o robô da triagem · todas as abas.
- 08/12/2026 · Calendário Afro (tarefa de terça) · Semana 15–21/12: 7 pastas com ficha.md (fatos com fonte), roteiro.json (curto e completo), busca.json, imagens conferidas e decupagem.json. Robôs genéricos video-hyperframes/calendario_episodio.py e calendario_episodio_deitado.py + calendario-montar.yml (sáb/dom de madrugada, só aprovados; Reels e Shorts em arquivos separados com a tela final padrão). E-mail de validação enviado; item no painel. Nada publicado nem agendado · Washington (validar na quarta).
- 05/12/2026 · Expo (balanço pessoal, tarefa agendada) · Prévia enviada por e-mail ("Prévia para aprovar: seu balanço da Expo"): LinkedIn "3 aprendizados" (231 palavras, só fatos das matérias, sem falas atribuídas) e roteiro de Reels com VID_20261203_174758527 (fala) + apoio da pasta Drive "Expo 2026 - Dia 1". Pasta "Washington — Expo" segue vazia; sem áudio/texto dele no Gmail. Nada publicado; aguarda "sim" · aba Expo.
- 03/12/2026 · YouTube (playlist Expo) · Playlist da Expo reordenada do mais recente para o mais antigo. Robô novo yt-ordenar-playlist.yml (botão no GitHub, campo "nome") para ordenar qualquer playlist; vídeos novos das playlists "Expo" e "Afro Cubo" agora entram no topo automaticamente (youtube.py, NO_TOPO) · aba YouTube.
- 03/12/2026 · Expo (vídeo de abertura) · Vídeo do Washington tratado (sem pessoas brancas, sem a cartela com data, logo no canto) e agendado para 3/12 às 8h em campanhas/expo-abertura: Reels no Instagram e no Facebook com "Comente APP" e Short no YouTube com "APP Áfricas Play" (playlist Expo). Vinheta de 6 s para abrir os vídeos da Expo no galho midia (campanhas/expo-abertura/2026-12-03/vinheta.mp4). REGRA NOVA: todo vídeo termina com a tela final padrão do Radar (campanhas/PADRAO-VISUAL.md); Comente APP agora atende os Reels de campanha · todas as abas que fazem vídeo.
- 02/12/2026 · Afro Cubo Day · Carrossel de 16 telas (20h30) e Short de 35 s (21h30, Reels e YouTube Shorts, playlist nova "Afro Cubo Day") agendados em campanhas/afro-cubo-day/2026-12-03, só nas redes do Áfricas, collab @cubo.network @iambrunobrigida @sebraeforstartups; horários deslocados para não bater com o carrossel (20h) e o Reels (21h) da Expo · aba Expo e Gerente.
- 02/12/2026 · Afro Cubo Day · Primeiro teste real da postagem rápida OK: card "Eu vou participar!" publicado no @africasplay e Facebook do Áfricas, no Instagram/Facebook pessoais (robô, conta pessoal nova no ao_vivo.py) e no LinkedIn pessoal (Chrome). Botão Aprovar da página corrigido (foto sempre em JPG); prévia com escolha Áfricas/Pessoal · todas as abas.
- 02/12/2026 · Afro Cubo Day · Expo África Brasil cadastrada na página Enviar material: programação dos dias 3 e 4, 20 palestrantes com foto conferida (assets/materias/expo) e plano do evento com 13 peças (as agendadas no robô aparecem como Aprovada). Anna Almeida duplicada apagada no Cubo · aba Expo.
- 02/12/2026 · Afro Cubo Day · PEDIDO PARA TERÇA EM DIANTE (Washington): juntar a página Enviar material ao painel (vale para eventos e qualquer atividade de rua); quando for evento, botão para ele autorizar e o evento aparecer atualizado também nas landing pages por cidade (aplicativo.africas.com.br). Não fazer antes da adaptação do painel · Gerente.
- 02/12/2026 · Afro Cubo Day · Página "Enviar material — Áfricas" (https://claude.ai/artifact/6jLYBJTzLgvwpZmQJ3ehc8): destinos Dia a dia e eventos (Afro Cubo Day cadastrado), fotos de palestrantes, postagem rápida com prévia feita pelo Claude dentro da página e botões Aprovar story/post/Reels. Aprovar grava rascunho AFRICAS-PUBLICAR no Gmail; robô novo ao-vivo.yml (a cada 5 min, sem crédito do Claude) publica e grava o resultado na etiqueta aovivo-status · todas as abas.
- 02/12/2026 · Gerente · Painel com números reais: robô painel-numeros.yml (a cada 30 min, sem crédito do Claude) grava na etiqueta painel-dados do Gmail (sem enviar e-mail; ficam as 3 últimas); o painel lê ao abrir e no botão "Atualizar agora". Banco D1 "painel-africas" criado na Cloudflare (vazio; a chave da Cloudflare do GitHub não está valendo) · todas as abas.
- 02/12/2026 · Gerente · Biblioteca de fotos criada (89 nomes, 118 fotos, 20 conferidas); tarefas agendadas enxugadas; pós-Expo definido · todas as abas.
- 02/12/2026 · Gerente (conversa geral) · Travas de foto/narração e Unsplash suspenso no código; Hub Central criado; relatório de 01/12 organizado por frente · todas as abas.

- 09/12/2026 (noite): e-mail da conta saiu de dentro dos robôs; agora vem do Secret GMAIL_CONTA (criado pelo Washington). Campanha de convites automática: grupos em sequência sozinhos (1 > 2 > 3 > 4), respostas da página e do e-mail param os lembretes (recusa sai do cadastro; resposta vira cartão no painel), lembretes 2 e 3 dos grupos 3 e 4, texto do grupo 4 (instituições), 6 perguntas. Triagem etapa 2 feita à mão: Olodum, Periferia do Futuro, Nosso Kilombo, Axé Colorido, exposição Katendê (aprovadas), Gilberto Gil/Planeta Brasil e Ocupa Dicró (na fila). Texto 2 na fila: Itaú Cultural e Prêmio SIM. FALTA: texto 5 com página de pedido de fotos (Valesca, Afrikanizm, Hackathon Black Money) e a triagem automática a cada 15 min (etapa 2 no robô).
- PRÓXIMA SESSÃO (Washington, 09/12 noite): é a primeira coisa a fazer quando começarmos a trabalhar, sem horário marcado. Terminar 100% das assessorias: (3) fechar a fase e entregar o texto de passagem da Fase 3 (Divulgação) e (4) triagem automática dos e-mails novos das assessorias (matéria entra direto, com botão Pausar), mais o texto 5 com página de pedido de fotos. Matérias de assessoria já entram sozinhas desde 09/12 (painel_acoes.py, 30 min, botão Pausar).
