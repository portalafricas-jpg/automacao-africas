import { useEffect, useMemo, useState } from 'react';
import { View, Text, ScrollView, Image, Pressable, TextInput, Share, Linking, Platform, SafeAreaView, StatusBar, useWindowDimensions } from 'react-native';
import AsyncStorage from '@react-native-async-storage/async-storage';
import { WebView } from 'react-native-webview';
import { MARCA } from './marca';

const COR = MARCA.cor;
const TEMAS = {
  claro: { fundo: '#F6F4F3', cartao: '#FFFFFF', texto: '#1D1D1D', fraco: '#7A7A7A', linha: '#ECECEC', destaque: '#8A5A00', patro: '#F1EFEC' },
  escuro: { fundo: '#141414', cartao: '#1F1F1F', texto: '#EFEFEF', fraco: '#9A9A9A', linha: '#2A2A2A', destaque: '#E8A317', patro: '#262626' },
};
const MAX_BLOCOS = 5;

// ---------- utilidades ----------
function semAcento(s) { return (s || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, ''); }
function categoriaDe(nome) {
  const n = semAcento(nome);
  const c = MARCA.categorias.find((c) => c.chaves.some((k) => n.includes(semAcento(k))));
  return c ? c.id : 'cidade';
}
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
    .replace(/&nbsp;/g, ' ').replace(/&amp;/g, '&').replace(/&quot;/g, '"').replace(/&#39;|&#8217;/g, '’')
    .replace(/&lt;/g, '<').replace(/&gt;/g, '>')
    .split(/\n{2,}/).map((p) => p.trim()).filter(Boolean);
}
const mins = (h) => { const [a, b] = h.split(':').map(Number); return a * 60 + b; };
function tabelaDoDia(linha) {
  const d = new Date().getDay();
  return d === 0 ? linha.domingo || [] : d === 6 ? linha.sabado || [] : linha.util || [];
}
function proximos(linha, n = 4) {
  const agora = new Date(); const m = agora.getHours() * 60 + agora.getMinutes();
  return tabelaDoDia(linha).filter((h) => mins(h) >= m).slice(0, n).map((h) => ({ h, falta: mins(h) - m }));
}
const fmtFalta = (f) => (f < 60 ? `em ${f} min` : `em ${Math.floor(f / 60)} h ${String(f % 60).padStart(2, '0')}`);

async function guardar(chave, valor) { try { await AsyncStorage.setItem(chave, JSON.stringify(valor)); } catch (e) {} }
async function ler(chave, padrao) { try { const v = await AsyncStorage.getItem(chave); return v ? JSON.parse(v) : padrao; } catch (e) { return padrao; } }

// ---------- app ----------
export default function App() {
  const [pronto, setPronto] = useState(false);
  const [tela, setTela] = useState({ nome: 'inicio' });
  const [historico, setHistorico] = useState([]);
  const [blocos, setBlocos] = useState(null);
  const [tema, setTema] = useState('claro');
  const [fonte, setFonte] = useState(17);
  const [favoritas, setFavoritas] = useState([]);
  const [avisos, setAvisos] = useState({ cidade: true, esporte: true, onibus: true });
  const [menu, setMenu] = useState(false);
  const [noticias, setNoticias] = useState([]);
  const [video, setVideo] = useState(null);
  const [onibus, setOnibus] = useState({ linhas: [], avisos: [] });
  const [erro, setErro] = useState('');
  const t = TEMAS[tema];

  useEffect(() => {
    (async () => {
      setBlocos(await ler('blocos', null));
      setTema(await ler('tema', 'claro'));
      setFonte(await ler('fonte', 17));
      setFavoritas(await ler('favoritas', []));
      setAvisos(await ler('avisos', { cidade: true, esporte: true, onibus: true }));
      setPronto(true);
    })();
    carregar();
  }, []);

  async function carregar() {
    try {
      const r = await fetch(`${Platform.OS === 'web' ? '/api' : MARCA.api}/home`);
      const d = await r.json();
      setNoticias((d.noticias || []).map((n) => ({ ...n, cat: categoriaDe(n.categoria) })));
      setVideo(d.video || null);
      setOnibus(d.onibus || { linhas: [], avisos: [] });
      setErro('');
    } catch (e) { setErro('Sem conexão agora. Puxe para atualizar.'); }
  }

  const ir = (nova) => { setHistorico((h) => [...h, tela]); setTela(nova); setMenu(false); };
  const voltar = () => { const c = [...historico]; setTela(c.pop() || { nome: 'inicio' }); setHistorico(c); };
  const inicio = () => { setHistorico([]); setTela({ nome: 'inicio' }); setMenu(false); };
  const salvarBlocos = (b) => { setBlocos(b); guardar('blocos', b); };
  const trocaTema = () => { const n = tema === 'claro' ? 'escuro' : 'claro'; setTema(n); guardar('tema', n); };
  const trocaFonte = (d) => { const n = Math.min(24, Math.max(14, fonte + d)); setFonte(n); guardar('fonte', n); };
  const trocaFavorita = (id) => { const n = favoritas.includes(id) ? favoritas.filter((x) => x !== id) : [...favoritas, id]; setFavoritas(n); guardar('favoritas', n); };
  const trocaAviso = (id) => { const n = { ...avisos, [id]: !avisos[id] }; setAvisos(n); guardar('avisos', n); };

  if (!pronto) return <View style={{ flex: 1, backgroundColor: COR }} />;
  const ctx = { t, tema, fonte, noticias, video, onibus, favoritas, avisos, blocos: blocos || MARCA.blocosPadrao, ir, voltar, inicio, abrirMenu: () => setMenu(true), trocaTema, trocaFonte, trocaFavorita, trocaAviso, salvarBlocos, carregar, erro };

  if (!blocos) return <Moldura t={t}><MonteHome ctx={ctx} primeira /></Moldura>;

  let conteudo;
  if (tela.nome === 'materia') conteudo = <Materia ctx={ctx} n={tela.n} />;
  else if (tela.nome === 'monte') conteudo = <MonteHome ctx={ctx} />;
  else if (tela.nome === 'onibus') conteudo = <Onibus ctx={ctx} />;
  else if (tela.nome === 'avisos') conteudo = <Avisos ctx={ctx} />;
  else if (tela.nome === 'categoria') conteudo = <Categoria ctx={ctx} id={tela.id} />;
  else if (tela.nome === 'videos') conteudo = <Videos ctx={ctx} />;
  else conteudo = <Inicio ctx={ctx} />;

  const comRodape = tela.nome !== 'materia' && tela.nome !== 'monte';
  return (
    <Moldura t={t} escuro={tema === 'escuro'}>
      {conteudo}
      {comRodape && <Rodape ctx={ctx} atual={tela} abrirMenu={() => setMenu(true)} />}
      {menu && <Menu ctx={ctx} fechar={() => setMenu(false)} />}
    </Moldura>
  );
}

function Moldura({ t, escuro, children }) {
  return (
    <SafeAreaView style={{ flex: 1, backgroundColor: COR }}>
      <StatusBar barStyle="light-content" backgroundColor={COR} />
      <View style={{ flex: 1, backgroundColor: t.fundo, maxWidth: Platform.OS === 'web' ? 520 : undefined, width: '100%', alignSelf: 'center' }}>{children}</View>
    </SafeAreaView>
  );
}

function Topo({ ctx, titulo, esquerda, direita, logo }) {
  return (
    <View style={{ backgroundColor: COR, paddingHorizontal: 14, paddingVertical: 12, flexDirection: 'row', alignItems: 'center' }}>
      <View style={{ width: 40 }}>{esquerda}</View>
      {logo ? <View style={{ flex: 1, alignItems: 'center' }}><Image source={MARCA.logo} accessibilityLabel={titulo} style={{ height: 30, width: 30 * MARCA.logoProporcao }} resizeMode="contain" /></View>
        : <Text style={{ flex: 1, textAlign: 'center', color: '#fff', fontSize: 18, fontWeight: '700' }} numberOfLines={1}>{titulo}</Text>}
      <View style={{ width: 40, alignItems: 'flex-end' }}>{direita}</View>
    </View>
  );
}
const BotaoIcone = ({ txt, onPress, cor = '#fff' }) => (
  <Pressable onPress={onPress} hitSlop={10}><Text style={{ color: cor, fontSize: 22 }}>{txt}</Text></Pressable>
);
const Voltar = ({ ctx }) => <BotaoIcone txt="←" onPress={ctx.voltar} />;

// ---------- Início ----------
function Inicio({ ctx }) {
  const { t, noticias, blocos, ir, erro } = ctx;
  const [filtro, setFiltro] = useState('voce');
  const urgentes = noticias.filter((n) => n.urgente);
  const cats = blocos.filter((b) => MARCA.categorias.some((c) => c.id === b));
  const lista = filtro === 'voce' ? noticias : noticias.filter((n) => n.cat === filtro);
  const manchetes = [...urgentes, ...lista.filter((n) => !n.urgente)].slice(0, 5);
  const usados = new Set(manchetes.map((n) => n.id));
  const outras = MARCA.categorias.filter((c) => !cats.includes(c.id));

  return (
    <View style={{ flex: 1 }}>
      <Topo ctx={ctx} logo titulo={MARCA.nome} esquerda={<BotaoIcone txt="☰" onPress={ctx.abrirMenu} />} direita={<BotaoIcone txt="🔔" onPress={() => ir({ nome: 'avisos' })} />} />
      <VideoDoDia ctx={ctx} />
      <ScrollView>
        <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={{ padding: 10, gap: 8 }}>
          {[{ id: 'voce', nome: 'Para você' }, ...MARCA.categorias.filter((c) => cats.includes(c.id))].map((c) => (
            <Pressable key={c.id} onPress={() => setFiltro(c.id)} style={{ backgroundColor: filtro === c.id ? COR : t.cartao, borderRadius: 18, paddingHorizontal: 14, paddingVertical: 7 }}>
              <Text style={{ color: filtro === c.id ? '#fff' : t.texto, fontWeight: '600' }}>{c.nome}</Text>
            </Pressable>
          ))}
        </ScrollView>
        {!!erro && <Text style={{ color: t.fraco, textAlign: 'center', margin: 10 }}>{erro}</Text>}
        {!noticias.length && !erro && <Text style={{ color: t.fraco, textAlign: 'center', margin: 30 }}>Carregando as notícias…</Text>}
        {blocos.map((b) => {
          if (b === 'manchetes') return manchetes.length ? <Manchetes key={b} ctx={ctx} itens={manchetes} /> : null;
          if (b === 'onibus') return <CartaoOnibus key={b} ctx={ctx} />;
          if (b === 'videos') return null;
          const c = MARCA.categorias.find((x) => x.id === b);
          const itens = noticias.filter((n) => n.cat === b && !usados.has(n.id)).slice(0, 3);
          return c && itens.length ? <Secao key={b} ctx={ctx} titulo={`${c.icone} ${c.nome}`} itens={itens} verTodos={() => ir({ nome: 'categoria', id: b })} /> : null;
        })}
        <Patrocinio ctx={ctx} />
        {outras.map((c) => {
          const itens = noticias.filter((n) => n.cat === c.id).slice(0, 2);
          return itens.length ? <Secao key={c.id} ctx={ctx} titulo={`${c.icone} ${c.nome}`} itens={itens} verTodos={() => ir({ nome: 'categoria', id: c.id })} /> : null;
        })}
        <Pressable onPress={ctx.carregar} style={{ alignSelf: 'center', margin: 18 }}><Text style={{ color: COR, fontWeight: '600' }}>Atualizar notícias</Text></Pressable>
      </ScrollView>
    </View>
  );
}

function VideoDoDia({ ctx }) {
  const { video, t } = ctx;
  const [aberto, setAberto] = useState(false);
  if (!video || !video.id) return null;
  const capa = `https://i.ytimg.com/vi/${video.id}/hqdefault.jpg`;
  return (
    <View style={{ backgroundColor: '#222' }}>
      <Pressable onPress={() => setAberto(!aberto)} style={{ flexDirection: 'row', alignItems: 'center', padding: 8, gap: 10 }}>
        {!aberto && <Image source={{ uri: capa }} style={{ width: 64, height: 36, borderRadius: 6 }} />}
        <Text style={{ color: '#ff4d5a' }}>●</Text>
        <Text style={{ color: '#fff', fontWeight: '600', flex: 1 }} numberOfLines={1}>{aberto ? video.titulo || 'Vídeo do dia' : 'Vídeo do dia'}</Text>
        <Text style={{ color: '#fff' }}>{aberto ? 'Reduzir ▴' : 'Expandir ▾'}</Text>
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
    <View style={{ marginBottom: 8 }}>
      <ScrollView horizontal pagingEnabled showsHorizontalScrollIndicator={false} snapToInterval={w + 10} decelerationRate="fast"
        contentContainerStyle={{ paddingHorizontal: 10, gap: 10 }} onScroll={(e) => setPag(Math.round(e.nativeEvent.contentOffset.x / (w + 10)))} scrollEventThrottle={32}>
        {itens.map((n) => (
          <Pressable key={n.id} onPress={() => ir({ nome: 'materia', n })} style={{ width: w, backgroundColor: t.cartao, borderRadius: 18, overflow: 'hidden' }}>
            <View>
              {n.foto ? <Image source={{ uri: n.foto }} style={{ width: '100%', height: 190 }} /> : <View style={{ height: 120, backgroundColor: t.linha }} />}
              {n.urgente && (
                <View style={{ position: 'absolute', left: 10, top: 10, backgroundColor: '#fff', borderRadius: 14, paddingHorizontal: 10, paddingVertical: 4, flexDirection: 'row', alignItems: 'center', gap: 5 }}>
                  <Text style={{ color: COR, fontSize: 10 }}>●</Text><Text style={{ color: MARCA.corEscura, fontWeight: '700', fontSize: 12 }}>Urgente</Text>
                </View>
              )}
            </View>
            <View style={{ padding: 12 }}>
              <Text style={{ color: t.texto, fontSize: 18, fontWeight: '700', lineHeight: 23 }} numberOfLines={3}>{n.titulo}</Text>
              <Text style={{ color: t.fraco, marginTop: 6 }}>{haQuanto(n.data)} · {MARCA.categorias.find((c) => c.id === n.cat)?.nome}</Text>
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

function Secao({ ctx, titulo, itens, verTodos }) {
  const { t } = ctx;
  return (
    <View style={{ marginTop: 10 }}>
      <View style={{ flexDirection: 'row', justifyContent: 'space-between', paddingHorizontal: 14, marginBottom: 8 }}>
        <Text style={{ color: t.texto, fontSize: 17, fontWeight: '700' }}>{titulo}</Text>
        <Pressable onPress={verTodos}><Text style={{ color: COR, fontWeight: '600' }}>Ver todos ›</Text></Pressable>
      </View>
      {itens.map((n) => <Linha key={n.id} ctx={ctx} n={n} />)}
    </View>
  );
}
function Linha({ ctx, n }) {
  const { t, ir } = ctx;
  return (
    <Pressable onPress={() => ir({ nome: 'materia', n })} style={{ flexDirection: 'row', gap: 12, backgroundColor: t.cartao, marginHorizontal: 10, marginBottom: 8, borderRadius: 16, padding: 10 }}>
      {n.foto ? <Image source={{ uri: n.foto }} style={{ width: 92, height: 70, borderRadius: 12 }} /> : <View style={{ width: 92, height: 70, borderRadius: 12, backgroundColor: t.linha }} />}
      <View style={{ flex: 1 }}>
        <Text style={{ color: t.texto, fontWeight: '600', fontSize: 15, lineHeight: 20 }} numberOfLines={3}>{n.titulo}</Text>
        <Text style={{ color: t.fraco, marginTop: 4, fontSize: 12 }}>{haQuanto(n.data)}</Text>
      </View>
    </Pressable>
  );
}
const Patrocinio = ({ ctx }) => (
  <View style={{ marginHorizontal: 10, marginVertical: 10, borderRadius: 14, borderWidth: 1, borderStyle: 'dashed', borderColor: ctx.t.fraco, padding: 14, alignItems: 'center', backgroundColor: ctx.t.patro }}>
    <Text style={{ color: ctx.t.fraco }}>Espaço do patrocinador</Text>
  </View>
);

// ---------- Matéria ----------
function Materia({ ctx, n }) {
  const { t, fonte, trocaFonte, trocaTema, tema } = ctx;
  const ps = paragrafos(n.html || n.resumo);
  const compartilhar = async () => {
    try {
      if (Platform.OS === 'web' && navigator.share) await navigator.share({ title: n.titulo, url: n.link });
      else await Share.share({ message: `${n.titulo}\n${n.link}` });
    } catch (e) {}
  };
  return (
    <View style={{ flex: 1, backgroundColor: t.fundo }}>
      <View style={{ flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', padding: 12, backgroundColor: t.fundo }}>
        <BotaoIcone txt="←" cor={t.texto} onPress={ctx.voltar} />
        <View style={{ flexDirection: 'row', backgroundColor: t.cartao, borderRadius: 18 }}>
          <Pressable onPress={() => trocaFonte(-1)} style={{ paddingHorizontal: 12, paddingVertical: 5 }}><Text style={{ color: t.texto }}>A−</Text></Pressable>
          <Pressable onPress={() => trocaFonte(1)} style={{ paddingHorizontal: 12, paddingVertical: 5 }}><Text style={{ color: t.texto, fontWeight: '700' }}>A+</Text></Pressable>
        </View>
        <BotaoIcone txt={tema === 'claro' ? '🌙' : '☀️'} onPress={trocaTema} />
      </View>
      <ScrollView contentContainerStyle={{ paddingBottom: 90 }}>
        <View style={{ paddingHorizontal: 16 }}>
          <Text style={{ color: COR, fontWeight: '700' }}>{MARCA.categorias.find((c) => c.id === n.cat)?.nome}</Text>
          <Text style={{ color: t.texto, fontSize: fonte + 7, fontWeight: '800', lineHeight: (fonte + 7) * 1.25, marginVertical: 6 }}>{n.titulo}</Text>
          {!!n.resumo && <Text style={{ color: t.destaque, fontSize: fonte, lineHeight: fonte * 1.4 }}>{n.resumo}</Text>}
          <Text style={{ color: t.fraco, marginVertical: 8 }}>{n.autor ? `Por ${n.autor} · ` : ''}{haQuanto(n.data)}</Text>
        </View>
        {!!n.foto && <Image source={{ uri: n.foto }} style={{ marginHorizontal: 12, height: 220, borderRadius: 16 }} />}
        <View style={{ paddingHorizontal: 16, paddingTop: 12 }}>
          {ps.map((p, i) => (
            <View key={i}>
              <Text style={{ color: t.texto, fontSize: fonte, lineHeight: fonte * 1.6, marginBottom: 14 }}>{p}</Text>
              {i === 1 && <Patrocinio ctx={ctx} />}
            </View>
          ))}
          <Pressable onPress={() => Linking.openURL(n.link)}><Text style={{ color: COR, marginBottom: 10 }}>Ver no site</Text></Pressable>
        </View>
      </ScrollView>
      <Pressable onPress={compartilhar} style={{ position: 'absolute', left: 16, right: 16, bottom: 16, backgroundColor: COR, borderRadius: 26, padding: 14, alignItems: 'center' }}>
        <Text style={{ color: '#fff', fontWeight: '700', fontSize: 16 }}>Compartilhe esta matéria  ↗</Text>
      </Pressable>
    </View>
  );
}

// ---------- Monte sua Home ----------
function MonteHome({ ctx, primeira }) {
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
  const mover = (id, d) => {
    const i = sel.indexOf(id); const j = i + d;
    if (i < 0 || j < 0 || j >= sel.length) return;
    const c = [...sel]; [c[i], c[j]] = [c[j], c[i]]; setSel(c);
  };
  return (
    <View style={{ flex: 1 }}>
      <Topo ctx={ctx} titulo="Monte sua Home" esquerda={primeira ? null : <Voltar ctx={ctx} />} />
      <ScrollView contentContainerStyle={{ padding: 12, paddingBottom: 100 }}>
        <Text style={{ color: t.fraco, fontSize: 15, marginBottom: 12, textAlign: 'center' }}>Escolha até {MAX_BLOCOS} blocos para o topo da sua tela e coloque na ordem que quiser. Sem cadastro.</Text>
        {ordem.map((id) => {
          const b = todos.find((x) => x.id === id); const on = sel.includes(id); const pos = sel.indexOf(id);
          return (
            <View key={id} style={{ flexDirection: 'row', alignItems: 'center', backgroundColor: t.cartao, borderRadius: 16, padding: 12, marginBottom: 8, gap: 10, opacity: on ? 1 : 0.75 }}>
              <Text style={{ fontSize: 20 }}>{b.icone}</Text>
              <Text style={{ flex: 1, color: t.texto, fontSize: 16, fontWeight: '600' }}>{b.nome}</Text>
              {on && <>
                <Pressable onPress={() => mover(id, -1)} hitSlop={8}><Text style={{ color: pos > 0 ? t.texto : t.linha, fontSize: 18 }}>▲</Text></Pressable>
                <Pressable onPress={() => mover(id, 1)} hitSlop={8}><Text style={{ color: pos < sel.length - 1 ? t.texto : t.linha, fontSize: 18 }}>▼</Text></Pressable>
              </>}
              <Chave on={on} onPress={() => alterna(id)} />
            </View>
          );
        })}
        <Text style={{ color: aviso ? COR : t.fraco, textAlign: 'center', marginTop: 4 }}>{aviso || `${sel.length} de ${MAX_BLOCOS} escolhidos`}</Text>
      </ScrollView>
      <Pressable onPress={() => { if (!sel.length) { setAviso('Escolha pelo menos um bloco.'); return; } ctx.salvarBlocos(sel); if (!primeira) ctx.voltar(); }}
        style={{ position: 'absolute', left: 16, right: 16, bottom: 16, backgroundColor: COR, borderRadius: 26, padding: 14, alignItems: 'center' }}>
        <Text style={{ color: '#fff', fontWeight: '700', fontSize: 16 }}>Pronto, montar minha Home</Text>
      </Pressable>
    </View>
  );
}
const Chave = ({ on, onPress }) => (
  <Pressable onPress={onPress} hitSlop={8} style={{ width: 46, height: 26, borderRadius: 13, backgroundColor: on ? COR : '#C8C8C8', padding: 3, alignItems: on ? 'flex-end' : 'flex-start' }}>
    <View style={{ width: 20, height: 20, borderRadius: 10, backgroundColor: '#fff' }} />
  </Pressable>
);

// ---------- Ônibus ----------
function CartaoOnibus({ ctx }) {
  const { t, onibus, favoritas, ir } = ctx;
  const linha = onibus.linhas.find((l) => favoritas.includes(l.id));
  const p = linha ? proximos(linha, 1)[0] : null;
  return (
    <Pressable onPress={() => ir({ nome: 'onibus' })} style={{ flexDirection: 'row', alignItems: 'center', gap: 12, backgroundColor: t.cartao, margin: 10, borderRadius: 16, padding: 14 }}>
      <Text style={{ fontSize: 26 }}>🚌</Text>
      <View style={{ flex: 1 }}>
        {linha ? <>
          <Text style={{ color: t.texto, fontWeight: '700', fontSize: 16 }}>{p ? `Linha ${linha.numero} ${fmtFalta(p.falta)}` : `Linha ${linha.numero}: sem mais saídas hoje`}</Text>
          <Text style={{ color: t.fraco }}>{linha.nome}{p ? ` · ${p.h}` : ''}</Text>
        </> : <>
          <Text style={{ color: t.texto, fontWeight: '700', fontSize: 16 }}>Meu ônibus</Text>
          <Text style={{ color: t.fraco }}>Toque para escolher sua linha favorita</Text>
        </>}
      </View>
      <Text style={{ color: '#E8A317', fontSize: 18 }}>★</Text>
    </Pressable>
  );
}
function Onibus({ ctx }) {
  const { t, onibus, favoritas, trocaFavorita, noticias } = ctx;
  const [busca, setBusca] = useState('');
  const [aberta, setAberta] = useState(null);
  const b = semAcento(busca);
  const linhas = onibus.linhas.filter((l) => !b || semAcento(`${l.numero} ${l.nome} ${(l.bairros || []).join(' ')}`).includes(b));
  const favs = linhas.filter((l) => favoritas.includes(l.id));
  const resto = linhas.filter((l) => !favoritas.includes(l.id));
  const transito = noticias.filter((n) => /[ôo]nibus|tr[âa]nsito|linha|interdi|obra/i.test(n.titulo)).slice(0, 3);
  return (
    <View style={{ flex: 1 }}>
      <Topo ctx={ctx} titulo="Ônibus" esquerda={<Voltar ctx={ctx} />} />
      <ScrollView contentContainerStyle={{ paddingBottom: 30 }}>
        <TextInput value={busca} onChangeText={setBusca} placeholder="Buscar linha ou bairro" placeholderTextColor={t.fraco}
          style={{ backgroundColor: t.cartao, color: t.texto, margin: 10, borderRadius: 22, paddingHorizontal: 16, paddingVertical: 10, fontSize: 15 }} />
        {onibus.exemplo && <Text style={{ color: t.fraco, marginHorizontal: 14, marginBottom: 6 }}>Horários de exemplo. Os dados da NovoCard entram na próxima etapa.</Text>}
        {(onibus.avisos || []).map((a, i) => (
          <View key={i} style={{ backgroundColor: '#FFF4E0', marginHorizontal: 10, marginBottom: 8, borderRadius: 14, padding: 10 }}><Text style={{ color: '#7A4A00' }}>ℹ️ {a}</Text></View>
        ))}
        {!!favs.length && <Text style={{ color: t.texto, fontWeight: '700', fontSize: 17, marginHorizontal: 14, marginVertical: 6 }}>Favoritas</Text>}
        {favs.map((l) => <CartaoLinha key={l.id} ctx={ctx} l={l} fav aberta={aberta === l.id} abrir={() => setAberta(aberta === l.id ? null : l.id)} />)}
        <Text style={{ color: t.texto, fontWeight: '700', fontSize: 17, marginHorizontal: 14, marginVertical: 6 }}>Todas as linhas</Text>
        {resto.map((l) => <CartaoLinha key={l.id} ctx={ctx} l={l} aberta={aberta === l.id} abrir={() => setAberta(aberta === l.id ? null : l.id)} />)}
        {!linhas.length && <Text style={{ color: t.fraco, textAlign: 'center', margin: 20 }}>Nenhuma linha encontrada.</Text>}
        {!!transito.length && <Secao ctx={ctx} titulo="🚦 Trânsito" itens={transito} verTodos={() => ctx.ir({ nome: 'categoria', id: 'cidade' })} />}
        <Patrocinio ctx={ctx} />
      </ScrollView>
    </View>
  );
}
function CartaoLinha({ ctx, l, fav, aberta, abrir }) {
  const { t, trocaFavorita } = ctx;
  const ps = proximos(l, 4);
  return (
    <Pressable onPress={abrir} style={{ backgroundColor: t.cartao, marginHorizontal: 10, marginBottom: 8, borderRadius: 16, padding: 12 }}>
      <View style={{ flexDirection: 'row', alignItems: 'center', gap: 10 }}>
        <View style={{ backgroundColor: COR, borderRadius: 10, paddingHorizontal: 8, paddingVertical: 3 }}><Text style={{ color: '#fff', fontWeight: '800' }}>{l.numero}</Text></View>
        <Text style={{ flex: 1, color: t.texto, fontWeight: '600' }} numberOfLines={2}>{l.nome}</Text>
        <Pressable onPress={() => trocaFavorita(l.id)} hitSlop={10}><Text style={{ fontSize: 20, color: fav ? '#E8A317' : t.fraco }}>{fav ? '★' : '☆'}</Text></Pressable>
      </View>
      {ps.length ? (
        <View style={{ marginTop: 8 }}>
          <View style={{ alignSelf: 'flex-start', backgroundColor: '#FCEBEB', borderRadius: 12, paddingHorizontal: 10, paddingVertical: 3 }}>
            <Text style={{ color: MARCA.corEscura, fontWeight: '700' }}>Próximo {ps[0].h} · {fmtFalta(ps[0].falta)}</Text>
          </View>
          <View style={{ flexDirection: 'row', gap: 6, marginTop: 8 }}>
            {ps.slice(1).map((p) => <View key={p.h} style={{ borderWidth: 1, borderColor: t.linha, borderRadius: 12, paddingHorizontal: 10, paddingVertical: 3 }}><Text style={{ color: t.texto }}>{p.h}</Text></View>)}
          </View>
        </View>
      ) : <Text style={{ color: t.fraco, marginTop: 6 }}>Sem mais saídas hoje</Text>}
      {aberta && (
        <View style={{ marginTop: 10, borderTopWidth: 1, borderTopColor: t.linha, paddingTop: 8 }}>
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
  const itens = [...MARCA.categorias.map((c) => ({ id: c.id, nome: `${c.icone} ${c.nome}` })), { id: 'onibus', nome: '🚌 Mudança no meu ônibus' }, { id: 'videos', nome: '▶️ Vídeo do dia' }];
  return (
    <View style={{ flex: 1 }}>
      <Topo ctx={ctx} titulo="Avisos no celular" esquerda={<Voltar ctx={ctx} />} />
      <ScrollView contentContainerStyle={{ padding: 10, paddingBottom: 30 }}>
        <Text style={{ color: t.fraco, textAlign: 'center', marginBottom: 10, fontSize: 15 }}>Escolha o que você quer receber.</Text>
        <View style={{ flexDirection: 'row', alignItems: 'center', backgroundColor: '#FCEBEB', borderRadius: 16, padding: 12, marginBottom: 8, gap: 10 }}>
          <Text style={{ color: COR }}>●</Text>
          <View style={{ flex: 1 }}><Text style={{ color: MARCA.corEscura, fontWeight: '700', fontSize: 16 }}>Urgente</Text><Text style={{ color: MARCA.corEscura }}>Sempre ligado, para todos</Text></View>
          <Text>🔒</Text>
        </View>
        {itens.map((i) => (
          <View key={i.id} style={{ flexDirection: 'row', alignItems: 'center', backgroundColor: t.cartao, borderRadius: 16, padding: 12, marginBottom: 8 }}>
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
  const c = MARCA.categorias.find((x) => x.id === id);
  const itens = ctx.noticias.filter((n) => n.cat === id);
  return (
    <View style={{ flex: 1 }}>
      <Topo ctx={ctx} titulo={c?.nome} esquerda={<Voltar ctx={ctx} />} />
      <ScrollView contentContainerStyle={{ paddingVertical: 10 }}>
        {itens.map((n) => <Linha key={n.id} ctx={ctx} n={n} />)}
        {!itens.length && <Text style={{ color: ctx.t.fraco, textAlign: 'center', margin: 30 }}>Ainda não há notícias aqui.</Text>}
      </ScrollView>
    </View>
  );
}
function Videos({ ctx }) {
  const { video, t } = ctx;
  return (
    <View style={{ flex: 1 }}>
      <Topo ctx={ctx} titulo="Vídeos" esquerda={<Voltar ctx={ctx} />} />
      {video && video.id ? <><Player id={video.id} /><Text style={{ color: t.texto, fontWeight: '700', fontSize: 17, margin: 14 }}>{video.titulo}</Text></>
        : <Text style={{ color: t.fraco, textAlign: 'center', margin: 30 }}>Os vídeos aparecem aqui quando o canal estiver ligado.</Text>}
    </View>
  );
}

// ---------- Rodapé que acompanha a Home ----------
function Rodape({ ctx, atual, abrirMenu }) {
  const { t, blocos, ir } = ctx;
  const atalhos = blocos.filter((b) => b !== 'manchetes').slice(0, 2).map((b) => {
    if (b === 'onibus') return { id: b, icone: '🚌', nome: 'Ônibus', ir: { nome: 'onibus' } };
    if (b === 'videos') return { id: b, icone: '▶️', nome: 'Vídeos', ir: { nome: 'videos' } };
    const c = MARCA.categorias.find((x) => x.id === b);
    return { id: b, icone: c.icone, nome: c.nome, ir: { nome: 'categoria', id: b } };
  });
  const itens = [{ id: 'inicio', icone: '🏠', nome: 'Início', ir: { nome: 'inicio' } }, ...atalhos];
  const ativo = (i) => (i.ir.nome === atual.nome && (i.ir.id || null) === (atual.id || null));
  return (
    <View style={{ flexDirection: 'row', backgroundColor: t.cartao, borderTopWidth: 1, borderTopColor: t.linha, paddingVertical: 6 }}>
      {itens.map((i) => (
        <Pressable key={i.id} onPress={() => (i.id === 'inicio' ? ctx.inicio() : ir(i.ir))} style={{ flex: 1, alignItems: 'center' }}>
          <Text style={{ fontSize: 20, opacity: ativo(i) ? 1 : 0.55 }}>{i.icone}</Text>
          <Text style={{ fontSize: 12, color: ativo(i) ? COR : t.fraco, fontWeight: ativo(i) ? '700' : '400' }}>{i.nome}</Text>
        </Pressable>
      ))}
      <Pressable onPress={abrirMenu} style={{ flex: 1, alignItems: 'center' }}>
        <Text style={{ fontSize: 20, opacity: 0.55, color: t.texto }}>☰</Text>
        <Text style={{ fontSize: 12, color: t.fraco }}>Mais</Text>
      </Pressable>
    </View>
  );
}

function Menu({ ctx, fechar }) {
  const { t, ir, trocaTema, tema } = ctx;
  const opcoes = [
    ['🧩', 'Monte sua Home', () => ir({ nome: 'monte' })],
    ['🚌', 'Ônibus', () => ir({ nome: 'onibus' })],
    ['▶️', 'Vídeos', () => ir({ nome: 'videos' })],
    ['🔔', 'Avisos no celular', () => ir({ nome: 'avisos' })],
    [tema === 'claro' ? '🌙' : '☀️', tema === 'claro' ? 'Modo escuro' : 'Modo claro', trocaTema],
    ...MARCA.categorias.map((c) => [c.icone, c.nome, () => ir({ nome: 'categoria', id: c.id })]),
    ['🌐', 'Abrir o site', () => Linking.openURL(MARCA.site)],
  ];
  return (
    <Pressable onPress={fechar} style={{ position: 'absolute', top: 0, left: 0, right: 0, bottom: 0, backgroundColor: 'rgba(0,0,0,0.45)' }}>
      <Pressable style={{ width: '78%', height: '100%', backgroundColor: t.fundo }}>
        <View style={{ backgroundColor: COR, padding: 18 }}><Text style={{ color: '#fff', fontSize: 20, fontWeight: '800' }}>{MARCA.nome}</Text></View>
        <ScrollView>
          {opcoes.map(([ic, nome, fn]) => (
            <Pressable key={nome} onPress={fn} style={{ flexDirection: 'row', gap: 14, paddingHorizontal: 18, paddingVertical: 14, borderBottomWidth: 1, borderBottomColor: t.linha }}>
              <Text style={{ fontSize: 18 }}>{ic}</Text><Text style={{ color: t.texto, fontSize: 16 }}>{nome}</Text>
            </Pressable>
          ))}
        </ScrollView>
      </Pressable>
    </Pressable>
  );
}
