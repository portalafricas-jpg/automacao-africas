# Ajustes 30 de dezembro: Áfricas (site, redes e vídeos)
Relatório de passagem escrito em 30/12/2026, 10h45. Uma etapa por vez: terminar, Washington validar, seguir.

## O que já está pronto (não refazer)
- **Tragédia:** atleta de qualquer time, artista ou pessoa pública negra, ou família, entra como urgente.
- **Samba e demais gêneros pretos** entram sem precisar de recorte racial no texto.
- **Balanço e relatório** valem depois da data; agenda velha, não. Em musa de Carnaval, o destaque é das mulheres negras.
- **Foto sem crédito** da própria matéria é aceita ("Reprodução/nome do site"). Foto que parece feita por IA é recusada.
- **Biblioteca de pessoas** guarda e confere fotos sozinha: 212 nomes, 183 fotos conferidas.
- **Revisão das recusadas:** a cada duas horas, das 6h às 22h, nos dois sites.
- **Matérias de 29/12:** 16 das 17 recuperadas foram enviadas ao site.
- **Gravação dos robôs:** corrigida para não perder a rodada quando dois gravam ao mesmo tempo.

## O que fazer, nesta ordem
### 1. Regra do feed do Instagram e do Facebook (aguarda o sim do Washington)
- Hoje vale a "linha equilibrada" (10/12, teste de duas semanas que devia ter sido avaliado em 24/12 e não foi): `estado/regra-conteudo.json`, `COTAS_PILAR` e `pilar_de` em `redes.py`.
- Ela não barra "notícia de outro site". Barra **agenda** e **notícia dura**. Desde 23/12, deixou fora do feed 90 de 159 matérias do robô.
- Proposta: (a) África, diáspora, racismo e política que atinge a população negra entram; (b) samba e música preta entram em lançamento, homenagem e marco de carreira; (c) só a agenda simples, de data e local, fica nos stories; (d) as mais importantes na frente.
- Decidir junto o volume: hoje são até 14 por dia, com cota de 2 a 4 por assunto, e na prática saem de 4 a 10. O Washington quer mais volume, com critério.
- A da Somália foi posta à frente pela lista `estado/redes-feed-ja.json` (títulos que ele manda para o feed). Conferir se saiu.

### 2. Aproveitar o conteúdo que já está no site
- A fila de stories tem 54 peças, e há matéria forte que nunca foi ao feed: Andreia de Jesus, Cuba, Drogba, Fundo de Quintal, Zezé Motta.
- Escolher com ele as melhores e recuperar em lote. Artista famoso tem de aparecer.

### 3. Crescimento do Instagram
- Queixa dele: de 2 a 8 seguidores novos por dia, sem constância, perto dos 4 mil há um mês.
- Verificar pela API da Meta se dá para ler alcance, salvamentos e compartilhamentos por post, e avaliar 90 dias (só leitura).
- Comparar com páginas do nicho: Notícia Preta, Africanize, Afro TV, Cultura Preta e Poder Preto. Parte já foi vista na conversa "Crescimento do Instagram do Áfricas".
- Entregar propostas de profissional de redes, com base em dado, sem repetir o que ele já disse.

### 4. Ferramenta Social Media Skills (já instalada na conta)
- São instruções de estratégia, roteiro, legenda, gancho e análise. Não se conecta ao Instagram nem publica: quem publica é o nosso robô.
- Usar de verdade em: roteiro de Reels, gancho, legenda, auditoria e estratégia de Instagram. Não usar o serviço de agendamento que ela cita.

### 5. Vídeos
- Em andamento em outra conversa: prévia do Fundo de Quintal, 50 anos. Roteiro aprovado, foto do grupo confirmada por ele, arquivo separado autorizado, sem mexer no robô diário e sem publicar. Conferir onde parou antes de refazer.
- Meta: um Reels por dia a partir de matéria (proposta, ainda sem o sim).
- Já temos: narração grátis (`narracao.py`), HyperFrames, Radar, Short de matéria única e a proposta do estilo Vox. Ver `temas/videos-youtube.md`.
- Procurar outras ferramentas de vídeo: grátis primeiro, com qualidade, que rodem no GitHub ou no próprio Claude. Trazer poucas, com exemplo visual, para ele escolher.

### 6. Site e entrada de conteúdo
- A revisão das 10h devolveu à fila agenda sem recorte claro (São Silvestre, Show da Virada, Réveillon do Sauípe). Afinar para trazer só o que tem força.
- 189 fotos da biblioteca ainda não foram aprovadas. Ver quais são de grupo e quais só têm falta do nome.
- Fontes: iG Gente Carnaval já entrou hoje. Faltam Jornal do Rap e Lista Preta.

## Perguntas em aberto para ele
1. A nova regra do feed pode valer?
2. Quantos posts por dia no feed?
3. Um Reels por dia: começa quando?

## Regras de trabalho
Resultado, não narração. Português simples. Ele autoriza e o Claude faz. Peça visual tem prévia antes de publicar. Robô ou API antes do navegador. Nada pago sem o sim dele. Conferir foto e nome. Este repositório é público: nada de dado pessoal.
