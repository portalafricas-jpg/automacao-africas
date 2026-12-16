# App Araraquara News — plano por fases

Regra do Washington: uma fase por vez; validar, fechar e não voltar para ajustar.
Prévia: https://app-araraquara.africasplay.workers.dev (com ?abertura mostra a abertura de novo).
Código: app-an/ (Expo). Servidor de dados: app-an/servidor/worker.js. Publicação da prévia: .github/workflows/app-an-previa.yml.

1. Abertura (onboarding) — FECHADA em 16/12/2026. 4 passos: boas-vindas (foto aérea da Matriz), "Horário na palma da mão" (foto do terminal + celular desenhado), "O que importa, primeiro" (Fonte Luminosa), Monte sua Home -> "Entrar no app". Sem pedido de permissão na abertura.
2. Home — em andamento.
3. Matérias.
4. Ônibus (dados reais da NovoCard). Ideias do Washington para esta fase:
   - itinerário com bolinhas por rua que se preenchem conforme o horário (previsão pela tabela);
   - dentro do ônibus, o GPS do próprio celular mostra o trajeto e os minutos até o ponto (sem GPS na frota; mapa de ruas gratuito, ex.: OpenStreetMap);
   - passageiros informam que entraram no ônibus; cálculo tem de resistir a acidente, chuva e semáforo quebrado (dado de passageiro só vale se recente e coerente; senão volta para a tabela);
   - sempre chamar de "previsão", nunca prometer tempo real exato.
5. Permissões no momento certo: localização ao abrir o Ônibus; aviso ao favoritar uma linha; quem não escolheu ônibus recebe o convite de avisos de notícias depois de alguns minutos de uso.
6. Demais: vídeos, favoritos, lojas (imagens e textos), teste interno, publicação.
