<!-- Cópia do COMECE-AQUI.md, lida sozinha quando o repositório é anexado. Mudou um, copie no outro. -->
# COMECE AQUI (toda conversa nova lê só este arquivo antes de responder)

Vale para tudo: Áfricas, Araraquara News, Portal Cidade, Acontece, Seicho-No-Ie, Hora Bus, apps e páginas pessoais do Washington.
**Está tudo conectado.** Proibido responder "não tenho acesso", "não está conectado" ou "preciso de chave" sem ter lido esta página e tentado pelo robô.

## Por que parece que não tem acesso
A conversa não enxerga as chaves, e isso é normal: elas ficam no cofre do GitHub e **só os robôs usam**. Para ler ou publicar em qualquer rede, a conversa manda o robô rodar e lê o resultado no registro da rodada:
`gh api -X POST repos/portalafricas-jpg/automacao-africas/actions/workflows/ARQUIVO.yml/dispatches -f ref=main` e depois `gh api .../actions/runs/ID/logs`.

## Ordem dos caminhos
1. Robô ou API pelo GitHub. 2. Conector do Claude (Gmail, Agenda, Drive, Docs, Planilhas, Slides, Canva). 3. Chrome **só** se não existir outro caminho, dizendo o motivo antes. O Instagram aberto pelo navegador não mostra nada sem login: não usar.

## O que cada caminho faz
| Preciso de | Caminho |
|---|---|
| Publicar matéria no Áfricas | gravar no RSS da categoria, em `feeds/` (robô `robo.yml`). Nunca pelo painel |
| Publicar matéria no Araraquara News | gravar no RSS, em `araraquara/feeds/` (`araraquara.yml`; matéria avulsa: `an-publicar-materia.yml`). Nunca pelo painel, que pede captcha |
| Fontes do Araraquara News | `araraquara/fontes.json` (sites, Instagram e XML das prefeituras, tudo no mesmo arquivo) |
| Redes do Áfricas (Instagram, Facebook, TikTok, LinkedIn, Threads, YouTube) | `redes.yml`, `tiktok.yml`, `linkedin.yml`, `linkedin-pagina.yml`, `threads.yml`, robôs `yt-*.yml` |
| Redes do Araraquara News e Portal Cidade | `an-redes.yml` |
| Seicho-No-Ie Araraquara (copia o perfil oficial) | `seicho.yml`, pasta `seicho/` |
| Ler posts e números de qualquer Instagram profissional | consulta oficial da Meta dentro de um robô (exemplo: `ferramentas/teste_fotosclientes.py` com `teste-legendas.yml`) |
| Comente APP e respostas | `comentarios.yml` (Instagram e Facebook, a cada 2 minutos) |
| Páginas pessoais do Washington | `ao-vivo.yml`, com conta "pessoal" |
| E-mails: africas, contato e redacao do Áfricas, e os do Araraquara News | conector Gmail da conta principal; leitura automática em `triagem.yml` |
| Resultados das redes e painel | `metricas.yml` (7h), `painel-numeros.yml` |
| Links prontos para os grupos do Facebook | `grupos.yml` (dias úteis, 8h) |
| Narração grátis (voz masculina e feminina aprovadas) | `narracao.py`, `teste-voz.yml` |
| Fotos | Drive (Biblioteca Araraquara News e pastas do Áfricas) e banco de fotos dos robôs |
| Rodízio de clientes no site do Araraquara News | `araraquara/clientes.json` e, no repositório aplicativo-africasplay, `an/clientes.js` |
| Apps e lojas (Google Play, App Store, Expo, Firebase, AdMob) | conectados; `app-an/PLANO.md` e `app-an/RECEITA-DOS-APPS.md` |
| Hora Bus | `bus/RELATORIO-ONIBUS.md` |
| Páginas e formulários (Cloudflare e aplicativo.africas.com.br) | `formulario-publicar.yml`, `paginas-publicar.yml`, repositório aplicativo-africasplay |

## Links que ele usa
- **Enviar material** (subir fotos, vídeos e texto; feira, Expo, CASE 26): https://claude.ai/artifact/6jLYBJTzLgvwpZmQJ3ehc8
- **Painel Áfricas Play:** https://claude.ai/artifact/QPjUM2rGmoMx2c8hexoTGu
- Mesa do TikTok: https://aplicativo.africas.com.br/tiktok/
- Formulário das assessorias: https://formulario-africas.africasplay.workers.dev
- Prévia do app Araraquara News: https://app-araraquara.africasplay.workers.dev

## O que NÃO está ligado (só isto)
Notificação do app pelo OneSignal, Google Analytics, AdSense e Ad Manager nos robôs; Flickr do Ministério da Igualdade Racial; X (não será pago). TikTok publica como rascunho até sair a auditoria. Facebook do Araraquara News com limite temporário da Meta (22/12/2026). Áudio e vídeo do WhatsApp só com ele mandando o arquivo.

## Onde está o resto (abrir só o que for preciso)
- Araraquara News: `araraquara/PENDENCIAS.md` (etapas). Áfricas: `estado/ESTADO.md` e `estado/pendencias/`.
- Antes de produzir qualquer peça: `PADROES.md` e a linha editorial.
- `CONEXOES.md` é o arquivo morto, com o histórico. É enorme: **nunca ler inteiro**, procurar com `grep`.

## Regras de trabalho
- Uma etapa por vez; termina, ele valida e não volta. Prévia antes de publicar. Responder em português, resultado primeiro, sem gastar crédito à toa.
- **Nome das abas:** mesma linha de assunto, mesmo nome com número: "Hora Bus", "Hora Bus 1", "Hora Bus 2". Só muda o nome se o assunto for outro, e o Claude avisa.
- **Ao trocar de aba:** antes, atualizar a lista da frente (PENDENCIAS ou ESTADO) e esta página se algo novo foi conectado. O texto de passagem tem só: nome da aba, "leia COMECE-AQUI.md", o que ficou pronto e o próximo passo.
- Conexão, robô ou link novo entra **nesta página** na mesma hora. Manter com menos de 7 mil caracteres.
- Repositório público: nada de chave, senha, e-mail pessoal, telefone ou conversa.
