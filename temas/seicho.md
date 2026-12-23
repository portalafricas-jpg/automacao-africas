# Seicho-No-Ie Araraquara
Atualizado em 23/12/2026 (09h45)

## Como está hoje
- A unidade de Araraquara replica posts do perfil oficial @seichonoieoficial no Instagram (@seichonoieararaquara) e no Facebook da unidade.
- O robô está ligado, no modo publicar. Religado em 23/12/2026, às 9h38, com o adaptador corrigido.
- Regra de lugar: a legenda nunca diz que a foto é de Araraquara e nunca troca o lugar mostrado na foto (ex.: Vila Velha, Convento da Penha).
- Post de Vila Velha das 8h12 de 23/12 foi refeito com a legenda certa. O post da Avenida Paulista de 00h08 de 23/12 não foi mexido (decisão do Washington).
- Vídeo e podcast ficam de fora nesta fase. YouTube e podcast entram em outra etapa.
- Se o post vem de outra cidade e fala de evento local, não replica.

## Como se faz (arquivos, robôs e comandos, com o nome exato)
- Configuração: `seicho/config.json`. Aqui ficam ligado, modo, lista de bloqueio, atraso e regras.
- Robô: `seicho/replicar.py`.
- Prévia, sem publicar: `python seicho/replicar.py --ensaio`. Grava `seicho/previas/previa.json`.
- Publicar: `python seicho/replicar.py`.
- Publicar um post escolhido (mesmo com a replicação pausada): workflow `seicho.yml` com o campo forcar_id, ID do post oficial.
- Apagar no Facebook: workflow `seicho-apagar.yml` com o horário HH:MM. A API da Meta não apaga no Instagram: isso é feito no app.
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
- Campo "horario" e "horarios_dia" no config estão antigos (19h e 8/12/19). Não valem: a regra vigente é 1 hora depois, seg a sex.
- A docstring do robô diz "no máximo 3 por rodada". O código publica 1 por rodada.
- A regra de segunda a sexta é checada no dia em que o robô roda, não no dia do post.
- Frequência do robô: de hora em hora (workflow `seicho.yml`, cron).
- Texto de convite aprovado em 22/12 (aparece no código como o bloco de contato da unidade, com "Venha nos visitar!").
- Vídeo e podcast: etapa seguinte, ainda sem data.

## Onde abrir mais (só o nome dos arquivos)
- seicho/config.json
- seicho/replicar.py
- seicho/estado/replicados.json
- seicho/previas/previa.json
- guardar_midia.sh
- Histórico de conexões (conexões do projeto)
