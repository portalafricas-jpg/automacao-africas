# Seicho-No-Ie Araraquara
Atualizado em 23/12/2026

## Como está hoje
- A unidade de Araraquara replica posts do perfil oficial @seichonoieoficial no Instagram (@seichonoieararaquara) e no Facebook da unidade.
- O robô está ligado, no modo publicar. Foi ligado em 22/12/2026, às 20h11, com o sim do Washington.
- Vídeo e podcast ficam de fora nesta fase. YouTube e podcast entram em outra etapa.
- Se o post vem de outra cidade e fala de evento local, não replica.

## Como se faz (arquivos, robôs e comandos, com o nome exato)
- Configuração: `seicho/config.json`. Aqui ficam ligado, modo, lista de bloqueio, atraso e regras.
- Robô: `seicho/replicar.py`.
- Prévia, sem publicar: `python seicho/replicar.py --ensaio`. Grava `seicho/previas/previa.json`.
- Publicar: `python seicho/replicar.py`.
- Registro do que já foi replicado: `seicho/estado/replicados.json`. Ele impede repetir post.
- Imagens baixadas: pasta `seicho/capas/`. Elas sobem com `guardar_midia.sh`.
- Legenda: o Claude (Haiku) adapta o texto para Araraquara. Depois, o robô acrescenta o bloco de contato da unidade e as hashtags.
- Chaves usadas (só os nomes): META_USER_TOKEN e ANTHROPIC_API_KEY.
- O agendamento (frequência do robô) não está nas fontes.

## Regras e decisões do Washington (com a data)
- 13/12/2026: o token META_USER_TOKEN passou a alcançar também a página e o Instagram da Seicho No Ie.
- 22/12/2026: serviço social e projeto próprio. Ligado com o sim do Washington.
- 22/12/2026, até o fim do dia: de hora em hora, 1 post por rodada, de ontem e de hoje.
- 22/12/2026, 20h11: texto de convite aprovado. Ligado nessa hora.
- 22/12/2026, 20h19: escolha do Washington. A partir de 23/12, cada post do oficial é replicado 1 hora depois, só de segunda a sexta.
- Regras de conteúdo:
  - Material genérico replica.
  - Evento local de outra cidade não replica.
  - A legenda leva o contato da unidade.
  - Vídeo e podcast ficam para a etapa seguinte.
- Não replica: vídeo, post sem legenda, post sem foto.
- Lista de bloqueio: cerimônia, palestra, entrada franca, inscrições, ingresso, seminário, evento, salão nobre, sede central, jabaquara, grande purificação.
- 22/12/2026: as palavras "inscreva" e "encontro" saíram da lista de bloqueio, por serem de temas gerais.

## Falta
- Horário antigo ainda no config: o campo "horario" diz 19:00 todo dia, e "horarios_dia" diz 8, 12 e 19. Isso conflita com a regra nova (1 hora depois, seg a sex). Vale a regra nova. O código não usa "horarios_dia".
- A docstring do robô diz "no máximo 3 por rodada". O código publica 1 por rodada.
- O telefone da unidade ainda é o marcador [telefone] no código.
- A regra de segunda a sexta é checada no dia em que o robô roda, não no dia do post.
- Frequência de hora em hora: não está escrita nas fontes do código.
- Texto de convite aprovado em 22/12: não está nas fontes.
- Vídeo e podcast: etapa seguinte, ainda sem data.

## Onde abrir mais (só o nome dos arquivos)
- seicho/config.json
- seicho/replicar.py
- seicho/estado/replicados.json
- seicho/previas/previa.json
- guardar_midia.sh
- Histórico de conexões (conexões do projeto)
