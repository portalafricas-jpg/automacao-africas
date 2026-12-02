# Relatório geral de 01/12/2026, organizado por frente

Cada aba lê só a sua parte. Ao resolver um item, marque [x] e escreva uma linha no Diário do `estado/ESTADO.md`.

## Painel (sistema de administração)
- [x] Diagnóstico (02/12): a segunda não atualizou porque o crédito do Claude acabou e a tarefa das 7h29 falhou. Na quarta, a tarefa rodou normalmente.
- [ ] O número de inscritos do YouTube (702) e o de seguidores do Instagram estão **escritos fixos** no código da página. Não existe contador de 3 em 3 minutos: a página lê a planilha a cada 2 horas. Terça: ligar os números de verdade.
- [ ] Botões (aprovar, pausar, corrigir) ainda **não aplicam nada**: só gravam o clique na planilha. Terça: robô do GitHub que lê os cliques e aplica (tarefa já preparada para 7/12).
- [ ] "Para aprovar" sem imagem e sem nada pronto: ligar a fila de verdade com prévia.
- [ ] **Pedido de 02/12:** o painel passa a ser o lugar de gerenciar tudo (menos as abas):
  - área por menu (ex.: Expo, Eventos, Cubo) onde Washington **sobe fotos, vídeos e texto**; o Claude/robô produz e a peça aparece ali para liberar ou ajustar;
  - botão **Automático por menu** (ex.: só a Expo no automático), além do Automático geral;
  - criar o menu do **Afro Cubo Day / Cubo**;
  - tudo de forma fácil de entender.
- [ ] Destravar o calendário e o acesso às abas do painel.

## Expo
- [x] Campanha pré-evento conferida em 02/12: 1/12 completo, 2/12 e 3/12 programados com vídeo pronto. (29 e 30/11 não tinham programação.)
- [ ] 3 e 4/12: protocolo de eventos (Washington manda o material; o Claude produz).
- [ ] Arquivos da Expo saem do GitHub a partir de 5 ou 6/12.

## Redes sociais / Instagram
- [x] 02/12: trava de foto (sem foto, foto fraca ou foto de banco genérico = não sai).
- [ ] Terça: filtro de repetição mais forte (casos Sebrae 3 matérias, PII cerca de 8, Lula). Já existe trava de mesmo fato (`mesmo_fato.py` e anti-repetição); precisa ser revisada.
- [ ] Terça: prioridade por engajamento (lista do que engaja; nomes como Liniker, Viviane Araújo, Zezé Motta viram destaque no Instagram e no YouTube). Caso Liniker/Mangueira tratado como matéria comum.
- [ ] Terça: cortar posts sem apelo (ex.: "Choro na Rua", "PodEducar", "Projeto SETA").
- [ ] Terça: avaliação do que traz seguidor e do que derruba o alcance (carrosséis de 3 slides com 11 a 29 curtidas).
- [ ] Filtro de coerência da imagem com o tema (caso "quilombolas" com arte "Novembro Consciência Negra"): precisa de conferência visual; terça.
- [ ] Levantar a lista completa do que falta configurar nas redes (TikTok, LinkedIn, Threads, Instagram pessoal: ver CONEXOES.md).

## YouTube
- [x] 02/12: trava de narração (vídeo narrado sem voz não sai).
- [ ] Terça: grade de boletins às 12h e às 19h.
- [ ] Terça: contador real de inscritos.
- [ ] Terça: vídeos musicais e especiais com várias fotos (caso Margareth Menezes e Lazzo).
- [ ] Terça: atualizar as capas antigas programadas.
- [ ] Caso Jau (40 anos): material antigo e fora de sequência; conferir a origem.

## Imagens e banco de mídia
- [x] 02/12: Unsplash suspenso. Sem foto real = não publica.
- [x] 02/12: lista da biblioteca criada (`biblioteca/indice.json`): 89 nomes, 118 fotos, 20 conferidas (Expo).
- [ ] Terça: conferência foto × nome das fotos "a conferir", cópia para armazenamento fora do GitHub e alimentação automática a cada matéria (até 15 por nome).
- [ ] Depois: completar o acervo próprio (3 a 4 fotos boas de cada personalidade recorrente: Margareth Menezes, Alcione, Liniker etc.).
- [ ] Depois: reavaliar o Unsplash (inclusive vídeos) e o Canva (fotos e vídeos), com a busca certa.

## Calendário Afro
- [x] Piloto aprovado = padrão oficial. Ciclo semanal agendado (terça 19h05).

## Assessoria de imprensa
- [ ] Campanha parada: retomar na terça.

## Curadoria e automação
- [x] Hub Central criado em 02/12 (`estado/ESTADO.md`).

## Terça 19h (bloco pesado, nesta ordem)
1. Painel de verdade: gráficos simples e coloridos de crescimento de TODOS os canais (dia a dia e semana, com histórico em estado/relatorios/numeros-historico.json desde 02/12) e, no fim, um relatório escrito de avaliação (cresceu, parou de crescer, caiu, o que fazer);  números reais, botões aplicando, fila com imagem, upload por menu, Automático por menu, menu da Cubo.
2. Filtro de repetição e prioridade por engajamento.
3. YouTube: grade 12h/19h, capas, vídeos com várias fotos.
4. Avaliação do que traz seguidor.
5. Assessorias.
(O Calendário Afro roda sozinho na tarefa das 19h05.)
