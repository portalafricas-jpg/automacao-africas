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
