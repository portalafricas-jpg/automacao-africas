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
    { id: 'cidade', nome: 'Cidade', icone: 'business-outline', atalho: { nome: 'Cidade', icone: 'business-outline' }, filtros: [['Saúde', 'sa[úu]de|upa|hospital|vacina'], ['Educação', 'escola|educa|ensino|aluno'], ['Emprego', 'emprego|vaga|trabalh'], ['Trânsito', 'tr[âa]nsito|[ôo]nibus|rua|avenida|obra']], chaves: ['cidade', 'cotidiano', 'saude', 'saúde', 'educacao', 'educação', 'emprego', 'tempo', 'brasil', 'mundo', 'geral'] },
    { id: 'politica', nome: 'Política', icone: 'library-outline', atalho: { nome: 'Política', icone: 'library-outline' }, filtros: [['Prefeitura', 'prefeit'], ['Câmara', 'c[âa]mara|vereador']], chaves: ['politica', 'política'] },
    { id: 'policial', nome: 'Policial', icone: 'shield-outline', atalho: { nome: 'Policial', icone: 'shield-outline' }, filtros: [], chaves: ['policial', 'policia', 'polícia', 'seguranca', 'segurança'] },
    { id: 'esporte', nome: 'Esporte', icone: 'football-outline', atalho: { nome: 'Esporte', icone: 'football-outline' }, filtros: [['Ferroviária', 'ferrovi[áa]ria|afe\\b'], ['Guerreiras Grenás', 'guerreiras|gren[áa]s|feminin'], ['Basquete', 'basquete'], ['Futebol paulista', 'corinthians|palmeiras|s[ãa]o paulo|santos']], chaves: ['esporte', 'esportes', 'ferroviaria', 'ferroviária'] },
    { id: 'cultura', nome: 'Cultura', icone: 'color-palette-outline', atalho: { nome: 'Agenda', icone: 'ticket-outline' }, filtros: [['Cinema', 'cinema|filme|moviecom|trailer'], ['Teatro', 'teatro|espet[áa]culo|pe[çc]a'], ['Música', 'show|m[úu]sica|samba|choro|banda|cantor'], ['Eventos', 'festival|feira|exposi|evento|oficina']], chaves: ['cultura', 'agenda', 'cinema', 'lazer'] },
    { id: 'regiao', nome: 'Região', icone: 'location-outline', atalho: { nome: 'Região', icone: 'location-outline' }, filtros: [['Matão', 'mat[ãa]o'], ['Américo Brasiliense', 'am[ée]rico'], ['São Carlos', 's[ãa]o carlos'], ['Ibaté', 'ibat[ée]']], chaves: ['regiao', 'região'] },
  ],
  blocosExtras: [
    { id: 'manchetes', nome: 'Manchetes', icone: 'newspaper-outline' },
    { id: 'onibus', nome: 'Meu ônibus', icone: 'bus-outline' },
    { id: 'videos', nome: 'Vídeos', icone: 'play-circle-outline' },
  ],
  blocosPadrao: ['manchetes', 'onibus', 'cidade', 'esporte'],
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
