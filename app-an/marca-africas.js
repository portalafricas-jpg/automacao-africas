// Roupa do Áfricas Play: cópia da roupa do Araraquara News com os valores do Áfricas.
// Pendências marcadas com TODO (api do Áfricas, logo, fotos). Não usada enquanto o build não escolher esta roupa.
export const MARCA = {
  nome: 'Áfricas Play',
  // fotos dos autores (as mesmas do site do Araraquara News)
  autores: {
    'Washington Andrade': require('./assets/autores/washington.jpg'),
    'Thays Andrade': 'https://www.araraquaranews.com.br/uploads/images/cache/thays-dos-santos-araraquara-araraquara-2656a-720-2e371a29.webp',
    'Larissa Mariano': 'https://www.araraquaranews.com.br/uploads/images/cache/larissa-mariano-mariano-851d3-720-e31d850a.webp',
    'Maria José Trintin Andrade': 'https://www.araraquaranews.com.br/uploads/images/cache/maria-jose-trintin-andrade-720-26e5acdf.webp',
    'Maria J. T. Andrade': 'https://www.araraquaranews.com.br/uploads/images/cache/maria-jose-trintin-andrade-720-26e5acdf.webp',
    'Ricardo Martins': 'https://www.araraquaranews.com.br/uploads/images/cache/ricardo-martins-martins-6f725-720-cb8fe418.webp',
  },
  logo: require('./assets/logo-branco.png'),
  logoProporcao: 943 / 302,
  site: 'https://www.africas.com.br',
  contato: { email: 'contato@araraquaranews.com.br', telefone: '(16) 99790-7987', whatsapp: 'https://wa.me/5516997907987', pagina: 'https://www.araraquaranews.com.br/contato', sobre: 'https://www.araraquaranews.com.br/sobre', termos: 'https://www.araraquaranews.com.br/termos-de-uso-e-privacidade' },
  api: 'TODO_API_AFRICAS', // worker próprio do Áfricas (ainda não criado)
  cor: '#ffcc00', // amarelo do final dos vídeos (ffcc00)
  corEscura: '#B38F00',
  fotosAbertura: { boasVindas: require('./assets/abertura/boas-vindas.jpg'), onibus: require('./assets/abertura/onibus.jpg'), urgente: require('./assets/abertura/urgente.jpg'), avisos: require('./assets/abertura/avisos.jpg'), aoVivo: require('./assets/abertura/ferroviaria.jpg'), agenda: require('./assets/abertura/agenda.jpg') },
  // Passos extras da abertura do Áfricas (no lugar dos passos do Araraquara News).
  // TODO: fotos reais (Washington manda na segunda); o texto da Grande Travessia é o que o Washington passou.
  passosExtras: [
    { cartao: null, foto: 'boasVindas', selo: 'GRANDE TRAVESSIA', titulo: 'Participe da Grande Travessia',
      texto: '**2.000 pessoas negras**, de graça, de navio para **Luanda, Angola**.',
      vantagens: ['Cadastro **pelo app**', 'Acompanhe **cada etapa** da travessia'] },
    { cartao: null, foto: 'agenda', selo: 'CALENDÁRIO AFRO', titulo: 'Calendário Afro',
      texto: 'Uma **data**, um **herói negro**, todo dia.',
      vantagens: ['Datas do **movimento negro**', 'Heróis negros **narrados**'] },
    { cartao: null, foto: 'avisos', selo: 'AGENDA E PODCASTS', titulo: 'Agenda, podcasts e colunistas',
      texto: '**Eventos**, **podcasts** e **colunistas** do Áfricas Play.',
      vantagens: ['Agenda de **cultura negra**', 'Podcasts e **colunistas**'] },
  ],
  slogan: 'Araraquara na palma da mão',
  cidade: { lat: -21.79, lon: -48.18 },
  categorias: [
    { id: 'cidade', nome: 'Cotidiano', inclui: 'Cotidiano · Saúde · Educação · Meio ambiente · Pet', icone: 'business-outline', atalho: { nome: 'Cotidiano', icone: 'business-outline' }, filtros: [['Saúde', 'sa[úu]de|upa|hospital|vacina'], ['Educação', 'escola|educa|ensino|aluno'], ['Trânsito', 'tr[âa]nsito|[ôo]nibus|rua|avenida|obra']], chaves: ['cidade', 'cotidiano', 'saude', 'saúde', 'educacao', 'educação', 'meio ambiente', 'meio-ambiente', 'pet', 'falecimento', 'tempo', 'geral'] },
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
  blocosPadrao: ['cidade', 'cultura'],
  // Fileira de políticos no bloco de Política. MODELO: as fotos reais entram quando estiverem na pasta do Drive.
  // "busca" é como o nome aparece nas matérias; sem foto, a bolinha mostra as iniciais.
  politicos: [
    { nome: 'Edinho Silva', curto: 'Edinho', cargo: 'Deputado', busca: 'edinho', foto: require('./assets/politicos/edinho-silva.jpg') },
    { nome: 'Tainara', curto: 'Tainara', cargo: 'Deputada', busca: 'tainara', foto: require('./assets/politicos/tainara.jpg') },
    // Vereadores de Araraquara: fotos da pasta do Drive do Washington (nome do arquivo = nome do vereador).
    { nome: 'Alcindo Sabino', curto: 'Alcindo', cargo: 'Vereador', busca: 'alcindo', foto: require('./assets/politicos/alcindo-sabino.jpg') },
    { nome: 'Aluisio Boi', curto: 'Aluisio', cargo: 'Vereador', busca: 'aluisio boi', foto: require('./assets/politicos/aluisio-boi.jpg') },
    { nome: 'Balda', curto: 'Balda', cargo: 'Vereador', busca: 'balda', foto: require('./assets/politicos/balda.jpg') },
    { nome: 'Coronel Prado', curto: 'Cel. Prado', cargo: 'Vereador', busca: 'coronel prado', foto: require('./assets/politicos/coronel-prado.jpg') },
    { nome: 'Cristiano da Silva', curto: 'Cristiano', cargo: 'Vereador', busca: 'cristiano da silva', foto: require('./assets/politicos/cristiano-da-silva.jpg') },
    { nome: 'Dr. Lelo', curto: 'Dr. Lelo', cargo: 'Vereador', busca: 'lelo', foto: require('./assets/politicos/dr-lelo.jpg') },
    { nome: 'Enfermeiro Delmiran', curto: 'Delmiran', cargo: 'Vereador', busca: 'delmiran', foto: require('./assets/politicos/enfermeiro-delmiran.jpg') },
    { nome: 'Fabi Virgílio', curto: 'Fabi', cargo: 'Vereadora', busca: 'fabi virg', foto: require('./assets/politicos/fabi-virgilio.jpg') },
    { nome: 'Filipa Brunelli', curto: 'Filipa', cargo: 'Vereadora', busca: 'filipa', foto: require('./assets/politicos/filipa-brunelli.jpg') },
    { nome: 'Geani Trevisól', curto: 'Geani', cargo: 'Vereadora', busca: 'geani', foto: require('./assets/politicos/geani-trevisol.jpg') },
    { nome: 'Guilherme Bianco', curto: 'Guilherme', cargo: 'Vereador', busca: 'guilherme bianco', foto: require('./assets/politicos/guilherme-bianco.jpg') },
    { nome: 'João Clemente', curto: 'João', cargo: 'Vereador', busca: 'joão clemente', foto: require('./assets/politicos/joao-clemente.jpg') },
    { nome: 'Marcelinho', curto: 'Marcelinho', cargo: 'Vereador', busca: 'marcelinho', foto: require('./assets/politicos/marcelinho.jpg') },
    { nome: 'Marcão da Saúde', curto: 'Marcão', cargo: 'Vereador', busca: 'marcão da saúde', foto: require('./assets/politicos/marcao-da-saude.jpg') },
    { nome: 'Maria Paula', curto: 'Maria Paula', cargo: 'Vereadora', busca: 'maria paula', foto: require('./assets/politicos/maria-paula.jpg') },
    { nome: 'Michel Kary', curto: 'Michel', cargo: 'Vereador', busca: 'michel kary', foto: require('./assets/politicos/michel-kary.jpg') },
    { nome: 'Paulo Landim', curto: 'Landim', cargo: 'Vereador', busca: 'landim', foto: require('./assets/politicos/paulo-landim.jpg') },
    { nome: 'Rafael de Angeli', curto: 'Rafael', cargo: 'Vereador', busca: 'rafael de angeli', foto: require('./assets/politicos/rafael-de-angeli.jpg') },
  ],
  canalJogos: 'Áfricas Play',
};
