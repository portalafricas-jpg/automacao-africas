# PADRÕES DO ÁFRICAS — consultar ANTES de produzir qualquer peça (regra do Washington, 10/12/2026)

Mantra: **básico bem feito e tudo automático.** Nenhum vídeo, carrossel, story ou matéria é montado "do zero" ou
"do jeito que achar": primeiro abre este arquivo, acha o padrão da peça e segue. Não existe padrão para a peça?
Pergunta ao Washington antes de inventar, e o padrão novo entra aqui depois de aprovado.
Toda aba nova lê este arquivo junto com estado/ESTADO.md e CONEXOES.md.

| Peça | Padrão (arquivo) | Script que já faz |
|---|---|---|
| Vídeo de FALA (evento, bruto de assessoria, entrevista curta) | modelo CASE 27/11 + este resumo | video-ferramentas/reels_fala_padrao.py (transcrição e máscara: workflow "Ferramentas de vídeo") |
| Final de TODO vídeo | tela final do Radar (logo, "Comente APP" amarelo, selos) — campanhas/PADRAO-VISUAL.md | video.tela_final() |
| Reels/Shorts de evento | campanhas/PADRAO-EVENTOS.md + skill padrao-reels-evento-africas | expo_dia1_reels.py / afro_cubo_reels.py |
| Short de matéria única | short_materia.py (narração, HyperFrames) | short-materia.yml |
| Radar (Reels do meio-dia e das 19h) | video.py | redes.yml |
| Estilo geral de vídeo | manual-estilo-video.md | — |
| Carrossel | redes.py (fotos da matéria primeiro, mínimo 4 telas, texto diferente em cada) | redes.yml |
| Carrossel do Araraquara News | araraquara/redes_an.py, telas_carrossel: TODAS as fotos da matéria entram (foto fora da proporção 4:5 vai inteira em 1080x1350, nunca descartada), 1ª tela a foto original inteira, tela final do APP por último. Aprovado em 23/12/2026 (Ferroviária) | an-redes.yml |
| Páginas do Áfricas | skill padrao-paginas-africas (formulário das assessorias) | cloudflare/formulario.js |

## Vídeo de fala — o que não pode faltar
1. Abertura curta (1,6 s) com categoria e título sobre o próprio vídeo.
2. Fala cortada em FINAL DE FRASE, num ponto que dê ideia de fim (nunca corte seco); de preferência 20 a 45 s.
3. Áudio tratado: corte de grave, redução de ruído, voz na frente, compressão, -14 LUFS.
4. Legenda embaixo: frase curta branca, palavra falada em AMARELO; texto REVISADO (transcrição large-v3 só dá o tempo;
   trecho duvidoso vai ao Washington).
5. Palavras-chave grandes passando devagar POR TRÁS da pessoa (máscara): POUCAS, só as mais fortes (num vídeo de
   ~30 s, no máximo 2; ex.: SIMBOLOGIA e MULHERES PRETAS), entrando junto com a fala, com RESPIRO de pelo menos 2 a 3 s
   sem nada correndo entre uma e outra. Não é toda palavra que aparece escrita: palavra fraca (ex.: APLICATIVOS) fica
   de fora, senão polui (Washington, 11/12/2026).
6. Zoom suave nas falas fortes.
7. Logo à esquerda em cima; "Siga @africasplay" embaixo.
8. BAIXE O APP + selos das lojas nos últimos segundos.
9. Saída escurecendo com fade de áudio, entrando na tela final padrão (3 s). Nada de foto parada sem relação no fim.
10. Sem data nem "hoje" dentro do vídeo. Legenda das redes: "Vídeo autorizado por <assessoria>".
Publicar: prévia → "sim" do Washington → publica → confere.

## Protocolo anti-repetição v2 (aprovado por Washington em 17/12/2026) — Áfricas e Araraquara News
Vale para site e redes, em todas as entradas (fontes, buscas, assessorias, Instagram das fontes, matérias digitadas no painel). Código: mesmo_fato.py.
1. Ficha do fato: nomes de pessoas/entidades, tipo de fato e foto de cada matéria.
2. Compara com os últimos 3 dias do robô E do RSS geral do site (africas.com.br/noticias.xml e araraquaranews.com.br/noticias.xml).
3. Suspeita = mesma pessoa/nome forte (1 basta), 2 nomes em comum, ou mesma foto. O Claude confere cada suspeita.
4. Teste da virada: só entra de novo se o fato MUDOU DE ESTADO (internado → morreu/teve alta; preso → solto/condenado; concorria → venceu/perdeu; marcado → cancelado). Horário, nome do hospital, "segundo o hospital", outra fonte ou nova declaração dizendo o mesmo = MESMO fato: não publica.
5. Foto: a mesma foto não é capa de duas matérias em 24 horas. Troca por outra foto da própria matéria (Áfricas) ou da biblioteca (Araraquara News); sem outra, só publica se for virada.
6. Redes: o mesmo fato não vai duas vezes para as redes, mesmo que o site tenha duas matérias.
7. Bloqueadas ficam registradas com o motivo (sem e-mail).

## Matérias de cinema e agendas culturais: qualidade sempre (Washington, 19/12/2026)
- Regra: usar TODAS as ferramentas que tivermos. Se temos banner, trailer e texto, tudo entra na matéria do site. Nada de fazer só uma parte.
- Matéria de cinema (semana, fim de semana, estreia): para CADA filme, na ordem: banner oficial do filme (cartaz do site do Moviecom) → descritivo com as informações do filme (história, gênero, classificação, duração, horários) → trailer oficial do filme logo em seguida. Nunca um único trailer jogado no final.
- Agenda cultural (Agenda cultural, Sextou, Sábado cultural, Domingo cultural): cada evento com a sua foto ou cartaz e, se houver vídeo oficial do evento ou do artista, o vídeo junto do evento.
- Capa e recortes (site, carrossel, app): enquadrar sempre a IMAGEM principal (a pessoa ou a figura do cartaz), nunca o título escrito. Sempre tem imagem. Erro de 19/12: o recorte da capa dos Vingadores pegou só uma nuvem e não dava para saber que era o filme.
- App do Araraquara News: a imagem dos filmes no app não muda agora (só registro). O banner do filme é melhor que a capa do vídeo.
- A matéria de cinema de 19/12/2026 já publicada fica como está (o site ainda não tem API para editar).

## Legendas do Instagram: Áfricas e Araraquara News (aprovado em 22/12/2026)
- Regra única em `legenda_interesse.py`, usada pelos dois robôs. Atenção, interesse, desejo e UM pedido só: "Quer saber ...? Digite APP e receba a matéria no direct."
- Sem data, preço, endereço nem desfecho; sem pergunta genérica ao público (substitui a regra de 10/12).
- Autor do texto, crédito da foto, arrobas e hashtags continuam sempre.
- Falecimento: sóbrio, sem pergunta. Risco à saúde ou à segurança: a legenda traz a orientação e o telefone (só se estiver na matéria).
- Medir de 23 a 29/12 contra 16 a 22/12: comentários APP, envios, alcance e seguidores novos.

## Respostas aos comentários e frase quebrada: Áfricas e Araraquara News (22/12/2026)
- Falas em `respostas_comentarios.py`: variadas, em três tons (comum, notícia séria, falecimento). Não repetir as últimas.
- Só afirmar o que está na matéria; não tomar lado sobre polícia, política ou suspeito; nunca negar que as respostas são automáticas.
- Crítica continua sem resposta do robô: vai por e-mail para a redação.
- `frase_quebrada.py`: anotação de rascunho ("de 42 anos? não informado") sai do título, da linha fina e do corpo antes de publicar.

## Matérias repetidas, protocolo v3: Áfricas e Araraquara News (22/12/2026)
- Além de nome e foto, o robô desconfia do ASSUNTO parecido (`mesmo_fato.py`) e o Claude confere: mesmo fato não sai; fato que mudou de estado sai.
- Janela de 5 dias (eram 3), contando o que entra direto no site. PAT, boletim e previsão só são repetidos no mesmo dia.
- Para medir de novo: Actions > "Testar legendas (não publica)" > repetidas.

## Vagas de emprego, só Araraquara News (aprovado em 22/12/2026)
- `araraquara/vagas.py`: página única por dia (a partir das 8h10, para o carrossel sair por volta das 9h; sem 4 vagas novas, espera o alerta do dia) com um botão por vaga + carrossel. APP entrega o link da página.
- Capa: foto da empresa mais conhecida da lista (`biblioteca/fotos-empresas.json`; o robô guarda sozinho no Drive, pasta Empresas, toda foto de divulgação conferida), que escurece até o título. Sem barra preta. Sem foto da empresa, imagem de vagas do dia.
- Vaga sem empresa identificada, repetida em 10 dias ou fora da página da empresa não entra. Mínimo de 4.
- O site apaga cor de fundo: botão sempre em texto vermelho com contorno, no mesmo parágrafo da vaga. RSS do site é lido sempre em UTF-8.
- Carrossel: as 5 telas prontas em `araraquara/materias/vagas-DATA/`; nunca a arte do site. Modelo aprovado: post de 22/12/2026.

## Rodízio de clientes, Araraquara News (22/12/2026)
- `araraquara/clientes.json` tem a lista (ativo true/false). O robô lê o último post 5 vezes por dia; o site só mostra o pronto, um cliente por página aberta.
- Só a palavra "Publicidade" em cima. Aparece em todas as matérias, inclusive falecimento (decisão dele, 22/12). Dois botões pequenos na mesma linha: "Ver no Instagram" e "Divulgue sua loja" (WhatsApp).
- Cliente novo no rodízio (22/12/2026): ANTES de pôr no ar, conferir na biografia a cidade, o endereço ou o DDD 16 (o primeiro @ do Skinão era de São Gonçalo/RJ). Não rodar testes seguidos na Meta: a cota por hora é a mesma das respostas e dos posts.

## Previsão do tempo do Araraquara News (DEFINITIVO, aprovado por Washington em 24/12/2026)
Regra dele: este é o único modelo. Não criar outro, não trocar telas, cores nem música sem ele pedir.
- Vídeo em pé (1080x1920), 16 segundos, uma vez por dia, a partir das 19h30, com a previsão do dia seguinte.
- Telas, nesta ordem: capa (dia, grau e chance de chuva), manhã/tarde/noite, região (4 cidades), final preto "Escreva APP".
- Fundo: foto do céu de acordo com a previsão. Os dados entram um de cada vez e saem antes da próxima tela, sem texto em cima de texto.
- Data curta: "SEXTA-FEIRA, 25 DEZ". Nome longo de cidade em duas linhas.
- Música: musicas/noticias-1.mp3, sem narração.
- Site: capa como foto e as telas 2 e 3 no texto. A tela "Escreva APP" é só das redes, nunca na matéria.
- Se o Instagram recusar o vídeo, vão as mesmas telas em carrossel.
- Arquivos: araraquara/tempo.py, tempo_carrossel.py e tempo_video.py; publicação em redes_an.py.

## Matéria sem rodapé de "mais informações" (Washington, 31/12/2026) — Áfricas, Araraquara News e assessorias
- Nunca terminar a matéria com "Quer mais informações? Acesse o site da Câmara", "site oficial", "leia mais no site", "para saber mais, acesse" ou qualquer chamada para outro site.
- A fonte aparece só dentro do texto, quando for indispensável para o leitor (ex.: link de inscrição, ingresso ou documento necessário).
- O texto tem de ficar completo sem o rodapé: se a informação faltar, escreve-se a informação, não se manda o leitor para outro lugar.
- Regra aplicada nos redatores: robo.py (Áfricas), araraquara/robo_an.py (Araraquara News), ferramentas/triagem_auto.py (assessorias). Qualquer redator novo segue esta regra.

## Padrão Reels: vídeo vertical de matéria (Washington, 31/12/2026) — Araraquara News agora; Áfricas a partir de janeiro de 2027

Nome: **Padrão Reels**. Um só formato para os dois sites. Só troca o logo da tela final.

**Quando vale:** matéria de alerta, urgente, polícia, acidente, esporte, serviço e cultura com fato e foto boa. Sem limite de quantidade. Se a matéria vira Reels, não sai carrossel nem post dela: entram o Reels e o story (Washington, 31/12/2026). Carrossel fica só para os casos que não são Reels.
**Site:** matéria do Araraquara News segue os critérios acima sem perguntar. O Áfricas fica para depois (sem pergunta por enquanto).
**Não entra como Reels:** velório, cartaz de filme, campanha da prefeitura, vacina e horário de abre e fecha.
**Áfricas:** o noticiário das 20h já tem formato próprio e não muda.

**Passo a passo (vídeo de 15 segundos, a partir da prévia aprovada em 31/12/2026):**
1. Título: aparece como um piscar de olhos (0,5 s) e sai. A narração só começa depois que ele sai. O título é o primeiro quadro, usado como capa.
2. Foto horizontal: preenche uma janela quadrada no topo da tela (1080 x 1080), cortada para cobrir, sem barra e sem fundo borrado. A barra preta fica embaixo, toda chapada.
3. Câmera: a foto desliza devagar da esquerda para a direita e volta, uma ida e uma volta, em sincronia com a narração do fato. Para quando entra "Comente".
4. Legenda: bloco de até 4 linhas (3 ou 2 se precisar), centralizado na área preta, tamanho 120 pt, sempre com o texto inteiro visível. A palavra falada acende em amarelo e apaga quando passa. Os tempos são medidos no áudio, palavra por palavra, nunca estimados.
5. Tela final (a partir de "Comente"): logo, "Quer saber mais?", "Comente APP", "O link chega no seu direct." e os selos das lojas (Google Play e App Store). Os selos não são clicáveis. Só o logo muda entre Áfricas e Araraquara News.
6. A narração do fato termina antes de "Comente". Texto da narração sempre igual ao roteiro aprovado. Palavras reconhecidas erradas são corrigidas no texto da legenda, mantendo os tempos.

**Implementação:** ferramentas/teste_aida.py (função video, modelo C). A base da legenda entra uma vez por bloco; o amarelo entra por cima.

**Matéria com várias fotos (Washington, 31/12/2026):** usa todas as fotos. Cada foto ocupa uma tela. A foto de capa (tela 1) pode voltar na tela 2, e assim por diante, porque a capa dura só um instante. A narração e o texto ficam mais longos para dar tempo de passar todas as fotos.

**Um formato por conteúdo (Washington, 31/12/2026):** cada matéria ou agenda sai em um só formato: Reels ou carrossel. Os formatos atuais são carrossel, Reels e stories. Não sai carrossel e Reels da mesma coisa.
- **Reels narrado:** matéria de alerta, urgente, polícia, acidente, esporte, serviço e cultura, com fato e foto boa, e toda agenda (agenda cultural, agenda esportiva, cinema). Falecimento e matérias da prefeitura ficam em carrossel. A agenda vira um vídeo com cinco ou seis itens, uma foto ou cartaz por item e uma frase curta por evento.
- **Carrossel:** continua para o que já sai em carrossel hoje (velório, cartaz de filme e as peças de foto e app). Carrossel não tem envelope.
- **Demais matérias:** carrossel (sem post simples: post não é formato).
- **Stories:** continuam como estão.

**Câmera conforme o número de fotos (Washington, 31/12/2026):**
- **Uma foto:** a câmera vai e volta durante a narração.
- **Duas fotos:** ida e volta contínua; a câmera vai da esquerda para a direita na primeira foto e volta da direita para a esquerda na segunda.
- **Três ou mais:** sem ida e volta, só zoom lento, uma foto entrando e a outra afastando. Assim não dá sensação de correria.

**Voz da narração por assunto (Washington, 31/12/2026):**
- **Feminina:** cultura, entretenimento e política.
- **Masculina:** acidente, esporte e polícia.

**Critério de Reels (Washington, 31/12/2026):** vira Reels a matéria de alerta, urgente, polícia, acidente, esporte, serviço e cultura, com fato e foto boa, mais toda agenda. Continua em carrossel, como antes: falecimento, matérias da prefeitura com banner, post inteiro ou texto. Esse critério vale como está, sem o marcador de palavras do título.

**Teste de uma semana (Washington, 31/12/2026):** de 31/12/2026 a 7/1/2027, o critério de Reels acima vale como teste. Depois da semana, o Washington decide se fica.
**Texto na imagem (Washington, 31/12/2026, fechado em conversa):** se a imagem da matéria tiver mais de 15% da área com texto, a matéria continua em carrossel (o banner mais a tela do app). Vale para abre e fecha, cartaz de cinema, agenda de vacina e cultura com horário. Cultura só com foto vira Reels. A marca ou nome do próprio site na foto não conta nessa porcentagem, e foto de site oficial autorizado com marca no meio pode entrar no Reels. O número 15% foi estimado; a medição ainda não existe no robô (a função atual só conta palavras, mínimo de 5).
