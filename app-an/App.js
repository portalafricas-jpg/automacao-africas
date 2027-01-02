import { useEffect, useRef, useState } from 'react';
import { SafeAreaProvider, SafeAreaView } from 'react-native-safe-area-context';
import { View, Text, ScrollView, Image, Pressable, TextInput, Share, Linking, Platform, RefreshControl, StatusBar, useWindowDimensions, useColorScheme, Animated, BackHandler } from 'react-native';
import { LinearGradient } from 'expo-linear-gradient';
import * as Haptics from 'expo-haptics';
import AsyncStorage from '@react-native-async-storage/async-storage';
import { WebView } from 'react-native-webview';
import * as Notifications from 'expo-notifications';
import Constants from 'expo-constants';
import { BlurView } from 'expo-blur';
import { Ionicons } from '@expo/vector-icons';
import { MARCA as MARCA_ARAR } from './marca';
import { MARCA as MARCA_AFRICAS } from './marca-africas';
// Escolha da roupa no build: EXPO_PUBLIC_ROUPA=africas usa a roupa do Áfricas; sem isso, fica o Araraquara News.
const MARCA = process.env.EXPO_PUBLIC_ROUPA === 'africas' ? MARCA_AFRICAS : MARCA_ARAR;

const COR = MARCA.cor;
const TEMAS = {
  claro: { fundo: '#F5F4F2', cartao: '#FFFFFF', texto: '#1A1A1A', fraco: '#767676', linha: '#E9E7E4', destaque: '#8A5A00', patro: '#EFEDEA', vidro: 'rgba(255,255,255,0.82)', suave: '#FDECEC', escuro: false },
  escuro: { fundo: '#121212', cartao: '#262626', texto: '#F0F0F0', fraco: '#A8A8A8', linha: '#3D3D3D', destaque: '#E8A317', patro: '#242424', vidro: 'rgba(30,30,30,0.82)', suave: '#3A1515', escuro: true },
};
const MIN_BLOCOS = 4;
const Ico = ({ n, s = 20, c }) => <Ionicons name={n} size={s} color={c} />;
const vibrar = () => { if (Platform.OS !== 'web') Haptics.impactAsync(Haptics.ImpactFeedbackStyle.Light).catch(() => {}); };
const API = Platform.OS === 'web' ? '' : MARCA.api.replace(/\/api$/, '');
function Entrar({ children, atraso = 0 }) {
  const v = useRef(new Animated.Value(0)).current;
  useEffect(() => { Animated.timing(v, { toValue: 1, duration: 320, delay: atraso, useNativeDriver: Platform.OS !== 'web' }).start(); }, []);
  return <Animated.View style={{ opacity: v, transform: [{ translateY: v.interpolate({ inputRange: [0, 1], outputRange: [14, 0] }) }] }}>{children}</Animated.View>;
}
function saudacao() {
  const h = new Date().getHours();
  return h < 5 ? 'Boa noite' : h < 12 ? 'Bom dia' : h < 18 ? 'Boa tarde' : 'Boa noite';
}

// ---------- utilidades ----------
const semAcento = (s) => (s || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');
// Vagas, concursos e processos seletivos vão para Emprego, mesmo publicados como Cotidiano no site.
const EMPREGO = /\bvagas?\b|concurso|processo seletivo|est[áa]gio|jovem aprendiz/i;
const CRIME = /\b(pres[oa]s?|prende[mu]?|pris[ãa]o|tr[áa]fico|traficante|assalt\w*|roub\w*|furt\w*|homic[íi]dio|assassin\w*|esfaque\w*|facada|baleado|apreendid\w*|flagrante|estupro|latroc[íi]nio)\b/i;
function categoriaDe(nome, titulo) {
  if (titulo && CRIME.test(titulo) && !/acidente|colis[ãa]o|esporte|falecimento/i.test(`${titulo} ${semAcento(nome)}`)) return 'policial';
  if (titulo && EMPREGO.test(titulo) && !/policial|esporte/i.test(semAcento(nome))) return 'emprego';
  const n = semAcento(nome);
  const c = MARCA.categorias.find((c) => c.chaves.some((k) => n.includes(semAcento(k))));
  return c ? c.id : 'cidade';
}
const nomeCat = (id) => MARCA.categorias.find((c) => c.id === id)?.nome || '';
function haQuanto(data) {
  const d = new Date(data);
  if (isNaN(d)) return '';
  const min = Math.round((Date.now() - d.getTime()) / 60000);
  if (min < 60) return `Há ${Math.max(min, 1)} min`;
  if (min < 1440) return `Há ${Math.round(min / 60)} h`;
  return d.toLocaleDateString('pt-BR', { day: '2-digit', month: 'short' });
}
function paragrafos(html) {
  return (html || '')
    .replace(/<\/(p|div|h\d|li)>/gi, '\n\n').replace(/<br\s*\/?>/gi, '\n').replace(/<[^>]+>/g, '')
    .replace(/&nbsp;/g, ' ').replace(/&amp;/g, '&').replace(/&quot;/g, '"').replace(/&#39;|&#8217;/g, '’').replace(/&lt;/g, '<').replace(/&gt;/g, '>')
    .split(/\n{2,}/).map((p) => p.trim()).filter(Boolean);
}
// Texto da matéria em blocos, mantendo intertítulos (H2/H3), negrito, itálico, links, listas, citações e vídeos do YouTube.
const ENT = (x) => x.replace(/&nbsp;/g, ' ').replace(/&amp;/g, '&').replace(/&quot;/g, '"').replace(/&#39;|&#8217;/g, '’').replace(/&#8216;/g, '‘').replace(/&#8220;/g, '“').replace(/&#8221;/g, '”').replace(/&#8211;/g, '–').replace(/&lt;/g, '<').replace(/&gt;/g, '>');
function trechos(h) {
  const out = []; let b = 0, i = 0, href = null;
  for (const tok of h.replace(/<br\s*\/?>/gi, '\n').split(/(<[^>]+>)/)) {
    if (!tok) continue;
    const m = tok.match(/^<(\/?)(strong|b|em|i|a)\b([^>]*)>$/i);
    if (m) {
      const fecha = !!m[1]; const tag = m[2].toLowerCase();
      if (tag === 'strong' || tag === 'b') b += fecha ? -1 : 1;
      else if (tag === 'em' || tag === 'i') i += fecha ? -1 : 1;
      else href = fecha ? null : ((m[3].match(/href="([^"]+)"/i) || [])[1] || null);
      continue;
    }
    if (tok.startsWith('<')) continue;
    const txt = ENT(tok); if (txt) out.push({ txt, b: b > 0, i: i > 0, href });
  }
  return out;
}
// Rodapé do site de origem (privacidade, cookies, "site de origem") nunca aparece no texto.
const RODAPE = /privacidade|cookies|site de origem|termos de uso|leia (mais|tamb[ée]m) (em|no)|publicado originalmente/i;
// vídeo da matéria (primeiro vídeo do YouTube no texto), para o botão na Home e o vídeo no topo da matéria
function idVideo(n) { const m = ((n && n.html) || '').match(/youtube(?:-nocookie)?\.com\/embed\/([\w-]{11})/); return m ? m[1] : null; }
const BotaoVideo = ({ pequeno }) => (
  <View pointerEvents="none" style={pequeno
    ? { position: 'absolute', left: 6, bottom: 6, width: 40, height: 40, borderRadius: 20, backgroundColor: 'rgba(0,0,0,0.6)', alignItems: 'center', justifyContent: 'center' }
    : { position: 'absolute', left: '8%', bottom: '14%', width: 84, height: 84, borderRadius: 42, backgroundColor: 'rgba(0,0,0,0.45)', alignItems: 'center', justifyContent: 'center' }}>
    <Ico n="play" s={pequeno ? 18 : 34} c="#fff" />
  </View>
);
function blocosTexto(html) {
  const h = (html || '').replace(/<p\b[^>]*>[\s\S]*?<\/p>/gi, (p) => (RODAPE.test(p) ? '' : p)).replace(/<figure[\s\S]*?<\/figure>/gi, (f) => { const y = f.match(/youtube(?:-nocookie)?\.com\/embed\/([\w-]{11})/); return y ? `<yt>${y[1]}</yt>` : ''; })
    .replace(/<iframe[^>]+youtube(?:-nocookie)?\.com\/embed\/([\w-]{11})[^>]*>\s*<\/iframe>/gi, '<yt>$1</yt>')
    .replace(/(<h[1-6][^>]*>\s*Trailer\s*:?\s*<\/h[1-6]>|<p[^>]*>\s*<strong>\s*Trailer\s*:?\s*<\/strong>\s*<\/p>|<p[^>]*>\s*Trailer\s*:?\s*<\/p>)\s*<p[^>]*>\s*([A-Za-z0-9_-]{11})\s*<\/p>/gi, '$1<yt>$2</yt>')
    .replace(/<img[^>]*>/gi, '');
  const out = [];
  const re = /<(h2|h3|h4|p|li|blockquote|yt)\b[^>]*>([\s\S]*?)<\/\1>/gi;
  let m;
  while ((m = re.exec(h))) {
    const tag = m[1].toLowerCase();
    if (tag === 'yt') { out.push({ tipo: 'video', id: m[2] }); continue; }
    const partes = trechos(m[2]); const plano = partes.map((x) => x.txt).join('').trim();
    if (!plano) continue;
    // parágrafo todo em negrito e curto = intertítulo
    const tudoNegrito = tag === 'p' && partes.every((x) => x.b || !x.txt.trim()) && plano.length < 90;
    out.push({ tipo: tag === 'h2' || tudoNegrito ? 'h2' : tag === 'h3' || tag === 'h4' ? 'h3' : tag === 'li' ? 'item' : tag === 'blockquote' ? 'cita' : 'p', partes, plano });
  }
  if (!out.length) return paragrafos(html).map((x) => ({ tipo: 'p', partes: [{ txt: x }], plano: x }));
  return out;
}
const minutosLeitura = (ps) => Math.max(1, Math.round(ps.join(' ').split(/\s+/).length / 200));
const mins = (h) => { const [a, b] = h.split(':').map(Number); return a * 60 + b; };
// Ônibus (tabela oficial da NovoCard). A madrugada (00h a 03h59) conta como fim do dia de serviço anterior.
const NOMES_DIA = { util: 'Dias úteis', sabado: 'Sábado', domingo: 'Domingo e feriado' };
// hora de Brasília (UTC-3, sem horário de verão), qualquer que seja o fuso do aparelho
const agoraBR = () => new Date(Date.now() - 3 * 3600000);
const diaServico = () => { const d = new Date(agoraBR().getTime() - 4 * 3600000).getUTCDay(); return d === 0 ? 'domingo' : d === 6 ? 'sabado' : 'util'; };
const minS = (h) => { const m = mins(h); return m < 240 ? m + 1440 : m; };
const agoraS = () => { const a = agoraBR(); const m = a.getUTCHours() * 60 + a.getUTCMinutes(); return m < 240 ? m + 1440 : m; };
const destino = (sentido) => { const p = sentido.split(' / '); return p.length > 1 ? p.slice(1).join(' / ') : sentido; };
const origem = (sentido) => sentido.split(' / ')[0];
function proximasDe(s, n = 3) { const m = agoraS(); return (s.horas || []).filter((x) => minS(x.h) >= m).slice(0, n).map((x) => ({ ...x, falta: minS(x.h) - m })); }
// próxima saída de cada sentido de hoje, a mais próxima primeiro
function proximos(l, n = 4) {
  return (l[diaServico()] || []).map((s) => ({ sentido: s.sentido, p: proximasDe(s, 1)[0] })).filter((x) => x.p).sort((a, b) => a.p.falta - b.p.falta).slice(0, n);
}
const PALAVRAS_FRACAS = new Set(['via', 'terminal', 'centro', 'av', 'avenida', 'tci', 'de', 'da', 'do', 'das', 'dos', 'jd', 'jardim', 'sao', 'paulo', 'portugal', 'atende']);
const palavras = (t) => new Set(semAcento(t).split(/[^a-z0-9]+/).filter((w) => w.length > 2 && !PALAVRAS_FRACAS.has(w)));
const parecido = (a, b) => { const A = palavras(a); const B = palavras(b); if (!A.size || !B.size) return 0; let c = 0; A.forEach((w) => { if (B.has(w)) c++; }); return c / Math.max(A.size, B.size); };
// itinerário do sentido: compara a origem e o destino dos nomes
function itinerarioDe(l, sentido) {
  let melhor = null; let nota = 0.34;
  (l.itinerario || []).forEach((it) => {
    const v = parecido(origem(sentido), origem(it.sentido)) * 2 + parecido(destino(sentido), destino(it.sentido));
    if (v > nota) { nota = v; melhor = it; }
  });
  if (!melhor && (l.itinerario || []).length === 1 && (l[diaServico()] || []).length <= 1) melhor = l.itinerario[0];
  return melhor;
}
// duração da viagem pela tabela: saída de volta mais próxima depois de cada ida (mediana, entre 8 e 80 min); sem volta, 30 min
function duracaoDe(l, dia, s) {
  const volta = (l[dia] || []).filter((x) => x !== s).map((x) => ({ x, v: parecido(origem(x.sentido), destino(s.sentido)) })).sort((a, b) => b.v - a.v)[0];
  if (!volta || volta.v < 0.34) return 30;
  const vs = volta.x.horas.map((h) => minS(h.h));
  const d = s.horas.map((h) => { const t = minS(h.h); const r = vs.find((v) => v > t); return r ? r - t : 0; }).filter((x) => x >= 8 && x <= 80).sort((a, b) => a - b);
  return d.length ? d[Math.floor(d.length / 2)] : 30;
}
const fmtFaltam = (f) => (f > 0 ? `faltam ${fmtTempo(f)}` : 'saindo agora');
const fmtTempo = (f) => (f < 60 ? `${f} min` : `${Math.floor(f / 60)} h ${String(f % 60).padStart(2, '0')}`);
const fmtFalta = (f) => (f < 60 ? `em ${f} min` : `em ${Math.floor(f / 60)} h ${String(f % 60).padStart(2, '0')}`);
async function guardar(k, v) { try { await AsyncStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }
async function ler(k, p) { try { const v = await AsyncStorage.getItem(k); return v ? JSON.parse(v) : p; } catch (e) { return p; } }

// ---------- app ----------
export default function App() {
  const sistema = useColorScheme();
  const [pronto, setPronto] = useState(false);
  // Pilha de telas: as anteriores continuam montadas (escondidas), então ao voltar a pessoa cai no mesmo lugar onde estava.
  const [pilha, setPilha] = useState([{ nome: 'inicio' }]);
  const tela = pilha[pilha.length - 1];
  const [visto, setVisto] = useState(false);
  const [blocos, setBlocos] = useState(MARCA.blocosPadrao);
  const [ocultos, setOcultos] = useState([]);
  const [modo, setModo] = useState('auto');
  const [fonte, setFonte] = useState(17);
  const [favoritas, setFavoritas] = useState([]);
  const [salvas, setSalvas] = useState([]);
  const [avisos, setAvisos] = useState({ cidade: true, esporte: true, onibus: true });
  const [menu, setMenu] = useState(false);
  const [compacto, setCompacto] = useState(false);
  const [dados, setDados] = useState({ noticias: [], video: null, videos: [], instagram: [], podcast: [], atualizado: null, tempo: null, onibus: { linhas: [], avisos: [] } });
  const [erro, setErro] = useState('');
  // fase 5: traçados das linhas (baixados só quando precisa), localização, permissão de avisos, lembretes e a folha de baixo
  const [tracados, setTracados] = useState(null);
  const pedindoTracados = useRef(false);
  const [perm, setPerm] = useState({ estado: '', quando: 0, vezes: 0 });
  const [lembretes, setLembretes] = useState([]);
  const [folha, setFolha] = useState(null);
  const uso = useRef(0);
  const dadosRef = useRef(null);
  const pendente = useRef(null); const recarregou = useRef(false); const tratados = useRef(new Set()); const [toque, setToque] = useState(0);
  const nativo = Platform.OS !== 'web';
  const escuro = modo === 'auto' ? sistema === 'dark' : modo === 'escuro';
  const t = escuro ? TEMAS.escuro : TEMAS.claro;

  useEffect(() => {
    (async () => {
      const forcar = Platform.OS === 'web' && typeof location !== 'undefined' && location.search.includes('abertura');
      setVisto(forcar ? false : await ler('visto', false));
      const bl = (await ler('blocos', MARCA.blocosPadrao)).filter((b) => b !== 'manchetes');
      setBlocos(bl);
      setOcultos(await ler('ocultos', []));
      setModo(await ler('modo', 'auto'));
      setFonte(await ler('fonte', 17));
      setFavoritas(await ler('favoritas', []));
      setSalvas(await ler('salvas', []));
      // avisos: se a pessoa ainda não mexeu, seguem os assuntos que ela pôs na Home
      const avGuardado = await ler('avisos', null);
      if (avGuardado) setAvisos(avGuardado);
      else { const av = { onibus: true }; MARCA.categorias.forEach((c) => { av[c.id] = bl.includes(c.id); }); setAvisos(av); }
      setPerm(await ler('perm', { estado: '', quando: 0, vezes: 0 }));
      setLembretes(await ler('lembretes', []));
      uso.current = await ler('uso', 0);
      setPronto(true);
    })();
    // abertura rápida: mostra a última Home guardada na hora; se ela tem menos de 30 s, não busca de novo
    (async () => {
      const c = await ler('an-home', null);
      if (c && c.d) { aplicar(c.d); if (Date.now() - c.t < 30000) return; }
      carregar();
    })();
  }, []);

  function aplicar(d) {
    setDados({ ...d, noticias: (d.noticias || []).map((n) => ({ ...n, cat: categoriaDe(n.categoria, n.titulo) })), onibus: d.onibus || { linhas: [], avisos: [] }, videos: d.videos || [], instagram: d.instagram || [], podcast: d.podcast || [], filmes: (d.filmes && d.filmes.filmes) || [], trailers: d.trailers || [], jogos: d.jogos || [], camara: d.camara || [] });
  }
  async function carregar() {
    try {
      const d = await (await fetch(`${Platform.OS === 'web' ? '/api' : MARCA.api}/home`)).json();
      aplicar(d);
      guardar('an-home', { d, t: Date.now() });
      setErro('');
    } catch (e) { setErro('Sem conexão agora. Toque para tentar de novo.'); }
  }

  dadosRef.current = dados;
  // tempo de uso: depois de 3 minutos, convite dos avisos (volta em 7 dias se a pessoa disser "agora não"; no máximo 2 vezes)
  useEffect(() => {
    if (!pronto || !visto) return;
    const i = setInterval(() => {
      uso.current += 1; guardar('uso', uso.current);
      setPerm((p) => {
        const pode = p.estado !== 'sim' && p.vezes < 2 && (!p.quando || Date.now() - p.quando > 7 * 86400000);
        if (uso.current >= 3 && pode) setFolha((f) => f || { tipo: 'convite' });
        return p;
      });
    }, 60000);
    return () => clearInterval(i);
  }, [pronto, visto]);
  // avisos no celular: só pergunta ao sistema depois do "Quero receber"
  useEffect(() => {
    if (!nativo) return;
    try {
      Notifications.setNotificationHandler({ handleNotification: async () => ({ shouldShowBanner: true, shouldShowList: true, shouldPlaySound: true, shouldSetBadge: false }) });
      if (Platform.OS === 'android') {
        Notifications.setNotificationChannelAsync('noticias', { name: 'Notícias', importance: Notifications.AndroidImportance.HIGH });
        Notifications.setNotificationChannelAsync('onibus', { name: 'Ônibus', importance: Notifications.AndroidImportance.HIGH });
      }
      // toque no aviso: guarda o pedido e abre quando o app estiver pronto (vale também com o app fechado)
      const tocou = (r) => {
        if (!r) return;
        const idn = r.notification.request.identifier;
        if (tratados.current.has(idn)) return;
        tratados.current.add(idn);
        pendente.current = r.notification.request.content.data || {}; recarregou.current = false;
        setToque((x) => x + 1);
      };
      Notifications.getLastNotificationResponseAsync().then(tocou).catch(() => {});
      const sub = Notifications.addNotificationResponseReceivedListener(tocou);
      return () => sub.remove();
    } catch (e) {}
  }, []);
  // abre a matéria (ou a linha) do aviso tocado; se a matéria ainda não está na lista, busca a lista nova uma vez
  useEffect(() => {
    const d = pendente.current;
    if (!d || !pronto || !visto) return;
    if (d.tipo === 'linha' && d.id) { pendente.current = null; ir({ nome: 'linha', id: String(d.id) }); return; }
    if (d.tipo === 'materia' && d.id) {
      const n = ((dados && dados.noticias) || []).find((x) => String(x.id) === String(d.id));
      if (n) { pendente.current = null; ir({ nome: 'materia', n }); return; }
      if (d.n && d.n.titulo) { pendente.current = null; ir({ nome: 'materia', n: { ...d.n, cat: categoriaDe(d.n.categoria, d.n.titulo) } }); if (!recarregou.current) { recarregou.current = true; carregar(); } return; }
      if (!recarregou.current) { recarregou.current = true; carregar(); return; }
      if (d.link) { pendente.current = null; Linking.openURL(d.link).catch(() => {}); return; }
    }
    pendente.current = null;
  }, [toque, dados, pronto, visto]);
  // inscrição no servidor: assuntos ligados e linhas favoritas (refeita quando mudam)
  useEffect(() => {
    if (!nativo || perm.estado !== 'sim') return;
    (async () => {
      try {
        const projectId = Constants.expoConfig?.extra?.eas?.projectId || Constants.easConfig?.projectId;
        if (!projectId) return;
        const token = (await Notifications.getExpoPushTokenAsync({ projectId })).data;
        await fetch(`${MARCA.api}/avisos`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ token, temas: Object.keys(avisos).filter((k) => avisos[k]), linhas: favoritas }) });
      } catch (e) {}
    })();
  }, [perm.estado, avisos, favoritas]);
  async function ativarAvisos(depois) {
    let ok = true;
    if (nativo) { try { const r = await Notifications.requestPermissionsAsync(); ok = r.granted || r.status === 'granted'; } catch (e) { ok = false; } }
    const p = ok ? { estado: 'sim', quando: Date.now(), vezes: perm.vezes } : { estado: 'negado', quando: Date.now(), vezes: perm.vezes + 1 };
    setPerm(p); guardar('perm', p); setFolha(null);
    if (ok && typeof depois === 'function') depois();
  }
  function fecharFolha(adiou) {
    if (adiou && folha && (folha.tipo === 'convite' || folha.tipo === 'linha') && perm.estado !== 'sim') { const p = { ...perm, estado: 'depois', quando: Date.now(), vezes: perm.vezes + 1 }; setPerm(p); guardar('perm', p); }
    setFolha(null);
  }
  // lembrete de partida: o próprio celular avisa, toda semana, nos dias daquela tabela
  async function criarLembrete(f) {
    const [hh, mm] = f.h.split(':').map(Number);
    let m = hh * 60 + mm - f.antes; let virou = 0;
    if (m < 0) { m += 1440; virou = -1; }
    const dias = { util: [2, 3, 4, 5, 6], sabado: [7], domingo: [1] }[f.dia].map((d) => ((d - 1 + virou + 7) % 7) + 1);
    const ids = [];
    if (nativo) {
      try {
        const l = dados.onibus.linhas.find((x) => x.id === f.id);
        for (const weekday of dias) {
          ids.push(await Notifications.scheduleNotificationAsync({
            content: { title: `Ônibus das ${f.h} em ${f.antes} min`, body: `${l ? l.nome : 'Sua linha'}: de ${origem(f.sentido)} para ${destino(f.sentido)}. Previsão pela tabela.`, data: { tipo: 'linha', id: f.id } },
            trigger: { type: Notifications.SchedulableTriggerInputTypes.WEEKLY, weekday, hour: Math.floor(m / 60), minute: m % 60, channelId: 'onibus' },
          }));
        }
      } catch (e) {}
    }
    const n = [...lembretes.filter((x) => !(x.id === f.id && x.h === f.h && x.sentido === f.sentido && x.dia === f.dia)), { id: f.id, sentido: f.sentido, h: f.h, dia: f.dia, antes: f.antes, ids }];
    setLembretes(n); guardar('lembretes', n); setFolha(null);
  }
  async function tirarLembrete(x) {
    if (nativo) for (const i of x.ids || []) { try { await Notifications.cancelScheduledNotificationAsync(i); } catch (e) {} }
    const n = lembretes.filter((y) => y !== x); setLembretes(n); guardar('lembretes', n);
  }
  const web = Platform.OS === 'web' && typeof window !== 'undefined';
  const ir = (nova) => {
    setPilha((p) => [...p, nova].slice(-12)); setMenu(false); setCompacto(false);
    if (web) try { window.history.pushState({ app: true }, ''); } catch (e) {}
  };
  const voltarAgora = () => { setPilha((p) => (p.length > 1 ? p.slice(0, -1) : p)); setMenu(false); setCompacto(false); };
  // o voltar do app e o voltar do celular/navegador fazem a mesma coisa
  const voltar = () => { if (web && window.history.state && window.history.state.app) window.history.back(); else voltarAgora(); };
  const inicio = () => { setPilha([{ nome: 'inicio' }]); setMenu(false); setCompacto(false); };
  useEffect(() => {
    if (web) { const f = () => voltarAgora(); window.addEventListener('popstate', f); return () => window.removeEventListener('popstate', f); }
    const sub = BackHandler.addEventListener('hardwareBackPress', () => { let usou = false; setPilha((p) => { if (p.length > 1) { usou = true; return p.slice(0, -1); } return p; }); return usou; });
    return () => sub.remove();
  }, []);
  const ultimoY = useRef(0);
  const rolou = (e) => {
    const y = e.nativeEvent.contentOffset.y; const d = y - ultimoY.current;
    if (Math.abs(d) > 12) { setCompacto(d > 0 && y > 80); ultimoY.current = y; }
  };

  const ctx = {
    t, escuro, modo, fonte, ...dados, favoritas, salvas, avisos, blocos, ocultos, erro, ir, voltar, inicio, rolou, compacto, carregar,
    abrirMenu: () => setMenu(true),
    // os assuntos escolhidos para a Home já ficam ligados nos avisos (a pessoa pode mudar na tela Avisos no celular)
    salvarBlocos: (b, o) => { setBlocos(b); guardar('blocos', b); if (o) { setOcultos(o); guardar('ocultos', o); } const av = { ...avisos }; MARCA.categorias.forEach((c) => { av[c.id] = b.includes(c.id); }); setAvisos(av); guardar('avisos', av); },
    tracados, pedirTracados: () => { if (tracados || pedindoTracados.current) return; pedindoTracados.current = true; fetch(`${API}/onibus-tracados.json`).then((r) => r.json()).then(setTracados).catch(() => { pedindoTracados.current = false; }); },
    perm, folha, fecharFolha, ativarAvisos, lembretes, criarLembrete, tirarLembrete, abrirLembrete: (f) => setFolha({ tipo: 'lembrete', ...f }),
    ocultar: (id) => { const o = [...new Set([...ocultos, id])]; const b = blocos.filter((x) => x !== id); setOcultos(o); guardar('ocultos', o); setBlocos(b); guardar('blocos', b); },
    trocaModo: (m) => { setModo(m); guardar('modo', m); },
    trocaFonte: (d) => { const n = Math.min(26, Math.max(14, fonte + d)); setFonte(n); guardar('fonte', n); },
    trocaFavorita: (id) => { vibrar(); const novo = !favoritas.includes(id); const n = novo ? [...favoritas, id] : favoritas.filter((x) => x !== id); setFavoritas(n); guardar('favoritas', n); if (novo && perm.estado !== 'sim' && perm.vezes < 2) setFolha({ tipo: 'linha', id }); if (novo && !avisos.onibus) { const av = { ...avisos, onibus: true }; setAvisos(av); guardar('avisos', av); } },
    trocaSalva: (m) => { vibrar(); const ja = salvas.some((x) => x.id === m.id); const n = ja ? salvas.filter((x) => x.id !== m.id) : [{ ...m, html: m.html }, ...salvas].slice(0, 60); setSalvas(n); guardar('salvas', n); },
    trocaAviso: (id) => { const n = { ...avisos, [id]: !avisos[id] }; setAvisos(n); guardar('avisos', n); },
    concluirAbertura: async () => {
      // primeira abertura: o celular pergunta se pode mandar avisos ANTES de entrar no app
      if (nativo) {
        try {
          const r = await Notifications.requestPermissionsAsync();
          const ok = r.granted || r.status === 'granted';
          const p = ok ? { estado: 'sim', quando: Date.now(), vezes: perm.vezes } : { estado: 'negado', quando: Date.now(), vezes: perm.vezes + 1 };
          setPerm(p); guardar('perm', p);
        } catch (e) {}
      }
      setVisto(true); guardar('visto', true);
    },
  };

  if (!pronto) return <View style={{ flex: 1, backgroundColor: COR }} />;
  if (!visto) return <Moldura t={t}><Abertura ctx={ctx} /></Moldura>;

  const telaDe = (tl) => {
    if (tl.nome === 'materia') return <Materia key={tl.n.id} ctx={ctx} n={tl.n} />;
    else if (tl.nome === 'monte') return <MonteHome ctx={ctx} />;
    else if (tl.nome === 'onibus') return <Onibus ctx={ctx} />;
    else if (tl.nome === 'linha') return <PaginaLinha key={tl.id} ctx={ctx} id={tl.id} />;
    else if (tl.nome === 'avisos') return <Avisos ctx={ctx} />;
    else if (tl.nome === 'contato') return <Contato ctx={ctx} />;
    else if (tl.nome === 'categoria') return <Categoria ctx={ctx} id={tl.id} />;
    else if (tl.nome === 'videos') return <Videos ctx={ctx} id={tl.id} />;
    else if (tl.nome === 'filme') return <PaginaVideo ctx={ctx} titulo="Filme" id={tl.f.trailer} nome={tl.f.nome} texto={tl.f.texto} filme={tl.f} lista={ctx.filmes.map((f) => ({ id: f.trailer, nome: f.nome, dest: { nome: 'filme', f } }))} />;
    else if (tl.nome === 'trailer') return <PaginaVideo ctx={ctx} titulo="Lançamentos dos Streamings" id={tl.v.id} nome={tl.v.nome || tl.v.titulo} texto={`Trailer oficial do canal ${tl.v.marca} no YouTube.`} lista={(ctx.trailers || []).map((v) => ({ id: v.id, nome: v.nome || v.titulo, dest: { nome: 'trailer', v } }))} />;
    else if (tl.nome === 'jogo') return <PaginaVideo ctx={ctx} titulo="Jogo" id={tl.j.id} nome={tl.j.titulo} texto={`Transmissão da equipe ${MARCA.canalJogos}.`} lista={ctx.jogos.map((j) => ({ id: j.id, nome: j.titulo, dest: { nome: 'jogo', j } }))} />;
    else if (tl.nome === 'camara') return <PaginaVideo ctx={ctx} titulo="TV Câmara" id={tl.v.id} nome={tl.v.titulo} texto="Sessões e vídeos da TV Câmara de Araraquara." lista={ctx.camara.map((v) => ({ id: v.id, nome: v.titulo, dest: { nome: 'camara', v } }))} />;
    else if (tl.nome === 'politico') return <PaginaPolitico ctx={ctx} p={tl.p} />;
    else if (tl.nome === 'falecimentos') return <PaginaFalecimentos ctx={ctx} />;
    else if (tl.nome === 'favoritos') return <Favoritos ctx={ctx} />;
    return <Inicio ctx={ctx} />;
  };
  // vídeo escondido não fica tocando: páginas de vídeo só existem quando estão na frente
  const VIDEO = ['filme', 'jogo', 'camara'];

  return (
    <Moldura t={t}>
      {pilha.map((tl, i) => {
        const frente = i === pilha.length - 1;
        if (!frente && VIDEO.includes(tl.nome)) return null;
        return (
          <View key={i + tl.nome} pointerEvents={frente ? 'auto' : 'none'} importantForAccessibility={frente ? 'auto' : 'no-hide-descendants'} accessibilityElementsHidden={!frente}
            style={{ position: 'absolute', top: 0, left: 0, right: 0, bottom: 0, opacity: frente ? 1 : 0 }}>
            {telaDe(tl)}
          </View>
        );
      })}
      {tela.nome !== 'materia' && tela.nome !== 'monte' && <Rodape ctx={ctx} atual={tela} compacto={compacto} />}
      {menu && <Menu ctx={ctx} fechar={() => setMenu(false)} />}
      <Folha ctx={ctx} />
    </Moldura>
  );
}

function Moldura({ t, children }) {
  return (
    // margens seguras: nada fica embaixo da barra de status (topo) nem da barra de botões do celular (rodapé)
    <SafeAreaProvider>
      <SafeAreaView edges={['top', 'left', 'right']} style={{ flex: 1, backgroundColor: COR }}>
        <StatusBar barStyle="light-content" backgroundColor={COR} />
        <SafeAreaView edges={['bottom']} style={{ flex: 1, backgroundColor: t.fundo }}>
          <View style={{ flex: 1, backgroundColor: t.fundo, maxWidth: Platform.OS === 'web' ? 520 : undefined, width: '100%', alignSelf: 'center', overflow: 'hidden' }}>{children}</View>
        </SafeAreaView>
      </SafeAreaView>
    </SafeAreaProvider>
  );
}
function Topo({ titulo, esquerda, direita, logo }) {
  return (
    <View style={{ backgroundColor: COR, paddingHorizontal: 14, paddingVertical: 11, flexDirection: 'row', alignItems: 'center' }}>
      <View style={{ minWidth: 40 }}>{esquerda}</View>
      {logo ? <View style={{ flex: 1, alignItems: 'center' }}><Image source={MARCA.logo} accessibilityLabel={titulo} style={{ height: 30, width: 30 * MARCA.logoProporcao }} resizeMode="contain" /></View>
        : <Text style={{ flex: 1, textAlign: 'center', color: '#fff', fontSize: 18, fontWeight: '700' }} numberOfLines={1}>{titulo}</Text>}
      <View style={{ minWidth: 40, alignItems: 'flex-end' }}>{direita}</View>
    </View>
  );
}
const BotaoIcone = ({ n, onPress, cor = '#fff', rotulo }) => (
  <Pressable onPress={onPress} hitSlop={10} accessibilityRole="button" accessibilityLabel={rotulo}><Ico n={n} s={24} c={cor} /></Pressable>
);
const Voltar = ({ ctx }) => <BotaoIcone n="chevron-back" rotulo="Voltar" onPress={ctx.voltar} />;
const BotaoPrincipal = ({ txt, onPress, estilo }) => (
  <Pressable onPress={onPress} accessibilityRole="button" style={[{ backgroundColor: COR, borderRadius: 28, paddingVertical: 15, alignItems: 'center' }, estilo]}>
    <Text style={{ color: '#fff', fontWeight: '700', fontSize: 16 }}>{txt}</Text>
  </Pressable>
);
const Vidro = ({ t, style, children }) => (Platform.OS === 'web'
  ? <View style={[style, { backgroundColor: t.vidro, backdropFilter: 'blur(18px)' }]}>{children}</View>
  : <BlurView intensity={60} tint={t.escuro ? 'dark' : 'light'} style={[style, { overflow: 'hidden' }]}>{children}</BlurView>);

// ---------- Abertura (onboarding) ----------
// Texto com palavras-chave em destaque: o que vem entre ** ** sai em negrito na cor da marca.
const Destaque = ({ txt, t, centro = true }) => (
  <Text style={{ color: t.fraco, fontSize: centro ? 16 : 15, lineHeight: centro ? 23 : 20, textAlign: centro ? 'center' : 'left', marginTop: centro ? 10 : 0 }}>
    {txt.split('**').map((p, i) => (i % 2 ? <Text key={i} style={{ color: COR, fontWeight: '800' }}>{p}</Text> : p))}
  </Text>
);
// Vantagens com o "V" marcando uma a uma (entram em sequência).
function Vantagens({ itens, t }) {
  return (
    <View style={{ marginTop: 16, gap: 10, alignSelf: 'center', maxWidth: 380, width: '100%' }}>
      {itens.map((x, i) => (
        <Entrar key={x} atraso={250 + i * 280}>
          <View style={{ flexDirection: 'row', alignItems: 'center', gap: 12, backgroundColor: t.cartao, borderRadius: 14, paddingVertical: 10, paddingHorizontal: 12 }}>
            <View style={{ width: 26, height: 26, borderRadius: 8, backgroundColor: COR, alignItems: 'center', justifyContent: 'center' }}><Ico n="checkmark" s={18} c="#fff" /></View>
            <View style={{ flex: 1 }}><Destaque txt={x} t={t} centro={false} /></View>
          </View>
        </Entrar>
      ))}
    </View>
  );
}

// Selo do passo da abertura: pílula vermelha, bem visível.
const Selo = ({ children }) => (
  <View style={{ alignSelf: 'center', backgroundColor: COR, borderRadius: 14, paddingHorizontal: 14, paddingVertical: 5, marginBottom: 8 }}>
    <Text style={{ color: '#fff', fontWeight: '800', letterSpacing: 1.2, fontSize: 14 }}>{children}</Text>
  </View>
);

function Abertura({ ctx }) {
  const { t } = ctx;
  const { width, height } = useWindowDimensions();
  const w = Math.min(width, 520);
  const ref = useRef(null);
  const [pag, setPag] = useState(0);
  const EX = MARCA.passosExtras || [];
  const total = 3 + EX.length; const ULT = total - 1;
  const ir = (p) => setPag(p);
  const fim = () => ctx.concluirAbertura();
  const pagina = (filho) => <ScrollView style={{ flex: 1, paddingHorizontal: 26 }} contentContainerStyle={{ paddingBottom: 170 }} showsVerticalScrollIndicator={false}>{filho}</ScrollView>;
  const Foto = ({ src, children, topo }) => (
    <View style={{ marginHorizontal: -26, height: Math.round(height * (src === F.boasVindas ? 0.5 : 0.4)), marginBottom: 6 }}>
      <Image source={src} style={{ position: 'absolute', width: '100%', height: '100%' }} resizeMode="cover" />
      <LinearGradient colors={['rgba(0,0,0,0)', t.fundo]} locations={[0.55, 1]} style={{ position: 'absolute', left: 0, right: 0, top: 0, bottom: 0 }} />
      {topo && <View style={{ position: 'absolute', right: 18, top: 62 }}>{topo}</View>}
      <View style={{ position: 'absolute', left: 26, right: 26, bottom: 0 }}>{children}</View>
    </View>
  );
  const F = MARCA.fotosAbertura;
  const Celular = () => (
    <View style={{ alignSelf: 'center', width: 196, height: 300, borderRadius: 30, borderWidth: 7, borderColor: '#151515', backgroundColor: '#F5F4F2', overflow: 'hidden' }}>
      <View style={{ backgroundColor: COR, paddingVertical: 8, alignItems: 'center' }}><Text style={{ color: '#fff', fontWeight: '800', fontSize: 12 }}>Ônibus</Text></View>
      <View style={{ margin: 8, backgroundColor: '#fff', borderRadius: 14, padding: 10 }}>
        <View style={{ flexDirection: 'row', alignItems: 'center', gap: 6 }}>
          <View style={{ backgroundColor: COR, borderRadius: 6, paddingHorizontal: 5 }}><Text style={{ color: '#fff', fontWeight: '800', fontSize: 11 }}>1</Text></View>
          <Text style={{ fontSize: 11, fontWeight: '700', color: '#1A1A1A', flex: 1 }} numberOfLines={1}>Centro × Terminal</Text>
          <Ico n="star" s={12} c="#E8A317" />
        </View>
        <Text style={{ fontSize: 20, fontWeight: '800', color: '#1A1A1A', marginTop: 6 }}>em 8 min</Text>
        <Text style={{ fontSize: 10, color: '#767676' }}>Previsão no seu ponto · 14h10</Text>
        <View style={{ flexDirection: 'row', alignItems: 'center', marginTop: 10 }}>
          <View style={{ width: 9, height: 9, borderRadius: 5, backgroundColor: COR }} />
          <View style={{ flex: 1, height: 3, backgroundColor: COR }} />
          <Ico n="bus" s={14} c={COR} />
          <View style={{ flex: 1, height: 3, backgroundColor: '#DDD' }} />
          <View style={{ width: 9, height: 9, borderRadius: 5, borderWidth: 2, borderColor: '#BBB', backgroundColor: '#fff' }} />
        </View>
        <View style={{ flexDirection: 'row', justifyContent: 'space-between', marginTop: 3 }}><Text style={{ fontSize: 9, color: '#767676' }}>Centro</Text><Text style={{ fontSize: 9, color: '#767676' }}>Seu ponto</Text></View>
      </View>
      <View style={{ marginHorizontal: 8, backgroundColor: '#FFF4E0', borderRadius: 10, padding: 7, flexDirection: 'row', gap: 5, alignItems: 'center' }}>
        <Ico n="notifications" s={11} c="#7A4A00" /><Text style={{ fontSize: 9.5, color: '#7A4A00', flex: 1 }}>Linha 215 muda de horário na segunda</Text>
      </View>
      <View style={{ flexDirection: 'row', gap: 5, margin: 8 }}>
        {['14h40', '15h10', '15h40'].map((h) => <View key={h} style={{ borderWidth: 1, borderColor: '#E0E0E0', borderRadius: 9, paddingHorizontal: 6, paddingVertical: 2, backgroundColor: '#fff' }}><Text style={{ fontSize: 10, color: '#1A1A1A' }}>{h}</Text></View>)}
      </View>
    </View>
  );
  const Titulo = ({ children }) => <Text style={{ color: t.texto, fontSize: 26, fontWeight: '800', textAlign: 'center', lineHeight: 32 }}>{children}</Text>;
  const Texto = ({ children }) => <Text style={{ color: t.fraco, fontSize: 16, textAlign: 'center', lineHeight: 24, marginTop: 12 }}>{children}</Text>;
  const Mini = ({ ic, a, b }) => (
    <View style={{ flexDirection: 'row', alignItems: 'center', gap: 12, backgroundColor: t.cartao, borderRadius: 18, padding: 14, alignSelf: 'stretch' }}>
      <Ico n={ic} s={26} c={COR} />
      <View style={{ flex: 1 }}><Text style={{ color: t.texto, fontWeight: '700', fontSize: 15 }}>{a}</Text><Text style={{ color: t.fraco }}>{b}</Text></View>
    </View>
  );

  return (
    <View style={{ flex: 1, backgroundColor: t.fundo }}>
      <View style={{ position: 'absolute', zIndex: 5, left: 0, right: 0, top: 0, flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', padding: 16, minHeight: 52 }}>
        <View style={{ flexDirection: 'row', gap: 6 }}>
          {Array.from({ length: total }).map((_, i) => <View key={i} style={{ width: i === pag ? 22 : 7, height: 7, borderRadius: 4, backgroundColor: i <= pag ? COR : 'rgba(255,255,255,0.7)' }} />)}
        </View>
        {pag < ULT && <Pressable onPress={() => ir(ULT)} hitSlop={10} style={{ backgroundColor: 'rgba(0,0,0,0.35)', borderRadius: 16, paddingHorizontal: 14, paddingVertical: 6 }}><Text style={{ color: '#fff', fontSize: 14, fontWeight: '600' }}>Pular</Text></Pressable>}
      </View>
      <View style={{ flex: 1 }}>{[
        pagina(<>
          <Foto src={F.boasVindas}>
            <View style={{ alignSelf: 'center', backgroundColor: COR, borderRadius: 26, paddingVertical: 18, paddingHorizontal: 24 }}>
              <Image source={MARCA.logo} style={{ height: 44, width: 44 * MARCA.logoProporcao }} resizeMode="contain" />
            </View>
          </Foto>
          <Titulo>Boas-vindas ao novo {MARCA.nome}</Titulo>
          <Texto>Notícias da cidade e da região e o que importa em Araraquara, tudo num só lugar.</Texto>
        </>),
        pagina(<>
          <Foto src={F.urgente}><Mini ic="flash-outline" a="Urgente" b="Você é o primeiro a saber" /></Foto>
          <Selo>URGENTE</Selo>
          <Titulo>Aconteceu? Você sabe na hora</Titulo>
          <Destaque t={t} txt="**Acidente**, **ocorrência policial**, **falta de água**: o alerta aparece no alto da tela." />
          <Vantagens t={t} itens={['**Alerta de urgência** de Araraquara e região', 'Notícias da cidade **o dia todo**', '**Vídeo do dia** para ficar por dentro']} />
        </>),
        ...EX.map((p) => pagina(<>
          {p.cartao === 'aoVivo' ? <Foto src={F[p.foto]}><View style={{ alignSelf: 'center', marginBottom: 6 }}><CartaoAoVivo p={p} /></View></Foto> : <Foto src={F[p.foto]}><CartaoAgenda t={t} /></Foto>}
          <Selo>{p.selo}</Selo>
          <Titulo>{p.titulo}</Titulo>
          <Destaque t={t} txt={p.texto} />
          {!!p.vantagens && <Vantagens t={t} itens={p.vantagens} />}
        </>)),
        <View style={{ flex: 1, paddingHorizontal: 26 }}><View style={{ flex: 1, marginHorizontal: -14, paddingTop: 50 }}><MonteHome ctx={ctx} embutido aoSalvar={fim} /></View></View>,
      ][pag]}</View>
      {pag !== ULT && (
        <View style={{ padding: 20, gap: 10 }}>
          {pag < ULT && <BotaoPrincipal txt={pag === 0 ? 'Começar' : 'Continuar'} onPress={() => ir(pag + 1)} />}
        </View>
      )}
    </View>
  );
}

// Selo de transmissão sobre a foto do Diego narrando: pequeno, no canto de cima, sem cobrir o rosto nem o microfone.
const CartaoAoVivo = ({ p }) => (
  <View style={{ backgroundColor: 'rgba(0,0,0,0.62)', borderRadius: 16, paddingVertical: 9, paddingHorizontal: 12, borderWidth: 1, borderColor: 'rgba(255,255,255,0.18)' }}>
    <View style={{ flexDirection: 'row', alignItems: 'center', gap: 7 }}>
      <View style={{ flexDirection: 'row', alignItems: 'center', gap: 5, backgroundColor: COR, borderRadius: 6, paddingHorizontal: 7, paddingVertical: 2 }}>
        <View style={{ width: 6, height: 6, borderRadius: 3, backgroundColor: '#fff' }} /><Text style={{ color: '#fff', fontWeight: '800', fontSize: 11 }}>AO VIVO</Text>
      </View>
      <Text style={{ color: '#fff', fontWeight: '700', fontSize: 14 }}>{p.time}</Text>
    </View>
    <View style={{ flexDirection: 'row', alignItems: 'center', gap: 5, marginTop: 6 }}>
      <Ico n="mic-outline" s={14} c="#fff" /><Text style={{ color: '#fff', fontSize: 12, opacity: 0.92 }}>{p.narrador}</Text>
      <View style={{ flexDirection: 'row', alignItems: 'flex-end', gap: 2, marginLeft: 6, height: 12 }}>
        {[5, 10, 7, 12, 6, 9].map((h, i) => <View key={i} style={{ width: 3, height: h, borderRadius: 2, backgroundColor: i < 4 ? COR : 'rgba(255,255,255,0.4)' }} />)}
      </View>
    </View>
  </View>
);
// Na abertura da agenda, só a fileira dos dias, no pé da foto: a cena do espetáculo é o que vende.
const CartaoAgenda = ({ t }) => (
  <View style={{ flexDirection: 'row', justifyContent: 'center', gap: 8, marginBottom: 6 }}>
    {['Hoje', 'Amanhã', 'Fim de semana'].map((d, i) => (
      <View key={d} style={{ backgroundColor: i === 0 ? COR : 'rgba(0,0,0,0.6)', borderRadius: 16, paddingHorizontal: 13, paddingVertical: 6, borderWidth: i ? 1 : 0, borderColor: 'rgba(255,255,255,0.25)' }}>
        <Text style={{ color: '#fff', fontSize: 13, fontWeight: '700' }}>{d}</Text>
      </View>
    ))}
  </View>
);

// Foto leve: versão reduzida da foto da matéria (serviço gratuito wsrv.nl), para carregar rápido no celular.
// Foto leve. Com altura, o recorte é feito no servidor de imagens mirando o ponto de interesse (rosto, pessoa),
// para não cortar cabeça; sem altura, a foto vem inteira, no formato original.
const leve = (url, w = 800, h) => (url && /^https?:/.test(url) ? `https://wsrv.nl/?url=${encodeURIComponent(url)}&w=${w}${h ? `&h=${h}&fit=cover&a=attention` : ''}&q=72&output=webp` : url);

// ---------- Início ----------
const FORMATOS = ['destaque', 'carrossel', 'grade'];
const ehLuto = (n) => /falecimento/i.test(n.categoria || '');
function Inicio({ ctx }) {
  const { t, noticias, blocos, ocultos, ir, erro } = ctx;
  const [filtro, setFiltro] = useState('ultimas');
  const [puxando, setPuxando] = useState(false);
  const visiveis = MARCA.categorias.filter((c) => !ocultos.includes(c.id));
  const cats = blocos.filter((b) => visiveis.some((c) => c.id === b));
  const outras = visiveis.filter((c) => !cats.includes(c.id));
  // Manchetes fixas no topo, para todos: urgentes primeiro, depois com foto. Assunto oculto só entra se for urgente ou destaque da redação.
  const podeTopo = (n) => !ehLuto(n) && (n.urgente || n.destaque || !ocultos.includes(n.cat));
  const base = noticias.filter(podeTopo);
  // Destaques do dia: urgente e destaque da redação primeiro; depois o maior peso editorial (nota do robô, assunto local, menos rotina) das últimas 36 h.
  const recente = (n) => Date.now() - new Date(n.data).getTime() < 36 * 3600000;
  const porPeso = (a, b) => (b.peso || 0) - (a.peso || 0);
  // Urgente fica no topo por 5 horas: 3 horas em cartão grande e 2 horas em linha (pedido do Washington, 30/12/2026); não entra nos destaques.
  const urgentes = noticias.filter((n) => n.urgente && !ehLuto(n) && Date.now() - new Date(n.data).getTime() < 5 * 3600000);
  const fixos = base.filter((n) => n.destaque && !n.urgente);
  const resto = base.filter((n) => !n.urgente && !n.destaque);
  // Destaque só para matéria de nota 5 ou mais e fora de rotina (previsão, vagas, agenda). O resto vai para "Últimas".
  const ROTINA_DESTAQUE = /previs[ãa]o|vagas?|boletim|concurso|inscri[çc]|agenda|programa[çc][ãa]o|cursinho|hor[áa]rio especial|fecham em|funcionamento/i;
  // Regra por categoria (pedido do Washington, 26/12/2026): os destaques seguem a ordem que a pessoa escolheu.
  // Urgente e destaque da redação vêm primeiro; depois, a principal matéria recente de cada um dos 5 primeiros assuntos escolhidos, na ordem dela.
  const ESCOLHIDOS_FORA = ['ultimas', 'videos', 'onibus', 'manchetes'];
  const escolhidos = blocos.filter((b) => !ESCOLHIDOS_FORA.includes(b) && !ocultos.includes(b)).slice(0, 5);
  const principalDe = (cat) => resto.filter((n) => n.cat === cat && recente(n) && !ehLuto(n) && !ROTINA_DESTAQUE.test(n.titulo || '')).sort(porPeso)[0];
  const porCategoria = escolhidos.map(principalDe).filter(Boolean);
  const manchetes = [...fixos, ...porCategoria].slice(0, 5 + fixos.length);
  // Na faixa, a notícia do próprio Araraquara News vem antes da de fora (pedido do Washington, 30/12/2026); depois, a mais recente.
  const daCasa = (n) => /araraquaranews\.com\.br/.test(n.link || '') ? 1 : 0;
  const faixaUrgente = urgentes.sort((a, b) => (daCasa(b) - daCasa(a)) || (new Date(b.data) - new Date(a.data)))[0];
  const usados = new Set(manchetes.map((n) => n.id));
  const atualizar = async () => { setPuxando(true); await ctx.carregar(); setPuxando(false); };

  // Blocos: escolhidos na ordem da pessoa, depois os outros assuntos visíveis; ocultos não aparecem.
  // Com poucos assuntos visíveis, cada bloco mostra mais matérias para a Home não ficar curta.
  const extra = 3;
  const ordem = [...blocos, ...outras.map((c) => c.id)].filter((b) => !ocultos.includes(b) && b !== 'ultimas' && b !== 'videos');
  const pecas = [];
  let nAssunto = 0;
  ordem.forEach((b) => {
    if (b === 'onibus') return;
    const c = visiveis.find((x) => x.id === b);
    if (!c) return;
    const doAssunto = noticias.filter((n) => n.cat === b && !ehLuto(n));
    let itens = doAssunto.filter((n) => !usados.has(n.id));
    if (itens.length < 4) itens = doAssunto;
    if (!itens.length) return;
    itens.slice(0, 1 + extra).forEach((n) => usados.add(n.id));
    pecas.push(<BlocoAssunto key={b} ctx={ctx} c={c} itens={itens} extra={extra} />);
    nAssunto += 1;
    if (nAssunto === 3) pecas.push(<Patrocinio key="patro" ctx={ctx} />);
  });
  const ultimas = ocultos.includes('ultimas') ? [] : noticias.filter((n) => !ehLuto(n) && !ocultos.includes(n.cat)).slice(0, 20);

  return (
    <View style={{ flex: 1 }}>
      <Topo logo titulo={MARCA.nome} esquerda={<BotaoIcone n="menu-outline" rotulo="Menu" onPress={ctx.abrirMenu} />}
        direita={<View style={{ flexDirection: 'row', alignItems: 'center', gap: 12 }}>
          {ctx.tempo && <View accessibilityLabel={`${ctx.tempo.agora} graus, ${ctx.tempo.texto}`} style={{ flexDirection: 'row', alignItems: 'center', gap: 3, opacity: 0.95 }}><Ico n={ctx.tempo.icone} s={16} c="#fff" /><Text style={{ color: '#fff', fontSize: 14, fontWeight: '600' }}>{ctx.tempo.agora}°</Text></View>}
          <BotaoIcone n="notifications-outline" rotulo="Avisos" onPress={() => ir({ nome: 'avisos' })} />
        </View>} />
      {!ctx.compacto && <VideoDoDia ctx={ctx} />}
      <ScrollView onScroll={ctx.rolou} scrollEventThrottle={32} contentContainerStyle={{ paddingBottom: 110 }}
        refreshControl={<RefreshControl refreshing={puxando} onRefresh={atualizar} tintColor={COR} colors={[COR]} />}>
        <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={{ paddingHorizontal: 8, paddingTop: 6, marginBottom: 10 }}>
          {[{ id: 'ultimas', nome: 'Últimas' }, ...cats.map((id) => visiveis.find((c) => c.id === id)), ...outras].map((c) => (
            <Pressable key={c.id} onPress={() => setFiltro(c.id)} style={{ paddingHorizontal: 10, paddingTop: 6, alignItems: 'center' }}>
              <Text style={{ color: filtro === c.id ? t.texto : t.fraco, fontWeight: filtro === c.id ? '800' : '600', fontSize: 15 }}>{c.nome}</Text>
              <View style={{ height: 2.5, borderRadius: 2, marginTop: 6, alignSelf: 'stretch', backgroundColor: filtro === c.id ? COR : 'transparent' }} />
            </Pressable>
          ))}
        </ScrollView>
        {!!erro && <Pressable onPress={ctx.carregar}><Text style={{ color: t.fraco, textAlign: 'center', margin: 10 }}>{erro}</Text></Pressable>}
        {!noticias.length && !erro && <Text style={{ color: t.fraco, textAlign: 'center', margin: 30 }}>Carregando as notícias…</Text>}
        {!noticias.length ? null : filtro !== 'ultimas' ? <FeedAssunto ctx={ctx} id={filtro} /> : <>
          {!!faixaUrgente && (Date.now() - new Date(faixaUrgente.data).getTime() < 3 * 3600000 ? (
            <Pressable onPress={() => ir({ nome: 'materia', n: faixaUrgente })} accessibilityRole="button" accessibilityLabel={`Urgente: ${faixaUrgente.titulo}`}
              style={{ marginHorizontal: 12, marginBottom: 14, backgroundColor: COR, borderRadius: 22, padding: 12, overflow: 'hidden' }}>
              <View style={{ alignSelf: 'flex-start', paddingTop: 4, paddingHorizontal: 2 }}>
                <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}>
                  <Ico n="flash-outline" s={26} c="#fff" />
                  <Text style={{ color: '#fff', fontWeight: '800', fontSize: 28 }}>Urgente</Text>
                </View>
                <View style={{ width: 56, height: 4, borderRadius: 2, marginTop: 6, backgroundColor: '#fff' }} />
              </View>
              <View style={{ height: 210, borderRadius: 16, overflow: 'hidden', backgroundColor: '#111', marginTop: 10 }}>
                {faixaUrgente.foto ? <ImagemNoticia url={faixaUrgente.foto} w={900} h={700} style={{ position: 'absolute', width: '100%', height: '100%' }} resizeMode="cover" /> : <CapaSemFoto />}
              </View>
              <Text style={{ fontWeight: '800', fontSize: 20, lineHeight: 25, marginTop: 10, color: '#fff' }} numberOfLines={3}>{faixaUrgente.titulo}</Text>
            </Pressable>
          ) : (
            <View style={{ marginHorizontal: 12, marginBottom: 14, backgroundColor: t.cartao, borderRadius: 16, padding: 10 }}>
              <View style={{ alignSelf: 'flex-start', paddingHorizontal: 4 }}>
                <View style={{ flexDirection: 'row', alignItems: 'center', gap: 6 }}>
                  <Ico n="flash-outline" s={16} c={t.texto} />
                  <Text style={{ color: t.texto, fontWeight: '700', fontSize: 16 }}>Urgente</Text>
                </View>
                <View style={{ width: 40, height: 3, borderRadius: 2, marginTop: 5, backgroundColor: COR }} />
              </View>
              <Linha ctx={ctx} n={faixaUrgente} />
            </View>
          ))}
          {!!manchetes.length && <Manchetes ctx={ctx} itens={manchetes} />}
          {pecas}
          <PodcastFaixa ctx={ctx} />
          {!!ultimas.length && <View style={{ marginTop: 24 }}>
            <Cabecalho ctx={ctx} icone="time-outline" titulo="Últimas postagens" mais={() => ctx.ocultar('ultimas')} />
            {ultimas.map((n) => <Linha key={n.id} ctx={ctx} n={n} />)}
          </View>}
        </>}
      </ScrollView>
    </View>
  );
}

function Atualizado({ ctx }) {
  const { t, atualizado } = ctx;
  if (!atualizado) return null;
  const min = Math.max(0, Math.round((Date.now() - new Date(atualizado).getTime()) / 60000));
  return <Text style={{ color: t.fraco, fontSize: 12, textAlign: 'center', marginTop: 2, marginBottom: 2 }}>{min < 1 ? 'Atualizado agora' : `Atualizado há ${min} min`} · puxe para baixo para atualizar</Text>;
}

function FeedAssunto({ ctx, id }) {
  const { t, noticias, ir } = ctx;
  const c = MARCA.categorias.find((x) => x.id === id) || {};
  const itens = noticias.filter((n) => n.cat === id);
  if (!itens.length) return <Text style={{ color: t.fraco, textAlign: 'center', margin: 30 }}>Ainda não há notícias de {c.nome?.toLowerCase()}.</Text>;
  return (
    <View>
      <CartaoGrande ctx={ctx} n={itens[0]} />
      {itens.slice(1).map((n) => <Linha key={n.id} ctx={ctx} n={n} />)}
      <Pressable onPress={() => ir({ nome: 'categoria', id })} style={{ alignSelf: 'center', flexDirection: 'row', alignItems: 'center', gap: 4, padding: 12 }}>
        <Text style={{ color: COR, fontWeight: '700' }}>Abrir {c.atalho?.nome === 'Agenda' ? 'a agenda' : c.nome} com filtros</Text><Ico n="chevron-forward" s={16} c={COR} />
      </Pressable>
    </View>
  );
}

function Bento({ ctx }) {
  const { t, onibus, favoritas, ir } = ctx;
  const linha = onibus.linhas.find((l) => favoritas.includes(l.id));
  const p = linha ? proximos(linha, 1)[0] : null;
  return (
    <Entrar><Pressable onPress={() => ir(linha ? { nome: 'linha', id: linha.id } : { nome: 'onibus' })} style={{ flexDirection: 'row', alignItems: 'center', gap: 12, backgroundColor: t.cartao, borderRadius: 18, padding: 10, marginHorizontal: 10, marginTop: 14 }}>
      <LinearGradient colors={[COR, MARCA.corEscura]} start={{ x: 0, y: 0 }} end={{ x: 1, y: 1 }} style={{ width: 96, height: 74, borderRadius: 12, alignItems: 'center', justifyContent: 'center' }}><Ico n="bus-outline" s={34} c="#fff" /></LinearGradient>
      <View style={{ flex: 1 }}>
        {linha ? <>
          <Text style={{ color: t.fraco, fontSize: 12 }} numberOfLines={1}>{linha.nome}</Text>
          <Text style={{ color: t.texto, fontSize: 18, fontWeight: '800' }}>{p ? `Próxima partida ${p.p.h}` : 'Sem mais partidas hoje'}</Text>
          {p && <Text style={{ color: t.fraco }} numberOfLines={1}>{fmtFaltam(p.p.falta)} · para {destino(p.sentido)}</Text>}
        </> : <>
          <Text style={{ color: t.texto, fontSize: 16, fontWeight: '700' }}>Meu ônibus</Text>
          <Text style={{ color: t.fraco }}>Toque para escolher sua linha</Text>
        </>}
      </View>
      <Ico n="chevron-forward" s={18} c={t.fraco} />
    </Pressable></Entrar>
  );
}

// Vídeo em destaque, no tamanho do cartão grande. Escolha automática (o admin vai poder fixar um à mão):
// terça com vídeo novo da Câmara -> sessão; jogo da Ferroviária nas últimas 24 h -> jogo do dia;
// de quinta a domingo -> trailer da estreia da semana; senão, o vídeo do dia.
function escolherVideo(ctx) {
  const { video, camara = [], jogos = [], filmes = [] } = ctx;
  if (video && video.id && video.fixo) return { id: video.id, titulo: video.titulo, rotulo: 'Vídeo do dia' };
  const agora = new Date(); const dia = agora.getDay();
  const horas = (d) => (agora - new Date(d)) / 3600000;
  const cam = camara.find((v) => horas(v.data) < 20);
  if (dia === 2 && cam) return { id: cam.id, titulo: cam.titulo, rotulo: 'Sessão da Câmara', dest: { nome: 'camara', v: cam } };
  const jogo = jogos.find((j) => horas(j.data) < 24);
  if (jogo) return { id: jogo.id, titulo: jogo.titulo, rotulo: 'Jogo do dia', dest: { nome: 'jogo', j: jogo } };
  if ((dia >= 4 || dia === 0) && filmes[0]?.trailer) return { id: filmes[0].trailer, titulo: filmes[0].nome, rotulo: 'Estreia da semana', dest: { nome: 'filme', f: filmes[0] } };
  if (video && video.id) return { id: video.id, titulo: video.titulo && video.titulo !== 'Vídeo do dia' ? video.titulo : '', rotulo: 'Vídeo do dia' };
  return null;
}
function VideoDestaque({ ctx }) {
  const { t } = ctx;
  const v = escolherVideo(ctx);
  const [tocando, setTocando] = useState(false);
  if (!v) return null;
  return (
    <Entrar><View style={{ backgroundColor: t.cartao, marginHorizontal: 10, marginTop: 14, borderRadius: 20, overflow: 'hidden' }}>
      {tocando ? <View style={{ alignItems: 'center', backgroundColor: '#000' }}><Player id={v.id} /></View> : (
        <Pressable onPress={() => setTocando(true)} style={{ height: 200, backgroundColor: '#000' }}>
          <Image source={{ uri: `https://i.ytimg.com/vi/${v.id}/hqdefault.jpg` }} style={{ width: '100%', height: '100%' }} resizeMode="cover" />
          <View style={{ position: 'absolute', left: 12, top: 12, backgroundColor: COR, borderRadius: 14, paddingHorizontal: 10, paddingVertical: 4, flexDirection: 'row', alignItems: 'center', gap: 6 }}>
            <Ico n="play" s={12} c="#fff" /><Text style={{ color: '#fff', fontWeight: '800', fontSize: 12 }}>{v.rotulo}</Text>
          </View>
          <View style={{ position: 'absolute', left: '50%', top: '50%', marginLeft: -30, marginTop: -30, width: 60, height: 60, borderRadius: 30, backgroundColor: 'rgba(0,0,0,0.6)', alignItems: 'center', justifyContent: 'center' }}><Ico n="play" s={28} c="#fff" /></View>
        </Pressable>
      )}
      {!!v.titulo && <Pressable onPress={() => (v.dest ? ctx.ir(v.dest) : setTocando(true))} style={{ padding: 14 }}>
        <Text style={{ color: t.texto, fontWeight: '800', fontSize: 18, lineHeight: 23 }} numberOfLines={3}>{v.titulo}</Text>
      </Pressable>}
    </View></Entrar>
  );
}
// Faixa do vídeo no topo da Home (escolha automática em escolherVideo): miniatura maior, título curto, Expandir.
function VideoDoDia({ ctx }) {
  const v = escolherVideo(ctx);
  const [aberto, setAberto] = useState(false);
  if (!v) return null;
  return (
    <View style={{ backgroundColor: '#1C1C1C' }}>
      <Pressable onPress={() => setAberto(!aberto)} style={{ flexDirection: 'row', alignItems: 'center', paddingHorizontal: 10, paddingVertical: 8, gap: 10 }}>
        {!aberto && <Image source={{ uri: `https://i.ytimg.com/vi/${v.id}/mqdefault.jpg` }} style={{ width: 96, height: 54, borderRadius: 8, backgroundColor: '#000' }} />}
        <View style={{ flex: 1 }}>
          <View style={{ flexDirection: 'row', alignItems: 'center', gap: 6 }}>
            <View style={{ width: 7, height: 7, borderRadius: 4, backgroundColor: '#FF4D5A' }} />
            <Text style={{ color: '#fff', fontWeight: '700', fontSize: 14 }}>{v.rotulo}</Text>
          </View>
          {!!v.titulo && <Text style={{ color: '#B5B5B5', fontSize: 12, marginTop: 2 }} numberOfLines={1}>{capitular(v.titulo)}</Text>}
        </View>
        <Text style={{ color: '#fff', fontSize: 13 }}>{aberto ? 'Reduzir' : 'Expandir'}</Text><Ico n={aberto ? 'chevron-up' : 'chevron-down'} s={18} c="#fff" />
      </Pressable>
      {aberto && <View style={{ alignItems: 'center' }}><Player id={v.id} /></View>}
    </View>
  );
}
// Título de vídeo todo em maiúsculas vira frase normal (lê melhor).
const capitular = (x) => (x && x === x.toUpperCase() ? x.charAt(0) + x.slice(1).toLowerCase() : x || '');
function Player({ id, parado }) {
  const { width } = useWindowDimensions();
  const w = Math.min(width, 520) - (parado ? 36 : 0); const h = Math.round((w * 9) / 16);
  const url = `https://www.youtube-nocookie.com/embed/${id}?autoplay=${parado ? 0 : 1}&playsinline=1&rel=0`;
  const video = Platform.OS === 'web' ? <iframe src={url} style={{ width: w, height: h, border: 0 }} allow="autoplay; encrypted-media; fullscreen" allowFullScreen />
    : <View style={{ width: w, height: h }}><WebView source={{ html: `<!doctype html><html><body style="margin:0;background:#000"><iframe src="${url}" style="position:absolute;top:0;left:0;width:100%;height:100%;border:0" allow="autoplay; encrypted-media; fullscreen" allowfullscreen></iframe></body></html>`, baseUrl: 'https://www.africas.com.br/' }} allowsFullscreenVideo allowsInlineMediaPlayback mediaPlaybackRequiresUserAction={false} /></View>;
  return <View>{video}<VerNaTV id={id} /></View>;
}
// Ver na Smart TV (pedido do Washington, 17/12/2026): abre o vídeo no app do YouTube, que tem o botão de transmitir para a TV
// e o "Vincular com código da TV". Vale para todo vídeo do app.
function VerNaTV({ id }) {
  const [ajuda, setAjuda] = useState(false);
  return (
    <View style={{ backgroundColor: '#111', paddingHorizontal: 12, paddingVertical: 9 }}>
      <View style={{ flexDirection: 'row', alignItems: 'center', gap: 10 }}>
        <Pressable onPress={() => Linking.openURL(`https://www.youtube.com/watch?v=${id}`)} accessibilityRole="button" accessibilityLabel="Assistir na Smart TV"
          style={{ flexDirection: 'row', alignItems: 'center', gap: 7, backgroundColor: COR, borderRadius: 20, paddingHorizontal: 14, paddingVertical: 8 }}>
          <Ico n="tv-outline" s={17} c="#fff" /><Text style={{ color: '#fff', fontWeight: '800', fontSize: 14 }}>Assistir na TV</Text>
        </Pressable>
        <Pressable onPress={() => setAjuda(!ajuda)} hitSlop={8}><Text style={{ color: '#bbb', fontSize: 13, textDecorationLine: 'underline' }}>Como funciona?</Text></Pressable>
      </View>
      {ajuda && <Text style={{ color: '#ddd', fontSize: 13, lineHeight: 19, marginTop: 8 }}>
        O vídeo abre no YouTube do celular. Toque no ícone de transmitir (a telinha com ondas) e escolha a sua Smart TV, ligada na mesma internet.
        Se a TV não aparecer: abra o YouTube na TV, vá em Configurações, "Vincular com código", e digite o código no YouTube do celular.
      </Text>}
    </View>
  );
}

// Capa da manchete sem foto: cartão da marca, nunca cinza vazio.
// Sem capa padrão: a foto da matéria é sempre a da própria matéria.
const CapaSemFoto = () => null;

// Foto da matéria: tenta o redimensionamento e, se falhar, a imagem original. Nunca usa capa padrão.
const ImagemNoticia = ({ url, w, h, style, resizeMode = 'cover' }) => {
  const [fase, setFase] = useState(0);
  if (!url || fase >= 2) return <View style={[style, { backgroundColor: '#3A3A3A' }]} />;
  const uri = fase === 0 ? leve(url, w, h) : url;
  return <Image source={{ uri }} style={style} resizeMode={resizeMode} onError={() => setFase(fase + 1)} />;
};
function Manchetes({ ctx, itens }) {
  const { t, ir } = ctx;
  const { width } = useWindowDimensions();
  const w = Math.min(width, 520) - 64; // sobra uma ponta do próximo cartão, para mostrar que desliza
  const [pag, setPag] = useState(0);
  const ref = useRef(null);
  const irPara = (i) => { const k = Math.max(0, Math.min(itens.length - 1, i)); ref.current?.scrollTo({ x: k * (w + 10), animated: true }); setPag(k); };
  const seta = (lado, i) => (
    <Pressable onPress={() => irPara(i)} accessibilityLabel={lado === 'right' ? 'Próxima manchete' : 'Manchete anterior'} hitSlop={8}
      style={{ position: 'absolute', top: 143, [lado]: 18, width: 40, height: 40, borderRadius: 20, backgroundColor: 'rgba(255,255,255,0.92)', alignItems: 'center', justifyContent: 'center' }}>
      <Ico n={lado === 'right' ? 'chevron-forward' : 'chevron-back'} s={22} c="#111" />
    </Pressable>
  );
  return (
    <View style={{ marginBottom: 4 }}>
      <ScrollView ref={ref} horizontal showsHorizontalScrollIndicator={false} snapToInterval={w + 10} snapToAlignment="start" decelerationRate="fast"
        contentContainerStyle={{ paddingLeft: 10, paddingRight: 24 }} onScroll={(e) => setPag(Math.round(e.nativeEvent.contentOffset.x / (w + 10)))} scrollEventThrottle={32}>
        {itens.map((n) => (
          <Pressable key={n.id} onPress={() => ir({ nome: 'materia', n })} style={{ width: w, height: 330, marginRight: 10, backgroundColor: '#333', borderRadius: 24, overflow: 'hidden' }}>
            {n.foto ? <ImagemNoticia url={n.foto} w={900} h={660} style={{ position: 'absolute', width: '100%', height: '100%' }} resizeMode="cover" /> : <CapaSemFoto />}
            {!!idVideo(n) && <BotaoVideo />}
            {!!n.foto && <LinearGradient colors={['rgba(0,0,0,0)', 'rgba(0,0,0,0.25)', 'rgba(0,0,0,0.85)']} locations={[0.3, 0.55, 1]} style={{ position: 'absolute', left: 0, right: 0, top: 0, bottom: 0 }} />}
            {n.urgente && (
              <View style={{ position: 'absolute', left: 12, top: 12, backgroundColor: '#fff', borderRadius: 14, paddingHorizontal: 10, paddingVertical: 4, flexDirection: 'row', alignItems: 'center', gap: 6 }}>
                <View style={{ width: 7, height: 7, borderRadius: 4, backgroundColor: COR }} /><Text style={{ color: MARCA.corEscura, fontWeight: '700', fontSize: 12 }}>Urgente</Text>
              </View>
            )}
            <View style={{ position: 'absolute', left: 16, right: 16, bottom: 16 }}>
              <Text style={{ color: '#fff', opacity: 0.85, fontWeight: '700', marginBottom: 4 }}>{nomeCat(n.cat)}</Text>
              <Text style={{ color: '#fff', fontSize: n.foto ? 22 : 26, fontWeight: '800', lineHeight: n.foto ? 27 : 31 }} numberOfLines={n.foto ? 4 : 6}>{n.titulo}</Text>
              <Text style={{ color: '#fff', opacity: 0.8, marginTop: 6 }}>{haQuanto(n.data)}</Text>
            </View>
          </Pressable>
        ))}
      </ScrollView>
      <View style={{ flexDirection: 'row', justifyContent: 'center', gap: 6, marginTop: 8 }}>
        {itens.map((n, i) => <View key={n.id} style={{ width: i === pag ? 16 : 6, height: 6, borderRadius: 3, backgroundColor: i === pag ? COR : t.linha }} />)}
      </View>
    </View>
  );
}

function Cabecalho({ ctx, icone, titulo, verTodos, acao = 'Ver todos', mais, pequeno }) {
  const { t } = ctx;
  const [menu, setMenu] = useState(false);
  return (
    <View style={{ marginBottom: 10 }}>
      <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8, paddingHorizontal: 14 }}>
        {icone && <Ico n={icone} s={pequeno ? 19 : 26} c={t.texto} />}
        <Text style={{ flex: 1, color: t.texto, fontSize: pequeno ? 19 : 28, fontWeight: '800' }}>{titulo}</Text>
        {verTodos && <Pressable onPress={verTodos} hitSlop={8} style={{ flexDirection: 'row', alignItems: 'center' }}><Text style={{ color: COR, fontWeight: '600' }}>{acao}</Text><Ico n="chevron-forward" s={16} c={COR} /></Pressable>}
        {mais && <Pressable onPress={() => setMenu(!menu)} hitSlop={10} accessibilityLabel="Mais opções" style={{ paddingLeft: 6 }}><Ico n="ellipsis-horizontal" s={20} c={t.fraco} /></Pressable>}
      </View>
      {!pequeno && <View style={{ width: 56, height: 4, borderRadius: 2, backgroundColor: COR, marginLeft: 14, marginTop: 6 }} />}
      {menu && (
        <View style={{ flexDirection: 'row', gap: 8, marginHorizontal: 14, marginTop: 8 }}>
          <Pressable onPress={() => { setMenu(false); mais(); }} style={{ flex: 1, flexDirection: 'row', alignItems: 'center', gap: 8, backgroundColor: t.cartao, borderRadius: 14, padding: 11 }}>
            <Ico n="eye-off-outline" s={18} c={COR} /><Text style={{ color: t.texto, fontWeight: '600', flex: 1 }}>Não mostrar mais {titulo}</Text>
          </Pressable>
          <Pressable onPress={() => setMenu(false)} style={{ backgroundColor: t.cartao, borderRadius: 14, padding: 11, justifyContent: 'center' }}><Text style={{ color: t.fraco }}>Cancelar</Text></Pressable>
        </View>
      )}
    </View>
  );
}

// Seção de assunto em formatos que se alternam: destaque, carrossel, grade; e "mini" para os assuntos não escolhidos.
function Secao({ ctx, c, itens, formato, icone, titulo, verTodos }) {
  const { t, ir } = ctx;
  const ver = verTodos || (c ? () => ir({ nome: 'categoria', id: c.id }) : null);
  const cab = <Cabecalho ctx={ctx} icone={icone || c?.icone} titulo={titulo || c?.nome} verTodos={ver} />;
  if (formato === 'carrossel' || formato === 'mini') {
    const mini = formato === 'mini'; const cw = mini ? 150 : 200; const ch = mini ? 96 : 130;
    return (
      <View style={{ marginTop: mini ? 16 : 22 }}>{cab}
        <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={{ paddingHorizontal: 10, gap: 10 }}>
          {itens.slice(0, mini ? 6 : 8).map((n) => (
            <Pressable key={n.id} onPress={() => ir({ nome: 'materia', n })} style={{ width: cw }}>
              {n.foto ? <ImagemNoticia url={n.foto} w={500} h={325} style={{ width: cw, height: ch, borderRadius: 16, backgroundColor: t.linha }} /> : <View style={{ width: cw, height: ch, borderRadius: 16, overflow: 'hidden' }}><CapaSemFoto /></View>}
              <Text style={{ color: t.texto, fontWeight: '700', fontSize: mini ? 13 : 15, lineHeight: mini ? 17 : 20, marginTop: 7 }} numberOfLines={3}>{n.titulo}</Text>
              <Text style={{ color: t.fraco, fontSize: 12, marginTop: 3 }}>{haQuanto(n.data)}</Text>
            </Pressable>
          ))}
        </ScrollView>
      </View>
    );
  }
  if (formato === 'grade') {
    const g = itens.slice(0, 4);
    return (
      <View style={{ marginTop: 22 }}>{cab}
        <View style={{ flexDirection: 'row', flexWrap: 'wrap', paddingHorizontal: 10, gap: 10 }}>
          {g.map((n) => (
            <Pressable key={n.id} onPress={() => ir({ nome: 'materia', n })} style={{ width: '48%', flexGrow: 1, backgroundColor: t.cartao, borderRadius: 18, overflow: 'hidden' }}>
              {n.foto ? <ImagemNoticia url={n.foto} w={500} h={240} style={{ width: '100%', height: 110 }} /> : <View style={{ height: 110 }}><CapaSemFoto /></View>}
              {!!idVideo(n) && <BotaoVideo />}
              <View style={{ padding: 10 }}>
                <Text style={{ color: t.texto, fontWeight: '700', fontSize: 14, lineHeight: 18 }} numberOfLines={4}>{n.titulo}</Text>
                <Text style={{ color: t.fraco, fontSize: 12, marginTop: 4 }}>{haQuanto(n.data)}</Text>
              </View>
            </Pressable>
          ))}
        </View>
      </View>
    );
  }
  // destaque: a primeira grande, as outras em linha
  return (
    <View style={{ marginTop: 22 }}>{cab}
      <CartaoGrande ctx={ctx} n={itens[0]} />
      {itens.slice(1, 3).map((n) => <Linha key={n.id} ctx={ctx} n={n} />)}
    </View>
  );
}
function Salvar({ ctx, n, cor, s = 20 }) {
  const ja = ctx.salvas.some((x) => x.id === n.id);
  return <Pressable onPress={() => ctx.trocaSalva(n)} hitSlop={10} accessibilityLabel={ja ? 'Tirar dos salvos' : 'Salvar para ler depois'}>
    <Ico n={ja ? 'bookmark' : 'bookmark-outline'} s={s} c={ja ? COR : cor || ctx.t.fraco} />
  </Pressable>;
}
const SeloFoto = ({ txt }) => <View style={{ position: 'absolute', left: 12, top: 12, backgroundColor: 'rgba(255,255,255,0.94)', borderRadius: 8, paddingHorizontal: 8, paddingVertical: 3 }}><Text style={{ color: '#111', fontWeight: '700', fontSize: 11 }}>{txt}</Text></View>;
function Assinatura({ ctx, n }) {
  const { t } = ctx;
  return (
    <View style={{ flexDirection: 'row', alignItems: 'center', gap: 6, marginTop: 8 }}>
      <View style={{ width: 18, height: 18, borderRadius: 9, backgroundColor: COR, alignItems: 'center', justifyContent: 'center', overflow: 'hidden' }}><Image source={MARCA.logo} style={{ width: 14, height: 14 / MARCA.logoProporcao }} resizeMode="contain" /></View>
      <Text style={{ color: t.fraco, fontSize: 12, flex: 1 }} numberOfLines={1}>{MARCA.nome} · {haQuanto(n.data)}{n.audio ? ' · tem áudio' : ''}</Text>
      <Salvar ctx={ctx} n={n} s={18} />
    </View>
  );
}
function CartaoGrande({ ctx, n }) {
  const { t, ir } = ctx;
  return (
    <Entrar><Pressable onPress={() => ir({ nome: 'materia', n })} style={{ marginHorizontal: 12, marginBottom: 14 }}>
      <View style={{ borderRadius: 16, overflow: 'hidden' }}>
        {n.foto ? <ImagemNoticia url={n.foto} w={900} h={420} style={{ width: '100%', height: 210, backgroundColor: t.linha }} /> : <View style={{ height: 150 }}><CapaSemFoto /></View>}
        <SeloFoto txt={nomeCat(n.cat)} />
      </View>
      <Text style={{ color: t.texto, fontWeight: '800', fontSize: 20, lineHeight: 25, marginTop: 10 }} numberOfLines={3}>{n.titulo}</Text>
      {!!n.resumo && <Text style={{ color: t.fraco, marginTop: 5, lineHeight: 20 }} numberOfLines={2}>{n.resumo}</Text>}
      <Assinatura ctx={ctx} n={n} />
    </Pressable></Entrar>
  );
}
function Linha({ ctx, n }) {
  const { t, ir } = ctx;
  return (
    <Entrar><Pressable onPress={() => ir({ nome: 'materia', n })} style={{ flexDirection: 'row', gap: 12, marginHorizontal: 12, paddingVertical: 10, borderTopWidth: 1, borderTopColor: t.linha }}>
      {n.foto ? <ImagemNoticia url={n.foto} w={240} h={240} style={{ width: 92, height: 92, borderRadius: 12, backgroundColor: t.linha }} /> : <View style={{ width: 92, height: 92, borderRadius: 12, overflow: 'hidden' }}><CapaSemFoto /></View>}
      <View style={{ flex: 1 }}>
        <Text style={{ color: COR, fontWeight: '700', fontSize: 11, letterSpacing: 0.3, textTransform: 'uppercase' }}>{nomeCat(n.cat)}</Text>
        <Text style={{ color: t.texto, fontWeight: '700', fontSize: 15, lineHeight: 20, marginTop: 2 }} numberOfLines={3}>{n.titulo}</Text>
        <View style={{ flexDirection: 'row', alignItems: 'center', marginTop: 4 }}>
          <Text style={{ color: t.fraco, fontSize: 12, flex: 1 }}>{haQuanto(n.data)}</Text>
          {!!idVideo(n) && <View style={{ width: 36, height: 36, borderRadius: 18, backgroundColor: '#fff', alignItems: 'center', justifyContent: 'center', marginRight: 10 }}><Ico n="play" s={16} c="#1A1A1A" /></View>}
          <Salvar ctx={ctx} n={n} s={17} />
        </View>
      </View>
    </Pressable></Entrar>
  );
}


// ---------- Bloco de assunto: cabeçalho, 1 foto grande + 3 menores, e o que é próprio do assunto ----------
function BlocoAssunto({ ctx, c, itens, extra = 3 }) {
  const { ir, t, noticias } = ctx;
  const ver = () => ir({ nome: 'categoria', id: c.id });
  const luto = c.id === 'cidade' ? noticias.filter(ehLuto).slice(0, 3) : [];
  // Cultura (ordem do Washington, 17/12/2026), para o box parecer sempre atualizado:
  // segunda a quarta: notícias, agenda, filmes, streamings · quinta: filmes, notícias, agenda, streamings
  // sexta: Sextou (agenda), filmes, streamings, notícias · sábado e domingo: streamings, Tá Rolando (agenda), filmes, notícias
  const dia = new Date().getDay();
  const ordemCultura = dia === 4 ? ['filmes', 'noticias', 'agenda', 'streaming'] : dia === 5 ? ['agenda', 'filmes', 'streaming', 'noticias']
    : dia === 6 || dia === 0 ? ['streaming', 'agenda', 'filmes', 'noticias'] : ['noticias', 'agenda', 'filmes', 'streaming'];
  const pecaNoticias = (
    <View key="noticias" style={{ marginTop: 8 }}>
      <CartaoGrande ctx={ctx} n={itens[0]} />
      {itens.slice(1, 1 + extra).map((n) => <Linha key={n.id} ctx={ctx} n={n} />)}
      {!!luto.length && (
        <View style={{ marginHorizontal: 10, marginTop: 6, backgroundColor: t.cartao, borderRadius: 16, padding: 12 }}>
          <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 4 }}>
            <Text style={{ color: t.fraco, fontWeight: '700', fontSize: 13, flex: 1 }}>Falecimentos</Text>
            <Pressable onPress={() => ir({ nome: 'falecimentos' })} hitSlop={8} style={{ flexDirection: 'row', alignItems: 'center' }}><Text style={{ color: COR, fontWeight: '600', fontSize: 13 }}>Ver todos</Text><Ico n="chevron-forward" s={14} c={COR} /></Pressable>
          </View>
          {luto.map((n) => (
            <Pressable key={n.id} onPress={() => ir({ nome: 'materia', n })} style={{ flexDirection: 'row', alignItems: 'center', gap: 10, paddingVertical: 6 }}>
              {n.foto ? <ImagemNoticia url={n.foto} w={160} h={160} style={{ width: 54, height: 54, borderRadius: 12, backgroundColor: t.linha }} />
                : <View style={{ width: 54, height: 54, borderRadius: 12, backgroundColor: t.suave, alignItems: 'center', justifyContent: 'center' }}><Ico n="flower-outline" s={22} c={t.fraco} /></View>}
              <Text style={{ color: t.texto, fontSize: 14, flex: 1, lineHeight: 19 }} numberOfLines={2}>{n.titulo}</Text>
            </Pressable>
          ))}
        </View>
      )}
    </View>
  );
  return (
    <View style={{ marginTop: 28, marginHorizontal: 10, backgroundColor: 'rgba(128,128,128,0.16)', borderRadius: 22, paddingTop: 16, paddingBottom: 14 }}>
      <Cabecalho ctx={ctx} icone={c.icone} titulo={c.nome} verTodos={ver} mais={() => ctx.ocultar(c.id)} />
      {c.id === 'politica' && <FileiraPoliticos ctx={ctx} />}
      {c.id === 'cultura' ? ordemCultura.map((p) => p === 'noticias' ? pecaNoticias : p === 'agenda' ? <AgendaCultural key="agenda" ctx={ctx} /> : p === 'filmes' ? <FilmesDaSemana key="filmes" ctx={ctx} /> : <TrailersStreaming key="streaming" ctx={ctx} />) : pecaNoticias}
      {c.id === 'esporte' && <JogosAoVivo ctx={ctx} />}
      {c.id === 'politica' && <CarrosselCapas ctx={ctx} escuro icone="tv-outline" titulo="TV Câmara" itens={(ctx.camara || []).map((v) => ({ id: v.id, nome: v.titulo, abrir: () => ctx.ir({ nome: 'camara', v }) }))} />}
    </View>
  );
}

const MESES = ['janeiro', 'fevereiro', 'março', 'abril', 'maio', 'junho', 'julho', 'agosto', 'setembro', 'outubro', 'novembro', 'dezembro'];
const DIAS = ['Dom', 'Seg', 'Ter', 'Qua', 'Qui', 'Sex', 'Sáb'];
// Data do evento tirada do texto da matéria ("sábado, 19 de dezembro"); a primeira data de hoje em diante.
function dataEvento(n, hoje) {
  const txt = `${n.resumo || ''} ${(n.html || '').replace(/<[^>]+>/g, ' ')}`.toLowerCase();
  const re = /(\d{1,2})(?:º)? de (janeiro|fevereiro|março|marco|abril|maio|junho|julho|agosto|setembro|outubro|novembro|dezembro)/g;
  let m; let melhor = null;
  while ((m = re.exec(txt))) {
    const mes = MESES.indexOf(m[2] === 'marco' ? 'março' : m[2]);
    let d = new Date(hoje.getFullYear(), mes, +m[1]);
    if (d < new Date(hoje.getFullYear(), hoje.getMonth() - 2, 1)) d = new Date(hoje.getFullYear() + 1, mes, +m[1]);
    if (d >= hoje && (!melhor || d < melhor)) melhor = d;
  }
  return melhor;
}
const EVENTO = /show|feira|festival|teatro|espet[áa]culo|exposi|apresenta|oficina|cinema|sess[ãa]o|m[úu]sica|samba|natal|bloco|concerto|dan[çc]a|circuito|mostra/i;
function AgendaCultural({ ctx }) {
  const { t, noticias, ir } = ctx;
  const agora = new Date(); const hoje = new Date(agora.getFullYear(), agora.getMonth(), agora.getDate());
  const dia = hoje.getDay();
  const nome = dia === 5 ? 'Sextou' : dia === 6 || dia === 0 ? 'Tá Rolando' : 'Agenda';
  // de sexta a domingo, só a programação até domingo; nos outros dias, tudo o que vem pela frente
  const limite = dia === 5 || dia === 6 || dia === 0 ? new Date(hoje.getFullYear(), hoje.getMonth(), hoje.getDate() + ((7 - dia) % 7), 23, 59) : null;
  let itens = noticias.filter((n) => n.cat === 'cultura' || (n.cat === 'regiao' && EVENTO.test(n.titulo)))
    .map((n) => ({ n, d: dataEvento(n, hoje) })).filter((x) => x.d && (!limite || x.d <= limite))
    .sort((a, b) => a.d - b.d);
  const vistos = new Set();
  itens = itens.filter((x) => { if (!x.n.foto) return true; const k = x.n.foto.split('?')[0] + '|' + x.d.toDateString(); if (vistos.has(k)) return false; vistos.add(k); return true; }).slice(0, 8);
  if (!itens.length) return null;
  const quando = (d) => { const dd = Math.round((d - hoje) / 86400000); return dd === 0 ? 'HOJE' : dd === 1 ? 'AMANHÃ' : DIAS[d.getDay()].toUpperCase(); };
  const W = 168; const H = 210;
  return (
    <View style={{ marginTop: 16 }}>
      <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8, paddingHorizontal: 14, marginBottom: 10 }}>
        <Ico n="ticket-outline" s={19} c={COR} />
        <Text style={{ flex: 1, color: t.texto, fontSize: 18, fontWeight: '800' }}>{nome}</Text>
      </View>
      <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={{ paddingHorizontal: 10, gap: 10 }}>
        {itens.map(({ n, d }) => (
          <Pressable key={n.id} onPress={() => ir({ nome: 'materia', n })} style={{ width: W }}>
            <View style={{ width: W, height: H, borderRadius: 18, overflow: 'hidden', backgroundColor: t.linha }}>
              {n.foto ? <ImagemNoticia url={n.foto} w={420} h={525} style={{ width: '100%', height: '100%' }} resizeMode="cover" /> : <CapaSemFoto />}
              <View style={{ position: 'absolute', left: 8, bottom: 8, backgroundColor: '#fff', borderRadius: 10, paddingHorizontal: 7, paddingVertical: 3, alignItems: 'center', minWidth: 44 }}>
                <Text style={{ color: COR, fontWeight: '800', fontSize: 11 }}>{quando(d)}</Text>
                <Text style={{ color: '#111', fontWeight: '900', fontSize: 26, lineHeight: 28 }}>{d.getDate()}</Text>
                <Text style={{ color: '#666', fontWeight: '700', fontSize: 10 }}>{MESES[d.getMonth()].slice(0, 3).toUpperCase()}</Text>
              </View>
            </View>
            <Text style={{ color: t.texto, fontWeight: '700', fontSize: 14, lineHeight: 18, marginTop: 7 }} numberOfLines={2}>{n.titulo}</Text>
          </Pressable>
        ))}
      </ScrollView>
    </View>
  );
}

// Carrossel de capas de vídeo (filmes da semana, jogos ao vivo)
function CarrosselCapas({ ctx, icone, titulo, itens, escuro }) {
  const { t } = ctx;
  if (!itens.length) return null;
  const W = 250; const H = 141;
  const cor = escuro ? '#fff' : t.texto;
  return (
    <View style={{ marginTop: 16, marginBottom: 26, backgroundColor: escuro ? '#161616' : 'transparent', paddingVertical: escuro ? 16 : 0 }}>
      <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8, paddingHorizontal: 14, marginBottom: 10 }}>
        <Ico n={icone} s={19} c={escuro ? '#fff' : COR} /><Text style={{ flex: 1, color: cor, fontSize: 18, fontWeight: '800' }}>{titulo}</Text>
      </View>
      <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={{ paddingHorizontal: 10, gap: 10 }}>
        {itens.map((x, i) => (
          <Pressable key={x.id + i} onPress={x.abrir} style={{ width: W }}>
            <View style={{ width: W, height: H, borderRadius: 16, overflow: 'hidden', backgroundColor: escuro ? '#2a2a2a' : t.linha }}>
              <Image source={{ uri: `https://i.ytimg.com/vi/${x.id}/hqdefault.jpg` }} style={{ width: '100%', height: '100%' }} resizeMode="cover" />
              {!!x.selo && <View style={{ position: 'absolute', left: 10, top: 10, backgroundColor: COR, borderRadius: 6, paddingHorizontal: 7, paddingVertical: 2 }}><Text style={{ color: '#fff', fontWeight: '800', fontSize: 11 }}>{x.selo}</Text></View>}
              <View style={{ position: 'absolute', left: 10, bottom: 10, width: 34, height: 34, borderRadius: 17, backgroundColor: 'rgba(0,0,0,0.6)', alignItems: 'center', justifyContent: 'center' }}><Ico n="play" s={16} c="#fff" /></View>
            </View>
            <Text style={{ color: cor, fontWeight: '700', fontSize: 15, lineHeight: 19, marginTop: 7 }} numberOfLines={2}>{x.nome}</Text>
          </Pressable>
        ))}
      </ScrollView>
    </View>
  );
}
const FilmesDaSemana = ({ ctx }) => (
  <CarrosselCapas ctx={ctx} icone="film-outline" titulo="Filmes da semana" itens={ctx.filmes.map((f, i) => ({ id: f.trailer, nome: f.nome, selo: i === 0 ? 'ESTREIA' : '', abrir: () => ctx.ir({ nome: 'filme', f }) }))} />
);
// Lançamentos dos Streamings (canais oficiais do Brasil). Só o nome da obra; selo NOVO nos 3 primeiros dias.
const marcaCurta = (m) => (m || '').replace(' Brasil', '').replace(' Pictures', '').toUpperCase();
const TrailersStreaming = ({ ctx }) => (
  <CarrosselCapas ctx={ctx} icone="tv-outline" titulo="Lançamentos dos Streamings" itens={(ctx.trailers || []).slice(0, 12).map((v) => ({ id: v.id, nome: v.plataforma ? v.plataforma.replace(' Brasil', '') : (v.nome || v.titulo), selo: '', abrir: () => ctx.ir({ nome: 'trailer', v }) }))} />
);
const JogosAoVivo = ({ ctx }) => (
  <CarrosselCapas ctx={ctx} escuro icone="radio-outline" titulo={MARCA.canalJogos} itens={ctx.jogos.map((j) => ({ id: j.id, nome: j.titulo, abrir: () => ctx.ir({ nome: 'jogo', j }) }))} />
);

// Página de vídeo dentro do app (filme ou jogo): player, título, texto e os outros da lista.
function PaginaVideo({ ctx, titulo, id, nome, texto, lista, filme }) {
  const { t, ir } = ctx;
  return (
    <View style={{ flex: 1 }}>
      <Topo titulo={titulo} esquerda={<Voltar ctx={ctx} />} />
      <ScrollView onScroll={ctx.rolou} scrollEventThrottle={32} contentContainerStyle={{ paddingBottom: 110 }}>
        <Player key={id} id={id} />
        <Text style={{ color: t.texto, fontWeight: '800', fontSize: 22, lineHeight: 27, margin: 14, marginBottom: 6 }}>{nome}</Text>
        {!!filme && <Text style={{ color: t.fraco, marginHorizontal: 14, marginBottom: 8 }}>{[filme.duracao ? `${filme.duracao} min` : '', filme.genero, filme.classificacao ? (filme.classificacao === 'L' ? 'Livre' : `${filme.classificacao} anos`) : ''].filter(Boolean).join(' · ')}</Text>}
        {!!texto && <Text style={{ color: t.texto, fontSize: 16, lineHeight: 24, marginHorizontal: 14 }}>{texto}</Text>}
        {!!filme && !!(filme.sessoes || []).length && <View style={{ marginHorizontal: 14, marginTop: 16 }}>
          <Text style={{ color: t.texto, fontWeight: '800', fontSize: 17, marginBottom: 8 }}>Sessões no Moviecom Jaraguá</Text>
          {filme.sessoes.map((s, i) => (
            <View key={i} style={{ flexDirection: 'row', alignItems: 'center', gap: 8, paddingVertical: 7, borderTopWidth: i ? 1 : 0, borderTopColor: t.linha, flexWrap: 'wrap' }}>
              {!!s.tipo && <Text style={{ color: '#fff', backgroundColor: '#1F4FA3', fontWeight: '700', fontSize: 11, paddingHorizontal: 6, paddingVertical: 2, borderRadius: 4 }}>{s.tipo}</Text>}
              <Text style={{ color: t.fraco, width: 52 }}>{s.sala}</Text>
              {s.horas.map((h) => <Text key={h} style={{ color: t.texto, fontWeight: '700', borderWidth: 1, borderColor: t.linha, borderRadius: 8, paddingHorizontal: 8, paddingVertical: 3 }}>{h}</Text>)}
            </View>
          ))}
          {!!filme.comprar && <Pressable onPress={() => Linking.openURL(filme.comprar)} style={{ backgroundColor: COR, borderRadius: 24, paddingVertical: 13, alignItems: 'center', marginTop: 12 }}>
            <Text style={{ color: '#fff', fontWeight: '800', fontSize: 15 }}>Comprar ingresso</Text>
          </Pressable>}
        </View>}
        {lista.filter((x) => x.id !== id).length > 0 && <Text style={{ color: t.texto, fontWeight: '800', fontSize: 18, margin: 14, marginTop: 22 }}>Mais</Text>}
        {lista.filter((x) => x.id !== id).map((x) => (
          <Pressable key={x.id} onPress={() => { ctx.voltar(); ir(x.dest); }} style={{ flexDirection: 'row', gap: 12, marginHorizontal: 10, marginBottom: 10 }}>
            <Image source={{ uri: `https://i.ytimg.com/vi/${x.id}/hqdefault.jpg` }} style={{ width: 140, height: 79, borderRadius: 12 }} />
            <Text style={{ flex: 1, color: t.texto, fontWeight: '600', lineHeight: 20 }} numberOfLines={3}>{x.nome}</Text>
          </Pressable>
        ))}
      </ScrollView>
    </View>
  );
}

// Políticos: bolinhas com foto (ou iniciais no modelo); quem teve matéria mais recente vem primeiro.
const materiasDe = (noticias, p) => (p.busca ? noticias.filter((n) => new RegExp(`\\b${p.busca}`, 'i').test(`${n.titulo} ${n.resumo} ${(n.html || '').replace(/<[^>]+>/g, ' ')}`)) : []);
function FileiraPoliticos({ ctx }) {
  const { t, noticias, ir } = ctx;
  const lista = (MARCA.politicos || []).map((p) => { const m = materiasDe(noticias, p); return { p, m, ult: m[0] ? new Date(m[0].data).getTime() : 0 }; })
    .sort((a, b) => b.ult - a.ult);
  const iniciais = (s) => s.split(' ').map((x) => x[0]).slice(0, 2).join('').toUpperCase();
  return (
    <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={{ paddingHorizontal: 10, gap: 14, paddingBottom: 12 }}>
      {lista.map(({ p, m }, i) => (
        <Pressable key={p.nome + i} onPress={() => !p.modelo && ir({ nome: 'politico', p })} style={{ width: 68, alignItems: 'center', opacity: p.modelo ? 0.5 : 1 }}>
          <View style={{ width: 64, height: 64, borderRadius: 32, borderWidth: 2.5, borderColor: m.length ? COR : t.linha, padding: 3 }}>
            {p.foto ? <Image source={p.foto} style={{ width: '100%', height: '100%', borderRadius: 30 }} />
              : <View style={{ flex: 1, borderRadius: 30, backgroundColor: t.suave, alignItems: 'center', justifyContent: 'center' }}><Text style={{ color: COR, fontWeight: '800', fontSize: 18 }}>{p.modelo ? '' : iniciais(p.nome)}</Text>{p.modelo && <Ico n="person-outline" s={24} c={COR} />}</View>}
          </View>
          <Text style={{ color: t.texto, fontSize: 12, fontWeight: '600', marginTop: 4 }} numberOfLines={1}>{p.curto}</Text>
          <Text style={{ color: t.fraco, fontSize: 10 }} numberOfLines={1}>{p.cargo}</Text>
        </Pressable>
      ))}
    </ScrollView>
  );
}
// Todos os avisos de falecimento das funerárias, com a foto (as pessoas se reconhecem pela foto).
function PaginaFalecimentos({ ctx }) {
  const { t, noticias } = ctx;
  const lista = noticias.filter(ehLuto);
  return (
    <View style={{ flex: 1 }}>
      <Topo titulo="Falecimentos" esquerda={<Voltar ctx={ctx} />} />
      <ScrollView onScroll={ctx.rolou} scrollEventThrottle={32} contentContainerStyle={{ paddingTop: 10, paddingBottom: 110 }}>
        {lista.length ? lista.map((n) => <Linha key={n.id} ctx={ctx} n={n} />)
          : <Text style={{ color: t.fraco, textAlign: 'center', margin: 30 }}>Nenhum aviso de falecimento nos últimos dias.</Text>}
      </ScrollView>
    </View>
  );
}

function PaginaPolitico({ ctx, p }) {
  const { t, noticias } = ctx;
  const m = materiasDe(noticias, p);
  return (
    <View style={{ flex: 1 }}>
      <Topo titulo={p.curto} esquerda={<Voltar ctx={ctx} />} />
      <ScrollView onScroll={ctx.rolou} scrollEventThrottle={32} contentContainerStyle={{ paddingBottom: 110 }}>
        <View style={{ alignItems: 'center', padding: 18 }}>
          <View style={{ width: 96, height: 96, borderRadius: 48, backgroundColor: t.suave, alignItems: 'center', justifyContent: 'center', overflow: 'hidden' }}>
            {p.foto ? <Image source={p.foto} style={{ width: 96, height: 96 }} /> : <Text style={{ color: COR, fontWeight: '800', fontSize: 30 }}>{p.nome.split(' ').map((x) => x[0]).slice(0, 2).join('')}</Text>}
          </View>
          <Text style={{ color: t.texto, fontWeight: '800', fontSize: 22, marginTop: 10 }}>{p.nome}</Text>
          <Text style={{ color: t.fraco }}>{p.cargo} · {m.length} {m.length === 1 ? 'matéria' : 'matérias'}</Text>
        </View>
        {m.length ? <><CartaoGrande ctx={ctx} n={m[0]} />{m.slice(1).map((n) => <Linha key={n.id} ctx={ctx} n={n} />)}</>
          : <Text style={{ color: t.fraco, textAlign: 'center', margin: 20 }}>Ainda não há matérias recentes com {p.curto}.</Text>}
      </ScrollView>
    </View>
  );
}

// Vídeos: os do YouTube que estão dentro das matérias + o vídeo do dia.
function FaixaVideos({ ctx }) {
  const { t, videos, ir } = ctx;
  if (!videos || !videos.length) return null;
  return (
    <View style={{ marginTop: 22, backgroundColor: '#161616', paddingVertical: 16 }}>
      <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8, paddingHorizontal: 14, marginBottom: 10 }}>
        <Ico n="play-circle-outline" s={19} c="#fff" /><Text style={{ flex: 1, color: '#fff', fontSize: 19, fontWeight: '800' }}>Vídeos</Text>
        <Pressable onPress={() => ir({ nome: 'videos' })} hitSlop={8} style={{ flexDirection: 'row', alignItems: 'center' }}><Text style={{ color: '#fff', fontWeight: '600' }}>Ver todos</Text><Ico n="chevron-forward" s={16} c="#fff" /></Pressable>
      </View>
      <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={{ paddingHorizontal: 10, gap: 10 }}>
        {videos.map((v) => (
          <Pressable key={v.id} onPress={() => ir({ nome: 'videos', id: v.id })} style={{ width: 230 }}>
            <View style={{ width: 230, height: 130, borderRadius: 16, overflow: 'hidden', backgroundColor: '#000' }}>
              <Image source={{ uri: `https://i.ytimg.com/vi/${v.id}/hqdefault.jpg` }} style={{ width: '100%', height: '100%' }} resizeMode="cover" />
              <View style={{ position: 'absolute', left: 10, bottom: 10, width: 34, height: 34, borderRadius: 17, backgroundColor: 'rgba(0,0,0,0.6)', alignItems: 'center', justifyContent: 'center' }}><Ico n="play" s={16} c="#fff" /></View>
            </View>
            <Text style={{ color: '#fff', fontWeight: '600', fontSize: 14, lineHeight: 18, marginTop: 7 }} numberOfLines={2}>{v.titulo}</Text>
          </Pressable>
        ))}
      </ScrollView>
    </View>
  );
}

// Instagram do Araraquara News: carrossel que roda sozinho e para quando a pessoa mexe.
function CarrosselInstagram({ ctx }) {
  const { t, instagram } = ctx;
  const ref = useRef(null); const pos = useRef(0); const pausa = useRef(0);
  const H = 320; const L = Math.round(H * 0.8); const G = 10;
  useEffect(() => {
    if (!instagram || instagram.length < 3) return;
    const id = setInterval(() => {
      if (Date.now() < pausa.current) return;
      pos.current = (pos.current + 1) % (instagram.length - 1);
      ref.current?.scrollTo({ x: pos.current * (L + G), animated: true });
    }, 3200);
    return () => clearInterval(id);
  }, [instagram]);
  if (!instagram || !instagram.length) return null;
  const perfil = 'https://www.instagram.com/araraquara_news/';
  return (
    <View style={{ marginTop: 22 }}>
      <Cabecalho ctx={ctx} icone="logo-instagram" titulo="Instagram" pequeno verTodos={() => Linking.openURL(perfil)} acao="Seguir" />
      <ScrollView ref={ref} horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={{ paddingHorizontal: 10, gap: G }}
        onScrollBeginDrag={() => { pausa.current = Date.now() + 8000; }} onScroll={(e) => { pos.current = Math.round(e.nativeEvent.contentOffset.x / (L + G)); }} scrollEventThrottle={64}>
        {instagram.map((m) => (
          <Pressable key={m.id} onPress={() => Linking.openURL(m.link)} style={{ width: m.video ? Math.round(H * 0.5625) : L, height: H, borderRadius: 16, overflow: 'hidden', backgroundColor: '#000' }}>
            <Image source={{ uri: m.foto }} style={{ width: '100%', height: '100%' }} resizeMode={m.video ? 'cover' : 'contain'} />
            {m.video && <View style={{ position: 'absolute', right: 8, top: 8 }}><Ico n="play" s={18} c="#fff" /></View>}
          </Pressable>
        ))}
      </ScrollView>
    </View>
  );
}

function PodcastFaixa({ ctx }) {
  const { t, podcast } = ctx;
  if (!podcast || !podcast.length) return null;
  return (
    <View style={{ marginTop: 22 }}>
      <Cabecalho ctx={ctx} icone="headset-outline" titulo="Podcast" />
      <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={{ paddingHorizontal: 10, gap: 10 }}>
        {podcast.map((p) => (
          <Pressable key={p.link} onPress={() => Linking.openURL(p.link)} style={{ width: 140 }}>
            {p.capa ? <Image source={{ uri: p.capa }} style={{ width: 140, height: 140, borderRadius: 16 }} /> : <View style={{ width: 140, height: 140, borderRadius: 16, backgroundColor: t.suave, alignItems: 'center', justifyContent: 'center' }}><Ico n="headset-outline" s={40} c={COR} /></View>}
            <Text style={{ color: t.texto, fontWeight: '700', fontSize: 14, marginTop: 7 }} numberOfLines={2}>{p.titulo}</Text>
          </Pressable>
        ))}
      </ScrollView>
    </View>
  );
}

// Espaço de publicidade: banner do AdMob (bloco no marca.js). Na prévia web aparece o lugar reservado;
// no app instalado entra o anúncio real (fase 7, publicidade).
const Patrocinio = ({ ctx }) => (
  <View style={{ alignItems: 'center', marginVertical: 18 }}>
    <Text style={{ color: ctx.t.fraco, fontSize: 10, letterSpacing: 1, marginBottom: 4 }}>PUBLICIDADE</Text>
    <View style={{ width: 320, height: 100, borderRadius: 12, backgroundColor: ctx.t.patro, alignItems: 'center', justifyContent: 'center' }}>
      <Text style={{ color: ctx.t.fraco }}>Anuncie aqui</Text>
    </View>
  </View>
);

// ---------- Matéria (leitura limpa) ----------
// Rodízio de clientes no fim da matéria (como no site): um cliente por matéria aberta, na ordem, com o post mais recente do Instagram.
const CLIENTES_URL = 'https://raw.githubusercontent.com/portalafricas-jpg/automacao-africas/clientes/clientes.json';
function RodizioClientes({ ctx }) {
  const { t } = ctx;
  const [c, setC] = useState(null);
  const [erroImg, setErroImg] = useState(false);
  const [proporcao, setProporcao] = useState(null);
  useEffect(() => {
    let vivo = true;
    (async () => {
      try {
        const r = await fetch(CLIENTES_URL);
        const d = await r.json();
        const lista = (d.clientes || []).filter((x) => x.ativo !== false && x.imagem);
        if (!lista.length) return;
        let prev = parseInt(await AsyncStorage.getItem('an-cliente'), 10);
        const n = isNaN(prev) ? Math.floor(Math.random() * lista.length) : (prev + 1) % lista.length;
        await AsyncStorage.setItem('an-cliente', String(n));
        if (vivo) setC(lista[n]);
      } catch (e) {}
    })();
    return () => { vivo = false; };
  }, []);
  useEffect(() => {
    if (!c?.imagem) return;
    let vivo = true;
    Image.getSize(c.imagem, (w, h) => { if (vivo && w && h) setProporcao(w / h); }, () => {});
    return () => { vivo = false; };
  }, [c]);
  if (!c || erroImg) return null;
  const abrir = (url) => url && Linking.openURL(url);
  // Só o cliente com WhatsApp cadastrado (hoje, o Galpão) tem o botão; o clique passa pelo worker que grava e avisa, igual ao site.
  const zap = c.whatsapp ? 'https://clique-an.africasplay.workers.dev/?w=' + encodeURIComponent(c.whatsapp) + '&c=' + encodeURIComponent(c.nome) + '&u=' + encodeURIComponent(c.usuario) + '&p=' + encodeURIComponent(c.link || '') + '&t=' + encodeURIComponent('Olá! Vi sua publicação no Araraquara News.') : '';
  return (
    <View style={{ marginHorizontal: 18, marginTop: 18, marginBottom: 6 }}>
      <Text style={{ color: t.fraco, fontSize: 11, letterSpacing: 0.5, textTransform: 'uppercase', marginBottom: 8 }}>Publicidade</Text>
      <View style={{ borderRadius: 16, overflow: 'hidden', backgroundColor: t.cartao, borderWidth: 1, borderColor: t.linha }}>
        <Pressable onPress={() => abrir(c.link)} style={{ flexDirection: 'row', alignItems: 'center', gap: 12, padding: 12 }}>
          {!!c.logo && <Image source={{ uri: c.logo }} style={{ width: 44, height: 44, borderRadius: 22, backgroundColor: t.linha }} />}
          <View style={{ flex: 1 }}>
            <Text style={{ color: t.texto, fontWeight: '700', fontSize: 16 }}>{c.nome}</Text>
            <Text style={{ color: t.fraco, fontSize: 14 }}>@{c.usuario}</Text>
          </View>
        </Pressable>
        <Pressable onPress={() => abrir(c.link)}>
          <Image source={{ uri: c.imagem }} onError={() => setErroImg(true)} style={{ width: '100%', aspectRatio: proporcao || 0.5625, backgroundColor: t.linha }} resizeMode="contain" />
        </Pressable>
        <View style={{ padding: 14 }}>
          {!!c.texto && <Text style={{ color: t.texto, fontSize: 15, lineHeight: 22, marginBottom: 12 }}>{c.texto}</Text>}
          <View style={{ flexDirection: 'row', gap: 8 }}>
            {!!zap ? (
              <Pressable onPress={() => abrir(zap)} style={{ flex: 1, alignItems: 'center', paddingVertical: 10, borderRadius: 8, backgroundColor: '#01a340' }}><Text style={{ color: '#fff', fontWeight: '700', fontSize: 13 }}>Fale no WhatsApp</Text></Pressable>
            ) : (
              <Pressable onPress={() => abrir(c.link)} style={{ flex: 1, alignItems: 'center', paddingVertical: 10, borderRadius: 8, borderWidth: 1, borderColor: t.linha }}><Text style={{ color: t.texto, fontWeight: '700', fontSize: 13 }}>Ver no Instagram</Text></Pressable>
            )}
            <Pressable onPress={() => abrir('https://wa.me/5516997907987?text=' + encodeURIComponent('Olá! Vi o anúncio no Araraquara News e quero divulgar minha loja.'))} style={{ flex: 1, alignItems: 'center', paddingVertical: 10, borderRadius: 8, backgroundColor: '#dc1e26' }}><Text style={{ color: '#fff', fontWeight: '700', fontSize: 13 }}>Divulgue sua loja</Text></Pressable>
          </View>
        </View>
      </View>
    </View>
  );
}

function Materia({ ctx, n }) {
  const { t, fonte, trocaFonte, trocaModo, escuro } = ctx;
  const [gaveta, setGaveta] = useState(false);
  const [prog, setProg] = useState(0);
  const bl = blocosTexto(n.html || `<p>${n.resumo || ''}</p>`);
  const credito = n.credito || ENT(((n.html || '').match(/<figcaption[^>]*>([\s\S]*?)<\/figcaption>/i) || [])[1] || '').replace(/<[^>]+>/g, '').trim();
  const quando = (() => { const d = new Date(n.data); if (isNaN(d)) return ''; const m = ['jan', 'fev', 'mar', 'abr', 'mai', 'jun', 'jul', 'ago', 'set', 'out', 'nov', 'dez'][d.getMonth()]; return `${d.getDate()} ${m} ${d.getFullYear()} / ${d.toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' }).replace(':', 'h')}`; })();
  // autor de cada categoria, igual ao painel do site (o app monta a autoria sozinho, pedido do Washington, 30/12/2026)
  const AUTOR_CAT = { cidade: 'Thays Andrade', esporte: 'Washington Andrade', policial: 'Washington Andrade', cultura: 'Larissa Mariano', politica: 'Maria José Trintin Andrade' };
  const autorM = n.autor || AUTOR_CAT[n.cat] || '';
  const pedaco = (x, k, cor) => <Text key={k} onPress={x.href ? () => Linking.openURL(x.href) : undefined}
    style={{ fontWeight: x.b ? '800' : undefined, fontStyle: x.i ? 'italic' : undefined, color: x.href ? COR : cor, textDecorationLine: x.href ? 'underline' : 'none' }}>{x.txt}</Text>;
  let nPar = 0;
  const compartilhar = async () => {
    try {
      if (Platform.OS === 'web' && navigator.share) await navigator.share({ title: n.titulo, url: n.link });
      else await Share.share({ message: `${n.titulo}\n${n.link}` });
    } catch (e) {}
  };
  const rolar = (e) => {
    const { contentOffset, contentSize, layoutMeasurement } = e.nativeEvent;
    const max = contentSize.height - layoutMeasurement.height;
    setProg(max > 0 ? Math.min(1, contentOffset.y / max) : 0);
  };
  return (
    <View style={{ flex: 1, backgroundColor: t.fundo }}>
      <View style={{ flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', paddingHorizontal: 14, paddingVertical: 10 }}>
        <BotaoIcone n="chevron-back" rotulo="Voltar" cor={t.texto} onPress={ctx.voltar} />
        <Text style={{ color: COR, fontWeight: '800', fontSize: 15, flex: 1, textAlign: 'center' }} numberOfLines={1}>{nomeCat(n.cat)}</Text>
        <BotaoIcone n="text-outline" rotulo="Tamanho da letra e modo escuro" cor={t.texto} onPress={() => setGaveta(true)} />
        <View style={{ width: 14 }} />
        <BotaoIcone n="share-social-outline" rotulo="Compartilhar" cor={t.texto} onPress={compartilhar} />
        <View style={{ width: 14 }} />
        <BotaoIcone n={ctx.salvas.some((x) => x.id === n.id) ? 'bookmark' : 'bookmark-outline'} rotulo="Salvar nos favoritos" cor={ctx.salvas.some((x) => x.id === n.id) ? COR : t.texto} onPress={() => ctx.trocaSalva(n)} />
      </View>
      <View style={{ height: 3, backgroundColor: t.linha }}><View style={{ height: 3, width: `${prog * 100}%`, backgroundColor: COR }} /></View>
      <ScrollView onScroll={rolar} scrollEventThrottle={32} contentContainerStyle={{ paddingBottom: 110 }}>
        {!!idVideo(n) ? <View style={{ marginHorizontal: -18 }}><Player id={idVideo(n)} /></View> : (!!n.foto && <FotoInteira uri={leve(n.foto, 1200)} fundo={t.linha} />)}
        {!!n.foto && <Text style={{ color: t.fraco, fontSize: 11, marginHorizontal: 18, marginTop: 5 }}>Foto: {credito || 'Divulgação'}</Text>}
        <View style={{ paddingHorizontal: 18, paddingTop: 12 }}>
          <Text style={{ color: t.texto, fontSize: fonte + 8, fontWeight: '800', lineHeight: (fonte + 8) * 1.22, marginVertical: 6 }}>{n.titulo}</Text>
          {!!n.resumo && <Text style={{ color: t.destaque, fontSize: fonte, lineHeight: fonte * 1.4 }}>{n.resumo}</Text>}
          <View style={{ flexDirection: 'row', alignItems: 'center', gap: 10, marginTop: 14, marginBottom: 12 }}>
            <View style={{ width: 40, height: 40, borderRadius: 20, backgroundColor: t.suave, alignItems: 'center', justifyContent: 'center', overflow: 'hidden' }}>
              {(MARCA.autores || {})[autorM] ? <Image source={typeof (MARCA.autores || {})[autorM] === 'string' ? { uri: leve((MARCA.autores || {})[autorM], 120, 120) } : (MARCA.autores || {})[autorM]} style={{ width: 40, height: 40 }} /> : <Text style={{ fontSize: 22 }}>📰</Text>}
            </View>
            <View style={{ flex: 1 }}>
              <Text style={{ color: t.texto, fontWeight: '800', fontSize: 15 }}>{autorM || 'Redação'}</Text>
              <Text style={{ color: t.fraco, fontSize: 13 }}>{quando}</Text>
            </View>
          </View>
        </View>
        {!!n.audio && <OuvirMateria ctx={ctx} n={n} />}
        <View style={{ paddingHorizontal: 18, paddingTop: 14 }}>
          {bl.map((x, i) => {
            if (x.tipo === 'video' && x.id === idVideo(n)) return null; // já está no topo
            if (x.tipo === 'video') return <View key={i} style={{ marginBottom: 18, borderRadius: 14, overflow: 'hidden', alignItems: 'center', backgroundColor: '#000' }}><Player id={x.id} parado /></View>;
            const pecas = x.partes.map((y, k) => pedaco(y, k, t.texto));
            const anuncio = x.tipo === 'p' && ++nPar === 2;
            return (
              <View key={i}>
                {x.tipo === 'h2' && <Text style={{ color: t.texto, fontSize: fonte + 4, fontWeight: '800', lineHeight: (fonte + 4) * 1.3, marginTop: 6, marginBottom: 10 }}>{x.plano}</Text>}
                {x.tipo === 'h3' && <Text style={{ color: t.texto, fontSize: fonte + 2, fontWeight: '800', lineHeight: (fonte + 2) * 1.3, marginTop: 4, marginBottom: 8 }}>{x.plano}</Text>}
                {x.tipo === 'p' && <Text style={{ color: t.texto, fontSize: fonte, lineHeight: fonte * 1.62, marginBottom: 16 }}>{pecas}</Text>}
                {x.tipo === 'item' && <View style={{ flexDirection: 'row', gap: 8, marginBottom: 8 }}><Text style={{ color: COR, fontSize: fonte, lineHeight: fonte * 1.55 }}>•</Text><Text style={{ flex: 1, color: t.texto, fontSize: fonte, lineHeight: fonte * 1.55 }}>{pecas}</Text></View>}
                {x.tipo === 'cita' && <View style={{ borderLeftWidth: 3, borderLeftColor: COR, paddingLeft: 12, marginBottom: 16 }}><Text style={{ color: t.texto, fontSize: fonte + 1, fontStyle: 'italic', lineHeight: (fonte + 1) * 1.5 }}>{pecas}</Text></View>}
                {anuncio && <Patrocinio ctx={ctx} />}
              </View>
            );
          })}
          <Reacoes ctx={ctx} n={n} compartilhar={compartilhar} />
          <RodizioClientes ctx={ctx} />
          <Patrocinio ctx={ctx} />
        </View>
        {(() => {
          const mais = ctx.noticias.filter((x) => x.cat === n.cat && x.id !== n.id && !ehLuto(x)).slice(0, 5);
          if (!mais.length) return null;
          return <View style={{ marginTop: 14 }}>
            <Cabecalho ctx={ctx} icone={(MARCA.categorias.find((c) => c.id === n.cat) || {}).icone} titulo={`Mais de ${nomeCat(n.cat)}`} verTodos={() => ctx.ir({ nome: 'categoria', id: n.cat })} />
            {mais.map((x) => <Linha key={x.id} ctx={ctx} n={x} />)}
          </View>;
        })()}
      </ScrollView>
      {gaveta && (
        <Pressable onPress={() => setGaveta(false)} style={{ position: 'absolute', top: 0, left: 0, right: 0, bottom: 0, backgroundColor: 'rgba(0,0,0,0.35)', justifyContent: 'flex-end' }}>
          <Pressable style={{ backgroundColor: t.cartao, borderTopLeftRadius: 26, borderTopRightRadius: 26, padding: 22, paddingBottom: 34 }}>
            <View style={{ alignSelf: 'center', width: 40, height: 5, borderRadius: 3, backgroundColor: t.linha, marginBottom: 16 }} />
            <Text style={{ color: t.texto, fontWeight: '800', fontSize: 17, marginBottom: 12 }}>Leitura</Text>
            <View style={{ flexDirection: 'row', alignItems: 'center', gap: 12 }}>
              <Pressable onPress={() => trocaFonte(-1)} style={{ flex: 1, backgroundColor: t.fundo, borderRadius: 16, padding: 14, alignItems: 'center' }}><Text style={{ color: t.texto, fontSize: 15 }}>A−</Text></Pressable>
              <Text style={{ color: t.fraco, width: 40, textAlign: 'center' }}>{fonte}</Text>
              <Pressable onPress={() => trocaFonte(1)} style={{ flex: 1, backgroundColor: t.fundo, borderRadius: 16, padding: 14, alignItems: 'center' }}><Text style={{ color: t.texto, fontSize: 21, fontWeight: '700' }}>A+</Text></Pressable>
            </View>
            <Pressable onPress={() => trocaModo(escuro ? 'claro' : 'escuro')} style={{ flexDirection: 'row', alignItems: 'center', gap: 12, marginTop: 16, backgroundColor: t.fundo, borderRadius: 16, padding: 14 }}>
              <Ico n={escuro ? 'sunny-outline' : 'moon-outline'} s={20} c={t.texto} />
              <Text style={{ color: t.texto, flex: 1, fontSize: 15 }}>{escuro ? 'Modo claro' : 'Modo escuro'}</Text>
            </Pressable>
          </Pressable>
        </Pressable>
      )}
    </View>
  );
}

// Salvar para ler depois e compartilhar, no fim da matéria. (Joinha retirado em 18/12/2026: básico bem feito.)
function Reacoes({ ctx, n, compartilhar }) {
  const { t } = ctx;
  const salva = ctx.salvas.some((x) => x.id === n.id);
  const Bot = ({ ic, txt, ativo, onPress }) => (
    <Pressable onPress={onPress} style={{ flex: 1, alignItems: 'center', gap: 4, paddingVertical: 10 }}>
      <Ico n={ic} s={24} c={ativo ? COR : t.texto} /><Text style={{ color: ativo ? COR : t.fraco, fontSize: 12, fontWeight: '600' }}>{txt}</Text>
    </Pressable>
  );
  return (
    <View style={{ borderTopWidth: 1, borderBottomWidth: 1, borderColor: t.linha, marginTop: 6, marginBottom: 6 }}>
      <Text style={{ color: t.texto, fontWeight: '700', textAlign: 'center', marginTop: 12 }}>Gostou da matéria?</Text>
      <View style={{ flexDirection: 'row' }}>
        <Bot ic={salva ? 'bookmark' : 'bookmark-outline'} txt={salva ? 'Salva' : 'Ler depois'} ativo={salva} onPress={() => ctx.trocaSalva(n)} />
        <Bot ic="share-social-outline" txt="Compartilhar" onPress={compartilhar} />
      </View>
    </View>
  );
}

// Ouvir a matéria: áudio gravado pelo robô com a voz do Radar. Na prévia web toca pelo navegador;
// no app instalado entra o tocador nativo na fase de publicação.
function OuvirMateria({ ctx, n }) {
  const { t } = ctx;
  const ref = useRef(null);
  const [tocando, setTocando] = useState(false);
  const [pos, setPos] = useState(0); const [dur, setDur] = useState(0);
  const [nativo, setNativo] = useState(false);
  useEffect(() => () => { try { ref.current?.pause(); } catch (e) {} }, []);
  const mmss = (x) => `${Math.floor(x / 60)}:${String(Math.floor(x % 60)).padStart(2, '0')}`;
  const alternar = () => {
    if (Platform.OS !== 'web') { setNativo(!nativo); return; }
    if (!ref.current) {
      const a = new window.Audio(API + n.audio);
      a.ontimeupdate = () => setPos(a.currentTime); a.onloadedmetadata = () => setDur(a.duration); a.onended = () => setTocando(false);
      ref.current = a;
    }
    if (tocando) { ref.current.pause(); setTocando(false); } else { ref.current.play(); setTocando(true); }
  };
  const pular = (s) => { if (ref.current) ref.current.currentTime = Math.max(0, ref.current.currentTime + s); };
  return (
    <View>
    <View style={{ marginHorizontal: 18, marginTop: 4, flexDirection: 'row', alignItems: 'center', gap: 12, backgroundColor: t.cartao, borderRadius: 16, padding: 10, borderWidth: 1, borderColor: t.linha }}>
      <Pressable onPress={alternar} accessibilityLabel={tocando ? 'Pausar' : 'Ouvir a matéria'} style={{ width: 44, height: 44, borderRadius: 22, backgroundColor: COR, alignItems: 'center', justifyContent: 'center' }}>
        <Ico n={tocando ? 'pause' : 'play'} s={20} c="#fff" />
      </Pressable>
      <View style={{ flex: 1 }}>
        <Text style={{ color: t.texto, fontWeight: '700' }}>Ouvir a matéria</Text>
        <View style={{ height: 3, borderRadius: 2, backgroundColor: t.linha, marginTop: 7 }}><View style={{ height: 3, borderRadius: 2, backgroundColor: COR, width: dur ? `${(pos / dur) * 100}%` : '0%' }} /></View>
        <Text style={{ color: t.fraco, fontSize: 11, marginTop: 4 }}>{dur ? `${mmss(pos)} / ${mmss(dur)}` : 'Narração em áudio'}</Text>
      </View>
      {tocando && <Pressable onPress={() => pular(-15)} hitSlop={8}><Ico n="play-back-outline" s={20} c={t.texto} /></Pressable>}
      {tocando && <Pressable onPress={() => pular(15)} hitSlop={8}><Ico n="play-forward-outline" s={20} c={t.texto} /></Pressable>}
    </View>
    {Platform.OS !== 'web' && nativo && (
      <View style={{ marginHorizontal: 18, marginTop: 8, height: 56, borderRadius: 14, overflow: 'hidden', backgroundColor: t.cartao }}>
        <WebView originWhitelist={['*']} allowsInlineMediaPlayback mediaPlaybackRequiresUserAction={false} style={{ backgroundColor: 'transparent' }}
          source={{ html: `<html><body style="margin:0;background:transparent;display:flex;align-items:center;height:100vh"><audio controls autoplay src="${API + n.audio}" style="width:100%;height:48px"></audio></body></html>` }} />
      </View>
    )}
    </View>
  );
}

// Foto da matéria no tamanho original: largura da tela, altura pela proporção da própria foto (nada cortado).
function FotoInteira({ uri, fundo }) {
  const [prop, setProp] = useState(16 / 9);
  useEffect(() => { Image.getSize(uri, (w, h) => w && h && setProp(Math.max(0.6, w / h)), () => {}); }, [uri]);
  return <Image source={{ uri }} style={{ width: '100%', aspectRatio: prop, backgroundColor: fundo }} resizeMode="contain" />;
}

// ---------- Monte sua Home ----------
function MonteHome({ ctx, embutido, aoSalvar }) {
  const { t } = ctx;
  const todos = [...MARCA.blocosExtras, ...MARCA.categorias].filter((b) => b.id !== 'onibus');
  const [sel, setSel] = useState(ctx.blocos.filter((b) => b !== 'manchetes' && b !== 'ultimas' && b !== 'onibus'));
  const [oc, setOc] = useState(ctx.ocultos || []);
  const [aviso, setAviso] = useState('');
  const fixo = (id) => id === 'ultimas'; // sempre no fim da Home: só tem o olho, não vai para o topo
  const ordem = [...sel, ...todos.map((b) => b.id).filter((id) => !sel.includes(id) && !oc.includes(id) && !fixo(id)), ...todos.map((b) => b.id).filter((id) => fixo(id) && !oc.includes(id)), ...todos.map((b) => b.id).filter((id) => oc.includes(id))];
  const alterna = (id) => {
    if (oc.includes(id)) return;
    if (sel.includes(id)) { setSel(sel.filter((x) => x !== id)); setAviso(''); return; }
    setSel([...sel, id]); setAviso('');
  };
  const esconde = (id) => {
    if (oc.includes(id)) { setOc(oc.filter((x) => x !== id)); return; }
    setOc([...oc, id]); setSel(sel.filter((x) => x !== id));
  };
  const mover = (id, d) => { const i = sel.indexOf(id); const j = i + d; if (i < 0 || j < 0 || j >= sel.length) return; const c = [...sel]; [c[i], c[j]] = [c[j], c[i]]; setSel(c); };
  const salvar = () => { if (sel.length < MIN_BLOCOS) { setAviso(`Escolha pelo menos ${MIN_BLOCOS} assuntos para o topo.`); return; } ctx.salvarBlocos(sel, oc); if (aoSalvar) aoSalvar(); else ctx.voltar(); };
  return (
    <View style={{ flex: 1 }}>
      {embutido ? <Text style={{ color: t.texto, fontSize: 26, fontWeight: '800', textAlign: 'center', marginTop: 4 }}>Monte seu app</Text>
        : <Topo titulo="Monte seu app" esquerda={<Voltar ctx={ctx} />} />}
      <ScrollView contentContainerStyle={{ padding: 12, paddingBottom: 100 }}>
        <Text style={{ color: COR, fontSize: 17, fontWeight: '700', marginBottom: 8, textAlign: 'center' }}>Ele vai ficar com a sua cara</Text>
        <Text style={{ color: t.fraco, fontSize: 15, marginBottom: 4, textAlign: 'center', lineHeight: 21 }}>Escolha pelo menos {MIN_BLOCOS} assuntos para o topo, na ordem que quiser. Os outros vêm depois.</Text>
        <Text style={{ color: t.fraco, fontSize: 14, marginBottom: 12, textAlign: 'center', lineHeight: 20 }}>Não quer ver um assunto? Toque no <Text style={{ fontWeight: '800', color: t.texto }}>olho</Text>. Alertas urgentes aparecem sempre.</Text>
        {ordem.map((id) => {
          const b = todos.find((x) => x.id === id); if (!b) return null;
          const on = sel.includes(id); const pos = sel.indexOf(id); const esc = oc.includes(id);
          return (
            <View key={id} style={{ flexDirection: 'row', alignItems: 'center', backgroundColor: t.cartao, borderRadius: 18, paddingVertical: 11, paddingHorizontal: 13, marginBottom: 8, gap: 10, opacity: esc ? 0.5 : 1 }}>
              <Ico n={b.icone} s={22} c={on ? COR : t.fraco} />
              <View style={{ flex: 1 }}>
                <Text style={{ color: t.texto, fontSize: 16, fontWeight: '600', textDecorationLine: esc ? 'line-through' : 'none' }}>{b.nome}</Text>
                {!!b.inclui && <Text style={{ color: t.fraco, fontSize: 12, marginTop: 1 }} numberOfLines={1}>{esc ? 'Não aparece no seu app' : b.inclui}</Text>}
              </View>
              {on && <>
                <Pressable onPress={() => mover(id, -1)} hitSlop={8} accessibilityLabel="Subir"><Ico n="chevron-up" s={20} c={pos > 0 ? t.texto : t.linha} /></Pressable>
                <Pressable onPress={() => mover(id, 1)} hitSlop={8} accessibilityLabel="Descer"><Ico n="chevron-down" s={20} c={pos < sel.length - 1 ? t.texto : t.linha} /></Pressable>
              </>}
              <Pressable onPress={() => esconde(id)} hitSlop={8} accessibilityLabel={esc ? 'Mostrar' : 'Esconder'}><Ico n={esc ? 'eye-off-outline' : 'eye-outline'} s={21} c={esc ? COR : t.fraco} /></Pressable>
              {!esc && !fixo(id) && <Chave on={on} onPress={() => alterna(id)} />}
              {!esc && fixo(id) && <View style={{ width: 48 }} />}
            </View>
          );
        })}
        <Text style={{ color: aviso ? COR : t.fraco, textAlign: 'center', marginTop: 4 }}>{aviso || `${sel.length} no topo · mínimo de ${MIN_BLOCOS}${oc.length ? ` · ${oc.length} escondido${oc.length > 1 ? 's' : ''}` : ''}`}</Text>
      </ScrollView>
      <BotaoPrincipal txt={embutido ? 'Entrar no app' : 'Salvar minha Home'} onPress={salvar} estilo={{ position: 'absolute', left: 16, right: 16, bottom: 16 }} />
    </View>
  );
}
const Chave = ({ on, onPress }) => (
  <Pressable onPress={onPress} hitSlop={8} accessibilityRole="switch" accessibilityState={{ checked: on }} style={{ width: 48, height: 28, borderRadius: 14, backgroundColor: on ? COR : '#C8C8C8', padding: 3, alignItems: on ? 'flex-end' : 'flex-start' }}>
    <View style={{ width: 22, height: 22, borderRadius: 11, backgroundColor: '#fff' }} />
  </Pressable>
);

// ---------- Ônibus ----------
// Abas com risquinho vermelho embaixo (padrão do Áfricas), sem pílula.
function AbasRisco({ ctx, itens, atual, escolher }) {
  const { t } = ctx;
  return (
    <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={{ paddingHorizontal: 10, gap: 18 }} style={{ borderBottomWidth: 1, borderBottomColor: t.linha }}>
      {itens.map(([id, nome]) => (
        <Pressable key={id} onPress={() => escolher(id)} accessibilityRole="tab" accessibilityState={{ selected: id === atual }} style={{ paddingTop: 10, paddingBottom: 8, maxWidth: 230 }}>
          <Text style={{ color: id === atual ? t.texto : t.fraco, fontWeight: id === atual ? '800' : '600' }} numberOfLines={1}>{nome}</Text>
          <View style={{ height: 3, borderRadius: 2, marginTop: 7, backgroundColor: id === atual ? COR : 'transparent' }} />
        </Pressable>
      ))}
    </ScrollView>
  );
}

function Onibus({ ctx }) {
  const { t, onibus, favoritas, noticias } = ctx;
  const [busca, setBusca] = useState('');
  const b = semAcento(busca).trim();
  // busca por nome da linha, sentido ou rua do itinerário
  const acha = (l) => !b || semAcento(`${l.nome} ${[...l.util, ...l.sabado, ...l.domingo].map((s) => s.sentido).join(' ')} ${(l.itinerario || []).map((i) => i.ruas.join(' ')).join(' ')}`).includes(b);
  const linhas = onibus.linhas.filter(acha);
  const favs = linhas.filter((l) => favoritas.includes(l.id));
  const resto = linhas.filter((l) => !favoritas.includes(l.id));
  const transito = noticias.filter((n) => /[ôo]nibus|tr[âa]nsito|interdi|obra/i.test(n.titulo)).slice(0, 3);
  const Cab = ({ txt }) => <Text style={{ color: t.texto, fontWeight: '800', fontSize: 18, marginHorizontal: 14, marginTop: 10, marginBottom: 8 }}>{txt}</Text>;
  return (
    <View style={{ flex: 1 }}>
      <Topo titulo="Ônibus" esquerda={<Voltar ctx={ctx} />} />
      <ScrollView onScroll={ctx.rolou} scrollEventThrottle={32} contentContainerStyle={{ paddingBottom: 110 }}>
        <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8, backgroundColor: t.cartao, margin: 10, borderRadius: 24, paddingHorizontal: 14 }}>
          <Ico n="search-outline" s={18} c={t.fraco} />
          <TextInput value={busca} onChangeText={setBusca} placeholder="Buscar linha, bairro ou rua" placeholderTextColor={t.fraco} style={{ flex: 1, color: t.texto, paddingVertical: 11, fontSize: 15 }} />
        </View>
        {(onibus.avisos || []).map((a, i) => (
          <View key={i} style={{ flexDirection: 'row', gap: 8, backgroundColor: '#FFF4E0', marginHorizontal: 10, marginBottom: 8, borderRadius: 16, padding: 12 }}>
            <Ico n="information-circle-outline" s={18} c="#7A4A00" /><Text style={{ color: '#7A4A00', flex: 1 }}>{a}</Text>
          </View>
        ))}
        {!!favs.length && <Cab txt="Favoritas" />}
        {favs.map((l) => <CartaoLinha key={l.id} ctx={ctx} l={l} fav />)}
        <Cab txt={b ? `${linhas.length} ${linhas.length === 1 ? 'linha' : 'linhas'}` : 'Todas as linhas'} />
        {resto.map((l) => <CartaoLinha key={l.id} ctx={ctx} l={l} />)}
        {!linhas.length && <Text style={{ color: t.fraco, textAlign: 'center', margin: 20 }}>Nenhuma linha passa por aí.</Text>}
        <Text style={{ color: t.fraco, fontSize: 12, marginHorizontal: 14, marginTop: 6 }}>Horários da tabela oficial da NovoCard. Previsão: pode variar com o trânsito.</Text>
        {!!transito.length && <Secao ctx={ctx} icone="car-outline" titulo="Trânsito" itens={transito} />}
        <Patrocinio ctx={ctx} />
      </ScrollView>
    </View>
  );
}

// Cartão da linha: próxima partida em destaque (de onde para onde, horário e quanto falta) e um botão claro para abrir.
function CartaoLinha({ ctx, l, fav }) {
  const { t, trocaFavorita, ir } = ctx;
  const p = proximos(l, 1)[0];
  const seguintes = p ? proximasDe((l[diaServico()] || []).find((x) => x.sentido === p.sentido), 3).slice(1) : [];
  const verm = t.escuro ? '#FF8A8A' : MARCA.corEscura;
  return (
    <Pressable onPress={() => ir({ nome: 'linha', id: l.id })} accessibilityRole="button" accessibilityLabel={`${l.nome}: ver horários, ruas e trajeto`} style={{ backgroundColor: t.cartao, marginHorizontal: 10, marginBottom: 10, borderRadius: 18, overflow: 'hidden' }}>
      <View style={{ padding: 14, paddingBottom: 10 }}>
        <View style={{ flexDirection: 'row', alignItems: 'center', gap: 10 }}>
          <Ico n="bus-outline" s={20} c={COR} />
          <Text style={{ flex: 1, color: t.texto, fontWeight: '800', fontSize: 16 }} numberOfLines={2}>{l.nome}</Text>
          <Pressable onPress={() => trocaFavorita(l.id)} hitSlop={10} accessibilityLabel={fav ? 'Tirar dos favoritos' : 'Favoritar'}><Ico n={fav ? 'star' : 'star-outline'} s={22} c={fav ? '#E8A317' : t.fraco} /></Pressable>
        </View>
        {p ? (
          <View style={{ flexDirection: 'row', alignItems: 'flex-end', marginTop: 10, gap: 10 }}>
            <View style={{ flex: 1 }}>
              <Text style={{ color: t.fraco, fontSize: 12, fontWeight: '700' }}>PRÓXIMA PARTIDA</Text>
              <Text style={{ color: t.texto, fontSize: 24, fontWeight: '800' }}>{p.p.h}</Text>
              <Text style={{ color: t.fraco }} numberOfLines={2}>De <Text style={{ color: t.texto, fontWeight: '600' }}>{origem(p.sentido)}</Text> para <Text style={{ color: t.texto, fontWeight: '600' }}>{destino(p.sentido)}</Text></Text>
              {!!seguintes.length && <Text style={{ color: t.fraco, marginTop: 3 }}>Depois: {seguintes.map((x) => x.h).join('  ·  ')}</Text>}
            </View>
            <View style={{ alignItems: 'flex-end' }}>
              <Text style={{ color: t.fraco, fontSize: 12 }}>{p.p.falta > 0 ? 'faltam' : 'saindo'}</Text>
              <Text style={{ color: verm, fontSize: 22, fontWeight: '800' }}>{p.p.falta > 0 ? fmtTempo(p.p.falta) : 'agora'}</Text>
            </View>
          </View>
        ) : <Text style={{ color: t.fraco, marginTop: 8 }}>Sem mais partidas hoje. Veja os horários de amanhã.</Text>}
      </View>
      <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8, borderTopWidth: 1, borderTopColor: t.linha, paddingHorizontal: 14, paddingVertical: 11 }}>
        <Ico n="time-outline" s={17} c={COR} /><Ico n="map-outline" s={17} c={COR} />
        <Text style={{ flex: 1, color: COR, fontWeight: '700' }}>Horários, ruas e trajeto</Text>
        <Ico n="chevron-forward" s={18} c={COR} />
      </View>
    </Pressable>
  );
}

function PaginaLinha({ ctx, id }) {
  const { t, onibus, favoritas, trocaFavorita } = ctx;
  const l = onibus.linhas.find((x) => x.id === id);
  const hoje = diaServico();
  const dias = ['util', 'sabado', 'domingo'].filter((d) => (l && l[d] || []).length);
  const [dia, setDia] = useState(dias.includes(hoje) ? hoje : dias[0]);
  const sentidos = (l && l[dia]) || [];
  const [sel, setSel] = useState(0);
  const [, setTique] = useState(0);
  useEffect(() => { const i = setInterval(() => setTique((x) => x + 1), 30000); return () => clearInterval(i); }, []);
  if (!l) return <View style={{ flex: 1 }}><Topo titulo="Ônibus" esquerda={<Voltar ctx={ctx} />} /><Text style={{ color: t.fraco, margin: 20 }}>Linha não encontrada.</Text></View>;
  const s = sentidos[Math.min(sel, sentidos.length - 1)];
  const ehHoje = dia === hoje;
  const prox = s && ehHoje ? proximasDe(s, 3) : [];
  const it = s ? itinerarioDe(l, s.sentido) : null;
  const siglas = Object.entries(l.siglas || {}).filter(([k]) => s && s.horas.some((h) => h.s === k));
  const fav = favoritas.includes(l.id);
  const meus = ctx.lembretes.filter((x) => x.id === l.id);
  const temLembrete = (h) => s && meus.some((x) => x.h === h && x.sentido === s.sentido && x.dia === dia);
  const Titulo = ({ txt }) => <Text style={{ color: t.texto, fontWeight: '800', fontSize: 17, marginHorizontal: 14, marginTop: 18, marginBottom: 8 }}>{txt}</Text>;
  return (
    <View style={{ flex: 1 }}>
      <Topo titulo="Ônibus" esquerda={<Voltar ctx={ctx} />} direita={<BotaoIcone n={fav ? 'star' : 'star-outline'} rotulo={fav ? 'Tirar dos favoritos' : 'Favoritar'} onPress={() => trocaFavorita(l.id)} cor={fav ? '#FFD36B' : '#fff'} />} />
      <ScrollView onScroll={ctx.rolou} scrollEventThrottle={32} contentContainerStyle={{ paddingBottom: 110 }}>
        <View style={{ paddingHorizontal: 14, paddingTop: 14 }}>
          <Text style={{ color: t.texto, fontSize: 22, fontWeight: '800' }}>{l.nome}</Text>
          {!!l.operadora && <Text style={{ color: t.fraco, marginTop: 4 }}>Operada por {l.operadora}</Text>}
        </View>
        <AbasRisco ctx={ctx} itens={dias.map((d) => [d, d === hoje ? `Hoje · ${NOMES_DIA[d]}` : NOMES_DIA[d]])} atual={dia} escolher={(d) => { setDia(d); setSel(0); }} />
        {sentidos.length > 1 && <AbasRisco ctx={ctx} itens={sentidos.map((x, i) => [i, sentidos.filter((y) => destino(y.sentido) === destino(x.sentido)).length > 1 ? `${origem(x.sentido)} → ${destino(x.sentido)}` : `Para ${destino(x.sentido)}`])} atual={Math.min(sel, sentidos.length - 1)} escolher={setSel} />}
        {s && <>
          <Text style={{ color: t.fraco, marginHorizontal: 14, marginTop: 12 }}>De <Text style={{ color: t.texto, fontWeight: '700' }}>{origem(s.sentido)}</Text> para <Text style={{ color: t.texto, fontWeight: '700' }}>{destino(s.sentido)}</Text></Text>
          {ehHoje && (prox.length ? (
            <View style={{ backgroundColor: t.cartao, marginHorizontal: 10, marginTop: 10, borderRadius: 18, padding: 14 }}>
              <Text style={{ color: t.fraco, fontSize: 12, fontWeight: '700' }}>PRÓXIMA PARTIDA</Text>
              <View style={{ flexDirection: 'row', alignItems: 'baseline', gap: 10, marginTop: 4 }}>
                <Text style={{ color: t.texto, fontSize: 34, fontWeight: '800' }}>{prox[0].h}</Text>
                <Text style={{ color: t.escuro ? '#FF8A8A' : MARCA.corEscura, fontSize: 17, fontWeight: '700' }}>{fmtFaltam(prox[0].falta)}</Text>
              </View>
              {!!prox[0].s && <Text style={{ color: t.fraco }}>{l.siglas[prox[0].s] || prox[0].s}</Text>}
              {prox.length > 1 && <Text style={{ color: t.fraco, marginTop: 6 }}>Depois: {prox.slice(1).map((x) => x.h).join('  ·  ')}</Text>}
            </View>
          ) : <Text style={{ color: t.fraco, marginHorizontal: 14, marginTop: 10 }}>Sem mais partidas hoje neste sentido.</Text>)}
          {ehHoje && it && <Trajeto ctx={ctx} l={l} s={s} it={it} />}
          <MapaLinha ctx={ctx} id={l.id} sentido={s.sentido} />
          <Titulo txt={`Horários · ${NOMES_DIA[dia]}`} />
          <Text style={{ color: t.fraco, marginHorizontal: 14, marginTop: -4, marginBottom: 8 }}>Toque no horário que você pega para criar um lembrete.</Text>
          <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 6, marginHorizontal: 12 }}>
            {s.horas.map((h, i) => {
              const passou = ehHoje && minS(h.h) < agoraS();
              const proxima = ehHoje && prox[0] && prox[0].h === h.h && prox[0].s === h.s;
              return (
                <Pressable key={i} onPress={() => ctx.abrirLembrete({ id: l.id, sentido: s.sentido, h: h.h, dia })} accessibilityLabel={`Lembrete da partida das ${h.h}`} style={{ flexDirection: 'row', alignItems: 'baseline', gap: 2, borderWidth: 1, borderColor: proxima || temLembrete(h.h) ? COR : t.linha, backgroundColor: proxima ? t.suave : 'transparent', borderRadius: 10, paddingHorizontal: 9, paddingVertical: 5, opacity: passou && !temLembrete(h.h) ? 0.4 : 1 }}>
                  {temLembrete(h.h) && <Ico n="alarm-outline" s={12} c={COR} />}
                  <Text style={{ color: t.texto, fontWeight: '700' }}>{h.h}</Text>
                  {!!h.s && <Text style={{ color: COR, fontSize: 10, fontWeight: '800' }}>{h.s}</Text>}
                </Pressable>
              );
            })}
          </View>
          {siglas.map(([k, v]) => <Text key={k} style={{ color: t.fraco, marginHorizontal: 14, marginTop: 8 }}><Text style={{ color: COR, fontWeight: '800' }}>{k}</Text>  {v}</Text>)}
          {!ehHoje && it && <ListaRuas ctx={ctx} it={it} />}
        </>}
        {!!meus.length && <>
          <Titulo txt="Meus lembretes" />
          {meus.map((x, i) => (
            <View key={i} style={{ flexDirection: 'row', alignItems: 'center', gap: 10, backgroundColor: t.cartao, marginHorizontal: 10, marginBottom: 8, borderRadius: 16, padding: 12 }}>
              <Ico n="alarm-outline" s={20} c={COR} />
              <View style={{ flex: 1 }}><Text style={{ color: t.texto, fontWeight: '700' }}>{x.h} · {x.antes} min antes</Text><Text style={{ color: t.fraco, fontSize: 13 }} numberOfLines={1}>{NOMES_DIA[x.dia]} · para {destino(x.sentido)}</Text></View>
              <Pressable onPress={() => ctx.tirarLembrete(x)} hitSlop={8}><Text style={{ color: COR, fontWeight: '700' }}>Tirar</Text></Pressable>
            </View>
          ))}
          {Platform.OS === 'web' && <Text style={{ color: t.fraco, fontSize: 12, marginHorizontal: 14 }}>Na prévia pelo navegador o lembrete fica salvo, mas só toca no app instalado.</Text>}
        </>}
        {(l.notas || []).map((n, i) => <Text key={i} style={{ color: t.fraco, marginHorizontal: 14, marginTop: 10 }}>{n}</Text>)}
        <Text style={{ color: t.fraco, fontSize: 12, marginHorizontal: 14, marginTop: 16 }}>Tabela oficial da NovoCard. A previsão usa os horários da tabela e pode variar com o trânsito.</Text>
        <Patrocinio ctx={ctx} />
      </ScrollView>
    </View>
  );
}

// Itinerário com bolinhas por rua. Previsão pela tabela: o ônibus que saiu mais recentemente avança
// rua a rua no tempo de viagem estimado. Sempre "previsão", nunca posição exata.
function Trajeto({ ctx, l, s, it }) {
  const { t } = ctx;
  const [aberto, setAberto] = useState(false);
  const dur = duracaoDe(l, diaServico(), s);
  const m = agoraS();
  const saiu = [...s.horas].reverse().find((h) => minS(h.h) <= m && m < minS(h.h) + dur);
  const n = it.ruas.length;
  const pos = saiu ? Math.min(n - 1, Math.floor(((m - minS(saiu.h)) / dur) * n)) : -1;
  const ini = aberto ? 0 : Math.max(0, pos - 2);
  const fim = aberto ? n : Math.min(n, (pos < 0 ? 0 : pos) + 4);
  return (
    <View style={{ backgroundColor: t.cartao, marginHorizontal: 10, marginTop: 10, borderRadius: 18, padding: 14 }}>
      <Text style={{ color: t.texto, fontWeight: '800', fontSize: 16 }}>Por onde passa</Text>
      <Text style={{ color: t.fraco, marginTop: 3 }}>{saiu ? `Previsão: o ônibus das ${saiu.h} deve estar perto de ${it.ruas[pos]}` : 'Nenhum ônibus na rua agora neste sentido, pela tabela.'}</Text>
      <View style={{ marginTop: 12 }}>
        {ini > 0 && <Text style={{ color: t.fraco, marginLeft: 26, marginBottom: 6 }}>{ini} {ini === 1 ? 'rua' : 'ruas'} antes</Text>}
        {it.ruas.slice(ini, fim).map((r, k) => {
          const i = ini + k; const feito = i < pos; const aqui = i === pos; const ultimo = i === n - 1;
          return (
            <View key={i} style={{ flexDirection: 'row', gap: 12 }}>
              <View style={{ width: 14, alignItems: 'center' }}>
                <View style={{ width: aqui ? 14 : 10, height: aqui ? 14 : 10, borderRadius: 7, marginTop: aqui ? 2 : 4, borderWidth: 2, borderColor: feito || aqui ? COR : t.linha, backgroundColor: feito ? COR : aqui ? t.cartao : t.cartao }} />
                {!ultimo && <View style={{ width: 2, flex: 1, minHeight: 14, backgroundColor: feito ? COR : t.linha }} />}
              </View>
              <View style={{ flex: 1, paddingBottom: 10, flexDirection: 'row', alignItems: 'center', gap: 6 }}>
                <Text style={{ flex: 1, color: aqui ? t.texto : feito ? t.fraco : t.texto, fontWeight: aqui ? '800' : '400' }}>{r}</Text>
                {aqui && <Ico n="bus-outline" s={16} c={COR} />}
              </View>
            </View>
          );
        })}
      </View>
      {(aberto || n > fim - ini) && <Pressable onPress={() => setAberto(!aberto)} hitSlop={8}><Text style={{ color: COR, fontWeight: '700', marginTop: 2 }}>{aberto ? 'Mostrar menos' : `Ver as ${n} ruas`}</Text></Pressable>}
      {it.obs && <Text style={{ color: t.fraco, fontSize: 12, marginTop: 6 }}>{it.obs}</Text>}
    </View>
  );
}
function ListaRuas({ ctx, it }) {
  const { t } = ctx;
  return (
    <View style={{ backgroundColor: t.cartao, marginHorizontal: 10, marginTop: 14, borderRadius: 18, padding: 14 }}>
      <Text style={{ color: t.texto, fontWeight: '800', fontSize: 16, marginBottom: 8 }}>Por onde passa</Text>
      <Text style={{ color: t.fraco, lineHeight: 21 }}>{it.ruas.join(' · ')}</Text>
    </View>
  );
}

// ---------- Fase 5: mapa, localização e avisos ----------
// Mapa do trajeto (mapa gratuito OpenStreetMap, dentro do app). Traçado do sentido escolhido em vermelho; os outros em cinza.
function MapaLinha({ ctx, id, sentido }) {
  const { t, tracados, pedirTracados } = ctx;
  const [grande, setGrande] = useState(false);
  useEffect(() => { pedirTracados(); }, []);
  const tr = tracados && tracados[id];
  if (!tracados) return <View style={{ height: 220, marginHorizontal: 10, marginTop: 10, borderRadius: 18, backgroundColor: t.cartao, alignItems: 'center', justifyContent: 'center' }}><Text style={{ color: t.fraco }}>Carregando o mapa…</Text></View>;
  if (!tr || !tr.tracado.length) return null;
  let melhor = -1; let nota = 0.34;
  tr.tracado.forEach((x, i) => { const v = parecido(origem(sentido), origem(x.nome.replace(/\s*[\/_-]\s*/g, ' / '))) * 2 + parecido(destino(sentido), destino(x.nome.replace(/\s*[\/_-]\s*/g, ' / '))); if (v > nota) { nota = v; melhor = i; } });
  const dados = JSON.stringify({ linhas: tr.tracado.map((x, i) => ({ p: x.pts, on: melhor < 0 || i === melhor })), pontos: tr.pontos, cor: COR, mexe: grande });
  const html = `<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1"><link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.css"><style>html,body,#m{margin:0;height:100%;background:#e8e8e8}.leaflet-control-attribution{font-size:9px}</style></head><body><div id="m"></div><script src="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.js"></script><script>
var D=${dados};var m=L.map('m',{zoomControl:D.mexe,dragging:D.mexe,scrollWheelZoom:false,doubleClickZoom:D.mexe,touchZoom:true,attributionControl:true});
m.attributionControl.setPrefix(false);
L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:18,attribution:'© OpenStreetMap'}).addTo(m);
var b=[];D.linhas.filter(function(l){return !l.on}).forEach(function(l){L.polyline(l.p,{color:'#888',weight:3,opacity:.55}).addTo(m)});
D.linhas.filter(function(l){return l.on}).forEach(function(l){L.polyline(l.p,{color:D.cor,weight:5,opacity:.95}).addTo(m);b=b.concat(l.p)});
D.pontos.forEach(function(p){L.circleMarker([p.lat,p.lon],{radius:6,color:D.cor,weight:2,fillColor:'#fff',fillOpacity:1}).bindTooltip(p.nome).addTo(m)});
m.fitBounds(b.length?b:[[-21.79,-48.18]],{padding:[18,18]});
</script></body></html>`;
  const h = grande ? 460 : 220;
  const mapa = Platform.OS === 'web' ? <iframe key={html.length + (grande ? 'g' : 'p')} srcDoc={html} title="Mapa da linha" style={{ width: '100%', height: h, border: 0, display: 'block' }} />
    : <WebView key={grande ? 'g' : 'p'} originWhitelist={['*']} source={{ html }} style={{ height: h }} scrollEnabled={false} />;
  return (
    <View style={{ backgroundColor: t.cartao, marginHorizontal: 10, marginTop: 10, borderRadius: 18, overflow: 'hidden' }}>
      <View style={{ flexDirection: 'row', alignItems: 'center', padding: 14, paddingBottom: 10, gap: 8 }}>
        <Ico n="map-outline" s={18} c={COR} />
        <Text style={{ flex: 1, color: t.texto, fontWeight: '800', fontSize: 16 }}>Trajeto no mapa</Text>
        <Pressable onPress={() => setGrande(!grande)} hitSlop={8} style={{ flexDirection: 'row', alignItems: 'center', gap: 4 }}>
          <Ico n={grande ? 'contract-outline' : 'expand-outline'} s={16} c={COR} /><Text style={{ color: COR, fontWeight: '700' }}>{grande ? 'Diminuir' : 'Ampliar'}</Text>
        </Pressable>
      </View>
      {mapa}
      <Text style={{ color: t.fraco, fontSize: 12, padding: 10 }}>{melhor >= 0 ? 'Em vermelho, o caminho deste sentido. Em cinza, as outras variações da linha.' : 'Caminhos da linha, do mapa oficial da NovoCard.'}{grande ? ' Arraste e use dois dedos para aproximar.' : ''}</Text>
    </View>
  );
}

// Folha que sobe de baixo: convite de avisos, avisos da linha favorita e lembrete de partida.
function Folha({ ctx }) {
  const { t, folha, fecharFolha } = ctx;
  if (!folha) return null;
  let corpo = null;
  if (folha.tipo === 'convite') corpo = <ConviteAvisos ctx={ctx} />;
  else if (folha.tipo === 'linha') corpo = <AvisoLinha ctx={ctx} id={folha.id} />;
  else if (folha.tipo === 'lembrete') corpo = <NovoLembrete ctx={ctx} f={folha} />;
  return (
    <View style={{ position: 'absolute', top: 0, left: 0, right: 0, bottom: 0, justifyContent: 'flex-end' }}>
      <Pressable onPress={() => fecharFolha(true)} style={{ position: 'absolute', top: 0, left: 0, right: 0, bottom: 0, backgroundColor: 'rgba(0,0,0,0.45)' }} accessibilityLabel="Fechar" />
      <View style={{ backgroundColor: t.fundo, borderTopLeftRadius: 24, borderTopRightRadius: 24, padding: 20, paddingBottom: 28 }}>
        <View style={{ alignSelf: 'center', width: 40, height: 4, borderRadius: 2, backgroundColor: t.linha, marginBottom: 14 }} />
        {corpo}
      </View>
    </View>
  );
}
const BotoesFolha = ({ ctx, sim, txtSim, nao, txtNao = 'Agora não' }) => (
  <View style={{ flexDirection: 'row', gap: 10, marginTop: 18 }}>
    <Pressable onPress={sim} style={{ flex: 1, backgroundColor: COR, borderRadius: 14, paddingVertical: 13, alignItems: 'center' }}><Text style={{ color: '#fff', fontWeight: '800' }}>{txtSim}</Text></Pressable>
    <Pressable onPress={nao} style={{ flex: 1, borderWidth: 1, borderColor: ctx.t.linha, borderRadius: 14, paddingVertical: 13, alignItems: 'center' }}><Text style={{ color: ctx.t.texto, fontWeight: '700' }}>{txtNao}</Text></Pressable>
  </View>
);
const juntar = (l) => (l.length > 1 ? `${l.slice(0, -1).join(', ')} e ${l[l.length - 1]}` : l[0] || '');

function ConviteAvisos({ ctx }) {
  const { t, blocos, ativarAvisos, fecharFolha } = ctx;
  const nomes = blocos.map((b) => MARCA.categorias.find((c) => c.id === b)).filter(Boolean).slice(0, 4).map((c) => c.nome);
  return (
    <View>
      <View style={{ width: 52, height: 52, borderRadius: 26, borderWidth: 1.5, borderColor: COR, alignItems: 'center', justifyContent: 'center', marginBottom: 12 }}><Ico n="notifications-outline" s={26} c={COR} /></View>
      <Text style={{ color: t.texto, fontWeight: '800', fontSize: 20 }}>Receber os avisos no celular?</Text>
      <Text style={{ color: t.fraco, marginTop: 8, lineHeight: 22, fontSize: 15 }}>As notícias urgentes de Araraquara{nomes.length ? ` e as principais de ${juntar(nomes)}, os assuntos que você escolheu para a sua Home` : ''}. No máximo duas por assunto por dia.</Text>
      <BotoesFolha ctx={ctx} sim={() => ativarAvisos()} txtSim="Quero receber" nao={() => fecharFolha(true)} />
    </View>
  );
}

function AvisoLinha({ ctx, id }) {
  const { t, onibus, ativarAvisos, fecharFolha, ir, perm } = ctx;
  const l = onibus.linhas.find((x) => x.id === id);
  if (!l) return null;
  return (
    <View>
      <View style={{ width: 52, height: 52, borderRadius: 26, borderWidth: 1.5, borderColor: COR, alignItems: 'center', justifyContent: 'center', marginBottom: 12 }}><Ico n="notifications-outline" s={26} c={COR} /></View>
      <Text style={{ color: t.texto, fontWeight: '800', fontSize: 20 }}>Avisos da linha {l.nome}</Text>
      <View style={{ flexDirection: 'row', gap: 10, marginTop: 12 }}><Ico n="swap-horizontal-outline" s={18} c={COR} /><Text style={{ flex: 1, color: t.fraco, lineHeight: 21 }}>Avisamos quando a NovoCard mudar os horários desta linha.</Text></View>
      <View style={{ flexDirection: 'row', gap: 10, marginTop: 10 }}><Ico n="alarm-outline" s={18} c={COR} /><Text style={{ flex: 1, color: t.fraco, lineHeight: 21 }}>Lembrete antes da partida: na página da linha, toque no horário que você pega.</Text></View>
      <BotoesFolha ctx={ctx} sim={() => { if (perm.estado === 'sim') { fecharFolha(false); ir({ nome: 'linha', id }); } else ativarAvisos(() => ir({ nome: 'linha', id })); }} txtSim={perm.estado === 'sim' ? 'Escolher horário' : 'Quero receber'} nao={() => fecharFolha(true)} />
    </View>
  );
}

function NovoLembrete({ ctx, f }) {
  const { t, onibus, criarLembrete, fecharFolha } = ctx;
  const l = onibus.linhas.find((x) => x.id === f.id);
  const [antes, setAntes] = useState(10);
  if (!l) return null;
  return (
    <View>
      <View style={{ width: 52, height: 52, borderRadius: 26, borderWidth: 1.5, borderColor: COR, alignItems: 'center', justifyContent: 'center', marginBottom: 12 }}><Ico n="alarm-outline" s={26} c={COR} /></View>
      <Text style={{ color: t.texto, fontWeight: '800', fontSize: 20 }}>Lembrete da partida das {f.h}</Text>
      <Text style={{ color: t.fraco, marginTop: 6, lineHeight: 21 }}>{l.nome} · de {origem(f.sentido)} para {destino(f.sentido)} · {NOMES_DIA[f.dia]}</Text>
      <Text style={{ color: t.texto, fontWeight: '700', marginTop: 16 }}>Avisar quanto tempo antes?</Text>
      <View style={{ flexDirection: 'row', gap: 8, marginTop: 8 }}>
        {[5, 10, 15, 20].map((m) => (
          <Pressable key={m} onPress={() => setAntes(m)} style={{ flex: 1, borderWidth: 1.5, borderColor: antes === m ? COR : t.linha, backgroundColor: antes === m ? t.suave : 'transparent', borderRadius: 12, paddingVertical: 10, alignItems: 'center' }}>
            <Text style={{ color: antes === m ? COR : t.texto, fontWeight: '800' }}>{m} min</Text>
          </Pressable>
        ))}
      </View>
      <BotoesFolha ctx={ctx} sim={() => criarLembrete({ ...f, antes })} txtSim="Criar lembrete" nao={() => fecharFolha(false)} txtNao="Cancelar" />
    </View>
  );
}

// ---------- Avisos ----------
function Contato({ ctx }) {
  const { t } = ctx;
  const linha = (ic, titulo, texto, url) => (
    <Pressable onPress={() => Linking.openURL(url)} style={{ flexDirection: 'row', alignItems: 'center', backgroundColor: t.cartao, borderRadius: 18, padding: 14, marginBottom: 8, gap: 12 }}>
      <Ico n={ic} s={22} c={COR} />
      <View style={{ flex: 1 }}><Text style={{ color: t.texto, fontWeight: '700', fontSize: 16 }}>{titulo}</Text><Text style={{ color: t.fraco }}>{texto}</Text></View>
      <Ico n="chevron-forward" s={18} c={t.fraco} />
    </Pressable>
  );
  return (
    <View style={{ flex: 1 }}>
      <Topo titulo="Fale conosco" esquerda={<Voltar ctx={ctx} />} />
      <ScrollView contentContainerStyle={{ padding: 10, paddingBottom: 110 }}>
        <Text style={{ color: t.texto, fontSize: 16, marginBottom: 12, paddingHorizontal: 4 }}>Fale com a redação do {MARCA.nome}. Sugestões, críticas, pautas e informações de contato:</Text>
        {linha('mail-outline', 'E-mail', MARCA.contato.email, 'mailto:' + MARCA.contato.email)}
        {linha('logo-whatsapp', 'WhatsApp', MARCA.contato.telefone, MARCA.contato.whatsapp)}
        {linha('call-outline', 'Telefone', MARCA.contato.telefone, 'tel:+5516997907987')}
        {linha('chatbubble-ellipses-outline', 'Formulário de contato no site', 'Assunto, nome, e-mail e mensagem', MARCA.contato.pagina)}
        {linha('globe-outline', 'Site', MARCA.site.replace('https://', ''), MARCA.site)}
        {linha('information-circle-outline', 'Sobre o jornal', 'Quem somos e a equipe', MARCA.contato.sobre)}
        {linha('shield-checkmark-outline', 'Termos de uso e privacidade', 'Como usamos seus dados', MARCA.contato.termos)}
        <Text style={{ color: t.fraco, fontSize: 13, marginTop: 14, paddingHorizontal: 4 }}>Atendimento: segunda a sexta, das 8h30 às 17h30.</Text>
      </ScrollView>
    </View>
  );
}

function Avisos({ ctx }) {
  const { t, avisos, trocaAviso } = ctx;
  const itens = [...MARCA.categorias.map((c) => ({ id: c.id, nome: c.nome, icone: c.icone })), { id: 'onibus', nome: 'Mudança no meu ônibus', icone: 'bus-outline' }, { id: 'videos', nome: 'Vídeo do dia', icone: 'play-circle-outline' }];
  return (
    <View style={{ flex: 1 }}>
      <Topo titulo="Avisos no celular" esquerda={<Voltar ctx={ctx} />} />
      <ScrollView onScroll={ctx.rolou} scrollEventThrottle={32} contentContainerStyle={{ padding: 10, paddingBottom: 110 }}>
        {ctx.perm.estado !== 'sim' && (
          <Pressable onPress={() => ctx.ativarAvisos()} style={{ flexDirection: 'row', alignItems: 'center', gap: 10, backgroundColor: COR, borderRadius: 18, padding: 14, marginBottom: 10 }}>
            <Ico n="notifications-outline" s={22} c="#fff" /><Text style={{ flex: 1, color: '#fff', fontWeight: '800', fontSize: 16 }}>Ligar os avisos no celular</Text><Ico n="chevron-forward" s={18} c="#fff" />
          </Pressable>
        )}
        <Text style={{ color: t.fraco, textAlign: 'center', marginBottom: 10, fontSize: 15 }}>Os assuntos que você escolheu para a Home já vêm ligados. No máximo dois avisos por assunto por dia.</Text>
        <View style={{ flexDirection: 'row', alignItems: 'center', backgroundColor: t.suave, borderRadius: 18, padding: 14, marginBottom: 8, gap: 12 }}>
          <Ico n="flash-outline" s={22} c={COR} />
          <View style={{ flex: 1 }}><Text style={{ color: t.texto, fontWeight: '700', fontSize: 16 }}>Urgente</Text><Text style={{ color: t.fraco }}>Sempre ligado, para todos</Text></View>
          <Ico n="lock-closed-outline" s={18} c={t.fraco} />
        </View>
        {itens.map((i) => (
          <View key={i.id} style={{ flexDirection: 'row', alignItems: 'center', backgroundColor: t.cartao, borderRadius: 18, padding: 14, marginBottom: 8, gap: 12 }}>
            <Ico n={i.icone} s={21} c={avisos[i.id] ? COR : t.fraco} />
            <Text style={{ flex: 1, color: t.texto, fontSize: 16 }}>{i.nome}</Text>
            <Chave on={!!avisos[i.id]} onPress={() => trocaAviso(i.id)} />
          </View>
        ))}
        {Platform.OS === 'web' && <Text style={{ color: t.fraco, textAlign: 'center', marginTop: 8 }}>Na prévia pelo navegador os avisos não chegam. Eles funcionam no app instalado.</Text>}
      </ScrollView>
    </View>
  );
}

// ---------- Categoria e vídeos ----------
function Categoria({ ctx, id }) {
  const { t } = ctx;
  const c = MARCA.categorias.find((x) => x.id === id) || {};
  const [f, setF] = useState(null);
  const todas = ctx.noticias.filter((n) => n.cat === id);
  const filtro = (c.filtros || []).find((x) => x[0] === f);
  const itens = filtro ? todas.filter((n) => new RegExp(filtro[1], 'i').test(`${n.titulo} ${n.resumo}`)) : todas;
  return (
    <View style={{ flex: 1 }}>
      <Topo titulo={c.atalho?.nome || c.nome} esquerda={<Voltar ctx={ctx} />} />
      <ScrollView onScroll={ctx.rolou} scrollEventThrottle={32} contentContainerStyle={{ paddingBottom: 110 }}>
        {!!(c.filtros || []).length && (
          <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={{ padding: 10, gap: 8 }}>
            {[['Tudo'], ...c.filtros].map(([nome]) => {
              const on = (nome === 'Tudo' && !f) || nome === f;
              return <Pressable key={nome} onPress={() => setF(nome === 'Tudo' ? null : nome)} style={{ backgroundColor: on ? COR : t.cartao, borderRadius: 18, paddingHorizontal: 15, paddingVertical: 7 }}><Text style={{ color: on ? '#fff' : t.texto, fontWeight: '600' }}>{nome}</Text></Pressable>;
            })}
          </ScrollView>
        )}
        <View style={{ height: 6 }} />
        {itens.map((n) => <Linha key={n.id} ctx={ctx} n={n} />)}
        {!itens.length && <Text style={{ color: t.fraco, textAlign: 'center', margin: 30 }}>{f ? `Nada de ${f.toLowerCase()} por enquanto.` : 'Ainda não há notícias aqui.'}</Text>}
      </ScrollView>
    </View>
  );
}

function Favoritos({ ctx }) {
  const { t, salvas, favoritas, onibus, blocos, ir } = ctx;
  const linhas = onibus.linhas.filter((l) => favoritas.includes(l.id));
  const assuntos = [...MARCA.blocosExtras, ...MARCA.categorias].filter((b) => blocos.includes(b.id) && b.id !== 'onibus');
  const Cab = ({ ic, txt, acao, onPress }) => (
    <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8, marginHorizontal: 14, marginTop: 18, marginBottom: 8 }}>
      <Ico n={ic} s={19} c={t.texto} /><Text style={{ flex: 1, color: t.texto, fontWeight: '800', fontSize: 18 }}>{txt}</Text>
      {acao && <Pressable onPress={onPress} style={{ flexDirection: 'row', alignItems: 'center', gap: 2 }}><Ico n="add" s={18} c={COR} /><Text style={{ color: COR, fontWeight: '600' }}>{acao}</Text></Pressable>}
    </View>
  );
  return (
    <View style={{ flex: 1 }}>
      <Topo titulo="Favoritos" esquerda={<Voltar ctx={ctx} />} />
      <ScrollView onScroll={ctx.rolou} scrollEventThrottle={32} contentContainerStyle={{ paddingBottom: 110 }}>
        <Cab ic="bookmark-outline" txt="Matérias salvas" />
        {salvas.map((n) => <Linha key={n.id} ctx={ctx} n={n} />)}
        {!salvas.length && <Text style={{ color: t.fraco, marginHorizontal: 14 }}>Na matéria, toque no marcador do alto para guardar e ler depois.</Text>}
        <Cab ic="grid-outline" txt="Meus assuntos" acao="Mudar" onPress={() => ir({ nome: 'monte' })} />
        <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8, marginHorizontal: 10 }}>
          {assuntos.map((a) => <View key={a.id} style={{ flexDirection: 'row', alignItems: 'center', gap: 6, backgroundColor: t.cartao, borderRadius: 18, paddingHorizontal: 12, paddingVertical: 8 }}><Ico n={a.icone} s={16} c={COR} /><Text style={{ color: t.texto }}>{a.nome}</Text></View>)}
        </View>
      </ScrollView>
    </View>
  );
}

function Videos({ ctx, id }) {
  const { videos, t } = ctx;
  const [atual, setAtual] = useState(id || videos[0]?.id);
  const v = videos.find((x) => x.id === atual);
  return (
    <View style={{ flex: 1 }}>
      <Topo titulo="Vídeos" esquerda={<Voltar ctx={ctx} />} />
      {atual ? <Player key={atual} id={atual} /> : null}
      <ScrollView onScroll={ctx.rolou} scrollEventThrottle={32} contentContainerStyle={{ paddingBottom: 110 }}>
        {v && <Text style={{ color: t.texto, fontWeight: '700', fontSize: 17, margin: 14 }}>{v.titulo}</Text>}
        {videos.filter((x) => x.id !== atual).map((x) => (
          <Pressable key={x.id} onPress={() => setAtual(x.id)} style={{ flexDirection: 'row', gap: 12, marginHorizontal: 10, marginBottom: 10 }}>
            <Image source={{ uri: `https://i.ytimg.com/vi/${x.id}/hqdefault.jpg` }} style={{ width: 140, height: 79, borderRadius: 12 }} />
            <Text style={{ flex: 1, color: t.texto, fontWeight: '600', lineHeight: 20 }} numberOfLines={3}>{x.titulo}</Text>
          </Pressable>
        ))}
        {!videos.length && <Text style={{ color: t.fraco, textAlign: 'center', margin: 30 }}>Os vídeos aparecem aqui assim que entrarem nas matérias.</Text>}
      </ScrollView>
    </View>
  );
}

// ---------- Rodapé flutuante que acompanha a Home e encolhe na leitura ----------
function Rodape({ ctx, atual, compacto }) {
  const { t, blocos, ir, noticias } = ctx;
  // Ônibus vem primeiro (utilidade do dia a dia); depois os assuntos na ordem da Home. No máximo 2 atalhos.
  const ordem = blocos.filter((b) => b !== 'onibus' && b !== 'manchetes' && b !== 'ultimas');
  const atalhos = ordem.slice(0, 2).map((b) => {
    if (b === 'onibus') return { id: b, icone: 'bus-outline', nome: 'Ônibus', ir: { nome: 'onibus' } };
    if (b === 'videos') return { id: b, icone: 'play-circle-outline', nome: 'Vídeos', ir: { nome: 'videos' } };
    const c = MARCA.categorias.find((x) => x.id === b);
    return { id: b, icone: c.atalho?.icone || c.icone, nome: c.atalho?.nome || c.nome, ir: { nome: 'categoria', id: b } };
  });
  const temUrgente = noticias.some((n) => n.urgente);
  const itens = [{ id: 'inicio', icone: 'home-outline', nome: 'Início', ir: { nome: 'inicio' }, ponto: temUrgente }, ...atalhos,
    { id: 'favoritos', icone: 'star-outline', nome: 'Favoritos', ir: { nome: 'favoritos' } }, { id: 'mais', icone: 'menu-outline', nome: 'Mais' }];
  const ativo = (i) => i.ir && i.ir.nome === atual.nome && (i.ir.id || null) === (atual.id || null);
  return (
    <View pointerEvents="box-none" style={{ position: 'absolute', left: 0, right: 0, bottom: compacto ? 10 : 14, alignItems: 'center' }}>
      <Vidro t={t} style={{ flexDirection: 'row', borderRadius: 32, paddingVertical: compacto ? 8 : 9, paddingHorizontal: compacto ? 10 : 8, width: compacto ? 260 : '94%', borderWidth: 1, borderColor: t.linha }}>
        {itens.map((i) => {
          const on = ativo(i);
          return (
            <Pressable key={i.id} accessibilityRole="tab" accessibilityLabel={i.nome} accessibilityState={{ selected: on }}
              onPress={() => (i.id === 'inicio' ? ctx.inicio() : i.id === 'mais' ? ctx.abrirMenu() : ir(i.ir))}
              style={{ flex: 1, alignItems: 'center', paddingVertical: 3, borderRadius: 22, backgroundColor: on ? t.suave : 'transparent' }}>
              <View><Ico n={on ? i.icone.replace('-outline', '') : i.icone} s={22} c={on ? COR : t.fraco} />
                {i.ponto && <View style={{ position: 'absolute', right: -3, top: -1, width: 8, height: 8, borderRadius: 4, backgroundColor: COR, borderWidth: 1.5, borderColor: t.cartao }} />}</View>
              {!compacto && <Text style={{ fontSize: 11, marginTop: 2, color: on ? COR : t.fraco, fontWeight: on ? '700' : '500' }} numberOfLines={1}>{i.nome}</Text>}
            </Pressable>
          );
        })}
      </Vidro>
    </View>
  );
}

function Menu({ ctx, fechar }) {
  const { t, ir, trocaModo, modo } = ctx;
  const opcoes = [
    ['grid-outline', 'Monte seu app', () => ir({ nome: 'monte' })],
    ['star-outline', 'Favoritos', () => ir({ nome: 'favoritos' })],
    ['play-circle-outline', 'Vídeos', () => ir({ nome: 'videos' })],
    ['notifications-outline', 'Avisos no celular', () => ir({ nome: 'avisos' })],
    ...MARCA.categorias.map((c) => [c.atalho?.icone || c.icone, c.atalho?.nome === 'Agenda' ? 'Cultura e agenda' : c.nome, () => ir({ nome: 'categoria', id: c.id })]),
    ['mail-outline', 'Fale conosco', () => ir({ nome: 'contato' })],
    ['globe-outline', 'Abrir o site', () => Linking.openURL(MARCA.site)],
  ];
  const modos = [['auto', 'Automático'], ['claro', 'Claro'], ['escuro', 'Escuro']];
  return (
    <Pressable onPress={fechar} style={{ position: 'absolute', top: 0, left: 0, right: 0, bottom: 0, backgroundColor: 'rgba(0,0,0,0.4)' }}>
      <Pressable style={{ width: '80%', height: '100%', backgroundColor: t.fundo }}>
        <View style={{ backgroundColor: COR, padding: 18 }}><Image source={MARCA.logo} style={{ height: 34, width: 34 * MARCA.logoProporcao }} resizeMode="contain" /></View>
        <ScrollView>
          {opcoes.map(([ic, nome, fn]) => (
            <Pressable key={nome} onPress={fn} style={{ flexDirection: 'row', alignItems: 'center', gap: 14, paddingHorizontal: 18, paddingVertical: 14, borderBottomWidth: 1, borderBottomColor: t.linha }}>
              <Ico n={ic} s={21} c={t.fraco} /><Text style={{ color: t.texto, fontSize: 16 }}>{nome}</Text>
            </Pressable>
          ))}
          <Text style={{ color: t.fraco, marginHorizontal: 18, marginTop: 16, marginBottom: 8 }}>Aparência</Text>
          <View style={{ flexDirection: 'row', marginHorizontal: 14, backgroundColor: t.cartao, borderRadius: 16, padding: 4, marginBottom: 30 }}>
            {modos.map(([id, nome]) => (
              <Pressable key={id} onPress={() => trocaModo(id)} style={{ flex: 1, alignItems: 'center', paddingVertical: 9, borderRadius: 12, backgroundColor: modo === id ? COR : 'transparent' }}>
                <Text style={{ color: modo === id ? '#fff' : t.texto, fontWeight: '600' }}>{nome}</Text>
              </Pressable>
            ))}
          </View>
        </ScrollView>
      </Pressable>
    </Pressable>
  );
}
