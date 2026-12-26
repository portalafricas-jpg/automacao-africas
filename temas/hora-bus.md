# Hora Bus (aplicativo de ônibus)

Atualizado em 26/12/2026

## Como está hoje

- O app Hora Bus existe nas duas lojas (Apple e Google Play). Fase 1 concluída em 18/12/2026, e os robôs já podem atualizá-lo.
- O transporte público sai do Araraquara News e vai para o Hora Bus. Por ora, as telas de ônibus ainda estão no Araraquara News.
- Desde 24/12/2026, o Araraquara News não mostra mais ônibus na abertura, na Home, no menu nem no rodapé. Também saiu de "Monte seu app" e dos assuntos de Favoritos. As telas continuam no código, mas sem entrada visível.
- Já existem, no Araraquara News e validados em 17/12/2026: horários da NovoCard (36 linhas), aba Ônibus, página da linha com mapa, linha favorita e lembrete de partida.
- O conceito da nova aba do Hora Bus ainda não foi aprovado. Nada novo é construído antes disso.

## Como se faz (arquivos, robôs e comandos, com o nome exato)

- Dados de ônibus hoje: `app-an/servidor/montar_onibus.py` gera `public/onibus.json` (horários, siglas, itinerário) e `public/onibus-tracados.json` (traçados).
- Robô atual: `.github/workflows/app-an-onibus-ler.yml` (toda segunda, 6h). Lê o site da NovoCard. Pela decisão de 9.2, deve ser substituído por um admin.
- Telas no Araraquara News: funções `Onibus`, `PaginaLinha` e `MapaLinha` em `app-an/App.js`. Ficam no código, fora da navegação.
- O servidor entrega tudo em `/api/home`.
- Chaves de loja ficam nos Secrets do GitHub: `ASC_API_KEY_P8` (Apple) e `PLAY_SERVICE_ACCOUNT_JSON` (Google). Não escrever valores aqui.
- Lojas: Apple, "HoraBus", id 1157490807. Google Play, "HoraBus", versão 748.0 em produção, assinatura pelo Play App Signing.

## Regras e decisões do Washington (com a data)

- **18/12/2026:** todo o transporte público sai do Araraquara News e vai para o Hora Bus.
- **18/12/2026:** o nome do app é Hora Bus. Dono: WL Andrade, mesma conta das outras lojas. Parceria com o contato da CTA, não acordo. Sem logo da CTA por enquanto.
- **18/12/2026:** ganho por cliques e espaços de publicidade, começando pelo AdMob.
- **18/12/2026:** o contato da CTA atualiza horários, linhas e nomes num admin criado pelo Claude. Acaba a leitura automática de sites.
- **18/12/2026:** o GPS da frota é da NovoCard (dona: Paraty). Pedido: estudar como um app de transporte recebe esse acesso.
- **18/12/2026:** no Araraquara News ficam só os alertas e matérias gerados pelo Hora Bus (semáforo quebrado, horário que mudou, acidente).
- **18/12/2026:** não há banco de dados de pessoas. Estudante, idoso e pessoa com deficiência vão para a página da Prefeitura. O Hora Bus não guarda dado pessoal. Isso vale sobre o item 5 do relatório.
- **18/12/2026:** um motorista por ônibus. A parte do motorista fica para depois.
- **18/12/2026:** antes de construir, discutir o conceito com o Washington.
- **17/12/2026:** falar "previsão", nunca "tempo real", até ter GPS da frota. Nunca prometer horário exato.
- **17/12/2026:** localização só para quem usa ônibus. Pedir permissão com cartão próprio antes ("Permitir" ou "Agora não").
- **17/12/2026:** "Perto de você" foi retirado. Volta quando a CTA passar os pontos com localização.
- **18/12/2026:** o repositório é público. Não colocar dado pessoal nem chave nele.

## Falta

- Confirmar o nome exato na loja (Washington).
- Aprovar o conceito "de onde estou para onde vou" com integração.
- Receber da CTA: pontos com código e GPS, linhas com número e sequência, horários, traçados, regras de integração, links de compra e recarga, semáforos.
- Acesso ao GPS da frota, com o contato técnico da NovoCard/Paraty.
- Construir o admin para o contato da CTA.
- Rota com integração, depois GPS ao vivo, depois semáforos e painel da coordenadora com o fluxo do acidente.
- Motorista: fase futura.
- Nada registrado sobre prazo.

## Onde abrir mais (só o nome dos arquivos)

- bus/RELATORIO-ONIBUS.md
- app-an/PLANO.md
- app-an/RECEITA-DOS-APPS.md
- app-an/servidor/montar_onibus.py
- app-an/App.js
- app-an/marca.js
- .github/workflows/app-an-onibus-ler.yml
