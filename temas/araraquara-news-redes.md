# Araraquara News e Portal Cidade: redes sociais e respostas
Atualizado em 25/12/2026

## Como está hoje
- Carrossel do AN (regra de 23/12/2026): sempre que a matéria tiver mais de uma foto, o carrossel leva todas: 1ª tela a foto original inteira, depois uma tela por foto com texto diferente, tela final do APP. Foto fora da proporção 4:5 vai inteira em 1080x1350, nunca some. Para republicar um post: an-redes.yml com refazer_ig=link, depois que ele apagar o anterior.
- Cinema da semana: os cartazes saem do texto da matéria do Moviecom e ficam na pasta da matéria, para o carrossel (25/12/2026).
- O robô publica as redes do Araraquara News desde 16/12/2026, às 14h30.
- Contas: Instagram @araraquara_news, página Facebook AraraquaraNews e página Facebook "Portal Cidade, Araraquara".
- O Portal Cidade recebe tudo que vai para o Facebook do Araraquara News, com chamada própria.
- Respostas nos comentários do Facebook (AN e Portal Cidade) estão ligadas desde 16/12/2026.
- Comente APP do Instagram do AN está ligado desde 15/12/2026, em cartão com foto e botões, igual para todos. Exigir seguir está bloqueado pela Meta (22/12).
- Comentário curto sobre a matéria (ex.: "Muito quente") recebe resposta com o convite do APP, no Instagram e no Facebook (25/12/2026). Pêsames também levam o convite.
- Regras de comentário do AN ficam em um só lugar, araraquara/regras_app_an.py, iguais no Instagram e no Facebook (25/12/2026).
- Respostas variadas, sem repetir as recentes (22/12).
- Legendas novas no AN: interesse e um pedido só, "Digite APP" (22/12). Medir de 23 a 29/12 contra 16 a 22/12.
- Threads do AN: ainda não começou.
- Facebook AraraquaraNews: a Meta limitou a conta por alguns dias (16/12). Não está confirmado se voltou a publicar.
- O site (3W Control) tem compartilhamento automático próprio, o "AutoShareAraraquara", que em 22/12 repetiu 2 posts. O robô agora confere e não repete; falta desligar esse compartilhamento no painel (ele ou o suporte).
- Previsão do tempo: modelo DEFINITIVO, vídeo de 16 s com música, às 19h30 (aprovado em 24/12/2026). Não usar outro. Regras em PADROES.md.

## Como se faz (arquivos, robôs e comandos, com o nome exato)
- Regras: araraquara/REGRAS-REDES.md
- Publicação: araraquara/redes_an.py, rodado por an-redes.yml, acionado pelo robo.yml a cada 15 min. Opções: amostra (sim, tempo ou vazio), ultima e refazer_ig. As legendas saem de araraquara/legenda_interesse.py.
- Regras de comentário do AN: araraquara/regras_app_an.py (REGRAS_AN), usado por comentarios_an.py e comentarios_fb_an.py. Teste sem publicar: teste-legendas.yml, opção semresposta.
- Conferência de foto: araraquara/olho.py, usado pelo robo_an antes de publicar (22/12).
- Registro: araraquara/estado/redes-an.json (guarda o post do Instagram de cada matéria, para o Comente APP).
- Respostas no Instagram: araraquara/comentarios_an.py, dentro do comentarios.yml. Textos das respostas: araraquara/respostas_comentarios.py. Liga e desliga em araraquara/comente-app-an.json.
- Trava de frase quebrada nas matérias: araraquara/frase_quebrada.py.
- Respostas no Facebook: araraquara/comentarios_fb_an.py, dentro do comentarios.yml (a cada 2 min). Liga e desliga em araraquara/comentarios-fb-an.json.
- Previsão do tempo: araraquara/tempo.py e tempo_carrossel.py, no robô principal às 19h30.
- Cinema da semana: araraquara/cinema_semana.py (salvar_banners e refazer por materia_da_pasta).
- Fontes: araraquara/fontes.json.
- Teste de contas: teste-contas-meta.yml (mostra as páginas que a chave alcança).
- Chave da Meta: META_USER_TOKEN (app AutoShareAfricas). Os robôs tiram a chave da página na hora a partir dela. META_PAGE_TOKEN não foi trocada.
- Imagens: tratamento_foto.py (localizador de rosto, ligado nas telas do AN em 22/12). Tela final do app: araraquara/assets/tela-app-an.jpg, função gerar_tela_app em redes_an.py.
- Natal (Instagram e Facebook): ferramentas/natal_publicar.py. Facebook saiu só com story por causa do limite da Meta (25/12/2026).

## Regras e decisões do Washington (com a data)
- 25/12: comentário curto sobre a matéria também recebe resposta com o convite do APP, no Instagram e no Facebook. Sem resposta: só emoji, só marcação de amigo ou conversa entre seguidores. Em crime, polícia, política ou justiça, não opinar: agradecer e convidar.
- 25/12: pêsames e elogios terminam com o convite "Digite APP que enviamos mais informações, caso queira." Uma vez por resposta.
- 25/12: fonte policial de trânsito (Instagram) foi incluída e tirada no mesmo dia, porque a Meta não lê conta não profissional. Não usar.
- 23/12 (regra do Washington): matéria com mais de uma foto vira carrossel, com cada foto numa tela. Nomes de arquivo das telas têm marca única. Telas com texto usam o amarelo do Áfricas (COR_AMARELO). Vale para Áfricas, Araraquara News e qualquer site novo.
- 16/12: só publica o que está no RSS geral do site (www.araraquaranews.com.br/noticias.xml). Nunca do banco do robô, nem das pastas de feed, nem de matéria recém-criada.
- 16/12: até 3 matérias por rodada, com 12 min entre posts do feed. Matéria urgente pula a fila.
- 16/12: número que não está na matéria é recusado pela checagem.
- 28/12 (Washington): falecimento nas redes do Araraquara News. Tela 1 = só a foto original, sem nada por cima. Tela 2 = a tela do app que já existe ("Quer ler a matéria completa? Escreva APP. Receba o link no direct."), sem alterações. Legenda = só a chamada para o site. Idade, velório, família e telefone de funerária ficam só na matéria do site.
- 16/12: carrossel com as fotos da matéria mais a tela final do APP. Foto única urgente, policial ou de falecimento vira capa mais tela do APP.
- 17/12: foto única vai inteira, sem tarja, título nem arte do site, no Instagram, no Facebook e no Portal Cidade.
- 17/12 (18h): a 1ª tela do carrossel também é a foto original inteira. Nunca faixa preta com título em foto com texto nem em falecimento.
- 22/12: o robô olha a foto antes de usar: cartaz ou fotografia. Se a conferência falhar, segue a regra antiga.
- 22/12: rosto na 1ª tela: a arte com título é cortada pelo próprio site. Avaliar fazer a capa própria do AN.
- 22/12: legendas: gancho e 1 parágrafo curto, com "Quer saber ...? Digite APP". Sem pergunta genérica ao público. Sem data, preço, endereço nem desfecho. Autor, crédito da foto, arrobas e hashtags continuam. Falecimento: sóbrio, sem pergunta. Risco à saúde ou segurança: a legenda traz a orientação e o telefone, só se estiverem na matéria.
- 22/12: respostas: só afirmar o que está no texto da matéria. Não opinar sobre polícia, político, partido, justiça ou suspeito. No máximo uma em cada quatro respostas leva emoji.
- 22/12: Comente APP em dois passos está bloqueado pela Meta (falta Acesso Avançado de instagram_manage_messages). Volta o cartão de um passo, para todos.
- Imagem com texto (posts da Prefeitura, por exemplo): não usar a arte do site. Usar a foto original. Sem foto limpa, vai para revisão humana no painel.
- Falecimento: não usar a arte do site. Usar a foto original. Nas respostas, nunca falar da causa. Velório e sepultamento vão para a matéria pelo APP, sem horário nem endereço. Nada de promessa nem boato.
- 16/12: nova chave da Meta. Acesso aos dados até 16/03/2027. Chave de usuário e de página não vencem.
- Convite do app (só na fase 2, quando o app estiver nas lojas): vai na próxima vez que a pessoa escrever APP, dentro das 24 h da Meta, uma vez por pessoa. Nada fora da janela.
- 23/12: protocolo de tempo: nenhuma ação passa de 2 minutos. Criar alarme para quem passar disso.
- 23/12: o protocolo de peça vale para carrossel, story, Reels e capa do AN e do Áfricas (ver abaixo).

- Carrossel com números grandes (regra do Washington, 26/12/2026): matéria do Araraquara News com número forte no texto (porcentagem, dinheiro, mil ou milhão, quantidades de dois dígitos ou mais) e só uma foto ganha carrossel no nosso padrão: capa de fundo, 2 ou 3 telas de número e tela do APP. Datas, horas e anos não contam. Vale em todas as redes que usam carrossel (Instagram, Facebook, Threads, Portal Cidade). Código: araraquara/redes_an.py, telas_numeros e tem_numeros.

- 28/12 (Washington, repetido): carrossel de AGENDA do Araraquara News. Tela 1 = a arte que o site cria para o Instagram, limpa. Da tela 2 em diante = cada foto original de evento com o NOME DO EVENTO por cima, no mesmo padrão de letra das telas de fala. O nome vem só da agenda real da semana (registro da agenda, campo telas_titulos); nunca inventar nome de evento. Foto sem nome não entra. A última tela é sempre a de chamada para o app, que não se tira. Até 10 telas (limite do Instagram).
- 28/12: carrossel do Araraquara News (vale para TODOS os carrosséis). Quando a peça usa o RSS do site: tela 1 = a arte que o site cria para o Instagram, limpa (sem texto nosso por cima); da tela 2 em diante = a foto original, com número por cima. Número sempre em algarismo ("2", "12 milhões"), nunca por extenso ("dois"), e embaixo só o assunto ("assassinatos"). Nada de frase escrita sobre foto. Carrossel que nós escrevemos (não vem do site) pode ter texto em qualquer tela. Agenda cultural: a tela do app fica sempre no fim (regra da agenda acima).

## Reels do AN (modelo aprovado em 23/12/2026)
Padrão a partir de 23/12/2026 (decisão do Washington): toda matéria do Araraquara News que chega por e-mail ou pela aba Enviar material vira este formato: vídeo inteiro de fundo, fotos da matéria entrando em quadros amarelos por cima do vídeo, narração do título e das falas, capa com título na grade. O Áfricas tem outro caminho e não usa este modelo. Se a matéria já está no site, faz só o Reels, sem republicar a matéria.
- Quadros de foto: borda amarela de 10 px, entram com leve escala e rotação, zoom suave dentro da foto (no rosto, quando for pessoa). Um quadro sai antes do próximo entrar, ou ficam os dois.
- Vídeo: roda inteiro, sem corte. Nunca reduzir o vídeo para dar espaço às fotos.
- Capa (obrigatória, regra de 23/12/2026): a capa montada por araraquara/reels/capa.py tem de ser enviada como cover_url ao publicar. Antes de dizer que um Reels está pronto, conferir que a capa vai no envio. Modelo em araraquara/reels/capa_modelo.png.
- Logo: wordmark (app-an/assets/logo-branco.png), canto superior esquerdo, 300 px. Nunca o ícone com quadrado preto.
- Abertura (0 a 4,4 s): o título é narrado e fica embaixo, na legenda padrão. O selo aparece acima dessa legenda só nesse trecho.
- Narração: voz masculina padrão (vozes-padrao/masculina.wav). Diz quem prendeu só quando for Polícia Federal.
- Legenda: até 3 palavras, embaixo, com a palavra falada em amarelo (#ffcc00).
- Palavras-chave: no máximo 2 por vídeo, animadas.
- Números e datas: podem aparecer animados (quantidade, valor, idade e data do fato). Nunca "hoje" nem data de publicação.
- Música: noticias-1.mp3 a 0,22, abaixa sob a fala e termina com fade. Áudio final em −14 LUFS.
- Final (3 s): tela final padrão do AN, com "Comente APP" e os botões das lojas. Ainda usa o ícone antigo (logo-an.png): trocar só com o sim do Washington.
- Legenda da rede: gancho, "Quer saber mais? Digite APP e receba a matéria completa no direct." e @araraquara_news. Sem data, preço nem endereço.
- Publicação: Instagram e Facebook do AN pelo caminho do ao_vivo (conta "araraquara"), pelo workflow reels-an-publicar.yml, acionado à mão. O arquivo fica na branch reels-an-saida.
- Gerador: araraquara/reels/gerar_reels_an.py (cópia; os caminhos são locais e precisam ser ajustados para o robô).

## Protocolo de peça (regra do Washington, 23/12/2026)
- 28/12 (vale para todo carrossel): a regra de tela 1 e de números por cima está no item "28/12" da seção de regras, acima.
Antes de montar qualquer carrossel, story, Reels ou capa do Araraquara News ou do Áfricas:
1. Ler este tema e o padrão da peça: campanhas/PADRAO-VISUAL.md e a seção "Reels do AN".
2. Usar o modelo aprovado do código (redes_an.py, desenhar_tela_texto) ou o padrão de campanha, sem criar layout novo.
3. Tamanho de letra fixo; título grande em branco sobre degradê escuro embaixo; destaque em amarelo; frases curtas; foto de ponta a ponta, sem faixa preta.
4. Antes de mostrar qualquer tela, conferir cada uma contra essa lista e dizer, na prévia, que o padrão foi seguido.
5. Não publicar sem o "sim" dele. Substituir peça já no ar só depois do "sim" e apagar a anterior antes.

## Capa do carrossel do Araraquara News (ajuste do Washington, 23/12/2026)
- Foto inteira de ponta a ponta; degradê escuro na metade de baixo; tag amarela com a editoria em maiúsculas logo acima do título; título centralizado, branco, negrito, no rodapé, em no máximo 3 linhas; ">> Leia em araraquaranews.com.br" na base.
- Título: o maior que caiba em 940 px, sem cortar nas bordas. Conferir a largura de cada linha.
- Proibido: faixa no alto, título alinhado à esquerda, logo no canto, subtítulo "Arraste para ver" e texto de apoio na capa.

## Falta
- Confirmar se a página AraraquaraNews voltou a publicar após a limitação da Meta.
- Threads do AN: adiado para 23/12 ou 24/12. Precisa de threads_read_replies e threads_manage_replies e de nova autorização.
- Medir as legendas de 23 a 29/12: comentários APP, envios, alcance e seguidores novos.
- Pedir à Meta o Acesso Avançado de instagram_manage_messages, para voltar a exigir seguir. Só com o sim do Washington.
- Decidir a capa própria do AN para rosto na 1ª tela.
- Pegar o @ do Instagram e a página do Facebook de todos os vereadores e do prefeito de Araraquara, e dos prefeitos da região, para marcar nas postagens.
- Peças de ALERTA (Inmet e Defesa Civil): menos vermelho, foto do céu. Mostrar prévia antes de ligar.
- Quando o app sair nas lojas: botões da App Store e do Google Play na tela final do carrossel, automático.
- Reels do AN: falta o Facebook, que a Meta limita (código 368), e medir o resultado.
- Carrossel especial da Câmara: título, foto do vereador com frase, tela do APP.
- Comparar formatos depois de 30 dias: alcance de não seguidores, seguidores novos, envios, salvamentos e retenção.
- Stories com link, Canal de Transmissão, Notas e Destaques: ver o que dá para automatizar.
- Falecimentos: resumo diário em carrossel ou Reels.
- Desligar o AutoShareAraraquara no painel do site (ele ou o suporte).

## Onde abrir mais (só o nome dos arquivos)
- araraquara/REGRAS-REDES.md
- araraquara/PENDENCIAS.md
- araraquara/redes_an.py
- araraquara/legenda_interesse.py
- araraquara/regras_app_an.py
- araraquara/olho.py
- araraquara/comentarios_an.py
- araraquara/respostas_comentarios.py
- araraquara/frase_quebrada.py
- araraquara/comentarios_fb_an.py
- araraquara/comente-app-an.json
- araraquara/comentarios-fb-an.json
- araraquara/estado/redes-an.json
- araraquara/tratamento_foto.py
- araraquara/cinema_semana.py
- araraquara/fontes.json
- campanhas/PADRAO-VISUAL.md
