# Araraquara News e Portal Cidade: redes sociais e respostas
Atualizado em 23/12/2026

## Como está hoje
- O robô publica as redes do Araraquara News desde 16/12/2026, às 14h30.
- Contas: Instagram @araraquara_news, página Facebook AraraquaraNews e página Facebook "Portal Cidade, Araraquara".
- O Portal Cidade recebe tudo que vai para o Facebook do Araraquara News, com chamada própria.
- Respostas nos comentários do Facebook (AN e Portal Cidade) estão ligadas desde 16/12/2026.
- Comente APP do Instagram do AN está ligado desde 15/12/2026.
- Threads do AN: ainda não começou.
- Facebook AraraquaraNews: a Meta limitou a conta por alguns dias (16/12). Não está confirmado se voltou a publicar.

## Como se faz (arquivos, robôs e comandos, com o nome exato)
- Regras: araraquara/REGRAS-REDES.md
- Publicação: araraquara/redes_an.py, rodado por an-redes.yml, acionado pelo robo.yml a cada 15 min. Opções: amostra e ultima.
- Registro: araraquara/estado/redes-an.json (guarda o post do Instagram de cada matéria, para o Comente APP).
- Respostas no Instagram: araraquara/comentarios_an.py, dentro do comentarios.yml. Liga e desliga em araraquara/comente-app-an.json.
- Respostas no Facebook: araraquara/comentarios_fb_an.py, dentro do comentarios.yml (a cada 2 min). Liga e desliga em araraquara/comentarios-fb-an.json.
- Teste de contas: teste-contas-meta.yml (mostra as páginas que a chave alcança).
- Chave da Meta: META_USER_TOKEN (app AutoShareAfricas). Os robôs tiram a chave da página na hora a partir dela. META_PAGE_TOKEN não foi trocada.
- Imagens: tratamento_foto.py (localizador de rosto, ligado nas telas do AN em 22/12). Tela final do app: araraquara/assets/tela-app-an.jpg, função gerar_tela_app em redes_an.py.

## Regras e decisões do Washington (com a data)
- 16/12: só publica o que está no RSS geral do site (www.araraquaranews.com.br/noticias.xml). Nunca do banco do robô, nem das pastas de feed, nem de matéria recém-criada.
- 16/12: até 3 matérias por rodada, com 12 min entre posts do feed. Matéria urgente pula a fila.
- 16/12: número que não está na matéria é recusado pela checagem.
- 16/12: legendas no padrão do Áfricas (gancho, expectativa, pergunta, chamada para o APP, autor, foto, hashtags).
- 16/12: carrossel com as fotos da matéria mais a tela final do APP. Foto única urgente, policial ou de falecimento vira capa mais tela do APP.
- 17/12: foto única vai inteira, sem tarja, título nem arte do site, no Instagram, no Facebook e no Portal Cidade.
- 17/12 (18h): a 1ª tela do carrossel também é a foto original inteira. Nunca faixa preta com título em foto com texto nem em falecimento.
- Imagem com texto (posts da Prefeitura, por exemplo): não usar a arte do site. Usar a foto original. Sem foto limpa, vai para revisão humana no painel.
- Falecimento: não usar a arte do site. Usar a foto original. Nas respostas, nunca falar da causa; velório e sepultamento vão para a matéria pelo APP, sem horário nem endereço; nada de promessa nem boato.
- 22/12: rosto na 1ª tela: a arte com título é cortada pelo próprio site. Avaliar fazer a capa própria do AN.
- 16/12: nova chave da Meta. Acesso aos dados até 16/03/2027 (vale esta data; a de 20/02/2027 é antiga). Chave de usuário e de página não vencem.
- Convite do app (só na fase 2, quando o app estiver nas lojas): vai na próxima vez que a pessoa escrever APP, dentro das 24 h da Meta, uma vez por pessoa. Também vai nas publicações e stories do lançamento. Nada fora da janela.
- 23/12: protocolo de tempo: nenhuma ação passa de 2 minutos. Criar alarme para quem passar disso.

## Falta
- Confirmar se a página AraraquaraNews voltou a publicar após a limitação da Meta.
- Threads do AN: adiado para 23/12 ou 24/12. Precisa de threads_read_replies e threads_manage_replies e de nova autorização.
- Lista de ajustes do Washington para o AN: quarta 23/12.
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
- araraquara/comentarios_an.py
- araraquara/comentarios_fb_an.py
- araraquara/comente-app-an.json
- araraquara/comentarios-fb-an.json
- araraquara/estado/redes-an.json
- araraquara/tratamento_foto.py
