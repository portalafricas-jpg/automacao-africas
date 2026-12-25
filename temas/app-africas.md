# Aplicativo Áfricas Play
Atualizado em 25/12/2026

## Como está hoje
- O app do Áfricas Play ainda não tem roupa nova registrada. Nada foi registrado sobre o início da construção.
- Lojas: o Áfricas Play está listado no Android (br.com.app.gpu2633271.gpuc8cfd42c63ec76c640904e227254c57c) e no iOS, versão 17.0.0. A conexão com as lojas foi feita em 16/12/2026.
- Como o app já está publicado, o nome do pacote e o bundle precisam ser exatamente os já publicados (confirmar).
- Firebase: ligado só ao app do Araraquara News. Nada registrado para o Áfricas.
- AdMob: não há registro de que o app do Áfricas esteja ligado.
- Notificações: o caminho é o serviço do Expo com Firebase (FCM V1). Se o Áfricas ainda usa OneSignal, ele deve migrar para esse caminho.

## Como se faz (arquivos, robôs e comandos, com o nome exato)
- Base: o mesmo código do Araraquara News, em app-an/ (Expo, React Native). A roupa de cada app fica em marca.js. O Áfricas Play terá uma roupa nova.
- Reaproveitar: abertura, Home por blocos, matéria, áudio e o servidor do Cloudflare (app-an/servidor/worker.js e wrangler.toml).
- Publicação da prévia web: robô .github/workflows/app-an-previa.yml, a cada envio para app-an/.
- Áudio das matérias: robô app-an-audios.yml.
- Firebase: robôs app-an-firebase-link.yml e app-an-firebase.yml (lojas/firebase_montar.py).
- Chaves: ficam no cofre do GitHub, com os nomes EXPO_TOKEN, ASC_API_KEY_P8 e PLAY_SERVICE_ACCOUNT_JSON. Também no cofre do Cloudflare, KV 'segredos-robo'.
- Versão nova de app publicado: subir o número da versão e o build (iOS) antes de enviar.
- Teste obrigatório antes de cada envio: exportar a versão web e abrir num navegador de teste, procurando erro de página.
- Fontes a trocar: RSS por categoria do portal africas.com.br, canal do YouTube do Áfricas, Calendário Afro e eventos.

## Regras e decisões do Washington (com a data)
- 17/12/2026: guardar a receita do Araraquara News para o Áfricas Play e outros apps.
- Básico bem feito e com o mínimo de crédito. Uma fase de cada vez; a fase fecha quando ele valida.
- O Claude constrói direto no app, testa antes de publicar e manda fotos das telas na conversa.
- Ícones de traço numa cor só. Nada de emoji, nada de "Bom dia", nada com cara de feito por IA.
- Fotos só da biblioteca (Drive) ou dele. Conferir se a foto bate com o nome ou o assunto. Sem banco de imagens genérico.
- Foco na pessoa negra nas fotos.
- Vídeo abre dentro do app. Só sai do app link de compra ou de reserva.
- Nunca pedir chave ao Washington.
- Conversa grande: propor aba nova com nome e texto de passagem.
- 18/12/2026: joinha (curtida) retirado. Fica o "Ler depois", salvo no aparelho.
- 22/12/2026: vida pessoal de atleta ou de qualquer pessoa não interessa. A foto tem de mostrar o fato (competição, prêmio, trabalho).
- 25/12/2026: OneSignal não se usa mais. Ele era o serviço antigo e pago. Notificações são pelo Expo com Firebase (FCM V1), como no Araraquara News. Regra definitiva.
- 25/12/2026: a chave de assinatura do Android fica só no Cloudflare (KV 'segredos-robo', chave 'keystore-an'). Hoje existe uma única cópia. Backup criptografado em lojas/backup/ é proposta, ainda sem o secret da senha criado pelo Washington.

## Falta
- Começar a roupa nova do Áfricas Play no mesmo código.
- Trocar as fontes: RSS por categoria, canal do YouTube, Calendário Afro e eventos.
- Fontes indicadas pelo Washington na lista do Áfricas: Jornal do Rap, Lista Preta e iG Carnaval.
- Conferir a relação foto x fato antes de publicar. Trocar a foto da matéria de 20/12 sobre o tricampeonato mundial de salto.
- Apagar as fotos de vida pessoal da biblioteca. Mostrar a lista ao Washington antes de apagar.
- Campanha no Instagram em janeiro, com vídeo, junto com o app novo.
- Ligar Firebase e AdMob ao Áfricas Play, se o Washington autorizar. Nada registrado.
- Migrar o Áfricas de OneSignal para Expo com Firebase, se ele ainda usa OneSignal (confirmar).

## Onde abrir mais
- app-an/RECEITA-DOS-APPS.md
- app-an/RECEITA-PUBLICAR-NAS-LOJAS.md
- app-an/PLANO.md
- estado/pendencias/africas-lista-22-12.md
- PADROES.md
- marca.js
