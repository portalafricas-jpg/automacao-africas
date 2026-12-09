# Protocolo de assessorias (aprovado por Washington em 27/11/2026)

Os textos dos e-mails e as regras de envio estão em `emails/modelos.md`. Este arquivo diz como o cadastro funciona.

## Arquivos

- `cadastro.json`: todas as pessoas da lista do Drive "Lista Assessorias + Colunistas + equipe + colaborador".
- `arrobas.json`: a tabela de arrobas, para reaproveitar em collab e legendas.

## Cadastro

- **O e-mail é a chave.** Nome repetido com o mesmo e-mail vira um cadastro só, e os outros nomes ficam como apelidos.
- **Mesmo e-mail de empresa usado por várias pessoas:** continua um cadastro por e-mail, com os nomes como apelidos. O e-mail vai uma vez só.
- **Mesmo nome com e-mails diferentes:** cada e-mail recebe o seu envio. O campo `mesma_pessoa` só liga os dois, para os lembretes pararem nos dois quando a pessoa responder em um deles.
- **E-mails corrigidos:** só erro certo, como o Gmail com ".com.br". Casos duvidosos ficam como vieram, com observação.
- **Situação:**
  - `ativo`: aparece no RSS do site. Recebe o modelo 7.
  - `parado`: está na lista e ainda não apareceu no RSS. Recebe o convite (modelo 1).
  - `novo`: assessoria que se cadastrou recentemente (é o que "nova" quer dizer na lista do Drive; definição do Washington em 29/11/2026). O e-mail que ela recebe será definido com o Washington; até lá, nada é enviado.
  - Não existe "pedido de pauta": as assessorias sempre mandam a pauta pronta (release). Quem manda pauta e não está no cadastro é tratado como `novo`.
  - Equipe, colunistas e colaboradores não recebem os e-mails de assessoria.
- **Sem janela de tempo.** A partir de 27/11/2026, toda vez que alguém aparecer no RSS, passa para `ativo`.
- **Atualização:** Washington completa a lista no Drive durante a semana, avisa, e o cadastro é sincronizado. Nada é apagado: quem sai da lista fica marcado.

## Tabela de arrobas

- **Espaço `assessoria`:** os @ que a assessoria mandou, pelo formulário ou por e-mail. Valem mais que os do sistema.
- **Espaço `sistema`:** os @ que o robô acha no texto das matérias (de artista, espaço cultural, evento ou projeto). Foi montado com as matérias já guardadas no GitHub, sem entrar no site.
- O robô consulta a tabela pelo nome (sem diferenciar maiúsculas e acentos) antes de pedir @ à assessoria e ao montar o collab (até 3 perfis).
- Nome marcado "a confirmar" não é usado na legenda até ser conferido.

## Formulário das assessorias v3 e triagem do redacao@ (decidido por Washington em 09/12/2026)

### Formulário (formulario-africas.africasplay.workers.dev, página única, com áudios na voz do Radar)
1. A matéria primeiro: "já está no site" com o link; "nas redes" depende da escolha dela.
2. Redes: a assessoria escolhe (Instagram, Facebook, Threads, YouTube; TikTok e LinkedIn quando forem liberados). O robô mostra só as redes em que a matéria faz sentido. O envio segue a programação da redação (urgência ou fila). Sem resposta em 24 horas, vai para as redes sem collab.
3. Instagram da assessoria: obrigatório. Collab: Sim ou Não. Com "quero a assessoria no collab", sobram 2 espaços; sem, 3. Nada de sugestões nossas nos espaços. Da segunda vez em diante, o robô preenche o Instagram e a escolha anterior, e ela decide.
4. Fotos: opcionais, mas no mínimo 4 para quem mandar (até 20, JPG ou PNG, até 10 MB, mínimo 1080 pixels). 4 a 7 = carrossel; 8 ou mais = carrossel e vídeo no YouTube. Quem aparece em cada foto é obrigatório; crédito geral ou por foto. Poucas e simétricas na matéria; todas vão para o banco de imagens de personalidades.
5. Vídeos: só arquivo bruto (sem link do YouTube), em pé (Reels e Shorts) e deitado (canal do YouTube), até 6 de até 2 GB, com autorização para publicar no canal @Africasplay.
6. Caixa de ideias (opcional): lida e avaliada toda semana.
7. Guarda: KV (respostas) e R2 "africas-assessorias" (fotos/, videos/, audios/).

### Triagem do redacao@ (modelo misto)
- No redacao@ entram pautas de assessoria. A resposta segue este protocolo, não um simples "recebemos".
- E-mail que não está no cadastro (assessoria nova), primeira pauta: o robô publica (ele escolhe a categoria, exceção aprovada) e responde com o link publicado, o convite para se cadastrar (africas.com.br/cadastrar + passo a passo canva.link/dhdb9w5np8okd5p) e o link do formulário. Se for evento, pede o vídeo do artista convidando os seguidores. Sai de "nova".
- Alguns dias depois, para todas (inclusive as de evento): pedido de entrevista para o canal do YouTube (modelo 11).
- E-mail que já está no cadastro e mandou pauta por e-mail: o robô NÃO publica; manda o lembrete educado de usar a plataforma (com o passo a passo), toda vez, com paciência. Pauta muito importante vai para o painel, para o Washington decidir.
- Cadastrada de verdade = aparece publicando no RSS do site com nome que não é da equipe nem colunista.
- Não é pauta de assessoria (convite, proposta comercial, entrevista com o Washington): vai para o painel com resposta pronta para aprovar. Spam e newsletter: ignorados.
- Assinatura em rodízio da equipe ("[Nome] | Equipe Áfricas Play"), saindo pelo redacao@. Textos 1 (primeira pauta) e 2 (lembrete da plataforma) aprovados em 09/12/2026, com 3 ou 4 versões.

## Regra de autonomia (Washington, 09/12/2026): nada para se ele não estiver perto do computador
- Conferir se a matéria está no site: SEMPRE pelo RSS geral do site (https://www.africas.com.br/noticias.xml), pelo robô no GitHub. Nunca abrir página do site pelo navegador, nunca pedir ao Washington para abrir link ou confirmar publicação, nunca gastar crédito com isso.
- Texto 1 aprovado espera em emails/aguardando-site/ com o campo "aguardar_link". A cada rodada do robô (:02, :17, :32, :47), ferramentas/liberar_quando_no_site.py lê o RSS geral e, se a matéria está lá, envia o e-mail pelo redacao@. Sem nenhuma ação do Washington.
- O que já foi aprovado segue sozinho; só vai ao Washington (painel) o que precisa de decisão nova ou prévia de peça visual.

## Regra da espera pelo material (Washington, 09/12/2026, vale para todas as assessorias)
Quem tem pressa é a assessoria; o Áfricas pode esperar para ter um conteúdo bem melhor e não gastar crédito duas vezes.
1. Matéria: sai com o que tem (como sempre).
2. Texto 1: traz a linha de prazo "Aguardamos o envio pela página em até 24 horas".
3. Carrossel e story: ESPERAM. A matéria entra em estado/redes-segurar.json no momento em que o texto 1 é preparado (os collabs e os endereços vêm pela página, junto com as fotos).
4. 24 horas depois do texto 1 sem resposta: o robô manda sozinho a cobrança (texto 3), mesma assinatura do rodízio, na mesma conversa, dando mais 24 horas.
5. Vídeo (deitado e em pé): só depois disso. Chegou material: vídeo com tudo (inclusive trechos do vídeo bruto enviado). Não chegou nada 24 horas depois da cobrança: carrossel e vídeo com o que temos, sem collab. A prévia do vídeo vai para o painel.
6. Crédito em todo vídeo, em todas as redes onde for usado (YouTube, Instagram, Facebook, Threads, TikTok, LinkedIn), na descrição ou legenda: "Vídeo cedido e autorizado por [nome], [assessoria] (@assessoria)". Só com fotos do release: "Imagens autorizadas por [nome], [assessoria]".
7. Quem controla o relógio é o robô (hora de envio do texto 1 em emails/enviados/, campo enviado_em). Nada disso se decide na conversa.

## Casos que se repetem (aprovados por Washington em 09/12/2026)
1. Material por e-mail (anexo, Drive, WeTransfer) em vez da página: recebemos e usamos. O robô agradece e manda, em outro e-mail, o texto 4 (convite ao cadastro com as vantagens: vídeo no YouTube, collab, Reels e Shorts, publicar sozinha).
2. Link do YouTube ou do Instagram em vez do arquivo bruto: não baixamos; entra incorporado na matéria; o texto 4 pede o arquivo original pela página.
3. Link que vence ou pede login (WeTransfer vence em 7 dias): o robô baixa na hora; se pedir login, responde pedindo de novo pela página.
4. Fotos sem o nome de quem aparece: entram as que mostram o evento sem ninguém em destaque; retrato de uma pessoa só entra com o nome; para as outras, o robô pede os nomes.
5. Resposta sem material ("obrigada"): não para o relógio. Só conta quem mandou material (anexo, link de arquivo ou envio pela página) ou recusou ("Não temos interesse": redes liberadas na hora, sem collab).
6. Evento antes de vencer o prazo: a espera vai no máximo até a véspera do evento, às 12h (campo "evento_em" na cobrança).
7. Outra pessoa da mesma assessoria responde: vale pelo mesmo domínio de e-mail (menos Gmail, Hotmail e afins).
8. WhatsApp: fica de fora por enquanto (o robô não tem acesso; será configurado mais à frente).
9. Já recebeu o texto 4 e manda de novo por e-mail: recebemos e mandamos o lembrete educado de usar a plataforma (texto 2), toda vez; pauta muito importante vai para o painel.
- REGRA DOS E-MAILS: nenhum e-mail nosso oferece "responder com anexo". Material só pela página.

## Sequência depois do texto 1 (Washington, 09/12/2026): usar SEMPRE os modelos aprovados de emails/modelos.md
- Pauta de evento: modelo 8 (vídeo-convite em pé, 20 a 60 segundos, com sugestão de fala; pedir um vídeo de cada artista, com "eu sou [nome do artista]" para a assessoria escolher) → no dia seguinte, modelo 11 (entrevista, perguntas tiradas da matéria) → na véspera, modelo 10, só se o vídeo não tiver chegado.
- Pauta sem evento (lançamento, livro, projeto): modelo 11, com os lembretes do modelo 12.
- Texto 3 é só a cobrança de fotos e collab. Não criar modelo novo quando já existe um aprovado.
- Agendamento: emails/agendados/*.json com "enviar_em" (ferramentas/agendados.py, a cada rodada do robô).

## Decisões da triagem (Washington, 09/12/2026)
- Caixa mista: o robô lê tudo o que chega no portalafricas@ (o redacao@ vem em cópia oculta, direto ou encaminhado do contato@araraquaranews). E-mail do Araraquara News, spam, post pago, newsletter e pauta sem protagonismo negro: ignorados, sem resposta.
- Pauta boa SEM foto real: o robô pede as fotos pela página (texto 5); a matéria sai quando as fotos chegarem.
- Evento ou notícia que JÁ PASSOU: esquecer (sem publicar e sem responder).
- Pauta que o robô do portal já publicou por outra fonte: não publica de novo.
- Convites de verdade (podcast, reunião, parceria): vão para um bloco "Convites para responder" na aba Hoje do painel, com resposta sugerida pelo Claude e botão para Washington só confirmar.
- Categoria do site automática; aprovação em lote ("Aprovar todas"), nunca uma por uma.

## Triagem automática (etapa 2, ligada em 09/12/2026, noite)
- Robô: ferramentas/triagem_auto.py, a cada 15 minutos (triagem.yml). Conversas já tratadas: estado/triagem/processados.json.
- Assessoria nova com foto real que passa na conferência foto × nome: matéria em materias/prontas/ (entra sozinha em 30 minutos, botão Pausar no painel) e texto 1 esperando o RSS geral. Carrossel e story ficam segurados (estado/redes-segurar.json); a cobrança (texto 3) nasce sozinha 24 horas depois do envio do texto 1.
- Sem foto real, ou fotos que não passam: texto 5 com a página de pedido de fotos (pedido "fotos" no formulario.js). A pauta espera em estado/triagem/espera-fotos/; quando as fotos chegam pela página (quem aparece em cada uma vem da página), a matéria é montada e entra sozinha. Recusa pela página encerra; 20 dias ou evento passado, vence.
- Já recebeu e-mail nosso: texto 2. Pauta forte: também cartão no painel. Convite de verdade: cartão "Convite para responder" no painel com resposta sugerida.
- Pedidos à mão para o robô: estado/triagem/forcar.json.

