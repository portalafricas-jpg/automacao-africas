// "Roupa" do app. Para o Áfricas Play, troca-se só este arquivo.
export const MARCA = {
  nome: 'Araraquara News',
  logo: require('./assets/logo-branco.png'),
  logoProporcao: 943 / 302,
  site: 'https://www.araraquaranews.com.br',
  api: 'https://app-araraquara.africasplay.workers.dev/api',
  cor: '#FF0000',
  corEscura: '#B00000',
  fotosAbertura: { boasVindas: require('./assets/abertura/boas-vindas.jpg'), onibus: require('./assets/abertura/onibus.jpg'), urgente: require('./assets/abertura/urgente.jpg'), avisos: require('./assets/abertura/avisos.jpg'), aoVivo: require('./assets/abertura/ferroviaria.jpg'), agenda: require('./assets/abertura/agenda.jpg') },
  // Passos extras da abertura (só nesta roupa), antes do "Monte sua Home".
  passosExtras: [
    { cartao: 'aoVivo', foto: 'aoVivo', selo: 'EXCLUSIVO', time: 'Ferroviária', narrador: 'Equipe De Bate e Pronto', titulo: 'Jogos da Ferroviária ao vivo',
      texto: 'Com a **equipe De Bate e Pronto**.',
      vantagens: ['Transmissão **ao vivo** dentro do app', 'Jogos completos para **rever quando quiser**', 'Todas as notícias da **Ferroviária**', '**Cobertura completa** do esporte local'] },
    { cartao: 'agenda', foto: 'agenda', selo: 'AGENDA CULTURAL', titulo: 'O que fazer em Araraquara',
      texto: '**Shows**, **teatro**, **cinema** e **feiras**. Muita coisa **de graça**.',
      vantagens: ['Programação de **hoje**, da **semana** e do **fim de semana**', '**Filmes em cartaz** com trailer e horários', 'Tudo num só lugar, **atualizado o tempo todo**'] },
  ],
  slogan: 'Araraquara na palma da mão',
  cidade: { lat: -21.79, lon: -48.18 },
  categorias: [
    { id: 'cidade', nome: 'Cidade', inclui: 'Cotidiano · Saúde · Educação · Meio ambiente · Pet', icone: 'business-outline', atalho: { nome: 'Cidade', icone: 'business-outline' }, filtros: [['Saúde', 'sa[úu]de|upa|hospital|vacina'], ['Educação', 'escola|educa|ensino|aluno'], ['Trânsito', 'tr[âa]nsito|[ôo]nibus|rua|avenida|obra']], chaves: ['cidade', 'cotidiano', 'saude', 'saúde', 'educacao', 'educação', 'meio ambiente', 'meio-ambiente', 'pet', 'falecimento', 'tempo', 'geral'] },
    { id: 'politica', nome: 'Política', inclui: 'Política · Seus políticos', icone: 'library-outline', atalho: { nome: 'Política', icone: 'library-outline' }, filtros: [['Prefeitura', 'prefeit'], ['Câmara', 'c[âa]mara|vereador']], chaves: ['politica', 'política'] },
    { id: 'policial', nome: 'Policial', inclui: 'Ocorrências e segurança', icone: 'shield-outline', atalho: { nome: 'Policial', icone: 'shield-outline' }, filtros: [], chaves: ['policial', 'policia', 'polícia', 'seguranca', 'segurança'] },
    { id: 'esporte', nome: 'Esporte', inclui: 'Esporte local · Jogos ao vivo', icone: 'football-outline', atalho: { nome: 'Esporte', icone: 'football-outline' }, filtros: [['Ferroviária', 'ferrovi[áa]ria|afe\\b'], ['Guerreiras Grenás', 'guerreiras|gren[áa]s|feminin'], ['Basquete', 'basquete'], ['Futebol paulista', 'corinthians|palmeiras|s[ãa]o paulo|santos']], chaves: ['esporte', 'esportes', 'futebol', 'ferroviaria', 'ferroviária'] },
    { id: 'cultura', nome: 'Cultura', inclui: 'Cultura · Agenda · Filmes', icone: 'color-palette-outline', atalho: { nome: 'Agenda', icone: 'ticket-outline' }, filtros: [['Cinema', 'cinema|filme|moviecom|trailer'], ['Teatro', 'teatro|espet[áa]culo|pe[çc]a'], ['Música', 'show|m[úu]sica|samba|choro|banda|cantor'], ['Eventos', 'festival|feira|exposi|evento|oficina']], chaves: ['cultura', 'agenda', 'cinema', 'lazer'] },
    { id: 'regiao', nome: 'Região', inclui: 'Matão · São Carlos · Américo · Ibaté', icone: 'location-outline', atalho: { nome: 'Região', icone: 'location-outline' }, filtros: [['Matão', 'mat[ãa]o'], ['Américo Brasiliense', 'am[ée]rico'], ['São Carlos', 's[ãa]o carlos'], ['Ibaté', 'ibat[ée]']], chaves: ['regiao', 'região'] },
    { id: 'emprego', nome: 'Emprego', inclui: 'Vagas e oportunidades', icone: 'briefcase-outline', atalho: { nome: 'Emprego', icone: 'briefcase-outline' }, filtros: [['Vagas', 'vaga|contrat'], ['Concursos', 'concurso|processo seletivo'], ['Cursos', 'curso|capacita|inscri']], chaves: ['emprego', 'empregos', 'vagas'] },
    { id: 'brasil', nome: 'Brasil e Mundo', inclui: 'Brasil · Mundo · Economia · Tecnologia', icone: 'globe-outline', atalho: { nome: 'Brasil', icone: 'globe-outline' }, filtros: [['Economia', 'econom|infla|juros|d[óo]lar|pre[çc]o'], ['Tecnologia', 'tecnolog|intelig[êe]ncia artificial|\\bia\\b|internet'], ['Mundo', 'mundo|internacional|eua|europa']], chaves: ['brasil', 'mundo', 'economia', 'tecnologia', 'internacional'] },
  ],
  blocosExtras: [
    { id: 'onibus', nome: 'Meu ônibus', inclui: 'Horários da sua linha', icone: 'bus-outline' },
    { id: 'ultimas', nome: 'Últimas postagens', inclui: 'As 10 mais recentes, no fim da Home', icone: 'time-outline' },
  ],
  // AdMob (conta pub-2229583566247590): app Android do Araraquara News e seus blocos. O iOS ainda falta cadastrar.
  admob: { appAndroid: 'ca-app-pub-2229583566247590~7482527481', banner: 'ca-app-pub-2229583566247590/8913306455', telaCheia: 'ca-app-pub-2229583566247590/1041667248' },
  blocosPadrao: ['onibus', 'cidade', 'esporte', 'cultura'],
  // Fileira de políticos no bloco de Política. MODELO: as fotos reais entram quando estiverem na pasta do Drive.
  // "busca" é como o nome aparece nas matérias; sem foto, a bolinha mostra as iniciais.
  politicos: [
    { nome: 'Edinho Silva', curto: 'Edinho', cargo: 'Deputado', busca: 'edinho' },
    { nome: 'Tainara', curto: 'Tainara', cargo: 'Deputada', busca: 'tainara' },
    { nome: 'Vereador', curto: 'Vereador', cargo: 'Vereador', busca: '', modelo: true },
    { nome: 'Vereadora', curto: 'Vereadora', cargo: 'Vereadora', busca: '', modelo: true },
    { nome: 'Vereador', curto: 'Vereador', cargo: 'Vereador', busca: '', modelo: true },
  ],
  canalJogos: 'De Bate e Pronto',
};
