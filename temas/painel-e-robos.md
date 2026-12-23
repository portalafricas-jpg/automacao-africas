# PAINEL, SAÚDE DOS ROBÔS E GASTOS
Atualizado em 23/12/2026

## Como está hoje
- O painel é de verdade desde 09/12. Mostra números reais, gráficos e a fila de aprovação com foto.
- Os números vêm de Instagram, Facebook, Threads, LinkedIn (seguidores) e YouTube. TikTok ainda não tem números.
- A planilha do painel foi aposentada em 09/12. Os dados agora vêm da etiqueta `painel-dados` do Gmail.
- Os robôs de gastos e de alertas de conta rodam sem o Claude.
- Em 23/12 de manhã, 4 falhas passageiras (robô do portal, Araraquara News, Postagem rápida e Botões do painel) voltaram sozinhas.
- As prefeituras de Araraquara e Matão recusam o robô (erro 403, testado em 22/12).
- Versão da voz (torch) fixada em 2.8.0 nos robôs que narram. Vale desde 22/12.

## Como se faz
- `painel_numeros.py` (robô `painel-numeros.yml`): roda a cada 30 min e grava o pacote de números na etiqueta `painel-dados`.
- `painel_acoes.py` (robô `painel-acoes.yml`): aplica os botões. A página grava um rascunho "AFRICAS-ACAO <id>" no Gmail. O robô aplica a ação (teste, aprovar, pausar, corrigir, tirar_do_ar, automatico, evento) e responde na etiqueta `painel-status`. O registro fica em `estado/painel/acoes.json`.
- `painel_fila.py`: fila de aprovação, na etiqueta `painel-fila`. Uma peça entra na fila gravando `estado/painel/fila/<id>.json`.
- Correções pedidas no painel ficam em `estado/painel/correcoes.json`.
- Acionador: o cron-job.org dispara `painel-numeros`, `painel-acoes` e `ao-vivo`, porque o agendador do GitHub atrasava. Fica no `redes.yml`.
- `vigia-gastos.yml`: todo dia útil às 9h confere espaço do repositório, gasto do Claude e saúde dos robôs. Relatório na segunda. Alerta vermelho na hora, por e-mail.
- `kv-uso.yml` (só manual): mede as operações do KV da Cloudflare das últimas 48h e grava `estado/kv-uso.json`. Só leitura.
- `vigia-alertas.yml`: de hora em hora, em silêncio, lê o Gmail e grava `estado/alertas-contas.json` com "situacao": "novo".
- Tarefa do Claude "Resolver alertas das contas" (dias úteis, 17h17): resolve os alertas "novo" e marca "resolvido". Não avisa o Washington do que resolveu. Só o que pede decisão humana vai para a agenda dele.
- `limpa-midia.yml`: apaga o galho `midia` com mais de 7 dias. Vídeo nunca vai para o main. Guardar com `bash guardar_midia.sh "mensagem" caminho/do/video.mp4`.
- Versão da peça de voz (torch) fixada em 2.8.0 nos 12 robôs que narram. Não soltar a versão.
- Cloudflare R2: vídeos brutos são apagados com 30 dias.
- Chaves e tokens ficam no cofre (Secrets do GitHub ou KV da Cloudflare). Não escrever valores em arquivo.

## Regras e decisões do Washington (com a data)
- 29/11: alerta urgente no celular pelo lembrete do Google Agenda (testado).
- 29/11: autorizado a corrigir erros sem perguntar, quando a causa for clara.
- 09/12: o painel tem informação demais e pouca ação. Simplificar na próxima terça: menos alerta, mais ação. Até lá, nada de cartão novo de leitura.
- 09/12: categoria do site automática (a do robô vale). Botão "Aprovar todas" na fila.
- 16/12: Threads e TikTok entram no painel sozinhos, sem perguntar, assim que der.
- 17/12: o painel do Araraquara News (3W Control) pede código a cada login. O robô não entra sozinho e não se burla o login. Correções e exclusões ali só com login do Washington.
- 18/12: "Não preciso ficar sabendo dos alertas, só que você resolva."
- 22/12: versão 2.8.0 da voz fixada. Não soltar.

## Falta
- Simplificar o painel (pedido de 09/12). Nada registrado de que foi feito.
- Números do TikTok: precisam do escopo user.info.stats, só depois da auditoria do Direct Post. Não mexer no app durante a análise.
- Prefeituras de Araraquara e Matão: resolver o erro 403.
- Resumo semanal de alertas no painel às sextas: conferir se está rodando.

## Onde abrir mais
- ESTADO.md (este hub)
- CONEXOES.md
- estado/painel/ (fila, acoes.json, correcoes.json)
- estado/alertas-contas.json
- estado/kv-uso.json
- vigia-gastos.yml, kv-uso.yml e painel_numeros.py
- araraquara/PENDENCIAS.md
