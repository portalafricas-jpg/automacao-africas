# Araraquara News: pendências (lembrar o Washington)

- [ ] PRIMEIRA TAREFA DE 11/12/2026 (pedido do Washington, 10/12 19h): robô com login e senha do painel do site
      (Araraquara News e Áfricas, guardados só nos Secrets do GitHub, colocados pelo Washington; nunca pedir a senha na conversa)
      para entrar sozinho, achar a matéria e apagar ou ajustar (foto, crédito, texto) quando sair algo errado e ele não
      estiver perto do computador. Motivo: matéria do acidente no Parque Delta saiu com foto do São Carlos Agora como
      "Divulgação" (ele apagou à mão). Botão "Tirar do ar / corrigir" no painel do Áfricas aciona esse robô.
- [ ] 11/12 (junto com o robô do painel): quando a assessoria manda material por e-mail ou pela página, o robô
      1) põe as fotos novas na matéria DO SITE (hoje só vão para o arquivo da matéria e o carrossel) e
      2) monta sozinho o vídeo NO PADRÃO (PADROES.md: preparar_bruto -> Ferramentas de vídeo -> Claude revisa a transcrição -> reels_fala_padrao.py), trocando o video_assessoria.py simples, manda a prévia ao
      painel e o alerta no celular "vídeo pronto". Hoje: fotos no carrossel + alerta; vídeo bruto guardado esperando
      (Rosenildo/Ruth Lopes e Marcele/Corre dos Crias).
- [ ] São Carlos Agora (Região e Segurança) PAUSADO em 10/12/2026 até o Washington mandar voltar.

- [ ] REDES SOCIAIS (fase das redes): pegar o @ do Instagram (e a página do Facebook) de TODOS os vereadores de Araraquara
      e do prefeito, e dos prefeitos da região, para marcar nas postagens. Lembrar o Washington no início da fase das redes.
- [x] Autorização do Google Drive (10/12): fotos novas vão para "Biblioteca Araraquara News".
- [x] Prefeitura de Araraquara bloqueando o robô: resolvido em 15/12 lendo o Instagram oficial (@prefeituradeararaquara), junto com Matão e Ferroviária. Oracle descartada.
- [ ] Redes sociais: carrossel, troca do dlvr.it, "comente para receber o link", previsão do tempo nas redes, código do post do Instagram dentro da matéria.

- [ ] QUARTA 23/12/2026 (depois que o crédito renovar, pedido do Washington): protocolo de tempo das ações. Nenhuma ação deve passar de 2 minutos; conferir por que algumas demoram (rodadas do GitHub, esperas, registro não gravado) e criar um alarme quando passar disso.
- [ ] Facebook AraraquaraNews: a Meta limitou o acesso da conta por alguns dias (16/12). Conferir se voltou a publicar.
- [x] Respostas nos comentários do Facebook do AN e do Portal Cidade (16/12).
- [ ] Threads do AN: adiado pelo Washington para quarta 23/12 ou quinta 24/12.
- [ ] Lista de ajustes do Washington para o AN: quarta 23/12.
- [ ] Quando o app do Araraquara News sair nas lojas: pôr os botões da App Store e do Google Play na tela final do carrossel (araraquara/assets/tela-app-an.jpg, gerar_tela_app em redes_an.py), automático, sem pedir.
- [ ] QUARTA 23/12/2026 (pedido do Washington, 19/12): melhorar as peças de TEMPO e ALERTA (previsão diária em tempo.py e alertas como o do Inmet).
      Hoje é "muito vermelhão". Novo modelo: foto do tempo no fundo combinando com a previsão (nublado = céu nublado, sol = céu com sol,
      chuva/tempestade = céu de chuva), com o vermelho da marca por cima, sem tomar tudo. Carrossel de 3 a 4 telas com texto pequeno
      + Reels com narração (voz grátis que já usamos). Fotos: usar a pasta de tempo da biblioteca do Drive; o que faltar, buscar e
      SALVAR na pasta de tempo do Drive para reutilizar. Mostrar prévia ao Washington antes de ligar.
      Obs.: o alerta do Inmet de 19/12 não saiu no feed (foto fora da proporção; corrigido no mesmo dia com a foto inteira no feed).

# LISTA ÚNICA DO ARARAQUARA NEWS (refeita linha por linha em 22/12/2026, 13h; substitui as anteriores)
Uma etapa por vez; ele valida, fecha e não volta. YouTube fora por enquanto. Pedido à Meta por último, depois do Áfricas.

## Prontas
- [x] 1 FOTOS E LAYOUT: olho confere a foto; "vídeo mostra" só com vídeo; arte do site na 1ª tela; pasta de emprego limpa.
- [x] 2 COMENTE APP E LEGENDAS: cartão com botões; legendas novas; respostas variadas; frase quebrada. Medir de 23 a 29/12.
- [x] 3 REPETIDAS: protocolo v3 (assunto, 5 dias).
- [x] 4 VAGAS: página com botões e carrossel, todo dia (validada em 22/12).
- [x] 5, parte 1, RODÍZIO DE CLIENTES: no ar, 9 clientes, peças de WhatsApp enviadas (validada em 22/12).
- [x] 7, parte 1, PREFEITURA pelo XML (validada em 22/12, 18h44).
- [x] Post repetido no Instagram: trava no ar (22/12, 20h17).
- [x] dlvr.it desligado; Portal Cidade no Facebook recebe tudo; Deinter 3 como fonte.

## 4 VAGAS (LIGADAS em 22/12/2026, primeira página e carrossel no ar)
- [x] Alerta diário do Google (caixa do Áfricas): matéria única + carrossel; matéria separada só para empresa grande; vaga sem empresa ou sem link confiável não entra. Layout aprovado por ele em 22/12. APP entrega UM link: a matéria com todas, cada vaga com o botão da candidatura. O robô confirma na página da empresa quando dá (assai.gupy.io e piracanjuba.gupy.io abrem e trazem link por vaga). Sem página da empresa: página pública da vaga no Google, montada só com o código da vaga (htidocid) do alerta, sem o rastreio da caixa dele; ele testa no celular se abre. TESTADO por ele: esse link abre só a lista geral, então NÃO usar. Robô MONTADO e desligado (araraquara/vagas.py, liga em vagas-config.json): link da empresa quando há, senão busca do Google com cargo e empresa. Falta o sim dele e conferir se o site mantém o desenho dos botões.

## 5 DINHEIRO (prioridade pedida por ele em 22/12)
- [x] (NO AR em 22/12, 14h50: araraquara/clientes.py, clientes.json, galho "clientes", cartão em aplicativo.africas.com.br/an/clientes.js, instalado no campo Head do painel; carrega em cerca de 1 segundo; botão "Divulgue sua loja aqui" vai para o WhatsApp comercial) Rodízio de clientes no fim da matéria: robô guarda o último post de cada cliente no GitHub, site só mostra. Mesma peça depois nas linhas de ônibus (Hora Bus) e no app.
- [x] Clientes do rodízio (22/12, 15h): 9 na lista, em araraquara/clientes.json. Entrar ou sair é só mudar o arquivo.
- [x] WhatsApp aos clientes do rodízio (22/12): modelo aprovado, capa + 9 peças e mensagem entregues; ele encaminha. Os 10 milhões de acessos ficaram de fora até ele mandar o print do painel. Instagram medido na Meta em 22/12: 15.877 seguidores, média de 28 novos por dia em 30 dias (43 na última semana, pico 87), 1.486.120 visualizações e 179.972 contas alcançadas.
- [x] Prefeitura de Araraquara e Matão pelo XML oficial FINALIZADA por ele em 22/12, 18h44 (18h04: primeira matéria publicada, "Praça das Bandeiras recebe Praçambá na Virada"). Texto e fotos saem do XML (feed_completo.py). O XML de Matão às vezes dá 403; o Instagram de Matão segue ligado de reserva.
- [ ] Campanha "Divulgue sua loja" (22/12, 17h56: ele decidiu NÃO publicar agora, vai ser uma campanha e conversamos depois). Vídeo de 39 s pronto: site/modelos/video-divulgue-sua-loja.html e .py, material em campanha-divulgue-sua-loja e voz-campanha. "Comente LOJA" já ligado. Antes de publicar: aval do Galpão, Unimed e Skinão, e print dos 10 milhões.
- [x] Aviso por e-mail a cada clique no WhatsApp do Galpão (validado por ele em 23/12, 10h09): worker clique-an + robô cliques_an.py, a cada 5 min, para a caixa do Washington (o contato@ recusa mensagens).
- [ ] Venda "Divulgue seu Instagram": página de cadastro na Base de Clientes (Pix, boleto, cartão), confirmação entra e sai sozinha do rodízio, relatório semanal de vendas, cobranças e pendências; usar as outras ferramentas da Base.
- [ ] Banner comercial entre as matérias e carrossel de divulgação do projeto.
- [ ] Artigos pagos: responder, cobrar antes (valores e regras no documento dele), publicar e agradecer; nada de sexo, drogas ou ilegal. DISCUTIR: publicidade precisa estar identificada.
- [ ] Campanhas 2027 com carrossel e vídeo prontos e antecedência combinada com o Ricardo: volta às aulas, Carnaval 9/2, Consumidor 15/3, Mães 9/5, Namorados 12/6, Pais 8/8, Black Friday 26/11 (conteúdo, espaço no site, app e Hora Bus).

## 6 REELS E ENGAJAMENTO (pedido reforçado em 22/12)
- [ ] Reels do Araraquara News: hoje não existe. Voz narrada, ganchos nos 3 primeiros segundos, palavras grandes, efeitos e transições melhores que "música e 2 fotos".
- [ ] "Documentário": juntar 2 ou 3 casos (ex.: acidentes) em um vídeo narrado.
- [ ] Testar a voz do Washington (VoxCPM2, grátis). Imagem dele: só depois e se for gratuito.
- [ ] Concorrentes (medido em 22/12, últimos 50 posts): @araraquaraagora 67.442 seguidores, só vídeo, 26 por dia; @falaararaquara 30.158, 3 por dia, vídeo com mediana de 20 mil visualizações; @portalmorada 24.398, 2 por dia, vídeo com mediana de 8 mil. Nós: 15.862, 47 por dia, nenhum vídeo, mediana de 1 curtida na foto e 5 no carrossel (posts de menos de 2 dias). Discutir: menos posts e mais vídeo.
- [ ] Carrossel especial da Câmara: título; foto do vereador com frase; tela do APP.
- [ ] Quadros: Na Tela (quinta), Sextou (sexta), Onde Ir (sábado), Informação útil (na semana); guia diário da cidade. Memória de Araraquara: fora.
- [x] TEMPO: validado por ele em 23/12 (19h40). Carrossel de 4 telas (capa com dia e grau, manhã/tarde/noite, região por cidade, fechamento do app) às 19h30 no Instagram; site recebe a 1ª capa e as outras no texto; Facebook espera o fim do limite da Meta. Pendências: nome longo (Américo Brasiliense) invade a coluna; música de fundo depende de vídeo; última tela no padrão do app (fundo preto); data curta "24 dez".
- [ ] Falecimentos: foto original; resumo diário em carrossel ou Reels.
- [ ] Stories com link; Canal de Transmissão, Notas e Destaques: ver o que dá para automatizar.
- [ ] Rosto na 1ª tela: a arte com título é cortada pelo PRÓPRIO SITE, que não localiza rosto. O localizador (tratamento_foto.py) foi ligado nas nossas telas em 22/12; avaliar fazer a nossa capa no lugar da arte do site.
- [ ] Comparar formatos depois de 30 dias: alcance de não seguidores, seguidores novos, envios, salvamentos, retenção.

## 7 FONTES E MATERIAL
- [x] Futebol Interior (Ferroviária e os 4 grandes) validado 23/12. Pautas de 15/12: descartadas por ele.
- [x] Daae e site da Ferroviária: RSS configurados 23/12 (testados). Vídeo da GCM e fotos do WhatsApp: já enviados, em outra aba.
- [ ] Adoção de animais: carrossel semanal com os novos + Reels narrado (depende do desbloqueio do site da Prefeitura).
- [ ] Fotos do WhatsApp (grupos SECOM e Notícias da Região), sem vítima, rosto ou placa. Desbloqueio de Prefeitura e Matão com o suporte.

## 8 VEREADORES
- [ ] Lista do Drive; e-mail com o link, pedindo fotos, vídeo bruto e entrevista, assinado só por Washington; marcar e pedir collab; pedir o @ da Maria Paula; depois deputado estadual e, a partir de janeiro, federal.

## 9 CONVERSÃO E PAINEL
- [ ] Palavra por assunto (APP, NOTÍCIA, SERVIÇO, AGENDA, VAGAS, CURSO, ENTREVISTA, ASSISTIR), escolhida pelo robô, uma por post. Avaliar depois de medir o APP.
- [ ] Segunda oportunidade: matérias relacionadas para quem leu; convite do app dentro das 24 horas da Meta.
- [ ] Painel: comentários, cliques, seguidores e instalações por assunto.
- [ ] Botão tirar do ar / corrigir e publicar direto no site o que não tem RSS (agenda de eventos por data, Sesc, futebol, emprego, patrocínio): depende do login do site no cofre.
- [ ] Threads do Araraquara News. Alarme para ação que passar de 2 minutos.

## 10 APLICATIVO
- [ ] App nas lojas; campanha "Um presente para você"; botões das lojas na tela final; rádio Uniara; horário de ônibus em tempo real.
