# App Araraquara News — plano por fases

Regra do Washington: uma fase por vez; validar, fechar e não voltar para ajustar.
Prévia: https://app-araraquara.africasplay.workers.dev (com ?abertura mostra a abertura de novo).
Código: app-an/ (Expo). Servidor de dados: app-an/servidor/worker.js. Publicação da prévia: .github/workflows/app-an-previa.yml.

1. Abertura (onboarding) — FECHADA em 16/12/2026. Passos: boas-vindas (foto aérea da Matriz), "Horário na palma da mão" (foto do terminal + celular desenhado), "O que importa, primeiro" (Fonte Luminosa), e, a pedido do Washington em 16/12 à noite, dois passos extras (marca.js > passosExtras): EXCLUSIVO "Jogos da Ferroviária ao vivo" com narração de Diego Souza (Arena da Fonte à noite, biblioteca do Drive) e AGENDA CULTURAL "O que fazer em Araraquara" (Casa da Cultura, biblioteca do Drive); por fim Monte sua Home -> "Entrar no app". Sem pedido de permissão na abertura.
2. Home — em andamento. Feito em 16/12: manchetes com foto primeiro (sem foto vira cartão da marca) e ponta do próximo cartão; abas filtram a lista inteira do assunto; seções em formatos que se alternam (destaque, carrossel, grade) e assuntos não escolhidos em carrossel menor; faixa de Vídeos (vídeos do YouTube que estão dentro das matérias + vídeo do dia); carrossel do Instagram @araraquara_news rodando sozinho (API da Meta; chave META_USER_TOKEN copiada pelo robô para o cofre do Cloudflare como META_TOKEN); lugar do Podcast (aparece quando houver fonte em conteudo.json > podcast); puxar para atualizar e "Atualizado há"; publicidade em faixa 320 x 100.
   Pendente: fonte do podcast e canal do YouTube do Araraquara News (o "vídeo do dia" atual é do canal De Bate e Pronto).
3. Matérias. Pedidos do Washington (16/12): tirar o botão "Compartilhe esta matéria" fixo no rodapé (compartilhar como nos apps de notícia, ícone no topo); intertítulos H2/H3 em negrito como no site; links do texto funcionando; vídeos dentro da matéria tocando no próprio texto.
4. Ônibus (dados reais da NovoCard). Ideias do Washington para esta fase:
   - itinerário com bolinhas por rua que se preenchem conforme o horário (previsão pela tabela);
   - dentro do ônibus, o GPS do próprio celular mostra o trajeto e os minutos até o ponto (sem GPS na frota; mapa de ruas gratuito, ex.: OpenStreetMap);
   - passageiros informam que entraram no ônibus; cálculo tem de resistir a acidente, chuva e semáforo quebrado (dado de passageiro só vale se recente e coerente; senão volta para a tabela);
   - sempre chamar de "previsão", nunca prometer tempo real exato.
5. Permissões no momento certo: localização ao abrir o Ônibus; aviso ao favoritar uma linha; quem não escolheu ônibus recebe o convite de avisos de notícias depois de alguns minutos de uso.
6. Demais: vídeos, favoritos, lojas (imagens e textos), teste interno, publicação.
