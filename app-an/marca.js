// "Roupa" do app. Para o Áfricas Play, troca-se só este arquivo.
export const MARCA = {
  nome: 'Araraquara News',
  logo: require('./assets/logo-branco.png'),
  logoProporcao: 943 / 302,
  site: 'https://www.araraquaranews.com.br',
  api: 'https://app-araraquara.africasplay.workers.dev/api',
  cor: '#FF0000',
  corEscura: '#B00000',
  slogan: 'Araraquara na palma da mão',
  cidade: { lat: -21.79, lon: -48.18 },
  categorias: [
    { id: 'cidade', nome: 'Cidade', icone: 'business-outline', chaves: ['cidade', 'cotidiano', 'saude', 'saúde', 'educacao', 'educação', 'emprego', 'tempo', 'brasil', 'mundo', 'geral'] },
    { id: 'politica', nome: 'Política', icone: 'library-outline', chaves: ['politica', 'política'] },
    { id: 'policial', nome: 'Policial', icone: 'shield-outline', chaves: ['policial', 'policia', 'polícia', 'seguranca', 'segurança'] },
    { id: 'esporte', nome: 'Esporte', icone: 'football-outline', chaves: ['esporte', 'esportes', 'ferroviaria', 'ferroviária'] },
    { id: 'cultura', nome: 'Cultura', icone: 'color-palette-outline', chaves: ['cultura', 'agenda', 'cinema', 'lazer'] },
    { id: 'regiao', nome: 'Região', icone: 'location-outline', chaves: ['regiao', 'região'] },
  ],
  blocosExtras: [
    { id: 'manchetes', nome: 'Manchetes', icone: 'newspaper-outline' },
    { id: 'onibus', nome: 'Meu ônibus', icone: 'bus-outline' },
    { id: 'videos', nome: 'Vídeos', icone: 'play-circle-outline' },
  ],
  blocosPadrao: ['manchetes', 'onibus', 'cidade', 'esporte'],
};
