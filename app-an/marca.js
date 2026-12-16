// "Roupa" do app. Para o Áfricas Play, troca-se só este arquivo.
export const MARCA = {
  nome: 'Araraquara News',
  site: 'https://www.araraquaranews.com.br',
  api: 'https://app-araraquara.africasplay.workers.dev/api',
  cor: '#D7192A',
  corEscura: '#A3101E',
  categorias: [
    { id: 'cidade', nome: 'Cidade', icone: '🏙️', chaves: ['cidade', 'cotidiano', 'saude', 'saúde', 'educacao', 'educação', 'emprego', 'tempo', 'brasil', 'mundo', 'geral'] },
    { id: 'politica', nome: 'Política', icone: '🏛️', chaves: ['politica', 'política'] },
    { id: 'policial', nome: 'Policial', icone: '🚨', chaves: ['policial', 'policia', 'polícia', 'seguranca', 'segurança'] },
    { id: 'esporte', nome: 'Esporte', icone: '⚽', chaves: ['esporte', 'esportes', 'ferroviaria', 'ferroviária'] },
    { id: 'cultura', nome: 'Cultura', icone: '🎭', chaves: ['cultura', 'agenda', 'cinema', 'lazer'] },
    { id: 'regiao', nome: 'Região', icone: '📍', chaves: ['regiao', 'região'] },
  ],
  blocosExtras: [
    { id: 'manchetes', nome: 'Manchetes', icone: '📰' },
    { id: 'onibus', nome: 'Meu ônibus', icone: '🚌' },
    { id: 'videos', nome: 'Vídeos', icone: '▶️' },
  ],
  blocosPadrao: ['manchetes', 'onibus', 'cidade', 'esporte'],
};
