import { useEffect, useRef, useState } from 'react';
import { View, Text, ScrollView, Image, Pressable, TextInput, Share, Linking, Platform, SafeAreaView, StatusBar, useWindowDimensions, useColorScheme, Animated } from 'react-native';
import { LinearGradient } from 'expo-linear-gradient';
import * as Haptics from 'expo-haptics';
import AsyncStorage from '@react-native-async-storage/async-storage';
import { WebView } from 'react-native-webview';
import { BlurView } from 'expo-blur';
import { Ionicons } from '@expo/vector-icons';
import { MARCA } from './marca';

const COR = MARCA.cor;
const TEMAS = {
  claro: { fundo: '#F5F4F2', cartao: '#FFFFFF', texto: '#1A1A1A', fraco: '#767676', linha: '#E9E7E4', destaque: '#8A5A00', patro: '#EFEDEA', vidro: 'rgba(255,255,255,0.82)', suave: '#FDECEC', escuro: false },
  escuro: { fundo: '#121212', cartao: '#1E1E1E', texto: '#F0F0F0', fraco: '#A0A0A0', linha: '#2B2B2B', destaque: '#E8A317', patro: '#242424', vidro: 'rgba(30,30,30,0.82)', suave: '#3A1515', escuro: true },
};
const MAX_BLOCOS = 5;
const Ico = ({ n, s = 20, c }) => <Ionicons name={n} size={s} color={c} />;
const vibrar = () => { if (Platform.OS !== 'web') Haptics.impactAsync(Haptics.ImpactFeedbackStyle.Light).catch(() => {}); };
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
function categoriaDe(nome) {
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
const minutosLeitura = (ps) => Math.max(1, Math.round(ps.join(' ').split(/\s+/).length / 200));
const mins = (h) => { const [a, b] = h.split(':').map(Number); return a * 60 + b; };
function tabelaDoDia(l) { const d = new Date().getDay(); return d === 0 ? l.domingo || [] : d === 6 ? l.sabado || [] : l.util || []; }
function proximos(l, n = 4) {
  const a = new Date(); const m = a.getHours() * 60 + a.getMinutes();
  return tabelaDoDia(l).filter((h) => mins(h) >= m).slice(0, n).map((h) => ({ h, falta: mins(h) - m }));
}
const fmtFalta = (f) => (f < 60 ? `em ${f} min` : `em ${Math.floor(f / 60)} h ${String(f % 60).padStart(2, '0')}`);
async function guardar(k, v) { try { await AsyncStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }
async function ler(k, p) { try { const v = await AsyncStorage.getItem(k); return v ? JSON.parse(v) : p; } catch (e) { return p; } }

// ---------- app ----------
export default function App() {
  const sistema = useColorScheme();
  const [pronto, setPronto] = useState(false);
  const [tela, setTela] = useState({ nome: 'inicio' });
  const [historico, setHistorico] = useState([]);
  const [visto, setVisto] = useState(false);
  const [blocos, setBlocos] = useState(MARCA.blocosPadrao);
  const [modo, setModo] = useState('auto');
  const [fonte, setFonte] = useState(17);
  const [favoritas, setFavoritas] = useState([]);
  const [salvas, setSalvas] = useState([]);
  const [avisos, setAvisos] = useState({ cidade: true, esporte: true, onibus: true });
  const [menu, setMenu] = useState(false);
  const [compacto, setCompacto] = useState(false);
  const [dados, setDados] = useState({ noticias: [], video: null, tempo: null, onibus: { linhas: [], avisos: [] } });
  const [erro, setErro] = useState('');
  const escuro = modo === 'auto' ? sistema === 'dark' : modo === 'escuro';
  const t = escuro ? TEMAS.escuro : TEMAS.claro;

  useEffect(() => {
    (async () => {
      const forcar = Platform.OS === 'web' && typeof location !== 'undefined' && location.search.includes('abertura');
      setVisto(forcar ? false : await ler('visto', false));
      setBlocos(await ler('blocos', MARCA.blocosPadrao));
      setModo(await ler('modo', 'auto'));
      setFonte(await ler('fonte', 17));
      setFavoritas(await ler('favoritas', []));
      setSalvas(await ler('salvas', []));
      setAvisos(await ler('avisos', { cidade: true, esporte: true, onibus: true }));
      setPronto(true);
    })();
    carregar();
  }, []);

  async function carregar() {
    try {
      const d = await (await fetch(`${Platform.OS === 'web' ? '/api' : MARCA.api}/home`)).json();
      setDados({ ...d, noticias: (d.noticias || []).map((n) => ({ ...n, cat: categoriaDe(n.categoria) })), onibus: d.onibus || { linhas: [], avisos: [] } });
      setErro('');
    } catch (e) { setErro('Sem conexão agora. Toque para tentar de novo.'); }
  }

  const ir = (nova) => { setHistorico((h) => [...h, tela]); setTela(nova); setMenu(false); setCompacto(false); };
  const voltar = () => { const c = [...historico]; setTela(c.pop() || { nome: 'inicio' }); setHistorico(c); setCompacto(false); };
  const inicio = () => { setHistorico([]); setTela({ nome: 'inicio' }); setMenu(false); setCompacto(false); };
  const ultimoY = useRef(0);
  const rolou = (e) => {
    const y = e.nativeEvent.contentOffset.y; const d = y - ultimoY.current;
    if (Math.abs(d) > 12) { setCompacto(d > 0 && y > 80); ultimoY.current = y; }
  };

  const ctx = {
    t, escuro, modo, fonte, ...dados, favoritas, salvas, avisos, blocos, erro, ir, voltar, inicio, rolou, carregar,
    abrirMenu: () => setMenu(true),
    salvarBlocos: (b) => { setBlocos(b); guardar('blocos', b); },
    trocaModo: (m) => { setModo(m); guardar('modo', m); },
    trocaFonte: (d) => { const n = Math.min(26, Math.max(14, fonte + d)); setFonte(n); guardar('fonte', n); },
    trocaFavorita: (id) => { vibrar(); const n = favoritas.includes(id) ? favoritas.filter((x) => x !== id) : [...favoritas, id]; setFavoritas(n); guardar('favoritas', n); },
    trocaSalva: (m) => { vibrar(); const ja = salvas.some((x) => x.id === m.id); const n = ja ? salvas.filter((x) => x.id !== m.id) : [{ ...m, html: m.html }, ...salvas].slice(0, 60); setSalvas(n); guardar('salvas', n); },
    trocaAviso: (id) => { const n = { ...avisos, [id]: !avisos[id] }; setAvisos(n); guardar('avisos', n); },
    concluirAbertura: () => { setVisto(true); guardar('visto', true); },
  };

  if (!pronto) return <View style={{ flex: 1, backgroundColor: COR }} />;
  if (!visto) return <Moldura t={t}><Abertura ctx={ctx} /></Moldura>;

  let conteudo;
  if (tela.nome === 'materia') conteudo = <Materia ctx={ctx} n={tela.n} />;
  else if (tela.nome === 'monte') conteudo = <MonteHome ctx={ctx} />;
  else if (tela.nome === 'onibus') conteudo = <Onibus ctx={ctx} />;
  else if (tela.nome === 'avisos') conteudo = <Avisos ctx={ctx} />;
  else if (tela.nome === 'categoria') conteudo = <Categoria ctx={ctx} id={tela.id} />;
  else if (tela.nome === 'videos') conteudo = <Videos ctx={ctx} />;
  else if (tela.nome === 'favoritos') conteudo = <Favoritos ctx={ctx} />;
  else conteudo = <Inicio ctx={ctx} />;

  return (
    <Moldura t={t}>
      {conteudo}
      {tela.nome !== 'materia' && tela.nome !== 'monte' && <Rodape ctx={ctx} atual={tela} compacto={compacto} />}
      {menu && <Menu ctx={ctx} fechar={() => setMenu(false)} />}
    </Moldura>
  );
}

function Moldura({ t, children }) {
  return (
    <SafeAreaView style={{ flex: 1, backgroundColor: COR }}>
      <StatusBar barStyle="light-content" backgroundColor={COR} />
      <View style={{ flex: 1, backgroundColor: t.fundo, maxWidth: Platform.OS === 'web' ? 520 : undefined, width: '100%', alignSelf: 'center', overflow: 'hidden' }}>{children}</View>
    </SafeAreaView>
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
function Abertura({ ctx }) {
  const { t } = ctx;
  const { width } = useWindowDimensions();
  const w = Math.min(width, 520);
  const ref = useRef(null);
  const [pag, setPag] = useState(0);
  const total = 4;
  const ir = (p) => setPag(p);
  const fim = () => ctx.concluirAbertura();
  const pagina = (filho) => <View style={{ flex: 1, paddingHorizontal: 26 }}>{filho}</View>;
  const Foto = ({ src, children }) => (
    <View style={{ marginHorizontal: -26, height: 360, marginBottom: 18 }}>
      <Image source={src} style={{ position: 'absolute', width: '100%', height: '100%' }} resizeMode="cover" />
      <LinearGradient colors={['rgba(0,0,0,0)', t.fundo]} locations={[0.55, 1]} style={{ position: 'absolute', left: 0, right: 0, top: 0, bottom: 0 }} />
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
        {pag < 3 && <Pressable onPress={() => ir(3)} hitSlop={10} style={{ backgroundColor: 'rgba(0,0,0,0.35)', borderRadius: 16, paddingHorizontal: 14, paddingVertical: 6 }}><Text style={{ color: '#fff', fontSize: 14, fontWeight: '600' }}>Pular</Text></Pressable>}
      </View>
      <View style={{ flex: 1 }}>{[
        pagina(<>
          <Foto src={F.boasVindas}>
            <View style={{ alignSelf: 'center', backgroundColor: COR, borderRadius: 26, paddingVertical: 18, paddingHorizontal: 24 }}>
              <Image source={MARCA.logo} style={{ height: 44, width: 44 * MARCA.logoProporcao }} resizeMode="contain" />
            </View>
          </Foto>
          <Titulo>Boas-vindas ao novo {MARCA.nome}</Titulo>
          <Texto>Notícias da cidade e da região, horários de ônibus e o que importa em Araraquara, tudo num só lugar.</Texto>
        </>),
        pagina(<>
          <View style={{ marginHorizontal: -26, height: 420, marginBottom: 14 }}>
            <Image source={F.onibus} style={{ position: 'absolute', width: '100%', height: 300 }} resizeMode="cover" />
            <LinearGradient colors={['rgba(0,0,0,0.05)', 'rgba(0,0,0,0.35)', t.fundo]} locations={[0, 0.45, 0.72]} style={{ position: 'absolute', left: 0, right: 0, top: 0, bottom: 0 }} />
            <View style={{ position: 'absolute', left: 0, right: 0, bottom: 0 }}><Celular /></View>
          </View>
          <Text style={{ color: COR, fontWeight: '800', textAlign: 'center', letterSpacing: 1, fontSize: 12, marginBottom: 4 }}>EXCLUSIVO</Text>
          <Titulo>Horário na palma da mão</Titulo>
          <Texto>Não perca mais seu ônibus. Veja quanto falta para passar no seu ponto, salve suas linhas e receba aviso quando o horário mudar.</Texto>
        </>),
        pagina(<>
          <Foto src={F.urgente}><Mini ic="flash-outline" a="Urgente" b="Você é o primeiro a saber" /></Foto>
          <Titulo>O que importa, primeiro</Titulo>
          <Texto>Quando algo importante acontece em Araraquara, aparece no alto da tela. E todo dia tem o vídeo do dia para você ficar por dentro.</Texto>
        </>),
        pagina(<View style={{ flex: 1, marginHorizontal: -14, paddingTop: 50 }}><MonteHome ctx={ctx} embutido aoSalvar={fim} /></View>),
      ][pag]}</View>
      {pag !== 3 && (
        <View style={{ padding: 20, gap: 10 }}>
          {pag < 3 && <BotaoPrincipal txt={pag === 0 ? 'Começar' : 'Continuar'} onPress={() => ir(pag + 1)} />}
        </View>
      )}
    </View>
  );
}

// ---------- Início ----------
function Inicio({ ctx }) {
  const { t, noticias, blocos, ir, erro } = ctx;
  const [filtro, setFiltro] = useState('ultimas');
  const cats = blocos.filter((b) => MARCA.categorias.some((c) => c.id === b));
  const lista = filtro === 'ultimas' ? noticias : noticias.filter((n) => n.cat === filtro);
  const manchetes = [...noticias.filter((n) => n.urgente), ...lista.filter((n) => !n.urgente)].slice(0, 5);
  const usados = new Set(manchetes.map((n) => n.id));
  const outras = MARCA.categorias.filter((c) => !cats.includes(c.id));
  return (
    <View style={{ flex: 1 }}>
      <Topo logo titulo={MARCA.nome} esquerda={<BotaoIcone n="menu-outline" rotulo="Menu" onPress={ctx.abrirMenu} />}
        direita={<View style={{ flexDirection: 'row', alignItems: 'center', gap: 12 }}>
          {ctx.tempo && <View accessibilityLabel={`${ctx.tempo.agora} graus, ${ctx.tempo.texto}`} style={{ flexDirection: 'row', alignItems: 'center', gap: 3, opacity: 0.95 }}><Ico n={ctx.tempo.icone} s={16} c="#fff" /><Text style={{ color: '#fff', fontSize: 14, fontWeight: '600' }}>{ctx.tempo.agora}°</Text></View>}
          <BotaoIcone n="notifications-outline" rotulo="Avisos" onPress={() => ir({ nome: 'avisos' })} />
        </View>} />
      <VideoDoDia ctx={ctx} />
      <ScrollView onScroll={ctx.rolou} scrollEventThrottle={32} contentContainerStyle={{ paddingBottom: 110 }}>
        <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={{ padding: 10, gap: 8 }}>
          {[{ id: 'ultimas', nome: 'Últimas' }, ...MARCA.categorias.filter((c) => cats.includes(c.id))].map((c) => (
            <Pressable key={c.id} onPress={() => setFiltro(c.id)} style={{ backgroundColor: filtro === c.id ? COR : t.cartao, borderRadius: 18, paddingHorizontal: 15, paddingVertical: 7 }}>
              <Text style={{ color: filtro === c.id ? '#fff' : t.texto, fontWeight: '600' }}>{c.nome}</Text>
            </Pressable>
          ))}
        </ScrollView>
        {!!erro && <Pressable onPress={ctx.carregar}><Text style={{ color: t.fraco, textAlign: 'center', margin: 10 }}>{erro}</Text></Pressable>}
        {!noticias.length && !erro && <Text style={{ color: t.fraco, textAlign: 'center', margin: 30 }}>Carregando as notícias…</Text>}
        {!!manchetes.length && blocos.includes('manchetes') && <Manchetes ctx={ctx} itens={manchetes} />}
        <Bento ctx={ctx} />
        {blocos.map((b) => {
          const c = MARCA.categorias.find((x) => x.id === b);
          if (!c) return null;
          const itens = noticias.filter((n) => n.cat === b && !usados.has(n.id)).slice(0, 3);
          return itens.length ? <Secao key={b} ctx={ctx} icone={c.icone} titulo={c.nome} itens={itens} verTodos={() => ir({ nome: 'categoria', id: b })} /> : null;
        })}
        <Patrocinio ctx={ctx} />
        {outras.map((c) => {
          const itens = noticias.filter((n) => n.cat === c.id && !usados.has(n.id)).slice(0, 2);
          return itens.length ? <Secao key={c.id} ctx={ctx} icone={c.icone} titulo={c.nome} itens={itens} verTodos={() => ir({ nome: 'categoria', id: c.id })} /> : null;
        })}
      </ScrollView>
    </View>
  );
}

function Bento({ ctx }) {
  const { t, blocos, onibus, favoritas, ir } = ctx;
  if (!blocos.includes('onibus')) return null;
  const linha = onibus.linhas.find((l) => favoritas.includes(l.id));
  const p = linha ? proximos(linha, 1)[0] : null;
  return (
    <Entrar><Pressable onPress={() => ir({ nome: 'onibus' })} style={{ flexDirection: 'row', alignItems: 'center', gap: 12, backgroundColor: t.cartao, borderRadius: 20, padding: 14, marginHorizontal: 10, marginTop: 8 }}>
      <View style={{ width: 44, height: 44, borderRadius: 22, backgroundColor: t.suave, alignItems: 'center', justifyContent: 'center' }}><Ico n="bus-outline" s={22} c={COR} /></View>
      <View style={{ flex: 1 }}>
        {linha ? <>
          <Text style={{ color: t.texto, fontSize: 18, fontWeight: '800' }}>{p ? `Linha ${linha.numero} ${fmtFalta(p.falta)}` : `Linha ${linha.numero}: sem saídas hoje`}</Text>
          <Text style={{ color: t.fraco }} numberOfLines={1}>{linha.nome}{p ? ` · ${p.h}` : ''}</Text>
        </> : <>
          <Text style={{ color: t.texto, fontSize: 16, fontWeight: '700' }}>Meu ônibus</Text>
          <Text style={{ color: t.fraco }}>Toque para escolher sua linha</Text>
        </>}
      </View>
      <Ico n="chevron-forward" s={18} c={t.fraco} />
    </Pressable></Entrar>
  );
}

function VideoDoDia({ ctx }) {
  const { video } = ctx;
  const [aberto, setAberto] = useState(false);
  if (!video || !video.id) return null;
  return (
    <View style={{ backgroundColor: '#1C1C1C' }}>
      <Pressable onPress={() => setAberto(!aberto)} style={{ flexDirection: 'row', alignItems: 'center', padding: 8, gap: 10 }}>
        {!aberto && <Image source={{ uri: `https://i.ytimg.com/vi/${video.id}/hqdefault.jpg` }} style={{ width: 64, height: 36, borderRadius: 6 }} />}
        <View style={{ width: 7, height: 7, borderRadius: 4, backgroundColor: '#FF4D5A' }} />
        <Text style={{ color: '#fff', fontWeight: '600', flex: 1 }} numberOfLines={1}>{aberto ? video.titulo || 'Vídeo do dia' : 'Vídeo do dia'}</Text>
        <Text style={{ color: '#fff' }}>{aberto ? 'Reduzir' : 'Expandir'}</Text><Ico n={aberto ? 'chevron-up' : 'chevron-down'} s={18} c="#fff" />
      </Pressable>
      {aberto && <Player id={video.id} />}
    </View>
  );
}
function Player({ id }) {
  const { width } = useWindowDimensions();
  const w = Math.min(width, 520); const h = Math.round((w * 9) / 16);
  const url = `https://www.youtube-nocookie.com/embed/${id}?autoplay=1&playsinline=1&rel=0`;
  if (Platform.OS === 'web') return <iframe src={url} style={{ width: w, height: h, border: 0 }} allow="autoplay; encrypted-media; fullscreen" allowFullScreen />;
  return <View style={{ width: w, height: h }}><WebView source={{ uri: url }} allowsFullscreenVideo allowsInlineMediaPlayback mediaPlaybackRequiresUserAction={false} /></View>;
}

function Manchetes({ ctx, itens }) {
  const { t, ir } = ctx;
  const { width } = useWindowDimensions();
  const w = Math.min(width, 520) - 20;
  const [pag, setPag] = useState(0);
  return (
    <View style={{ marginBottom: 6 }}>
      <ScrollView horizontal showsHorizontalScrollIndicator={false} snapToInterval={w + 10} snapToAlignment="start" decelerationRate="fast"
        contentContainerStyle={{ paddingLeft: 10, paddingRight: 10 }} onScroll={(e) => setPag(Math.round(e.nativeEvent.contentOffset.x / (w + 10)))} scrollEventThrottle={32}>
        {itens.map((n) => (
          <Pressable key={n.id} onPress={() => ir({ nome: 'materia', n })} style={{ width: w, height: 330, marginRight: 10, backgroundColor: '#333', borderRadius: 24, overflow: 'hidden' }}>
            {!!n.foto && <Image source={{ uri: n.foto }} style={{ position: 'absolute', width: '100%', height: '100%' }} resizeMode="cover" />}
            <LinearGradient colors={['rgba(0,0,0,0)', 'rgba(0,0,0,0.25)', 'rgba(0,0,0,0.85)']} locations={[0.3, 0.55, 1]} style={{ position: 'absolute', left: 0, right: 0, top: 0, bottom: 0 }} />
            {n.urgente && (
              <View style={{ position: 'absolute', left: 12, top: 12, backgroundColor: '#fff', borderRadius: 14, paddingHorizontal: 10, paddingVertical: 4, flexDirection: 'row', alignItems: 'center', gap: 6 }}>
                <View style={{ width: 7, height: 7, borderRadius: 4, backgroundColor: COR }} /><Text style={{ color: MARCA.corEscura, fontWeight: '700', fontSize: 12 }}>Urgente</Text>
              </View>
            )}
            <View style={{ position: 'absolute', left: 16, right: 16, bottom: 16 }}>
              <Text style={{ color: '#fff', opacity: 0.85, fontWeight: '700', marginBottom: 4 }}>{nomeCat(n.cat)}</Text>
              <Text style={{ color: '#fff', fontSize: 22, fontWeight: '800', lineHeight: 27 }} numberOfLines={4}>{n.titulo}</Text>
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
function Secao({ ctx, icone, titulo, itens, verTodos }) {
  const { t } = ctx;
  return (
    <View style={{ marginTop: 14 }}>
      <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8, paddingHorizontal: 14, marginBottom: 8 }}>
        {icone && <Ico n={icone} s={19} c={t.texto} />}
        <Text style={{ flex: 1, color: t.texto, fontSize: 18, fontWeight: '800' }}>{titulo}</Text>
        {verTodos && <Pressable onPress={verTodos} style={{ flexDirection: 'row', alignItems: 'center' }}><Text style={{ color: COR, fontWeight: '600' }}>Ver todos</Text><Ico n="chevron-forward" s={16} c={COR} /></Pressable>}
      </View>
      {itens.map((n) => <Linha key={n.id} ctx={ctx} n={n} />)}
    </View>
  );
}
function Linha({ ctx, n }) {
  const { t, ir } = ctx;
  return (
    <Entrar><Pressable onPress={() => ir({ nome: 'materia', n })} style={{ flexDirection: 'row', gap: 12, backgroundColor: t.cartao, marginHorizontal: 10, marginBottom: 8, borderRadius: 18, padding: 10 }}>
      {n.foto ? <Image source={{ uri: n.foto }} style={{ width: 96, height: 74, borderRadius: 12 }} /> : <View style={{ width: 96, height: 74, borderRadius: 12, backgroundColor: t.linha }} />}
      <View style={{ flex: 1 }}>
        <Text style={{ color: t.texto, fontWeight: '600', fontSize: 15, lineHeight: 20 }} numberOfLines={3}>{n.titulo}</Text>
        <Text style={{ color: t.fraco, marginTop: 4, fontSize: 12 }}>{haQuanto(n.data)}</Text>
      </View>
    </Pressable></Entrar>
  );
}
const Patrocinio = ({ ctx }) => (
  <View style={{ marginHorizontal: 10, marginVertical: 12, borderRadius: 16, borderWidth: 1, borderStyle: 'dashed', borderColor: ctx.t.fraco, padding: 14, alignItems: 'center', backgroundColor: ctx.t.patro }}>
    <Text style={{ color: ctx.t.fraco }}>Espaço do patrocinador</Text>
  </View>
);

// ---------- Matéria (leitura limpa) ----------
function Materia({ ctx, n }) {
  const { t, fonte, trocaFonte, trocaModo, escuro } = ctx;
  const [gaveta, setGaveta] = useState(false);
  const [prog, setProg] = useState(0);
  const ps = paragrafos(n.html || n.resumo);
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
        <Text style={{ color: t.fraco }}>{minutosLeitura(ps)} min de leitura</Text>
        <BotaoIcone n={ctx.salvas.some((x) => x.id === n.id) ? 'bookmark' : 'bookmark-outline'} rotulo="Salvar nos favoritos" cor={ctx.salvas.some((x) => x.id === n.id) ? COR : t.texto} onPress={() => ctx.trocaSalva(n)} />
      </View>
      <View style={{ height: 3, backgroundColor: t.linha }}><View style={{ height: 3, width: `${prog * 100}%`, backgroundColor: COR }} /></View>
      <ScrollView onScroll={rolar} scrollEventThrottle={32} contentContainerStyle={{ paddingBottom: 110 }}>
        <View style={{ paddingHorizontal: 18, paddingTop: 12 }}>
          <Text style={{ color: COR, fontWeight: '700' }}>{nomeCat(n.cat)}</Text>
          <Text style={{ color: t.texto, fontSize: fonte + 8, fontWeight: '800', lineHeight: (fonte + 8) * 1.22, marginVertical: 6 }}>{n.titulo}</Text>
          {!!n.resumo && <Text style={{ color: t.destaque, fontSize: fonte, lineHeight: fonte * 1.4 }}>{n.resumo}</Text>}
          <Text style={{ color: t.fraco, marginVertical: 10 }}>{n.autor ? `Por ${n.autor} · ` : ''}{haQuanto(n.data)}</Text>
        </View>
        {!!n.foto && <Image source={{ uri: n.foto }} style={{ marginHorizontal: 12, height: 220, borderRadius: 18 }} />}
        <View style={{ paddingHorizontal: 18, paddingTop: 14 }}>
          {ps.map((p, i) => (
            <View key={i}>
              <Text style={{ color: t.texto, fontSize: fonte, lineHeight: fonte * 1.62, marginBottom: 16 }}>{p}</Text>
              {i === 1 && <Patrocinio ctx={ctx} />}
            </View>
          ))}
          <Pressable onPress={() => Linking.openURL(n.link)}><Text style={{ color: COR, marginBottom: 10 }}>Ver no site</Text></Pressable>
        </View>
      </ScrollView>
      <View style={{ position: 'absolute', left: 16, right: 16, bottom: 16, flexDirection: 'row', gap: 10 }}>
        <Pressable onPress={() => setGaveta(true)} accessibilityLabel="Tamanho da letra e modo escuro" style={{ width: 56, borderRadius: 28, backgroundColor: t.cartao, alignItems: 'center', justifyContent: 'center', borderWidth: 1, borderColor: t.linha }}>
          <Text style={{ color: t.texto, fontWeight: '800', fontSize: 18 }}>Aa</Text>
        </Pressable>
        <BotaoPrincipal txt="Compartilhe esta matéria" onPress={compartilhar} estilo={{ flex: 1 }} />
      </View>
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

// ---------- Monte sua Home ----------
function MonteHome({ ctx, embutido, aoSalvar }) {
  const { t } = ctx;
  const todos = [...MARCA.blocosExtras, ...MARCA.categorias];
  const [sel, setSel] = useState(ctx.blocos);
  const [aviso, setAviso] = useState('');
  const ordem = [...sel, ...todos.map((b) => b.id).filter((id) => !sel.includes(id))];
  const alterna = (id) => {
    if (sel.includes(id)) { setSel(sel.filter((x) => x !== id)); setAviso(''); return; }
    if (sel.length >= MAX_BLOCOS) { setAviso(`Você já escolheu ${MAX_BLOCOS}. Desligue um para trocar.`); return; }
    setSel([...sel, id]); setAviso('');
  };
  const mover = (id, d) => { const i = sel.indexOf(id); const j = i + d; if (i < 0 || j < 0 || j >= sel.length) return; const c = [...sel]; [c[i], c[j]] = [c[j], c[i]]; setSel(c); };
  const salvar = () => { if (!sel.length) { setAviso('Escolha pelo menos um bloco.'); return; } ctx.salvarBlocos(sel); if (aoSalvar) aoSalvar(); else ctx.voltar(); };
  return (
    <View style={{ flex: 1 }}>
      {embutido ? <Text style={{ color: t.texto, fontSize: 26, fontWeight: '800', textAlign: 'center', marginTop: 4 }}>Monte sua Home</Text>
        : <Topo titulo="Monte sua Home" esquerda={<Voltar ctx={ctx} />} />}
      <ScrollView contentContainerStyle={{ padding: 12, paddingBottom: 100 }}>
        <Text style={{ color: t.fraco, fontSize: 15, marginBottom: 12, textAlign: 'center', lineHeight: 21 }}>Escolha até {MAX_BLOCOS} assuntos para o topo da sua tela e coloque na ordem que quiser. Sem cadastro.</Text>
        {ordem.map((id) => {
          const b = todos.find((x) => x.id === id); const on = sel.includes(id); const pos = sel.indexOf(id);
          return (
            <View key={id} style={{ flexDirection: 'row', alignItems: 'center', backgroundColor: t.cartao, borderRadius: 18, padding: 13, marginBottom: 8, gap: 12 }}>
              <Ico n={b.icone} s={22} c={on ? COR : t.fraco} />
              <Text style={{ flex: 1, color: t.texto, fontSize: 16, fontWeight: '600' }}>{b.nome}</Text>
              {on && <>
                <Pressable onPress={() => mover(id, -1)} hitSlop={8} accessibilityLabel="Subir"><Ico n="chevron-up" s={20} c={pos > 0 ? t.texto : t.linha} /></Pressable>
                <Pressable onPress={() => mover(id, 1)} hitSlop={8} accessibilityLabel="Descer"><Ico n="chevron-down" s={20} c={pos < sel.length - 1 ? t.texto : t.linha} /></Pressable>
              </>}
              <Chave on={on} onPress={() => alterna(id)} />
            </View>
          );
        })}
        <Text style={{ color: aviso ? COR : t.fraco, textAlign: 'center', marginTop: 4 }}>{aviso || `${sel.length} de ${MAX_BLOCOS} escolhidos`}</Text>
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
function Onibus({ ctx }) {
  const { t, onibus, favoritas, noticias } = ctx;
  const [busca, setBusca] = useState('');
  const [aberta, setAberta] = useState(null);
  const b = semAcento(busca);
  const linhas = onibus.linhas.filter((l) => !b || semAcento(`${l.numero} ${l.nome} ${(l.bairros || []).join(' ')}`).includes(b));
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
          <TextInput value={busca} onChangeText={setBusca} placeholder="Buscar linha ou bairro" placeholderTextColor={t.fraco} style={{ flex: 1, color: t.texto, paddingVertical: 11, fontSize: 15 }} />
        </View>
        {onibus.exemplo && <Text style={{ color: t.fraco, marginHorizontal: 14, marginBottom: 6 }}>Horários de exemplo. Os dados da NovoCard entram na próxima etapa.</Text>}
        {(onibus.avisos || []).map((a, i) => (
          <View key={i} style={{ flexDirection: 'row', gap: 8, backgroundColor: '#FFF4E0', marginHorizontal: 10, marginBottom: 8, borderRadius: 16, padding: 12 }}>
            <Ico n="information-circle-outline" s={18} c="#7A4A00" /><Text style={{ color: '#7A4A00', flex: 1 }}>{a}</Text>
          </View>
        ))}
        {!!favs.length && <Cab txt="Favoritas" />}
        {favs.map((l) => <CartaoLinha key={l.id} ctx={ctx} l={l} fav aberta={aberta === l.id} abrir={() => setAberta(aberta === l.id ? null : l.id)} />)}
        <Cab txt="Todas as linhas" />
        {resto.map((l) => <CartaoLinha key={l.id} ctx={ctx} l={l} aberta={aberta === l.id} abrir={() => setAberta(aberta === l.id ? null : l.id)} />)}
        {!linhas.length && <Text style={{ color: t.fraco, textAlign: 'center', margin: 20 }}>Nenhuma linha encontrada.</Text>}
        {!!transito.length && <Secao ctx={ctx} icone="car-outline" titulo="Trânsito" itens={transito} />}
        <Patrocinio ctx={ctx} />
      </ScrollView>
    </View>
  );
}
function CartaoLinha({ ctx, l, fav, aberta, abrir }) {
  const { t, trocaFavorita } = ctx;
  const ps = proximos(l, 4);
  return (
    <Pressable onPress={abrir} style={{ backgroundColor: t.cartao, marginHorizontal: 10, marginBottom: 8, borderRadius: 18, padding: 14 }}>
      <View style={{ flexDirection: 'row', alignItems: 'center', gap: 10 }}>
        <View style={{ backgroundColor: COR, borderRadius: 10, paddingHorizontal: 9, paddingVertical: 3 }}><Text style={{ color: '#fff', fontWeight: '800' }}>{l.numero}</Text></View>
        <Text style={{ flex: 1, color: t.texto, fontWeight: '600' }} numberOfLines={2}>{l.nome}</Text>
        <Pressable onPress={() => trocaFavorita(l.id)} hitSlop={10} accessibilityLabel={fav ? 'Tirar dos favoritos' : 'Favoritar'}><Ico n={fav ? 'star' : 'star-outline'} s={22} c={fav ? '#E8A317' : t.fraco} /></Pressable>
      </View>
      {ps.length ? (
        <View style={{ marginTop: 10 }}>
          <View style={{ alignSelf: 'flex-start', backgroundColor: t.suave, borderRadius: 12, paddingHorizontal: 10, paddingVertical: 4 }}>
            <Text style={{ color: t.escuro ? '#FF8A8A' : MARCA.corEscura, fontWeight: '700' }}>Próximo {ps[0].h} · {fmtFalta(ps[0].falta)}</Text>
          </View>
          <View style={{ flexDirection: 'row', gap: 6, marginTop: 8 }}>
            {ps.slice(1).map((p) => <View key={p.h} style={{ borderWidth: 1, borderColor: t.linha, borderRadius: 12, paddingHorizontal: 10, paddingVertical: 3 }}><Text style={{ color: t.texto }}>{p.h}</Text></View>)}
          </View>
        </View>
      ) : <Text style={{ color: t.fraco, marginTop: 6 }}>Sem mais saídas hoje</Text>}
      {aberta && (
        <View style={{ marginTop: 12, borderTopWidth: 1, borderTopColor: t.linha, paddingTop: 10 }}>
          {[['Dias úteis', l.util], ['Sábado', l.sabado], ['Domingo e feriado', l.domingo]].map(([nome, hs]) => (
            <View key={nome} style={{ marginBottom: 8 }}>
              <Text style={{ color: t.texto, fontWeight: '700', marginBottom: 4 }}>{nome}</Text>
              <Text style={{ color: t.fraco, lineHeight: 20 }}>{(hs || []).join('  ·  ') || 'Não circula'}</Text>
            </View>
          ))}
          <Text style={{ color: t.fraco, fontSize: 12 }}>Horário de saída programado. Pode variar com o trânsito.</Text>
        </View>
      )}
    </Pressable>
  );
}

// ---------- Avisos ----------
function Avisos({ ctx }) {
  const { t, avisos, trocaAviso } = ctx;
  const itens = [...MARCA.categorias.map((c) => ({ id: c.id, nome: c.nome, icone: c.icone })), { id: 'onibus', nome: 'Mudança no meu ônibus', icone: 'bus-outline' }, { id: 'videos', nome: 'Vídeo do dia', icone: 'play-circle-outline' }];
  return (
    <View style={{ flex: 1 }}>
      <Topo titulo="Avisos no celular" esquerda={<Voltar ctx={ctx} />} />
      <ScrollView onScroll={ctx.rolou} scrollEventThrottle={32} contentContainerStyle={{ padding: 10, paddingBottom: 110 }}>
        <Text style={{ color: t.fraco, textAlign: 'center', marginBottom: 10, fontSize: 15 }}>Escolha o que você quer receber.</Text>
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
  const assuntos = [...MARCA.blocosExtras, ...MARCA.categorias].filter((b) => blocos.includes(b.id));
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
        <Cab ic="bus-outline" txt="Minhas linhas" acao="Adicionar" onPress={() => ir({ nome: 'onibus' })} />
        {linhas.map((l) => <CartaoLinha key={l.id} ctx={ctx} l={l} fav aberta={false} abrir={() => ir({ nome: 'onibus' })} />)}
        {!linhas.length && <Text style={{ color: t.fraco, marginHorizontal: 14 }}>Toque na estrela de uma linha para ela aparecer aqui.</Text>}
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

function Videos({ ctx }) {
  const { video, t } = ctx;
  return (
    <View style={{ flex: 1 }}>
      <Topo titulo="Vídeos" esquerda={<Voltar ctx={ctx} />} />
      {video && video.id ? <><Player id={video.id} /><Text style={{ color: t.texto, fontWeight: '700', fontSize: 17, margin: 14 }}>{video.titulo}</Text></>
        : <Text style={{ color: t.fraco, textAlign: 'center', margin: 30 }}>Os vídeos aparecem aqui quando o canal estiver ligado.</Text>}
    </View>
  );
}

// ---------- Rodapé flutuante que acompanha a Home e encolhe na leitura ----------
function Rodape({ ctx, atual, compacto }) {
  const { t, blocos, ir, noticias } = ctx;
  // Ônibus vem primeiro (utilidade do dia a dia); depois os assuntos na ordem da Home. No máximo 2 atalhos.
  const ordem = [...blocos.filter((b) => b === 'onibus'), ...blocos.filter((b) => b !== 'onibus' && b !== 'manchetes')];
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
    ['grid-outline', 'Monte sua Home', () => ir({ nome: 'monte' })],
    ['star-outline', 'Favoritos', () => ir({ nome: 'favoritos' })],
    ['bus-outline', 'Ônibus', () => ir({ nome: 'onibus' })],
    ['play-circle-outline', 'Vídeos', () => ir({ nome: 'videos' })],
    ['notifications-outline', 'Avisos no celular', () => ir({ nome: 'avisos' })],
    ...MARCA.categorias.map((c) => [c.atalho?.icone || c.icone, c.atalho?.nome === 'Agenda' ? 'Cultura e agenda' : c.nome, () => ir({ nome: 'categoria', id: c.id })]),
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
