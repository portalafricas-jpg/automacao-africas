# Manual de estilo de vídeo — Áfricas Play

Aprovado por Washington em 28/11/2026. Vale para todo vídeo do robô (Reels, Shorts, TikTok, YouTube) e para quem editar à mão.

## 1. Regras de segurança (sempre)
- Nunca alterar, mover ou apagar o vídeo original. Tudo o que for gerado vai para pastas de prévia e de versão final.
- Nada sai sem prévia por e-mail e sem o "sim" do Washington.
- Só dizer que está pronto depois de conferir: imagem e som com a mesma duração, som do começo ao fim e legenda sincronizada.
- Conferir se cada foto bate com o nome da pessoa.
- Tudo é processado no GitHub. Nada vai para serviço externo pago.

## 2. Corte (vídeos gravados no celular, entrevistas)
- Pausas acima de 0,25 s saem. Fica 0,12 s de respiro em cada emenda.
- Quando a frase é repetida, fica a última tomada.
- Saem "éééé", "hmm" e estalos de boca que estiverem numa pausa.
- O vídeo começa direto na primeira palavra.
- Nunca cortar no meio de uma palavra.
- Em vídeo de tutorial (passo a passo), pode ficar uma pausa curta antes de cada passo.
- Antes de cortar, a lista de cortes vai para o Washington aprovar.

## 3. Som
- Volume final em -14 LUFS, o padrão do Instagram e do YouTube.
- Trilha de fundo bem baixinha, ligada ao tema.
- Enquadramento da foto (regra do Washington, 31/12/2026): o robô escolhe o modelo pela foto. Preenche a tela (modelo A) quando a foto já é vertical, ou quando dá para cortar no formato vertical sem perder ninguém: objeto único grande (carro, prédio), uma pessoa, ou duas pessoas juntas no centro. Vai a foto inteira com fundo desfocado (modelo B) quando é grupo, fila, multidão, faixa com texto, duas pessoas nas pontas, ou foto pequena que estica e borra. Na dúvida, vai a foto inteira, porque cortar errado é pior que sobrar borda.
- Vozes (regra do Washington, 31/12/2026): voz feminina para cultura, entretenimento e política; voz masculina para polícia, acidente e esporte. O robô escolhe a voz pela pauta; as vozes já estão escolhidas no GitHub, ninguém grava de novo. Locutor de FM e historiador continuam no Calendário Afro e nas colunas.

## 4. Legenda
- Transcrição sempre forçada em português.
- No máximo 3 palavras por vez, na parte de baixo do vídeo.
- A palavra falada no momento aparece em amarelo.
- Nunca cobrir o rosto. Sempre dentro da zona segura do Reels, do Shorts e do TikTok.
- Palavras-chave grandes passando devagar por trás da cabeça (só palavras-chave, nunca a transcrição inteira).

## 5. Visual
- Cores: fundo preto, texto branco, destaques em amarelo. Vermelho só no selo de breaking.
- Abertura: foto nítida em cima; parte de baixo em preto leve; gancho grande ("…que você precisa saber"); zoom bem leve.
- Toda foto pequena ou borrada ganha nitidez e contraste antes de entrar.
- Sem setas ou botões de "passar tela".
- Tela final: caixa "BAIXE O APP" com os selos das lojas em carrossel, apontando para app.africas.com.br.
- Animações de título e transições no HyperFrames (teste aprovado por Washington em 28/11/2026: "sutil, mas muito melhor, com mais qualidade"). Modelo: video-hyperframes/teste_hyperframes.py.

## 5.1 Zoom e transições (aprovado por Washington em 29/11/2026)
Técnicas das skills oficiais do HyperFrames (HeyGen, gratuitas): Ken Burns (references/motion.md) e cut-the-curve. Modelo: video-hyperframes/teste_efeitos_calendario.py (teste do João Cândido).
- Toda foto parada tem movimento de câmera lento (Ken Burns), sempre no invólucro da foto, nunca na imagem em si:
  - foto de pessoa: aproximação lenta no rosto (de 1,00 a 1,16 de zoom), com foco na pessoa negra;
  - foto larga ou jornal: a câmera passeia pela imagem (da esquerda para a direita);
  - momento de emoção (fim da história, morte, homenagem): o zoom mais lento de todos (de 1,00 a 1,10, sem aceleração).
- Transições entre cenas:
  - padrão: cut-the-curve (desliza cerca de 12% da tela e corta no meio do movimento);
  - abertura (gancho para a primeira foto): zoom-through (avança em direção à câmera);
  - corte com desfoque (rack-focus): no máximo um a cada 8 segundos, numa virada da narração;
  - zoom-through inverso: só uma vez por vídeo, no momento de virada ou desfecho da história.
- Textos entram em cascata (selo, linha 1, linha 2), um pouco depois da cena.
- Palavras-chave: só por trás da pessoa, quando o recorte dela der certo. Nunca por cima da pessoa e nunca a versão amarela transparente; se a foto não tiver pessoa ou o recorte falhar, a cena fica sem palavra-chave (pedido de Washington em 29/11/2026).
- Abertura (gancho): sempre com foto de fundo (escurecida, com zoom lento), nunca tela preta vazia. Texto que já está escrito grande na tela não aparece de novo na legenda; a legenda começa na frase seguinte (pedido de Washington em 29/11/2026).
- O teste de 29/11/2026 foi só um exemplo de efeitos, sem narração. O vídeo final sempre junta os efeitos com a narração, a legenda de até 3 palavras com a palavra falada em amarelo e as palavras-chave trocando por trás conforme a fala (seção 4), e o tempo de cada cena acompanha a narração.

## 5.2 Calendário Afro: dois vídeos por episódio (aprovado por Washington em 29/11/2026)
- Vertical (9:16): Reels, TikTok, Facebook e YouTube Shorts. Cerca de 1 minuto, roteiro curto. Modelo: video-hyperframes/piloto_calendario.py.
- Deitado (16:9): canal do YouTube. Roteiro completo, mesma voz do locutor de FM. Modelo: video-hyperframes/piloto_calendario_deitado.py.
- Mesmo projeto, mesmas fotos, mesma conferência foto × nome. O deitado reaproveita as vozes do vertical e grava só as frases que faltam.
- Fim dos dois vídeos: "Baixe o app". Só o Short ganha o botão do YouTube que leva ao vídeo completo.
- Rotina: o vertical é montado durante o dia; o deitado, de madrugada (por volta das 3h), para não disputar o robô com o portal e as redes.
- Prévias: primeiro em foto (as telas principais), para aprovação rápida; o vídeo só depois. Nada é publicado sem o "sim" do Washington.

## 5.3 Imagem em primeiro plano (pedido de Washington em 29/11/2026)
- O nosso forte é a imagem. Não escurecer a foto inteira para pôr o texto em cima.
- No deitado, a foto ocupa a tela toda (sem faixa preta embaixo); só um degradê leve atrás da legenda.
- Foto pequena ou em pé: moldura nítida sobre a mesma foto ampliada e desfocada ao fundo (não estoura a imagem).
- Cartelas (número ou frase forte) intercalam dois estilos:
  - lateral: a foto nítida à direita, com a parte principal à mostra; o texto no lado esquerdo, escurecido;
  - moldura: a foto inteira nítida numa moldura à direita, sobre ela mesma desfocada; o texto ao lado.
- No máximo uma cartela toda escura por vídeo (ex.: uma citação), como exceção.
- Moldura e texto sempre acima da legenda, sem encostar nela.

## 6. Texto dentro do vídeo
- Nada de data nem de "hoje", "desta manhã" dentro do vídeo. Tempo e data só na legenda de cada rede.
- No YouTube, data nem no título nem na descrição.

## 7. Material de terceiros
- Usar só material liberado para a imprensa (EPK.tv, Netflix, Warner, Disney via assessoria), com crédito.
- Fotos da Disney: só em matéria, do jeito que vieram, nunca em montagem nem em matéria crítica.
- Trailer do YouTube entra como link, nunca baixado.
- Entrevista estrangeira: legenda em português. Dublagem com voz só depois de conferir o termo de cada estúdio.

## 8. Ajustes rápidos que o Washington pode pedir na prévia
- "Deixa mais seco" (pausas de no máximo 0,15 s)
- "Ficou corrido" (respiro de 0,20 s)
- "Mantém a pausa entre 00:12 e 00:18"
- "Repeti entre 00:40 e 00:52, fica a última"
- "Atualiza o manual com o que pedi hoje"
