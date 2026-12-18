# Relatório do transporte público: do Araraquara News para o app Bus

Feito em 18/12/2026 a pedido do Washington. Decisão dele nesse dia: todo o transporte público sai do app Araraquara News
e vai para o app **Bus**, que já está publicado nas lojas e será "ressuscitado". A CTA (transporte público da cidade)
vai pôr praticamente tudo dentro do Bus. Este arquivo junta o que já foi feito, pensado e validado no Araraquara News,
mais a visão nova, para a aba própria do Bus.

## 1. O que JÁ ESTÁ FEITO e VALIDADO (no app Araraquara News, prévia app-araraquara.africasplay.workers.dev)

### Dados
- Horários OFICIAIS da NovoCard, lidos da página pública linhas_horarios.php (formulário POST linha=<id>): 36 linhas.
- Robô `.github/workflows/app-an-onibus-ler.yml` (toda segunda às 6h): baixa as páginas para `app-an/estado/novocard/`
  e o KML do mapa do Google de cada linha para `app-an/estado/novocard/kml/`.
- `app-an/servidor/montar_onibus.py` monta:
  - `public/onibus.json`: por linha, horários por dia (útil, sábado, domingo) e sentido, siglas (AI, DU, TCI...) e notas,
    itinerário com o nome das ruas, id do mapa do Google; marca `versao` e `mudou` quando a tabela muda;
  - `public/onibus-tracados.json`: traçado simplificado (~13 m) de 33 linhas e 78 pontos com nome; o app só baixa quando precisa.
- O servidor do app (Cloudflare Worker) entrega tudo em /api/home.

### Telas (aprovadas em 17/12: "ficou sim", básico fechado às 15h29)
- **Abertura:** passo "NOVIDADE — Ônibus com atualização em tempo real", com foto da cidade e celular desenhado com o
  ônibus. Atenção: a promessa "tempo real" só vale de verdade com o GPS da frota.
- **Monte seu app:** bloco "Meu ônibus — Horários da sua linha" (vem no padrão). Quem não escolhe ônibus não vê ônibus no rodapé.
- **Home:** cartão "Meu ônibus" que abre a linha favorita.
- **Aba Ônibus:** busca por linha, bairro ou RUA. Cartão de cada linha com a PRÓXIMA PARTIDA: horário grande,
  "De X para Y", "Depois:" e "faltam N min" à direita, mais a barra "Horários, ruas e trajeto".
  - Este cartão foi refeito depois que o Washington disse "não está intuitivo".
- **Página da linha:**
  - abas do dia (Hoje) e do sentido, com a próxima saída e "faltam";
  - "Por onde passa": bolinhas por rua que se preenchem pela PREVISÃO da tabela. A duração é estimada pela saída de volta (mediana entre 8 e 80 min);
  - grade de horários com siglas;
  - "Trajeto no mapa": Leaflet + OpenStreetMap, grátis e dentro do app. O caminho do sentido sai em vermelho, as variações em cinza, os pontos aparecem marcados, e há o botão Ampliar.
- **Linha favorita:** ao favoritar, abre a folha "Avisos da linha".
  - Mudança de horário: o servidor avisa quem favoritou.
  - Lembrete de partida: tocar no horário, escolher 5, 10, 15 ou 20 min antes. O próprio celular avisa toda semana, sem servidor.
  - "Meus lembretes" fica na página da linha.
- **Navegação:** voltar (pelo botão do app ou do celular) cai no mesmo lugar onde a pessoa estava.

### Testado e RETIRADO
- **"Perto de você" por localização:** saiu no mesmo dia. Washington: sem os pontos de ônibus "fica só mais um serviço".
  Volta quando a CTA passar os pontos com localização, e aí mostra o PONTO mais perto, não só a linha.
  A permissão de localização foi tirada do app.

### Regras validadas
- Sempre chamar de "previsão" enquanto não houver GPS da frota; nunca prometer horário exato.
- Pedir permissão só na hora certa e sempre com um cartão nosso antes ("Permitir" ou "Agora não"); a recusa não trava nada.
- Localização só para quem usa ônibus.

## 2. O que foi PENSADO e ainda não feito (ideias do Washington)
- Bolinhas por rua com o ônibus "andando" de verdade (hoje é pela tabela; com GPS vira real).
- Dentro do ônibus: o GPS do celular da pessoa mostra o trajeto e os minutos até o ponto.
- Passageiro informa "entrei neste ônibus". O cálculo tem de resistir a acidente, chuva e semáforo quebrado: dado de
  passageiro só vale se for recente e coerente, senão volta para a tabela.
- Painel para a coordenadora publicar avisos em tempo real.
- Descoberta: o site da NovoCard indica o app CittaMobi, que mostra ônibus no mapa em tempo real; ou seja, a frota
  já tem GPS.

## 3. A VISÃO NOVA do Bus (conversa do Washington com a CTA em 18/12/2026)
- **Público:** mais de 20 mil usuários por dia. A queixa principal é que o ônibus não chega na hora e ninguém avisa
  quando há problema no caminho (semáforo quebrado, acidente). Por isso as pessoas desistem do ônibus.
- **Concorrente:** o CittaMobi ("City Mobile"), que funciona com a lógica de escolher e favoritar a linha. O Bus terá
  outra lógica, pedida pela CTA e pelo Washington:
  - **DE ONDE ESTOU → PARA ONDE VOU:** o app mostra as opções com horário, minutos até o próximo, integração e quanto
    tempo de integração a pessoa ainda tem no passe;
  - **comprar a passagem:** pela página deles (link de compra pode sair do app).
- **Dados que a CTA tem e vai passar:**
  - todos os pontos mapeados com GPS (código de cada ponto);
  - todas as linhas, que agora terão número além do nome;
  - GPS da frota (pela empresa que coordena o GPS);
  - semáforos com geolocalização;
  - cadastro de idosos e estudantes.
- **Serviços dentro do Bus:**
  - horários e previsão;
  - semáforos quebrados;
  - avisos urgentes por linha;
  - informações para idosos e estudantes;
  - carteirinha de estudante (o estudante entra pelo Bus);
  - empresas e vale-transporte;
  - carteiras de trabalho.
- **Também terá:** cultura, esporte, cinema e o resto que construímos no Araraquara News. **Sem política:** não é
  jornal, é mobilidade urbana.
- **Administração para a CTA:** a coordenadora gerencia tudo num painel.
  - Acidente: o motorista é obrigado a tirar foto na hora e mandar, explicando o que houve.
  - Ela recebe, publica no app, e o app avisa quem usa aquela linha. Pode virar notícia no Araraquara News.
  - Relatórios depois.
  - O próprio motorista usa o app para receber as informações.

## 4. O que precisamos da CTA (para o Claude montar no GitHub e no Cloudflare)
Formato preferido: GTFS, o padrão mundial de transporte usado pelo Google Maps. Se não tiverem, servem planilha (Excel
ou CSV) ou acesso ao banco de dados ou a uma API.
1. **Pontos:** código, nome, rua, latitude e longitude.
2. **Linhas:** número, nome, sentidos e a sequência de pontos de cada sentido.
3. **Horários:** por linha, sentido e tipo de dia (útil, sábado, domingo, feriado).
4. **Traçado de cada linha:** o caminho no mapa.
5. **Regras de integração:** quais linhas integram, em quanto tempo e quantas vezes.
6. **GPS da frota, ao vivo:** acesso à API ou ao feed da empresa do GPS, com número do carro, linha, latitude,
   longitude e hora, a cada 15 a 30 segundos. Contato técnico dessa empresa.
7. **Semáforos:** código, local (latitude e longitude) e como recebem o aviso de "quebrado" (sistema ou planilha).
8. **Compra da passagem e recarga:** o link de cada página (vale o link de compra saindo do app).
9. **Idosos, estudantes e carteirinhas:** ver o cuidado abaixo antes de receber qualquer cadastro.

## 5. CUIDADO IMPORTANTE (decidir antes de receber cadastro de pessoas)
- O repositório do GitHub (automacao-africas) é PÚBLICO. Cadastro de idosos e estudantes é dado pessoal (Lei Geral de
  Proteção de Dados) e NUNCA pode ir para o GitHub nem para arquivo público.
- Precisa de um banco de dados privado (ex.: banco do Cloudflare com acesso restrito), contrato ou termo com a CTA
  dizendo quem responde pelos dados, consentimento no cadastro e login para estudante e idoso.
- Carteirinha de estudante e passe ligam com o sistema de bilhetagem (NovoCard): precisa do contato técnico deles.

## 6. Por onde começar no Bus (proposta, fase a fase)
1. Achar o app Bus nas lojas pela API (as lojas da Apple e do Google já estão conectadas) e fazer a ficha nova sem
   trocar o identificador.
2. Criar a "roupa" Bus no mesmo código do app (como o Araraquara News), aproveitando a abertura, a Home por blocos, as
   matérias, a navegação, os avisos e as telas de ônibus que já existem.
3. Com os dados da CTA: rota "de onde estou para onde vou" com integração, depois o GPS ao vivo, depois os semáforos e
   o painel da coordenadora com o fluxo do acidente.
4. Cadastros (idosos, estudantes, carteirinha) só depois de resolver o item 5.

Arquivos de referência: app-an/PLANO.md (fases 4 e 5), app-an/RECEITA-DOS-APPS.md, app-an/servidor/montar_onibus.py,
app-an/App.js (funções Onibus, PaginaLinha, MapaLinha), .github/workflows/app-an-onibus-ler.yml.

## 7. A fala do Washington em 18/12/2026, na íntegra (para nada se perder)
> Eu quero que você faça um relatório cirúrgico e completo dos ônibus. Tudo que nós implementamos, tudo que nós pensamos, tudo que já validamos, para que eu coloque numa outra aba, porque nós vamos separar toda essa questão do transporte público. Nós vamos, ao invés de colocar no app Araraquara News, nós vamos colocar no outro app que já está lá na loja também. Você tem acesso a tudo, não precisa validar, que chama Bus. Nós vamos ressuscitá-lo. Conversei agora na CTA, praticamente todo o transporte público da cidade vai para dentro do Bus. Semáforos, horário de ônibus, informações para os idosos, para os estudantes, carteirinhas, para as empresas, as carteiras de trabalho. Tudo eles vão ter acesso pelo Bus. Hoje tem mais de 20 mil usuários dia e a reclamação deles é que as pessoas reclamam que o ônibus não chega na hora. Por quê? Eles chamam CTA, que é o transporte público da cidade. Eles não informam quando tem um problema no caminho, um semáforo quebrado, não informa nada. Um ônibus que sofreu um acidente. Então as pessoas demoram para chegar ao ônibus e não usam. Existe já um app que usa na cidade, que é o City alguma coisa, City Mobile, que é uma porcaria, que a lógica é que a pessoa escolhe a linha, favorita a linha e usa. Eles querem que a gente use outra lógica que eu também quero, que a pessoa informe para onde vai, né? Da onde ela está, informe para onde vai. E aí o nosso app vai dar as opções de horários, com minutos, próximo, integração, quanto tempo ela tem de integração que ela pode usar no passe de ônibus, vai poder comprar a passagem em cada página deles. É uma outra lógica para atender a população e eu acho que isso vai aumentar as pessoas seguindo. Eles têm tudo em banco de dados, todos os pontos mapeados até com GPS, tem todas as linhas e vão ser além de ter um nome, agora vão ter números, isso eles passam tudo para nós. E eles também têm acesso aos dados do GPS, da empresa que coordena o GPS. Só precisa saber como você precisa, para que você implemente no GitHub todas essas informações, para a gente gerar um maior aplicativo de informação de transporte público, quase que do Brasil. Vai ter cultura, esporte, cinema, tudo que a gente pensou ali vai ter também, só não vai ter política, não é um jornal, é uma mobilidade urbana. Vai ter informações urgentes, vai ter informações de semáforo quebrado, tudo isso ela tem em banco de dados, todos em GPS. Em GPS não vão geolocalização, com aquele código, né, já mapeado, registrado de cada ponto e também de cada semáforo. Então tem o cadastro de todos os idosos, vai passar tudo para a gente, todos os estudantes. Então os estudantes vão ter que entrar ali para pegar a carteirinha de estudante, tudo no Bus. E depois vai ter que ter um administrativo para ela, onde ela gerencia tudo isso. Quando tem um acidente, tudo isso depois ela vai fazer um relatório de passo, tá? Quando tem um acidente, o motorista lá do ônibus na hora é obrigado a tirar foto e mandar para ela explicar qual que foi o acidente. E aí ela recebe e vai colocar tudo isso para a gente, pode virar notícia no Araraquara News, e vira uma informação para dentro do aplicativo que a gente avisa quem é daquela linha que está tendo esse problema. Até o próprio motorista vai usar o aplicativo para ter essas informações. Nós vamos revolucionar tudo isso nesse aplicativo Bus, tá? E muito mais coisa que vai vir, mas isso já é para você entender.

## 8. Ordem combinada para a aba do Bus
Primeiro DISCUTIR O CONCEITO com o Washington (a fala acima é o ponto de partida e ele ainda vai trazer mais coisas).
Nada é construído antes de o conceito ser discutido e aprovado.

## 9. Decisões do Washington na aba do Bus (18/12/2026)
Atenção: este repositório é público. O nome e o papel da pessoa de contato na CTA ficam fora daqui (combinado "em off").
Aqui ela aparece só como "contato da CTA".

### 9.1 Marca e dono
- O nome do app é **Hora Bus** (Washington vai confirmar o nome exato na loja). Dono: WL Andrade, mesma conta das lojas
  onde estão Araraquara News, Áfricas Play e Acontece. Continua assim.
- Não é acordo com a CTA: é parceria com o contato da CTA. Sem logo da CTA por enquanto (talvez lá na frente).
- Ganho: cliques e espaços publicitários; no começo, foco no AdMob.

### 9.2 Horários: quem atualiza
- Depois da parceria, nada de ler site de horários todo dia ou toda semana. O contato da CTA, que é quem muda os
  horários, entra num admin criado pelo Claude e atualiza ali (linhas, nomes, horários). Ela tem outro banco de dados
  com as linhas, os nomes e os horários; quando atualizar lá, atualiza também no admin do Hora Bus.
- O contato da CTA também é o contato técnico do projeto.

### 9.3 GPS da frota
- O GPS NÃO é do CittaMobi: é da NovoCard, cuja dona é a empresa Paraty. O contato da CTA consegue pedir o acesso
  técnico. Provavelmente do mesmo jeito que é fornecido ao CittaMobi, será fornecido ao Hora Bus.
- Pedido do Washington: estudar como um app de transporte público recebe esses acessos.

### 9.4 Araraquara News
- Quando o Hora Bus estiver no ar, o ônibus SAI do Araraquara News.
- No Araraquara News ficam só os alertas e as matérias que o sistema do Hora Bus gerar (semáforo quebrado, horário que
  mudou, acidente), ligados ao nosso banco de dados. Exemplo: o motorista manda a foto do acidente, o contato da CTA
  registra, e daí sai a matéria e o alerta para a cidade.

### 9.5 Dados pessoais: NÃO teremos nenhum
- Corrige a seção 5: não haverá banco de dados de pessoas. Estudante, idoso e pessoa com deficiência tocam num botão e
  vão para a página da Prefeitura, onde fazem o cadastro. O Hora Bus não guarda dado pessoal nenhum.
- Os únicos dados do Hora Bus: pontos de ônibus com localização, nomes das ruas, linhas, horários, traçados, semáforos
  e avisos.

### 9.6 Motorista
- Um motorista por ônibus. A parte do motorista fica para depois, quando for oferecida.

### 9.7 O app nas lojas (fase 1, 18/12/2026)
- Apple: "HoraBus", id 1157490807, identificador br.com.fabricadeaplicativos.app845709 (feito na Fábrica de Aplicativos),
  na conta WL Andrade. A descrição atual já fala do "HORABUS INFORMA" (ônibus extras, acidentes, mudanças de itinerário)
  e de notícias de Araraquara.
- Google Play: "HoraBus", pacote br.com.app.gpu845709.gpu146be644af879e7c2d30bdf4151f4ef6, na conta WL Andrade, versão
  748.0 em produção. Assinatura pelo Google (Play App Signing): dá para mandar versões novas com a nossa chave de envio.
  Ficha antiga: e-mail horabus1@gmail.com e site facebook.com/horabusararaquara.
- Fase 1 concluída: o app existe nas duas lojas e pode ser atualizado pelos robôs.
