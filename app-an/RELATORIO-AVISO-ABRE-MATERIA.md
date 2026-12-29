# Relatório: toque no aviso não abria a matéria (29/12/2026)

## Problema
O aviso chegava normalmente no celular. Ao tocar nele, o app abria na última tela usada, e não na matéria do aviso.

## Causa
1. **Com o app fechado**, o toque no aviso acontece antes de o app terminar de abrir. O app só começava a "escutar" os toques depois de pronto, então o toque daquela abertura se perdia. Faltava pedir ao sistema qual aviso abriu o app (`getLastNotificationResponseAsync`).
2. **Matéria nova**: o app procurava a matéria só na lista guardada no celular, que podia ser antiga. Se a matéria do aviso ainda não estivesse lá, o app não fazia nada.
3. A abertura da matéria tentava acontecer antes de o app sair da tela de abertura e de carregar os dados.

## Correção (app-an/App.js)
- O toque é guardado como "pedido pendente", tanto o que abriu o app fechado quanto o que chega com o app aberto. Cada aviso é tratado uma vez só.
- O pedido só é executado quando o app está pronto (dados carregados e abertura vista).
- O app procura a matéria pelo número (id) na lista. Se não achar, baixa a lista nova do servidor uma vez e procura de novo.
- Aviso de ônibus abre a linha pelo mesmo caminho.

## Por que assim
Corrige só o ponto, sem mudar o servidor nem o texto dos avisos. O servidor já manda o tipo e o número da matéria em cada aviso (`data: { tipo, id }`).

## Para valer no celular
Mudança só no código do app: precisa de versão nova nas lojas (71.0.2), já que a atualização sem loja (OTA) não está ligada. Envio só com o ok do Washington.

## Teste
- Montagem web ok.
- No celular: com o app fechado, mandar aviso de teste com matéria (`app-an-aviso-teste.yml`), tocar e conferir se abre a matéria. Repetir com o app aberto e em segundo plano.
