# Clientes e publicidade do Araraquara News
Atualizado em 26/12/2026

## Como está hoje
- O rodízio "Divulgue seu Instagram" está no ar desde 22/12/2026, 14h50. Ele mostra no fim da matéria o último post de cada cliente.
- O mesmo rodízio aparece no fim da matéria do app AN.
- No app, o botão de WhatsApp só aparece para cliente com número (hoje, o Galpão). O clique passa pelo worker.
- A palavra "Publicidade" aparece em todas as matérias, inclusive de falecimento (decisão do Washington, 22/12).
- Atualiza a cada 15 minutos. Botões pequenos na mesma linha: "Ver no Instagram" e "Divulgue sua loja" (WhatsApp comercial). No Galpão, o botão é verde, "Fale no WhatsApp", com o link da propaganda na mensagem.
- São 9 clientes na lista: Unimed Araraquara, Galpão Estofados, Vilacopos, Skinão da Construção (@skinaodaconstrucao_, o de Araraquara), ADN Construtora, Casa dos Pneus, Seicho-No-Ie Araraquara, Agência UIA e Juntus Informática.
- A campanha "Divulgue sua loja" está pronta, mas NÃO foi publicada. O Washington decidiu esperar.
- O Instagram do AN foi medido em 22/12: 15.877 seguidores, média de 28 novos por dia nos últimos 30 dias, 1.486.120 visualizações e 179.972 contas alcançadas.
- Os "10 milhões de acessos" ficaram de fora até o Washington mandar o print do painel.
- Capa e 9 peças de WhatsApp dos clientes estão prontas e entregues (22/12). O Washington ainda vai encaminhá-las.
- Aviso por e-mail a cada clique no "Fale no WhatsApp" do Galpão, validado em 23/12/2026. A cada 5 minutos o robô manda um e-mail por clique e apaga o registro. O aviso vai para a caixa do Washington ([e-mail]), porque o contato@ recusa mensagens. O e-mail mostra o nome do cliente, o @, o horário, a publicação e o WhatsApp do cliente (não o de quem clicou, que não chega ao robô).

## Como se faz (arquivos, robôs e comandos, com o nome exato)
- Aviso do clique: worker `cloudflare/clique.js` (nome `clique-an`, KV `cliques-araraquara-news`); robô `araraquara/cliques_an.py` (`avisar`), workflow `.github/workflows/an-clique-avisos.yml` (a cada 5 minutos). Destino: Secret `AVISO_DESTINO`, ou a conta do Gmail se o Secret não existir. Publicar o worker de novo: `an-clique-publicar.yml`. Endereço em `araraquara/cliques-an.json`.
- Lista de clientes: `araraquara/clientes.json`. Para entrar ou sair, mude o campo "ativo" (true ou false). A mudança vale na próxima rodada.
- Robô: `araraquara/clientes.py`. Ele guarda o último post de cada cliente no GitHub (galho "clientes"). O site e o app só mostram.
- Rodízio no GitHub: `.github/workflows/an-clientes.yml`. Roda em horários fixos e também é chamado pelo `.github/workflows/araraquara.yml`, a cada 15 minutos.
- Cartão no site: `aplicativo-africasplay/an/clientes.js`, publicado em aplicativo.africas.com.br/an/clientes.js. Botão no site: o mesmo arquivo.
- Rodízio no app: `app-an/App.js`. Modelo ilustrativo: `app-an/modelo-rodizio-clientes.png`.
- Ligação no painel: Config > Site, campo "Head", com o código de `site/codigo-head-clientes-an.html`. Mudanças no cartão são feitas no arquivo, sem mexer no painel.
- Capa e peças de WhatsApp: `site/modelos/capa-clientes-whatsapp.py` e `site/modelos/peca-clientes-whatsapp.py`.
- Vídeo da campanha: `site/modelos/video-divulgue-sua-loja.html` e `.py`. Material em `campanha-divulgue-sua-loja` e `voz-campanha`.
- Palavra "Comente LOJA": já ligada.
- Painel 3W Control: login com código de verificação. O robô NÃO entra sozinho. Correções e exclusões só com login feito pelo Washington.

## Regras e decisões do Washington (com a data)
- 22/12: o rodízio só aceita perfil comercial público.
- 22/12: o rodízio é chamado pelo robô do AN a cada 15 minutos, para atualizar junto (pedido de atualização em tempo real).
- 22/12: a mensagem aos clientes foi aprovada. Capa e 9 peças foram entregues, e ele encaminha.
- 22/12, 15h10: o texto para os clientes fala em "nova tecnologia para divulgar você". Não falar em bônus nem em preço. O espaço já fazia parte do combinado com eles.
- 22/12, 17h56: campanha "Divulgue sua loja" NÃO publicada agora. Conversamos depois.
- 22/12: antes de publicar a campanha, precisa do aval de Galpão, Unimed e Skinão, e do print dos 10 milhões.
- 22/12: aviso por e-mail a cada clique no WhatsApp do Galpão. Ele disse "ok pode ser".
- 22/12: a mesma peça do rodízio vai depois para as linhas de ônibus (Hora Bus). O app já recebeu (registrado em 26/12).
- 22/12: artigos pagos são cobrados antes. Não se aceita sexo, drogas ou nada ilegal. Valores e regras estão no documento dele.
- 22/12: texto de venda soma ("seu público + o nosso"), nunca diz que o cliente não é visto. Destacar que é inédito em Araraquara.
- 22/12: cliente novo só entra depois de conferir a cidade no perfil.
- 22/12: Galpão: o perfil principal é @galpaoestofados. O grupo tem também @galpaoplanejados e @galpaomobilidade; ele escolhe.
- 26/12: no app AN, o WhatsApp só aparece para cliente que tem número cadastrado. O clique passa pelo worker.
- 17/12: o painel 3W Control não tem API. A 3W prometeu avisar quando a conexão MCP estiver pronta.

## Falta
- Campanha "Divulgue sua loja": decidir quando publicar. Antes, aval de Galpão, Unimed e Skinão, e print do painel com os 10 milhões de acessos.
- Venda "Divulgue seu Instagram": cadastro, Pix, boleto e cartão, confirmação que entra e sai sozinha do rodízio, relatório semanal e cobranças. Usar as ferramentas da Base de Clientes.
- Banner comercial entre as matérias e carrossel de divulgação do projeto.
- Artigos pagos: responder, cobrar antes (valores e regras no documento dele), publicar e agradecer. Discutir: publicidade precisa estar identificada.
- Campanhas 2027 com carrossel e vídeo prontos, com antecedência combinada com o Ricardo: volta às aulas, Carnaval (9/2), Consumidor (15/3), Mães (9/5), Namorados (12/6), Pais (8/8) e Black Friday (26/11).
- Rodízio nas linhas de ônibus (Hora Bus).

## Onde abrir mais (só o nome dos arquivos)
- araraquara/PENDENCIAS.md
- araraquara/clientes.json
- araraquara/clientes.py
- .github/workflows/an-clientes.yml
- aplicativo-africasplay/an/clientes.js
- app-an/App.js
- app-an/modelo-rodizio-clientes.png
- site/modelos/video-divulgue-sua-loja.html
- anuncios/estado/admob.json
- app-an/PLANO.md
