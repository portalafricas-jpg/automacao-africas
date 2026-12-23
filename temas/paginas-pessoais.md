# Páginas pessoais do Washington

Atualizado em 23/12/2026

## Como está hoje

- Contas pessoais conectadas por API: Instagram @washington_andrade1 e página "Washington Lúcio Andrade" no Facebook (desde 28/11/2026). LinkedIn pessoal conectado por API desde 07/12/2026.
- A cópia automática para o Instagram pessoal está desligada (decisão de 28/11/2026, 18h30).
- Nada foi publicado nas contas pessoais. Há prévias prontas, só para revisão.
- Não há registro de publicação automática no Threads pessoal.

## Como se faz (arquivos, robôs e comandos, com o nome exato)

- **Instagram pessoal:** robô `pessoal.py`, ligado ao `redes.py`. A chave de liga/desliga fica em `pessoal-config.json`. Está desligada.
- **Prévia do Instagram pessoal:** robô `pessoal-previa.yml`. Ele mostra como sairia a legenda, mas não publica.
- **Postagem rápida pessoal:** na página Enviar material, escolha "Pessoal" em vez de "Áfricas". O `ao_vivo.py` publica no Instagram @washington_andrade1 e no Facebook "Washington Lúcio Andrade" quando o rascunho traz `"conta":"pessoal"`. A chave sai da `META_USER_TOKEN`.
- **LinkedIn pessoal:** robô `linkedin.py`, com o fluxo `linkedin.yml` (comandos: conferir, trocar-codigo, publicar). A chave fica trancada em `estado/linkedin-chave.json`.
- **Teste das contas Meta:** robô `teste-contas-meta.yml`. Mostra quais páginas a chave alcança e a validade.
- **Regra de conteúdo:** só conteúdo próprio do Washington, em primeira pessoa (CEO, palestrante, eventos e reuniões de que ele participa).
  - Evento em que ele participa: sai nas duas linhas, Áfricas e pessoal.
  - Conteúdo só do Áfricas: sai só no Áfricas.
- Posts pessoais só saem com prévia e com o "sim" dele.

## Regras e decisões do Washington (com a data)

- **28/11/2026:** Instagram pessoal conectado. A cópia automática foi ligada às 17h06 e desligada às 18h30. Vale a decisão mais nova: desligada.
- **28/11/2026:** Instagram e LinkedIn pessoais só com conteúdo próprio, em primeira pessoa.
- **28/11/2026:** nada é publicado sem o "sim" dele.
- **02/12/2026:** a postagem rápida pessoal foi criada (escolha "Pessoal" na página Enviar material).
- **02/12/2026:** regra de dupla linha em eventos (Áfricas e pessoal) confirmada.
- **07/12/2026:** LinkedIn pessoal passou a publicar por API. Antes, os posts saíam pelo Chrome dele. Vale a informação mais nova.

## Falta

- **Reautorizar o LinkedIn pessoal** antes de 05/02/2027. O LinkedIn não renova sozinho; é um clique do Washington.
- **Acesso aos dados da Meta** vence em 20/02/2027 e se renova com o uso.
- **Reels no Instagram pessoal:** fase 2, ainda não feita.
- **Threads pessoal:** não há registro de conexão.
- **Tarefas da Expo:** havia 6 tarefas agendadas (1/12, 3/12, 4/12, 5/12) para mandar prévias e lembretes. Não há registro de como terminaram.
- **Cópia automática no Instagram pessoal:** segue desligada. Só ligar com decisão nova do Washington.

## Onde abrir mais (só o nome dos arquivos)

- `estado/previa-instagram-pessoal.md`
- `pessoal.py`
- `pessoal-config.json`
- `pessoal-previa.yml`
- `redes.py`
- `ao_vivo.py`
- `linkedin.py`
- `linkedin.yml`
- `estado/linkedin-chave.json`
- `teste-contas-meta.yml`
