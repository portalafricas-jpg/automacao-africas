# Padrão do botão de vídeo — app Araraquara News (aprovado por Washington, 02/01/2027)

Regra: só as matérias com vídeo ganham o botão. O título e o resto do cartão ficam como são; o botão é a única mudança.

## Capa grande (Home, destaque)
- Círculo preto translúcido (rgba 0,0,0,0.45), 84 px.
- Play branco, 34 px.
- Posição: canto inferior esquerdo da capa (left 8%, bottom 14%).

## Miniatura pequena (lista da categoria)
- Fica embaixo, do lado direito do texto, ao lado do ícone de salvar. Não fica dentro da foto.
- Círculo branco, 64 px.
- Play preto (#1A1A1A), 34 px, no centro.

## Vídeo no topo da matéria
- O vídeo entra no topo, no lugar da capa, e não aparece de novo no meio do texto.

Código: `app-an/App.js` (`BotaoVideo`, `idVideo`, bloco de categoria e topo da matéria).
Status: no código; sai com o build de terça (ver `app-an/BUILD-PROXIMO.md`).
