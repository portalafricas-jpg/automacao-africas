# Assessorias, e-mails e triagem
Atualizado em 29/12/2026

## Como está hoje
- O cadastro de assessorias fica em `assessorias/cadastro.json`. A chave é o e-mail. Nada é apagado: quem sai da lista do Drive fica marcado.
- Situações: `ativo` (aparece no RSS, recebe modelo 7), `parado` (está na lista, recebe convite modelo 1) e `novo` (cadastrou-se recentemente). Para `novo`, nada é enviado até o Washington definir o e-mail.
- Equipe, colunistas e colaboradores não recebem e-mails de assessoria.
- O formulário v3 está publicado (09/12/2026). Recebe redes, Instagram, collab, fotos e vídeos.
- A triagem automática está ligada desde 09/12/2026. Lê a caixa portalafricas@ (redacao@ em cópia).
- Spam, e-mails do Araraquara News, newsletter e post pago são ignorados.
- A cobrança das assessorias consulta as respostas no KV uma vez por hora, na primeira rodada. Nas outras rodadas, só consulta se alguma cobrança vence naquele momento.
- A espera de fotos da triagem não relê pautas já recusadas. Só relê se chegarem fotos novas pela página.
- Quando a assessoria manda material pela página, o celular recebe um alerta com a matéria, fotos, vídeos, collab e redes. Vale para envios a partir de 28/12/2026, 17h. Cada envio gera um alerta só.

## Como se faz
**Arquivos**
- `assessorias/PROTOCOLO.md` (regras), `assessorias/cadastro.json`, `assessorias/arrobas.json`
- `emails/modelos.md` (textos e modelos)
- `emails/aguardando-site/` (texto 1 esperando a matéria sair no RSS)
- `emails/enviados/` (campo `enviado_em`), `emails/agendados/*.json` (campo `enviar_em`)
- `estado/redes-segurar.json` (carrossel e story esperando material)
- `estado/triagem/processados.json`, `estado/triagem/espera-fotos/` (campos `redes_vistas` e `nao_montada`), `estado/triagem/forcar.json`
- `materias/prontas/` (matéria que entra sozinha em 30 min, com botão Pausar)

**Robôs**
- `triagem.yml` roda `ferramentas/triagem_auto.py` a cada 15 min.
- `ferramentas/cobranca_assessorias.py` cuida das cobranças. Lê o KV no máximo 1x por hora. Também manda o alerta de material pelo `ferramentas/alerta_celular.py`.
- `ferramentas/liberar_quando_no_site.py` roda em :02, :17, :32 e :47 e confere o RSS geral (`https://www.africas.com.br/noticias.xml`).
- `ferramentas/agendados.py` roda a cada rodada.
- `formulario.js` tem o pedido "fotos" (página de fotos).
- `formulario-audios.yml` grava os áudios com a voz do Radar (aguarda aprovação dos textos).

**Armazenamento**
- R2 `africas-assessorias`: `fotos/<token>/`, `videos/<token>/`, `audios/`.
- KV guarda as respostas do formulário. O plano grátis tem 1.000 listagens por dia.

**Modelos**
- Textos da triagem: 1 (primeira pauta), 2 (lembrete da plataforma), 3 (cobrança), 4 (convite após material por e-mail), 5 (pedido de fotos).
- Modelos de assessoria: 1 (convite), 7 (ativo), 8 (vídeo-convite), 10 (véspera), 11 (entrevista), 12 (lembretes).
- Pauta de evento: modelo 8, no dia seguinte modelo 11, e na véspera modelo 10 só se o vídeo não chegou.

**Painel**
- Convites reais aparecem como cartão "Convite para responder".
- Aprovação é em lote ("Aprovar todas").

## Regras e decisões do Washington
- **27/11/2026:** protocolo aprovado. O e-mail é a chave do cadastro.
- **29/11/2026:** `novo` é assessoria que se cadastrou recentemente. Não existe pedido de pauta: as assessorias mandam a pauta pronta.
- **29/11/2026, estoque:** vídeos brutos no R2 são apagados em 30 dias. Banco de fotos e tabela de arrobas ficam para sempre.
- **09/12/2026, autonomia:** conferir a matéria só pelo RSS geral. Nunca abrir o site pelo navegador nem pedir confirmação ao Washington.
- **09/12/2026, espera pelo material:**
  1. A matéria sai com o que tem.
  2. O texto 1 traz "Aguardamos o envio pela página em até 24 horas".
  3. Carrossel e story esperam.
  4. Sem resposta em 24 horas, vai a cobrança (texto 3).
  5. Sem material em mais 24 horas, carrossel e vídeo saem sem collab.
- **09/12/2026, casos:**
  - Material por e-mail: usamos e mandamos o texto 4.
  - Link de YouTube ou Instagram: não baixamos; o vídeo entra incorporado.
  - Link que pede login: responde pedindo pela página.
  - Fotos sem nome: sem destaque, entram; retrato de uma pessoa só entra com nome.
  - "Obrigada" sem material: não para o relógio.
  - Evento antes do prazo: a espera vai até a véspera, às 12h.
  - Outra pessoa do mesmo domínio: vale como resposta da assessoria (menos Gmail, Hotmail e afins).
  - WhatsApp: fica de fora por enquanto.
- **Regra dos e-mails:** nenhum e-mail nosso oferece "responder com anexo". Material só pela página.
- **09/12/2026, triagem:**
  - Assessoria nova: o robô publica (escolhe a categoria) e responde com o texto 1.
  - Já cadastrada que manda pauta por e-mail: o robô não publica e manda o texto 2, sempre.
  - Pauta sem foto real: pede fotos (texto 5).
  - Evento ou notícia que já passou: esquecer.
  - Pauta que o portal já publicou: não publica de novo.
- **09/12/2026, fotos:** sem foto real do fato, a matéria não sai. Wikipédia e Commons estão suspensos no robô do portal.
- **09/12/2026, crédito em vídeo:** "Vídeo cedido e autorizado por [nome], [assessoria] (@assessoria)". Só com fotos: "Imagens autorizadas por [nome], [assessoria]".
- **09/12/2026, arrobas:** o espaço `assessoria` vale mais que o `sistema`. Nome marcado "a confirmar" não entra na legenda.
- **09/12/2026, collab:** até 3 perfis; com "quero a assessoria no collab", sobram 2.
- **22/12/2026, KV grátis:** a cobrança das assessorias consulta o KV só na 1ª rodada de cada hora, ou quando alguma cobrança vence.
- **22/12/2026, data sem fuso:** e-mail com data sem fuso travava as cobranças. Agora a data recebe UTC.
- **22/12/2026, prazo vencido:** cobrança vencida há mais de 2 dias é encerrada e não solta matéria nas redes. A matéria segue segurada.
- **23/12/2026, KV grátis na espera de fotos:** pauta já recusada com as fotos que vieram não é lida de novo a cada 15 min. Só volta a ser lida se a assessoria mandar fotos novas pela página.
- **28/12/2026, alerta de material:** quando a assessoria manda material pela página, o celular recebe um aviso com a matéria, fotos, vídeos, collab e redes. Vale a partir de 28/12/2026, 17h.
- **Vale o mais novo:** a triagem diária de 08/12 foi substituída pela automação de 09/12.

## Falta
- Washington definir o e-mail que a assessoria `novo` vai receber. Até lá, nada é enviado.
- Aprovação dos textos 3, 4 e 5, e da voz dos áudios do formulário. Não há registro.
- Washington completar a lista do Drive durante a semana, para sincronizar o cadastro.
- Configurar o WhatsApp, mais à frente.
- Conferir os nomes marcados "a confirmar" em `arrobas.json`.

## Onde abrir mais
- `assessorias/PROTOCOLO.md`
- `emails/modelos.md`
- `assessorias/cadastro.json`
- `assessorias/arrobas.json`
- `ferramentas/triagem_auto.py`
- `ferramentas/cobranca_assessorias.py`
- `ferramentas/alerta_celular.py`
