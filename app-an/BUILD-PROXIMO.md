# Build do Araraquara News (Android) — lista para terça, 05/01/2027

Build precisa de: `app-an/App.js`, `app-an/marca.js` ou `app-an/app.json`. Tudo o que está só no servidor já está no ar e não entra aqui.

## Entra no build
- `7f20ad069` — ao terminar a primeira abertura, o celular pergunta se pode mandar avisos antes de entrar no app.
- Últimas notícias: passa de 15 para 20 (`App.js`, lista `ultimas`).
- Padrão aprovado do botão de vídeo: `app-an/PADRAO-BOTAO-VIDEO.md`.
- `89fa1c75c` e `901b0f76a` — teste de vídeo: botão preto com play branco na capa e na miniatura das matérias com vídeo do YouTube e vídeo no topo da matéria, no lugar da capa. Teste feito primeiro na matéria do Rogério Corrêa (Esporte, Ferroviária, 1º/1/2027).
- `b8c7d4bb9` — áudios das matérias (só dados; entra junto com a versão).

## Já no ar (não precisa de build)
- Feed do app com até 100 matérias por categoria (`araraquara/feeds-app/`, worker lê de lá).
- Política, Regional, Cultura, Esporte, Cotidiano e Policial cheias com o acervo publicado.
- Alertas, vídeo do topo, ocultar matéria do Marcelo, matérias internacionais, correção da virada do dia.

## Pendente antes de enviar à Play
- Política de notícias do Google: página de contato no app e no site, e fonte em cada matéria.
- Depois de enviar: conferir a revisão na Play Console e registrar em `lojas/RELATORIO-LOJAS-LICOES.md`.
