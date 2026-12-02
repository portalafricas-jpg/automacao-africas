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

## Regras inegociáveis em vigor (02/12/2026)
- Sem foto real e adequada da pessoa ou do fato: **não publica** (portal, redes e matéria manual). Trava no código.
- Foto sem nitidez, pequena, print de tela ou fora do tema: **não sai** nas redes. Trava no código (`redes.py`, `SemFotoBoa`).
- Banco de imagens genérico (Unsplash) **suspenso** (`robo.py`, `BANCO_GENERICO_LIGADO = False`). Reavaliar depois, junto com o Canva.
- Formato narrado sem narração **não publica** (`video.py`, `SemNarracao`); proibido puxar material antigo "da gaveta".
- Conferência foto × nome em toda peça; foco na pessoa negra; sem siglas na narração; nada de data/"hoje" dentro do vídeo.

## Bloqueios e situação por frente
| Frente | Situação em 02/12/2026 |
|---|---|
| Expo | Campanha no ar: 1/12 completa; 2/12 rodando (stories, matérias 9h e 15h, carrossel 20h, Reels 21h com vídeo pronto); 3/12 pronto (matéria 9h, Reels 13h); 4/12 sem Reels (sai do material do evento). |
| Painel | Atualiza pela tarefa das 7h29 (seg a sex), que rodou hoje. Segunda não atualizou porque o crédito acabou. Botões ainda não aplicam nada (ver Terça). |
| Calendário Afro | Modelo piloto aprovado = padrão. Ciclo semanal: roteiros na terça 19h05 (tarefa agendada), validação na quarta, montagem no fim de semana. Estreia em 15/12 (ou 20/12). |
| Redes | Travas de foto e narração ligadas em 02/12. Repetição e prioridade por engajamento: terça. |
| YouTube | Grade 12h/19h, contador de inscritos, capas antigas e vídeos com várias fotos: terça. |
| Assessorias | Campanha parada: terça. |

## Diário das abas (uma linha por mudança, mais nova em cima)
- 02/12/2026 · Gerente (conversa geral) · Travas de foto/narração e Unsplash suspenso no código; Hub Central criado; relatório de 01/12 organizado por frente · todas as abas.
