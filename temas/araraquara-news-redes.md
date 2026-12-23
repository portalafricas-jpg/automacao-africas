# Araraquara News e Portal Cidade: redes sociais e respostas
Atualizado em 23/12/2026

## Como está hoje
- Carrossel do AN (regra de 23/12/2026, aprovada pelo Washington): sempre que a matéria tiver mais de uma foto, o carrossel leva todas: 1ª tela a foto original inteira, depois uma tela por foto com texto diferente, tela final do APP. Foto fora da proporção 4:5 vai inteira em 1080x1350, nunca some. Modelo: Ferroviária faz jogo-treino (23/12/2026, 5 telas). Para republicar um post: an-redes.yml com refazer_ig=link, depois que ele apagar o anterior.
- O robô publica as redes do Araraquara News desde 16/12/2026, às 14h30.
- Contas: Instagram @araraquara_news, página Facebook AraraquaraNews e página Facebook "Portal Cidade, Araraquara".
- O Portal Cidade recebe tudo que vai para o Facebook do Araraquara News, com chamada própria.
- Respostas nos comentários do Facebook (AN e Portal Cidade) estão ligadas desde 16/12/2026.
- Comente APP do Instagram do AN está ligado desde 15/12/2026, em cartão com foto e botões, igual para todos. Exigir seguir está bloqueado pela Meta (22/12).
- Respostas variadas, sem repetir as recentes (22/12).
- Legendas novas no AN: interesse e um pedido só, "Digite APP" (22/12). Medir de 23 a 29/12 contra 16 a 22/12.
- Threads do AN: ainda não começou.
- Facebook AraraquaraNews: a Meta limitou a conta por alguns dias (16/12). Não está confirmado se voltou a publicar.
- O site (3W Control) tem compartilhamento automático próprio, o "AutoShareAraraquara", que em 22/12 repetiu 2 posts. O robô agora confere e não repete; falta desligar esse compartilhamento no painel (ele ou o suporte).

## Como se faz (arquivos, robôs e comandos, com o nome exato)
- Regras: araraquara/REGRAS-REDES.md
- Publicação: araraquara/redes_an.py, rodado por an-redes.yml, acionado pelo robo.yml a cada 15 min. Opções: amostra e ultima. As legendas saem de araraquara/legenda_interesse.py.
- Conferência de foto: araraquara/olho.py, usado pelo robo_an antes de publicar (22/12).
- Registro: araraquara/estado/redes-an.json (guarda o post do Instagram de cada matéria, para o Comente APP).
- Respostas no Instagram: araraquara/comentarios_an.py, dentro do comentarios.yml. Textos das respostas: araraquara/respostas_comentarios.py. Liga e desliga em araraquara/comente-app-an.json.
- Trava de frase quebrada nas matérias: araraquara/frase_quebrada.py.
- Respostas no Facebook: araraquara/comentarios_fb_an.py, dentro do comentarios.yml (a cada 2 min). Liga e desliga em araraquara/comentarios-fb-an.json.
- Teste de contas: teste-contas-meta.yml (mostra as páginas que a chave alcança).
- Chave da Meta: META_USER_TOKEN (app AutoShareAfricas). Os robôs tiram a chave da página na hora a partir dela. META_PAGE_TOKEN não foi trocada.
- Imagens: tratamento_foto.py (localizador de rosto, ligado nas telas do AN em 22/12). Tela final do app: araraquara/assets/tela-app-an.jpg, função gerar_tela_app em redes_an.py.

## Regras e decisões do Washington (com a data)
- 23/12 (regra do Washington): matéria com mais de uma foto vira carrossel, com cada foto numa tela. Nomes de arquivo das telas agora têm marca única (antes, fotos com o mesmo nome se sobrescreviam e o carrossel repetia uma foto). Telas com texto agora usam o amarelo do Áfricas (COR_AMARELO), no lugar do vermelho. Vale para Áfricas, Araraquara News e qualquer site novo.
- 16/12: só publica o que está no RSS geral do site (www.araraquaranews.com.br/noticias.xml). Nunca do banco do robô, nem das pastas de feed, nem de matéria recém-criada.
- 16/12: até 3 matérias por rodada, com 12 min entre posts do feed. Matéria urgente pula a fila.
- 16/12: número que não está na matéria é recusado pela checagem.
- 16/12: carrossel com as fotos da matéria mais a tela final do APP. Foto única urgente, policial ou de falecimento vira capa mais tela do APP.
- 17/12: foto única vai inteira, sem tarja, título nem arte do site, no Instagram, no Facebook e no Portal Cidade.
- 17/12 (18h): a 1ª tela do carrossel também é a foto original inteira. Nunca faixa preta com título em foto com texto nem em falecimento.
- 22/12: o robô olha a foto antes de usar: cartaz ou fotografia. Se a conferência falhar, segue a regra antiga.
- 22/12: rosto na 1ª tela: a arte com título é cortada pelo próprio site. Avaliar fazer a capa própria do AN.
- 22/12: legendas: gancho e 1 parágrafo curto, com "Quer saber ...? Digite APP". Sem pergunta genérica ao público (substitui a regra de 10/12). Sem data, preço, endereço nem desfecho. Autor, crédito da foto, arrobas e hashtags continuam. Falecimento: sóbrio, sem pergunta. Risco à saúde ou segurança: a legenda traz a orientação e o telefone, só se estiverem na matéria.
- 22/12: respostas: só afirmar o que está no texto da matéria. Não opinar sobre polícia, político, partido, justiça ou suspeito. No máximo uma em cada quatro respostas leva emoji.
- 22/12: Comente APP em dois passos (checar se a pessoa segue) está bloqueado: a Meta exige Acesso Avançado de instagram_manage_messages. Só funcionaria com contas da equipe. Volta o cartão de um passo, para todos.
- Imagem com texto (posts da Prefeitura, por exemplo): não usar a arte do site. Usar a foto original. Sem foto limpa, vai para revisão humana no painel.
- Falecimento: não usar a arte do site. Usar a foto original. Nas respostas, nunca falar da causa. Velório e sepultamento vão para a matéria pelo APP, sem horário nem endereço. Nada de promessa nem boato.
- 16/12: nova chave da Meta. Acesso aos dados até 16/03/2027 (vale esta data; a de 20/02/2027 é antiga). Chave de usuário e de página não vencem.
- Convite do app (só na fase 2, quando o app estiver nas lojas): vai na próxima vez que a pessoa escrever APP, dentro das 24 h da Meta, uma vez por pessoa. Também vai nas publicações e stories do lançamento. Nada fora da janela.
- 23/12: protocolo de tempo: nenhuma ação passa de 2 minutos. Criar alarme para quem passar disso.

## Falta
- Confirmar se a página AraraquaraNews voltou a publicar após a limitação da Meta.
- Threads do AN: adiado para 23/12 ou 24/12. Precisa de threads_read_replies e threads_manage_replies e de nova autorização.
- Lista de ajustes do Washington para o AN: quarta 23/12.
- Medir as legendas de 23 a 29/12: comentários APP, envios, alcance e seguidores novos.
- Pedir à Meta o Acesso Avançado de instagram_manage_messages, para voltar a exigir seguir. Só com o sim do Washington.
- Decidir a capa própria do AN para rosto na 1ª tela.
- Pegar o @ do Instagram e a página do Facebook de todos os vereadores e do prefeito de Araraquara, e dos prefeitos da região, para marcar nas postagens.
- Peças de tempo e alerta (fase das redes): foto do céu combinando com a previsão, menos vermelho, carrossel e Reels. Mostrar prévia ao Washington antes de ligar.
- Quando o app sair nas lojas: botões da App Store e do Google Play na tela final do carrossel, automático.
- Reels do AN: ainda não existe. Voz narrada, ganchos nos 3 primeiros segundos.
- Carrossel especial da Câmara: título, foto do vereador com frase, tela do APP.
- Comparar formatos depois de 30 dias: alcance de não seguidores, seguidores novos, envios, salvamentos e retenção.
- Stories com link, Canal de Transmissão, Notas e Destaques: ver o que dá para automatizar.
- Falecimentos: resumo diário em carrossel ou Reels.

## Onde abrir mais (só o nome dos arquivos)
- araraquara/REGRAS-REDES.md
- araraquara/PENDENCIAS.md
- araraquara/redes_an.py
- araraquara/legenda_interesse.py
- araraquara/olho.py
- araraquara/comentarios_an.py
- araraquara/respostas_comentarios.py
- araraquara/frase_quebrada.py
- araraquara/comentarios_fb_an.py
- araraquara/comente-app-an.json
- araraquara/comentarios-fb-an.json
- araraquara/estado/redes-an.json
- araraquara/tratamento_foto.py
