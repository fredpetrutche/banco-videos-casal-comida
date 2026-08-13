# -*- coding: utf-8 -*-
"""Gera a pagina HTML do banco de videos virais — Casal + Comida."""
import html, json, statistics

def esc(t): return html.escape(t or "", quote=True)

D = json.load(open("colecao.json"))
D.sort(key=lambda x: -(x["views"] or 0))
for i, x in enumerate(D, 1): x["n"] = i

# ---- classificacao (feita a partir de autor + legenda + hashtags) ----
NOMES = {
 "A": ("Comédia de casal encenada", "Sketch com marido e esposa, quase sempre com twist ou mal-entendido no final."),
 "B": ("Comédia de pais e filhos", "Humor sobre a rotina com criança. Depende de filho em cena."),
 "C": ("Comida e restaurante", "A comida é a protagonista: reação, fartura, preço, ritual, reveal."),
 "D": ("Conselho sobre casamento", "Talking head ensinando algo sobre relacionamento. Não é humor."),
 "E": ("Paternidade e masculinidade", "Talking head sobre ser pai / ser homem. Não é humor."),
 "F": ("Emocional e romântico", "Storytelling bonito, casamento, surpresa, reação emocionada."),
 "G": ("Avulsos", "Conceitos soltos que não formam categoria. Provável descarte."),
}
# chave = code do video, imune a novos videos entrarem no ranking
CAT_POR_CODE = json.load(open("categorias.json"))
GRUPOS = {k: (n, d, [x["n"] for x in D if CAT_POR_CODE.get(x["code"]) == k]) for k, (n, d) in NOMES.items()}
DEP = {"A": "atuando", "B": "filhos", "C": "outra", "D": "solo", "E": "solo", "F": "atuando", "G": "misto"}
DEP_META = {
 "solo":     ("🟢 Solo",                    "#2e7d32", "#eaf4eb"),
 "figurante":("🟡 Esposa figurante",        "#8a6d1d", "#fdf3e0"),
 "outra":    ("👥 Precisa de outra pessoa", "#1e5b8a", "#e8f0f6"),
 "atuando":  ("🟠 Esposa atuando",          "#b3702a", "#fdeee0"),
 "filhos":   ("🔴 Precisa de filhos",       "#b3402a", "#fdeae5"),
 "misto":    ("⚫️ A definir",               "#6b5d55", "#f0ebe6"),
}
# correcoes video a video (chave = code). Sobrescreve o padrao da categoria.
DEP_OVERRIDE = json.load(open("overrides.json"))
GRUPO_COR = {"A":"#b3402a","B":"#8a5a2a","C":"#2e7d32","D":"#1e5b8a","E":"#4a3b8a","F":"#a83a72","G":"#8a6d55"}

CAT = {x["n"]: CAT_POR_CODE[x["code"]] for x in D}

def fviews(v):
    if not v: return "—"
    if v >= 1_000_000: return f"{v/1_000_000:.1f}M".replace(".", ",")
    return f"{v/1000:.0f}k"

def titulo(x):
    leg = (x["legenda"] or "").replace("\n", " ").strip()
    for corte in ["#", " / "]:
        if corte in leg: leg = leg.split(corte)[0].strip()
    leg = leg.strip(" .·—-")
    return leg[:78] if leg else f"@{x['autor']}"

# ---- cards ----
cards, meta_js = [], {}
for x in D:
    k = CAT[x["n"]]
    conf = x["code"] in DEP_OVERRIDE
    dep = DEP_OVERRIDE.get(x["code"], DEP[k])
    dlbl, dfg, dbg = DEP_META[dep]
    if conf: dlbl += " ✓"
    gnome = GRUPOS[k][0]
    emb = f"https://www.instagram.com/p/{x['code']}/embed/"
    dur = f"{x['duracao']:.0f}s" if x["duracao"] else ("foto" if not x["is_video"] else "—")
    legenda_full = (x["legenda"] or "").replace("\n", " ").strip()
    meta_js[str(x["n"])] = {"t": titulo(x), "u": x["url"], "c": k, "a": x["autor"]}
    opts_cat = "".join(f'<option value="{kk}"{" selected" if kk == k else ""}>{kk} · {esc(NOMES[kk][0])}</option>' for kk in "ABCDEFG")
    opts_dep = "".join(f'<option value="{dd}"{" selected" if dd == dep else ""}>{DEP_META[dd][0]}</option>' for dd in DEP_META)
    cards.append(f"""
<div class="card" data-n="{x['n']}" data-code="{x['code']}" data-cat="{k}" data-dep="{dep}" data-views="{x['views'] or 0}">
  <div class="cardhead"><span class="num">{x['n']}</span><span class="nome">{esc(titulo(x))}</span><span class="okmark">✓</span></div>
  <div class="badges">
    <select class="bsel cat-sel" title="Categoria — clique para trocar">{opts_cat}</select>
    <select class="bsel dep-sel" title="Nível de produção — clique para trocar">{opts_dep}</select>
  </div>
  <div class="meta">
    <a class="autor" href="https://www.instagram.com/{esc(x['autor'])}/" target="_blank" rel="noopener">@{esc(x['autor'])}</a>
    <span class="mv">👁 {fviews(x['views'])}</span><span class="mv">⏱ {dur}</span>
  </div>
  <label class="pick"><input type="checkbox" data-pick="{x['n']}"> <span>Quero modelar este</span></label>
  <div class="player"><iframe src="{emb}" loading="lazy" scrolling="no" allowtransparency="true"></iframe></div>
  <div class="cardbody">
    <div class="legenda-txt">{esc(legenda_full[:260]) or '<span class="vazio">sem legenda</span>'}</div>
    <a class="iglink" href="{esc(x['url'])}" target="_blank" rel="noopener">abrir no Instagram ↗</a>
  </div>
</div>""")

# ---- tabela de categorias ----
linhas = []
for k, (nome, desc, ns) in sorted(GRUPOS.items(), key=lambda kv: -len(kv[1][2])):
    vs = [D[n-1]["views"] or 0 for n in ns]
    dlbl = DEP_META[DEP[k]][0]
    linhas.append(f"<tr><td><b style='color:{GRUPO_COR[k]}'>{k}</b></td><td><b>{esc(nome)}</b><br>"
                  f"<span class='tdesc'>{esc(desc)}</span></td><td class='ctr'>{len(ns)}</td>"
                  f"<td class='ctr'>{fviews(statistics.median(vs))}</td><td class='ctr'>{fviews(max(vs))}</td>"
                  f"<td class='ctr'>{dlbl}</td></tr>")

filtros_cat = "".join(f'<button class="fbtn" data-fcat="{k}" style="--c:{GRUPO_COR[k]}">{k} · {esc(GRUPOS[k][0])} <span class="fq">{len(GRUPOS[k][2])}</span></button>' for k in "ABCDEFG")
DEP_CONT = {}
for x in D:
    d = DEP_OVERRIDE.get(x["code"], DEP[CAT[x["n"]]])
    DEP_CONT[d] = DEP_CONT.get(d, 0) + 1
filtros_dep = "".join(f'<button class="fbtn" data-fdep="{d}">{DEP_META[d][0]} <span class="fq">{DEP_CONT[d]}</span></button>'
                      for d in ["solo","figurante","outra","atuando","filhos","misto"] if DEP_CONT.get(d))

HTML = f"""<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Banco de Vídeos Virais — Casal + Comida</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: #faf6f0; color: #33241a; line-height: 1.55; }}
  .wrap {{ max-width: 1200px; margin: 0 auto; padding: 0 20px 80px; }}
  header {{ text-align: center; padding: 40px 16px 22px; }}
  header h1 {{ font-size: 2.1rem; color: #6b3f1d; letter-spacing: .5px; }}
  header .sub {{ font-size: 1.02rem; margin-top: 6px; }}
  header .sub2 {{ color: #b8862d; font-size: .88rem; margin-top: 4px; }}
  .box {{ background: #fff; border: 1px solid #e8dccc; border-radius: 14px; padding: 22px 26px; margin: 18px 0; box-shadow: 0 1px 4px rgba(107,63,29,.06); }}
  .box h2 {{ color: #6b3f1d; font-size: 1.22rem; margin-bottom: 10px; }}
  .box p {{ margin: 8px 0; }}
  nav.toc {{ position: sticky; top: 0; z-index: 8; background: #faf6f0; display: flex; gap: 10px; justify-content: center; flex-wrap: wrap; padding: 10px 0; border-bottom: 2px solid #e8dccc; }}
  .vtab {{ font-weight: 700; font-size: .98rem; padding: 9px 20px; border-radius: 999px; background: #fff; border: 2px solid #e8dccc; color: #6b3f1d; cursor: pointer; }}
  .vtab.active {{ background: #6b3f1d; border-color: #6b3f1d; color: #fff; }}
  .view {{ display: none; }} .view.active {{ display: block; }}
  table.cats {{ width: 100%; border-collapse: collapse; font-size: .88rem; margin-top: 10px; }}
  table.cats th {{ background: #6b3f1d; color: #fff; padding: 8px 10px; text-align: left; font-size: .82rem; }}
  table.cats td {{ border: 1px solid #e8dccc; padding: 8px 10px; vertical-align: top; }}
  table.cats tr:nth-child(even) td {{ background: #faf6f0; }}
  table.cats .ctr {{ text-align: center; white-space: nowrap; }}
  .tdesc {{ font-size: .8rem; color: #8a6d55; }}
  .filters {{ display: flex; gap: 7px; flex-wrap: wrap; margin: 12px 0; }}
  .flabel {{ font-size: .76rem; color: #8a6d55; text-transform: uppercase; letter-spacing: .5px; width: 100%; margin-top: 6px; }}
  .fbtn {{ border: 1px solid #e8dccc; background: #fff; color: #6b3f1d; padding: 6px 13px; border-radius: 999px; cursor: pointer; font-size: .83rem; font-family: inherit; }}
  .fbtn.active {{ background: var(--c, #6b3f1d); color: #fff; border-color: var(--c, #6b3f1d); }}
  .fq {{ opacity: .65; font-size: .74rem; }}
  .toolbar {{ position: sticky; top: 56px; z-index: 6; background: #faf6f0; padding: 10px 0 12px; border-bottom: 2px solid #e8dccc; }}
  .count {{ font-size: .85rem; color: #8a6d55; margin-top: 4px; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(330px, 1fr)); gap: 16px; margin-top: 18px; }}
  .card {{ background: #fff; border: 1px solid #e8dccc; border-radius: 14px; overflow: hidden; display: flex; flex-direction: column; box-shadow: 0 1px 4px rgba(107,63,29,.06); }}
  .card.hide {{ display: none; }}
  .card.picked {{ border-color: #2e7d32; box-shadow: 0 0 0 2px #2e7d3233; }}
  .cardhead {{ padding: 12px 14px 6px; font-size: .95rem; }}
  .num {{ font-weight: 800; color: #b8862d; margin-right: 5px; }}
  .nome {{ font-weight: 700; }}
  .badges {{ padding: 0 14px 6px; display: flex; gap: 6px; flex-wrap: wrap; }}
  .badge {{ font-size: .71rem; font-weight: 700; padding: 3px 9px; border-radius: 999px; }}
  .bsel {{ font-family: inherit; font-size: .71rem; font-weight: 700; padding: 4px 22px 4px 10px; border-radius: 999px;
           border: 1px solid transparent; cursor: pointer; -webkit-appearance: none; appearance: none; max-width: 100%;
           background-image: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='8' height='5'><path d='M0 0l4 5 4-5z' fill='%23555'/></svg>");
           background-repeat: no-repeat; background-position: right 8px center; }}
  .bsel:hover {{ filter: brightness(.94); }}
  .bsel:focus {{ outline: 2px solid #6b3f1d; outline-offset: 1px; }}
  .okmark {{ display: none; color: #2e7d32; font-weight: 800; margin-left: 6px; }}
  .card.edited .okmark {{ display: inline; }}
  .card.edited {{ border-color: #b8862d; }}
  .meta {{ padding: 0 14px 8px; display: flex; gap: 10px; flex-wrap: wrap; align-items: center; font-size: .78rem; }}
  .autor {{ font-weight: 700; color: #1155cc; text-decoration: none; }}
  .mv {{ color: #8a6d55; }}
  .pick {{ display: flex; align-items: center; gap: 8px; margin: 0 14px 10px; padding: 8px 12px; border: 1px solid #e0d4c2; background: #f7f2ea; border-radius: 9px; font-size: .84rem; font-weight: 700; color: #8a6d55; cursor: pointer; }}
  .pick input {{ width: 16px; height: 16px; accent-color: #2e7d32; cursor: pointer; }}
  .card.picked .pick {{ background: #eaf4eb; border-color: #2e7d32; color: #2e7d32; }}
  .player {{ background: #f5ebdf; }}
  .player iframe {{ width: 100%; height: 460px; border: 0; background: #fff; display: block; }}
  .cardbody {{ padding: 12px 14px 14px; font-size: .84rem; display: flex; flex-direction: column; gap: 7px; }}
  .legenda-txt {{ color: #5a4636; }}
  .vazio {{ color: #b3a08c; font-style: italic; }}
  .iglink {{ font-size: .79rem; color: #1155cc; }}
  .selbox {{ background: #fff; border: 2px solid #2e7d32; border-radius: 14px; padding: 16px 20px; margin: 16px 0; }}
  .selbox h3 {{ color: #2e7d32; margin-bottom: 8px; font-size: 1.05rem; }}
  .sellist {{ display: flex; gap: 6px; flex-wrap: wrap; margin-bottom: 10px; font-size: .84rem; }}
  .selchip {{ background: #f0f7f1; border: 1px solid #cfe3d2; color: #2e7d32; font-weight: 700; border-radius: 999px; padding: 4px 11px; }}
  .semsel {{ color: #8a6d55; font-style: italic; font-size: .86rem; }}
  .btn {{ border: 0; background: #2e7d32; color: #fff; font-weight: 700; font-size: .85rem; padding: 9px 18px; border-radius: 9px; cursor: pointer; font-family: inherit; }}
  .btn.ghost {{ background: #fff; color: #8a6d55; border: 1px solid #e8dccc; margin-left: 8px; }}
  footer {{ text-align: center; margin-top: 50px; font-size: .84rem; color: #8a6d55; }}
  @media (max-width: 600px) {{ .grid {{ grid-template-columns: 1fr; }} .toolbar {{ position: static; }} }}
</style>

<div class="wrap">
<header>
  <h1>Banco de Vídeos Virais</h1>
  <div class="sub">Perfil de casal · humor · comida e restaurante</div>
  <div class="sub2">{len(D)} vídeos · coleção "familia-viral"</div>
</header>

<nav class="toc">
  <button class="vtab active" data-view="v1">📋 Briefing</button>
  <button class="vtab" data-view="v2">🎬 Banco de vídeos</button>
  <button class="vtab" data-view="v3">✅ Selecionados</button>
</nav>

<section class="view active" id="v1">
  <div class="box">
    <h2>O que é este perfil</h2>
    <p>Perfil de humor de casal no Instagram, com <b>comida e restaurante como tema central</b>. O objetivo é construir audiência por entretenimento — sem custo de mídia — e converter esse alcance em <b>tráfego para a loja</b> e em <b>publi/permuta com restaurantes</b>.</p>
    <p>A restrição que manda em tudo: <b>o vídeo ideal é o que o Fred consegue fazer sozinho.</b> Quanto mais o roteiro depende da esposa atuar, mais difícil fica manter a frequência. Formato bom é formato que não trava esperando ninguém.</p>
  </div>

  <div class="box">
    <h2>O que tem de fato na coleção</h2>
    <p>Os {len(D)} vídeos salvos não formam um perfil só — formam sete grupos, e vários não têm relação entre si. Antes de modelar qualquer coisa, é preciso escolher <b>qual grupo é a espinha</b>.</p>
    <table class="cats">
      <tr><th>#</th><th>Categoria</th><th class="ctr">Qtd</th><th class="ctr">Views (mediana)</th><th class="ctr">Topo</th><th class="ctr">Produção</th></tr>
      {''.join(linhas)}
    </table>
    <p style="margin-top:14px"><b>Três coisas que os números mostram:</b></p>
    <p><b>1.</b> O maior grupo (D, 40 vídeos) <b>não é humor</b> — é talking head de conselho sobre casamento. É solo, mas é outro projeto.</p>
    <p><b>2.</b> Comida (C) tem <b>a maior mediana de views entre as categorias de humor</b> e é a mais ligada à loja — mas <b>quase nenhum vídeo dela é solo</b>. Revisando um a um: é casal dividindo pizza, marido trazendo café da manhã, funcionário de restaurante, dono da cafeteria filmando cliente. A comida viraliza justamente pela <i>reação de outra pessoa</i> à comida.</p>
    <p><b>3.</b> Comédia de casal (A) tem o maior teto de todos (69,7M), mas depende da esposa atuando.</p>
    <p style="margin-top:14px;background:#fdf3e0;border-radius:9px;padding:12px 14px"><b>O conflito central deste projeto:</b> as categorias que são realmente solo (D e E) <b>não são humor</b> — são talking head de conselho. As que são humor (A, B, C, F) <b>todas precisam de outra pessoa em cena</b>. Não existe, nesta coleção, um cluster que seja humor + comida + solo ao mesmo tempo. Ou o perfil aceita a dependência de uma segunda pessoa, ou vai precisar de referências fora daqui.</p>
    <p style="margin-top:12px;font-size:.86rem;color:#8a6d55"><i>Ressalva: essas medianas dizem quais vídeos chamaram sua atenção na hora de salvar — não são benchmark de mercado.</i></p>
  </div>

  <div class="box">
    <h2>Como usar esta página</h2>
    <p>Vá na aba <b>🎬 Banco de vídeos</b>. Os players tocam ali mesmo, sem sair da página. Filtre por categoria ou por nível de produção e marque <b>"Quero modelar este"</b> nos que valem a pena.</p>
    <p>A seleção fica salva no navegador. Quando terminar, a aba <b>✅ Selecionados</b> tem a lista pronta para copiar — só nesses eu faço a análise profunda (mecanismo, estrutura, roteiro, adaptação) e o agrupamento em formatos.</p>
    <p style="font-size:.86rem;color:#8a6d55"><i>O nível de produção é inferido da categoria, exceto onde tem <b>✓</b> — esses foram conferidos vídeo a vídeo. Se achar algum errado, me diga o número que eu corrijo e a correção fica gravada.</i></p>
  </div>
</section>

<section class="view" id="v2">
  <div class="toolbar">
    <div class="filters">
      <div class="flabel">Categoria</div>
      <button class="fbtn active" data-fcat="all">Todas <span class="fq">{len(D)}</span></button>
      {filtros_cat}
      <div class="flabel">Nível de produção</div>
      <button class="fbtn active" data-fdep="all">Todos</button>
      {filtros_dep}
    </div>
    <div class="count" id="count"></div>
  </div>
  <div class="grid" id="grid">{''.join(cards)}</div>
</section>

<section class="view" id="v3">
  <div class="selbox">
    <h3>Vídeos que você quer modelar</h3>
    <div class="sellist" id="sellist"></div>
    <button class="btn" id="copiar">Copiar lista</button>
    <button class="btn ghost" id="limpar">Limpar seleção</button>
  </div>
  <div class="box"><h2>Detalhe</h2><div id="seldet"></div></div>
  <div class="box">
    <h2>Correções de classificação</h2>
    <p>Tudo que você trocou nas tags dos cards fica registrado aqui. Copie e me mande para eu gravar nos arquivos do projeto.</p>
    <div id="editlist" style="margin:10px 0"></div>
    <button class="btn" id="copiaredits">Copiar correções</button>
    <button class="btn ghost" id="limparedits">Descartar correções</button>
  </div>
</section>

<footer>Banco de vídeos virais · coleção familia-viral · {len(D)} vídeos</footer>
</div>

<script>
const META = {json.dumps(meta_js, ensure_ascii=False)};
const CORCAT = {json.dumps(GRUPO_COR)};
const CORDEP = {json.dumps({d: [v[1], v[2]] for d, v in DEP_META.items()})};
const BASE = {json.dumps({x["code"]: [CAT[x["n"]], DEP_OVERRIDE.get(x["code"], DEP[CAT[x["n"]]])] for x in D})};
const KEY = "bvv-casal-comida-picks";
const KEY_ED = "bvv-casal-comida-edits";
let picks = new Set(JSON.parse(localStorage.getItem(KEY) || "[]"));
let edits = JSON.parse(localStorage.getItem(KEY_ED) || "{{}}");
let fcat = "all", fdep = "all";

document.querySelectorAll(".vtab").forEach(b => b.onclick = () => {{
  document.querySelectorAll(".vtab").forEach(x => x.classList.remove("active"));
  document.querySelectorAll(".view").forEach(x => x.classList.remove("active"));
  b.classList.add("active");
  document.getElementById(b.dataset.view).classList.add("active");
  window.scrollTo(0, 0);
}});

function aplicar() {{
  let vis = 0;
  const ct = {{}}, dt = {{}};
  document.querySelectorAll(".card").forEach(c => {{
    ct[c.dataset.cat] = (ct[c.dataset.cat] || 0) + 1;
    dt[c.dataset.dep] = (dt[c.dataset.dep] || 0) + 1;
    const ok = (fcat === "all" || c.dataset.cat === fcat) && (fdep === "all" || c.dataset.dep === fdep);
    c.classList.toggle("hide", !ok);
    if (ok) vis++;
  }});
  document.querySelectorAll("[data-fcat]").forEach(b => {{
    const q = b.querySelector(".fq"); if (!q) return;
    q.textContent = b.dataset.fcat === "all" ? {len(D)} : (ct[b.dataset.fcat] || 0);
  }});
  document.querySelectorAll("[data-fdep]").forEach(b => {{
    const q = b.querySelector(".fq"); if (!q) return;
    q.textContent = dt[b.dataset.fdep] || 0;
  }});
  document.getElementById("count").textContent = vis + " de {len(D)} vídeos · " + picks.size + " marcados";
}}

// ---- tags editaveis ----
function pintar(card) {{
  const cs = card.querySelector(".cat-sel"), ds = card.querySelector(".dep-sel");
  const cc = CORCAT[cs.value];
  cs.style.color = cc; cs.style.background = cc + "18"; cs.style.borderColor = cc + "40";
  const dc = CORDEP[ds.value];
  ds.style.color = dc[0]; ds.style.background = dc[1]; ds.style.borderColor = dc[0] + "40";
  card.dataset.cat = cs.value; card.dataset.dep = ds.value;
  const code = card.dataset.code, b = BASE[code];
  const mudou = cs.value !== b[0] || ds.value !== b[1];
  card.classList.toggle("edited", mudou);
  if (mudou) edits[code] = {{c: cs.value, d: ds.value, n: card.dataset.n}};
  else delete edits[code];
}}

function salvarEdits() {{
  localStorage.setItem(KEY_ED, JSON.stringify(edits));
  renderEdits(); aplicar();
}}

document.querySelectorAll(".card").forEach(card => {{
  const e = edits[card.dataset.code];
  if (e) {{
    card.querySelector(".cat-sel").value = e.c;
    card.querySelector(".dep-sel").value = e.d;
  }}
  pintar(card);
  card.querySelectorAll(".bsel").forEach(s => s.onchange = () => {{ pintar(card); salvarEdits(); }});
}});

function renderEdits() {{
  const el = document.getElementById("editlist");
  const ks = Object.keys(edits).sort((a, b) => edits[a].n - edits[b].n);
  if (!ks.length) {{ el.innerHTML = '<span class="semsel">Nenhuma correção ainda. Clique nas tags de um card para trocar.</span>'; return; }}
  el.innerHTML = ks.map(c => {{
    const e = edits[c], b = BASE[c];
    const p = [];
    if (e.c !== b[0]) p.push("categoria " + b[0] + " → <b>" + e.c + "</b>");
    if (e.d !== b[1]) p.push("produção " + b[1] + " → <b>" + e.d + "</b>");
    return '<p><b>#' + e.n + '</b> ' + p.join(" · ") + '</p>';
  }}).join("");
}}

document.getElementById("copiaredits").onclick = () => {{
  const out = {{}};
  Object.keys(edits).forEach(c => out[c] = {{cat: edits[c].c, dep: edits[c].d, n: +edits[c].n}});
  navigator.clipboard.writeText(JSON.stringify(out, null, 1)).then(() => {{
    const b = document.getElementById("copiaredits");
    b.textContent = "Copiado!"; setTimeout(() => b.textContent = "Copiar correções", 1500);
  }});
}};

document.getElementById("limparedits").onclick = () => {{
  if (!confirm("Descartar todas as correções de classificação?")) return;
  edits = {{}};
  document.querySelectorAll(".card").forEach(card => {{
    const b = BASE[card.dataset.code];
    card.querySelector(".cat-sel").value = b[0];
    card.querySelector(".dep-sel").value = b[1];
    pintar(card);
  }});
  salvarEdits();
}};

document.querySelectorAll("[data-fcat]").forEach(b => b.onclick = () => {{
  document.querySelectorAll("[data-fcat]").forEach(x => x.classList.remove("active"));
  b.classList.add("active"); fcat = b.dataset.fcat; aplicar();
}});
document.querySelectorAll("[data-fdep]").forEach(b => b.onclick = () => {{
  document.querySelectorAll("[data-fdep]").forEach(x => x.classList.remove("active"));
  b.classList.add("active"); fdep = b.dataset.fdep; aplicar();
}});

function salvar() {{
  localStorage.setItem(KEY, JSON.stringify([...picks]));
  render(); aplicar();
}}

document.querySelectorAll("[data-pick]").forEach(cb => {{
  const n = cb.dataset.pick;
  cb.checked = picks.has(n);
  cb.closest(".card").classList.toggle("picked", picks.has(n));
  cb.onchange = () => {{
    cb.checked ? picks.add(n) : picks.delete(n);
    cb.closest(".card").classList.toggle("picked", cb.checked);
    salvar();
  }};
}});

function render() {{
  const lista = document.getElementById("sellist"), det = document.getElementById("seldet");
  const ns = [...picks].sort((a, b) => a - b);
  if (!ns.length) {{
    lista.innerHTML = '<span class="semsel">Nenhum vídeo marcado ainda.</span>';
    det.innerHTML = '<span class="semsel">Marque os vídeos na aba Banco de vídeos.</span>';
    return;
  }}
  lista.innerHTML = ns.map(n => '<span class="selchip">' + n + '</span>').join("");
  det.innerHTML = ns.map(n => {{
    const m = META[n];
    return '<p><b>' + n + '.</b> ' + m.t + ' — <a href="' + m.u + '" target="_blank">@' + m.a + '</a> <span style="color:#8a6d55">[' + m.c + ']</span></p>';
  }}).join("");
}}

document.getElementById("copiar").onclick = () => {{
  const ns = [...picks].sort((a, b) => a - b);
  const txt = ns.map(n => n + ". " + META[n].t + " — " + META[n].u).join("\\n");
  navigator.clipboard.writeText(txt).then(() => {{
    const b = document.getElementById("copiar");
    b.textContent = "Copiado!"; setTimeout(() => b.textContent = "Copiar lista", 1500);
  }});
}};

document.getElementById("limpar").onclick = () => {{
  if (!confirm("Limpar todos os vídeos marcados?")) return;
  picks.clear();
  document.querySelectorAll("[data-pick]").forEach(cb => {{ cb.checked = false; cb.closest(".card").classList.remove("picked"); }});
  salvar();
}};

render(); renderEdits(); aplicar();
</script>
"""

open("index.html", "w").write(HTML)
print("OK — index.html gerado")
print("cards:", len(cards), "| categorias:", {k: len(v[2]) for k, v in GRUPOS.items()})
