# Araraquara News: site, fontes e matérias

Atualizado em 01/01/2027

## Como está hoje
- Texto parecido com a fonte não derruba mais a matéria. O robô aponta as frases repetidas e pede reescrita até 4 vezes. Fala entre aspas não conta. Limite: 15%, ou 35% em nota de órgão público (.gov.br, .leg.br). Se ainda faltar, fica na fila.
- Notas fixas em código (nota_certa): Ferroviária 8; dos quatro grandes 6; crime em Araraquara 8, na região 7; contratação de clube que não é nosso 0. A IA não derruba mais por opinião.
- Revisão das recusadas: das 6h às 23h59, a cada 2 horas. O que caiu por engano volta à fila. O que sobra aparece no painel, aba Hoje, sem alerta.
- Matéria sem foto: o título escolhe o tema do banco. Tenta de hora em hora, até 4 vezes, e depois vai à revisão.
- Fala Araraquara: descartado em 28/12 (o site proíbe IA). Fotos dele ficam de fora. Araraquara Agora fora de tudo, inclusive foto em busca (26/12 e 30/12).
- Portal Morada: só caso policial ou tragédia, sem esporte.
- Canal do Pet (iG): fonte de página, janela de 24 h, só com palavras de animais.
- Futebol Interior sem filtro de título. iG Esporte com filtro de times. Janela de 6 h nelas.
- RSS do DAAE e da Ferroviária em fontes.json.
- Instagram de trânsito (@agentesdetransitoararaquara) é fonte policial desde 31/12, só com fatos de trânsito (ocorrências, operações, fiscalizações de ação). Filtro de palavras bloqueia palestra, curso, campanha, conscientização, dicas e parabéns. Fotos liberadas, crédito "Agentes de Trânsito".
- Fonte policial: só @policiacivil_sp_deinter3.
- Prefeituras de Araraquara, Matão, Borborema e Taquaritinga pelo XML oficial (feed_completo.py), com texto e fotos. Matão segue de reserva no Instagram.
- Notícia da Prefeitura vale 24 h na fila; as outras fontes, 3 h. Limite de 4 por hora e 40 por dia. Urgente fica fora. Cidade de Araraquara sai antes do resto da região. Serviço local da região (IPTU, concurso, inscrição, prefeitura, coleta) não entra. Concurso da GCM com vagas entra.
- Robô araraquara.yml roda a cada 15 min pelo robo.yml. Feed geral: www.araraquaranews.com.br/noticias.xml.
- Foto: olho.py (Haiku) confere antes de usar. Todas vão à biblioteca; só as repetidas ficam de fora.
- Redator: sem rodapé de "mais informações" nem chamada para outro site ("site oficial", "leia mais no site", "para saber mais, acesse"). Fonte e link só no texto, quando indispensável (inscrição, ingresso, documento).

## Como se faz
- Robô: robo_an.py (nota_certa, tema_pelo_titulo, pos_araraquara, trechos_copiados, cidade_araraquara, servico_regiao). Agendado por robo.yml e araraquara.yml.
- Fontes: araraquara/fontes.json (RSS, Instagram, busca, página).
- Redator: robo_an.py, ferramentas/triagem_auto.py e robo.py (regra do corpo_html).
- Revisão: ferramentas/revisao_recusadas.py.
- Reescrita: teste-legendas.yml, opção reescrita.
- Esporte e tragédia: fontes.json (busca "tragédia com jogador") e robo_an.py (TRAGEDIA, livre).
- Publicar já: publicar_manual.py, opção --ja.
- Redes: redes_an.py e an-redes.yml. Até 3 por rodada, com 12 min entre posts. Registro em araraquara/estado/redes-an.json.
- Falecimento nas redes: tela 1 é a foto original, sem nada por cima. Tela 2 é a tela do app. Legenda só com a chamada para o site.
- Carrossel: texto amarelo. Números só se forte (%, dinheiro, mil, milhão ou dois dígitos+).
- Régua de notas: linha-editorial.md, de 0 a 10. Entra nota 7 ou mais.
- Texto: título até 60 caracteres; linha fina até 350; corpo até 3.500; pirâmide invertida; serviço no fim. Não citar o veículo de origem. Nunca inventar.
- Cópia: robo_an.py recusa texto com mais de 15% de sequências iguais ao original.
- Repetidas: mesmo_fato.py e anti_repeticao.py, janela de 5 dias.
- Banco de fotos: limpar_banco.py (manual). Catálogo em araraquara/biblioteca/catalogo.json.
- Cinema: cinema_semana.py, cartazes do Moviecom. Agenda Sesc: agenda_sesc.py.

## Regras e decisões do Washington (com a data)
- 31/12 fotos do Instagram de trânsito liberadas, com crédito "Agentes de Trânsito" (órgão público). Só casos factuais, nada de campanha ou conscientização.
- 30/12 concurso da GCM com vagas entra na lista. Não é filtrado como vaga.
- 30/12 matéria não termina com rodapé nem chamada para outro site. Fonte e link só no texto, quando indispensável.
- 30/12 teto diário subiu para 40. Ordem: urgente, cidade de Araraquara, depois região (polícia, cultura, tragédia). IPTU e serviço local de cidade da região não entram.
- 30/12 esporte: Ferroviária, Corinthians, Palmeiras, Santos e São Paulo (masc. e fem.) entram com fato confirmado de qualquer fonte de esporte. Não precisa ter ligação com Araraquara nem vir do perfil oficial.
- 30/12 tragédia: morte, desaparecimento ou acidente grave de jogador, técnico ou atleta de qualquer time, ou da família: nota 9, urgente, a qualquer hora, furando qualquer filtro. Se for pessoa pública negra, entra também no Áfricas. Só fato confirmado. Fato novo do caso entra; reação, não.
- 30/12 polícia: prisão, furto, roubo, agressão, arma, droga ou morte violenta em Araraquara, no mínimo 8; na região, 7. Santa Lúcia (AL) é nota 0.
- 30/12 "agora": quando o Washington manda, sai na hora.
- 30/12 se o fato não for de Araraquara, reescreve sem a cidade no texto.
- 30/12 samba, pagode, capoeira, rap, funk, candomblé e afins são cultura preta: nota mínima 7. Recusar por "falta de recorte racial" é engano.
- 30/12 balanço, relatório, pesquisa e recorde podem ser antigos. Agenda e programa que já passaram, não.
- 30/12 proposta recusada entra.
- 29/12 negociação, acerto ou empréstimo sem anúncio oficial também é publicado. Diga no título ou na linha fina que falta o anúncio.
- 28/12 Sesc: uma matéria por show, um dia antes, de segunda a quinta, a partir das 20h. Sexta fica com o Sextou.
- 28/12 noite: cultura às 20h, esporte às 21h30, futebol às 22h, do dia seguinte.
- 28/12 sábado e domingo: a partir das 9h. Um evento por horário. Jogos a partir das 10h.
- 28/12 dia do jogo: 15 min antes, só ALERTA no app. Pós-jogo à noite: matéria de todo jogo.
- 28/12 carrossel: toda agenda vira carrossel.
- 28/12 falecimento: não especular sobre a causa; convidar para o APP.
- 26/12 matéria de pesquisa, memória ou reportagem exclusiva de outro veículo não entra. Matéria nunca copia a fonte.
- 26/12 promoção de clube (sócio-torcedor) não é notícia.
- 21/12 Polícia e Agentes de Trânsito só com ação, operação, prisão ou crime.
- 17/12 Edinho Silva é sempre coberto.
- 10/12 crime vai para "policial"; acidente não é caso de polícia.

## Falta
- Quando o suporte liberar a API: tirar do ar os 95 registros do Araraquara Agora (araraquara/estado/publicadas.json). Até lá, não mexer.
- Vagas: ligar o robô araraquara/vagas.py (vagas-config.json) só com o sim do Washington. Conferir se o site mantém o desenho dos botões.
- Conta de trânsito: se não vier nada, ela precisa virar conta profissional (a Meta só lê conta profissional).
- Adoção de animais: carrossel semanal com os novos e Reels narrado (site da Prefeitura bloqueado).
- Fotos do WhatsApp (grupos SECOM e Notícias da Região), sem vítima, rosto ou placa. Desbloqueio de Prefeitura e Matão com o suporte.
- Botão para tirar do ar, corrigir e publicar direto no site o que não tem RSS: depende do login do site no cofre.
- Banner comercial entre as matérias e carrossel de divulgação do projeto.
- Artigos pagos: responder, cobrar antes e publicar. Ponto em discussão: publicidade precisa estar identificada.
- Capa própria no lugar da arte do site, que corta o rosto: o site não localiza rosto na 1ª tela.

## Onde abrir mais
- araraquara/PENDENCIAS.md
- araraquara/linha-editorial.md
- araraquara/REGRAS-REDES.md
- araraquara/regras_app_an.py
- araraquara/robo_an.py
- araraquara/redes_an.py
- araraquara/agenda_sesc.py
- araraquara/fontes.json
- araraquara/estado/fila.json
- araraquara/estado/publicadas.json
- araraquara/estado/redes-an.json
- araraquara/biblioteca/indice.json
- ferramentas/revisao_recusadas.py
- estado/ESTADO.md
- PADROES.md
