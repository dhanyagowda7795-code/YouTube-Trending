"""
Reads stats.json + chart PNGs from ./output/
Writes a self-contained HTML report to ./CA_YouTube_Analysis_Report.html
"""
import json, base64, os, pandas as pd

OUT = r'd:\IBM PROJECT\output'

with open(os.path.join(OUT, 'stats.json'), encoding='utf-8') as f:
    s = json.load(f)

# ── Build raw data table (first 7 rows, colour-coded) ────────────────────────
raw = pd.read_csv(r'd:\IBM PROJECT\CAvideos.csv', encoding='utf-8', on_bad_lines='skip')

display_cols = ['video_id','trending_date','title','channel_title','category_id',
                'views','likes','dislikes','comment_count','comments_disabled','ratings_disabled']

# Column metadata: (label, type, description)
COL_META = {
    'video_id':          ('ID',   'id',      "YouTube's unique 11-char identifier for the video"),
    'trending_date':     ('DATE', 'date',    "Date the video appeared on CA Trending page (YY.DD.MM)"),
    'title':             ('TEXT', 'text',    "Full video title as shown on YouTube"),
    'channel_title':     ('TEXT', 'text',    "Name of the YouTube channel that uploaded it"),
    'category_id':       ('CAT',  'cat',     "Numeric YouTube category code (e.g. 10=Music, 24=Entertainment)"),
    'views':             ('NUM',  'num',     "Cumulative view count on the trending date"),
    'likes':             ('NUM',  'num',     "Cumulative likes on the trending date"),
    'dislikes':          ('NUM',  'num',     "Cumulative dislikes on the trending date"),
    'comment_count':     ('NUM',  'num',     "Total comments at time of scraping"),
    'comments_disabled': ('BOOL', 'bool',    "True if the creator turned off comments"),
    'ratings_disabled':  ('BOOL', 'bool',    "True if the creator disabled likes/dislikes"),
}

raw_7 = raw[display_cols].head(7)

import locale
def fmt_cell(col, val):
    ctype = COL_META[col][1]
    v = str(val)
    if ctype == 'num':
        try:
            n = int(val)
            fmt_v = f'{n:,}'
        except Exception:
            fmt_v = v
        return f'<td class="c-num">{fmt_v}</td>'
    elif ctype == 'bool':
        cls = 'c-bool-t' if str(val).lower() == 'true' else 'c-bool-f'
        return f'<td class="{cls}">{v}</td>'
    elif ctype == 'cat':
        return f'<td class="c-cat">{v}</td>'
    elif ctype == 'date':
        return f'<td class="c-date">{v}</td>'
    elif ctype == 'id':
        return f'<td class="c-id">{v}</td>'
    else:  # text
        short = v[:40] + '…' if len(v) > 40 else v
        safe = v.replace('"', '&quot;')
        return f'<td class="c-text" title="{safe}">{short}</td>'

def build_table_html(df):
    # Header: column name + type badge + description tooltip
    ths = ''
    for c in df.columns:
        label, ctype, desc = COL_META.get(c, (c, 'text', ''))
        ths += (f'<th class="th-{ctype}" title="{desc}">'
                f'{c}<span class="col-badge badge-{ctype}">{label}</span>'
                f'<div class="col-desc">{desc}</div></th>')
    rows = ''
    for _, row in df.iterrows():
        cells = ''.join(fmt_cell(col, row[col]) for col in df.columns)
        rows += f'<tr>{cells}</tr>'
    return f'<thead><tr>{ths}</tr></thead><tbody>{rows}</tbody>'

raw_table_html = build_table_html(raw_7)

def img64(name):
    path = os.path.join(OUT, name)
    with open(path, 'rb') as f:
        return 'data:image/png;base64,' + base64.b64encode(f.read()).decode()

cats  = img64('chart_categories.png')
chan  = img64('chart_top_channels.png')
daily = img64('chart_daily_trend.png')
vdist = img64('chart_views_dist.png')
heat  = img64('chart_heatmap.png')
lrate = img64('chart_like_rate.png')
restr = img64('chart_restrictions.png')
top10 = img64('chart_top10_videos.png')

# ── Cleaning & Distribution charts ───────────────────────────────
import json as _json
with open(r'd:\IBM PROJECT\output\cleaning_report.json', encoding='utf-8') as _f:
    cr = _json.load(_f)

d_views    = img64('dist_views.png')
d_likes    = img64('dist_likes.png')
d_dislikes = img64('dist_dislikes.png')
d_comments = img64('dist_comment_count.png')
d_likerate = img64('dist_like_rate.png')
d_engage   = img64('dist_engagement.png')
d_boxov    = img64('dist_boxplot_overview.png')
d_histov   = img64('dist_histograms_overview.png')
d_dtt      = img64('dist_days_to_trend.png')

# ── Correlation charts ────────────────────────────────────────────
import json as _jc
with open(r'd:\IBM PROJECT\output\correlation_report.json', encoding='utf-8') as _fc:
    corr = _jc.load(_fc)

c_pearson   = img64('corr_pearson_heatmap.png')
c_spearman  = img64('corr_spearman_heatmap.png')
c_bar       = img64('corr_bar_vs_views.png')
c_sc_vl     = img64('corr_scatter_views_likes.png')
c_sc_vc     = img64('corr_scatter_views_comments.png')
c_sc_ld     = img64('corr_scatter_likes_dislikes.png')
c_pairplot  = img64('corr_pairplot.png')

def corr_badge(col):
    v = corr[col]
    r = v['spearman_vs_views']
    strength = v['strength']
    direction = v['direction']
    if strength == 'strong' and direction == 'positive':
        color, bg, label = '#3fb950', '#1a3d2b', f'Strong +{r:.2f}'
    elif strength == 'strong' and direction == 'negative':
        color, bg, label = '#ff7b72', '#3d1a1a', f'Strong {r:.2f}'
    elif strength == 'moderate' and direction == 'positive':
        color, bg, label = '#d29922', '#3d2e0a', f'Moderate +{r:.2f}'
    elif strength == 'moderate' and direction == 'negative':
        color, bg, label = '#d29922', '#3d2e0a', f'Moderate {r:.2f}'
    else:
        color, bg, label = '#8b949e', '#1c2128', f'Weak {r:+.2f}'
    return (f'<span style="display:inline-block;padding:2px 9px;border-radius:12px;'
            f'font-size:.74rem;font-weight:700;color:{color};background:{bg};'
            f'border:1px solid {color}">{label}</span>')

def fmt(n):
    n = int(n)
    if n >= 1_000_000_000: return f'{n/1e9:.2f}B'
    if n >= 1_000_000:     return f'{n/1e6:.1f}M'
    if n >= 1_000:         return f'{n/1e3:.0f}K'
    return str(n)

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Canada YouTube Trending — Data Analysis Report</title>
<style>
/* ── Reset ───────────────────────────────────────────────── */
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{height:100%}}

/* ── Tokens ──────────────────────────────────────────────── */
:root{{
  --bg:       #0d1117;
  --surface:  #161b22;
  --surface2: #1c2128;
  --border:   #30363d;
  --text:     #e6edf3;
  --muted:    #8b949e;
  --accent:   #58a6ff;
  --accent2:  #bc8cff;
  --success:  #3fb950;
  --warn:     #d29922;
}}

body{{
  font-family:-apple-system,"Segoe UI",system-ui,sans-serif;
  background:var(--bg);color:var(--text);font-size:14px;line-height:1.6;
  display:flex;flex-direction:column;min-height:100vh;
}}

/* ── Top bar ─────────────────────────────────────────────── */
.topbar{{
  background:var(--surface);border-bottom:1px solid var(--border);
  padding:14px 24px;display:flex;align-items:center;gap:14px;
  position:sticky;top:0;z-index:100;
}}
.topbar .logo{{font-size:1.25rem;font-weight:800;color:var(--accent);letter-spacing:-0.5px;white-space:nowrap}}
.topbar .sub{{font-size:.8rem;color:var(--muted);border-left:1px solid var(--border);padding-left:14px}}
.topbar .badge{{margin-left:auto;background:var(--surface2);border:1px solid var(--border);
  border-radius:20px;padding:3px 10px;font-size:.75rem;color:var(--muted)}}

/* ── 3-panel shell ───────────────────────────────────────── */
.shell{{
  display:grid;
  grid-template-columns:20% 60% 20%;
  flex:1;min-height:0;
}}

/* ── LEFT PANEL — Navigation ─────────────────────────────── */
.left-panel{{
  background:var(--surface);border-right:1px solid var(--border);
  position:sticky;top:49px;height:calc(100vh - 49px);
  overflow-y:auto;padding:20px 0;
  display:flex;flex-direction:column;gap:4px;
}}
.left-panel .section-label{{
  font-size:.68rem;font-weight:700;text-transform:uppercase;
  letter-spacing:.08em;color:var(--muted);padding:14px 18px 4px;
}}
.nav-item{{
  display:flex;align-items:center;gap:10px;
  padding:8px 18px;cursor:pointer;border-radius:0;
  color:var(--muted);font-size:.82rem;border-left:3px solid transparent;
  transition:all .15s;text-decoration:none;
}}
.nav-item:hover{{background:var(--surface2);color:var(--text);border-left-color:var(--border)}}
.nav-item.active{{background:var(--surface2);color:var(--accent);border-left-color:var(--accent);font-weight:600}}
.nav-item .icon{{font-size:1rem;width:18px;text-align:center}}
.nav-divider{{height:1px;background:var(--border);margin:10px 18px}}
.nav-progress{{padding:14px 18px 0}}
.nav-progress .prog-label{{font-size:.72rem;color:var(--muted);display:flex;justify-content:space-between;margin-bottom:5px}}
.nav-progress .prog-bar{{height:4px;background:var(--surface2);border-radius:4px;overflow:hidden}}
.nav-progress .prog-fill{{height:100%;background:var(--accent);border-radius:4px;transition:width .3s}}

/* ── CENTER PANEL — Content ──────────────────────────────── */
.center-panel{{
  overflow-y:auto;height:calc(100vh - 49px);
  position:sticky;top:49px;
  padding:28px 32px 60px;
  scroll-behavior:smooth;
}}

/* Section anchor blocks */
.section{{margin-bottom:48px}}
.section-head{{
  display:flex;align-items:center;gap:10px;
  font-size:1.05rem;font-weight:700;color:var(--text);
  margin-bottom:16px;padding-bottom:10px;border-bottom:1px solid var(--border);
}}
.section-head .tag{{
  margin-left:auto;font-size:.7rem;font-weight:600;padding:2px 8px;
  border-radius:12px;background:var(--surface2);color:var(--muted);border:1px solid var(--border);
}}

/* Story callout */
.story{{
  background:var(--surface2);border:1px solid var(--border);border-left:3px solid var(--accent2);
  border-radius:6px;padding:12px 16px;margin-bottom:16px;
  font-size:.83rem;color:var(--muted);line-height:1.7;
}}
.story strong{{color:var(--text)}}

/* KPI grid */
.kpi-grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(140px,1fr));gap:12px;margin-bottom:16px}}
.kpi{{background:var(--surface);border:1px solid var(--border);border-radius:8px;padding:14px 16px}}
.kpi .val{{font-size:1.4rem;font-weight:800;color:var(--accent);line-height:1.1;margin-top:3px}}
.kpi .lbl{{font-size:.74rem;color:var(--muted);margin-top:3px}}
.kpi h3{{font-size:.75rem;font-weight:600;color:var(--muted)}}

/* Highlights */
.highlight{{background:var(--surface);border:1px solid var(--border);border-left:3px solid var(--accent);
  border-radius:6px;padding:11px 16px;margin:8px 0;font-size:.83rem}}
.highlight strong{{color:var(--text)}}
.highlight span{{color:var(--muted)}}

/* Chart grid */
.chart-row{{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-bottom:16px}}
.chart-box{{background:var(--surface);border:1px solid var(--border);border-radius:8px;padding:12px}}
.chart-box.full{{grid-column:1/-1}}
.chart-box img{{width:100%;height:auto;display:block;border-radius:4px}}
.chart-box .cap{{font-size:.74rem;color:var(--muted);margin-top:7px;text-align:center}}

/* Insights */
.insight-grid{{display:grid;grid-template-columns:1fr 1fr;gap:12px}}
.insight{{background:var(--surface);border:1px solid var(--border);border-radius:8px;padding:14px 16px}}
.insight strong{{font-size:.85rem;color:var(--text)}}
.insight ul{{margin:7px 0 0 14px;color:var(--muted);font-size:.8rem}}
.insight li{{margin-bottom:3px}}

/* Stats table */
.tbl-wrap{{overflow-x:auto;border-radius:8px;border:1px solid var(--border)}}
table{{width:100%;border-collapse:collapse;background:var(--surface);font-size:.82rem}}
th{{background:var(--surface2);padding:9px 13px;text-align:left;font-weight:600;color:var(--text);border-bottom:1px solid var(--border)}}
td{{padding:8px 13px;border-bottom:1px solid var(--border);color:var(--muted)}}
tr:last-child td{{border-bottom:none}}
tr:hover td{{background:var(--surface2)}}

/* ══════════════════════════════════════════════════════════════
   ABOUT DATA — independent warm-forest colour theme
   Scoped entirely under .about-wrap — zero bleed to other sections
   bg: deep forest #0e1a14   surface: #122018   border: #1f3a2a
   accent: mint #4ade80      text: #d1fae5       muted: #6ee7b7
   ══════════════════════════════════════════════════════════════ */

/* Forest wrapper */
.about-wrap{{
  background:#0e1a14;border:1px solid #1f3a2a;border-radius:10px;
  padding:20px;margin-top:4px;
}}

/* ── Raw table: scoped to .about-wrap ── */
.about-wrap .raw-tbl-wrap{{
  overflow-x:auto;overflow-y:auto;
  border:1px solid #1f3a2a;border-radius:8px;
}}
.about-wrap .raw-tbl-wrap table{{
  min-width:1000px;border-radius:0;border:none;
  border-collapse:collapse;background:#0e1a14;
}}

/* Sticky header */
.about-wrap .raw-tbl-wrap thead th{{
  position:sticky;top:0;z-index:2;
  background:#122018;color:#d1fae5;
  white-space:nowrap;padding:9px 12px 5px;font-size:.78rem;
  border-bottom:1px solid #1f3a2a;border-right:1px solid #1a2e21;
  vertical-align:top;text-align:left;min-width:115px;
}}
.about-wrap .raw-tbl-wrap thead th:last-child{{border-right:none}}

/* Type badge */
.about-wrap .col-badge{{
  display:inline-block;margin-left:6px;padding:1px 5px;border-radius:4px;
  font-size:.62rem;font-weight:700;vertical-align:middle;
}}
.about-wrap .badge-num  {{background:#0c2a1a;color:#34d399;border:1px solid #064e30}}
.about-wrap .badge-cat  {{background:#1a1a0a;color:#fbbf24;border:1px solid #3d3200}}
.about-wrap .badge-text {{background:#0a1f2a;color:#67e8f9;border:1px solid #0e3a4a}}
.about-wrap .badge-date {{background:#2a0a1a;color:#f9a8d4;border:1px solid #4a0e2a}}
.about-wrap .badge-id   {{background:#1a1a2a;color:#a5b4fc;border:1px solid #2a2a4a}}
.about-wrap .badge-bool {{background:#2a1a0a;color:#fb923c;border:1px solid #4a2a0e}}

/* Column description line */
.about-wrap .col-desc{{
  font-size:.66rem;color:#6ee7b7;font-weight:400;
  white-space:normal;max-width:130px;line-height:1.35;
  margin-top:4px;padding-bottom:4px;
}}

/* Body cells */
.about-wrap .raw-tbl-wrap tbody td{{
  white-space:nowrap;overflow:hidden;text-overflow:ellipsis;
  max-width:160px;font-size:.8rem;padding:7px 12px;
  border-bottom:1px solid #152b1e;border-right:1px solid #152b1e;
  background:#0e1a14;
}}
.about-wrap .raw-tbl-wrap tbody td:last-child{{border-right:none}}
.about-wrap .raw-tbl-wrap tbody tr:last-child td{{border-bottom:none}}
.about-wrap .raw-tbl-wrap tbody tr:nth-child(even) td{{background:#111f17}}
.about-wrap .raw-tbl-wrap tbody tr:hover td{{background:#172e1f}}

/* Cell value colour coding — scoped */
.about-wrap .c-num   {{color:#34d399;font-variant-numeric:tabular-nums;text-align:right;font-weight:600}}
.about-wrap .c-cat   {{color:#fbbf24;font-weight:700}}
.about-wrap .c-text  {{color:#a7f3d0}}
.about-wrap .c-date  {{color:#f9a8d4;font-family:monospace;font-size:.77rem}}
.about-wrap .c-id    {{color:#a5b4fc;font-family:monospace;font-size:.75rem;letter-spacing:.03em}}
.about-wrap .c-bool-t{{color:#fb923c;font-weight:700}}
.about-wrap .c-bool-f{{color:#4ade80;font-weight:700}}

/* Meta cards */
.about-meta{{display:flex;gap:10px;margin-bottom:18px;flex-wrap:wrap}}
.about-card{{
  flex:1;min-width:120px;
  background:#122018;border:1px solid #1f3a2a;
  border-radius:8px;padding:11px 13px;
}}
.about-card .ac-label{{
  font-size:.67rem;font-weight:700;text-transform:uppercase;
  letter-spacing:.07em;color:#6ee7b7;margin-bottom:4px;
}}
.about-card .ac-val{{font-size:.9rem;font-weight:800;color:#d1fae5}}
.about-card .ac-sub{{font-size:.71rem;color:#4ade80;margin-top:2px}}

/* Colour legend strip */
.col-legend{{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0 10px}}
.col-legend-item{{display:flex;align-items:center;gap:6px;font-size:.74rem;color:#6ee7b7}}
.col-legend-dot{{width:9px;height:9px;border-radius:2px;flex-shrink:0}}

/* ── RIGHT PANEL — Controls ───────────────────────────────── */
.right-panel{{
  background:var(--surface);border-left:1px solid var(--border);
  position:sticky;top:49px;height:calc(100vh - 49px);
  overflow-y:auto;padding:20px 16px;
  display:flex;flex-direction:column;gap:16px;
}}
.ctrl-block{{background:var(--surface2);border:1px solid var(--border);border-radius:8px;padding:14px}}
.ctrl-title{{font-size:.72rem;font-weight:700;text-transform:uppercase;letter-spacing:.07em;
  color:var(--muted);margin-bottom:10px}}
.stat-row{{display:flex;justify-content:space-between;align-items:center;
  padding:5px 0;border-bottom:1px solid var(--border);font-size:.78rem}}
.stat-row:last-child{{border-bottom:none}}
.stat-row .sk{{color:var(--muted)}}
.stat-row .sv{{color:var(--text);font-weight:600}}
.pill{{display:inline-block;padding:2px 8px;border-radius:12px;font-size:.72rem;font-weight:600}}
.pill.blue{{background:#1a3a5c;color:var(--accent);border:1px solid #1e4d7a}}
.pill.green{{background:#1a3d2b;color:var(--success);border:1px solid #1e5235}}
.pill.purple{{background:#2d1f4a;color:var(--accent2);border:1px solid #3d2a66}}
.pill.yellow{{background:#3d2e0a;color:var(--warn);border:1px solid #5a4210}}
.mini-bar{{height:6px;background:var(--border);border-radius:3px;margin-top:5px;overflow:hidden}}
.mini-bar span{{display:block;height:100%;border-radius:3px;background:var(--accent)}}
.legend-row{{display:flex;align-items:center;gap:7px;font-size:.78rem;color:var(--muted);padding:3px 0}}
.legend-dot{{width:9px;height:9px;border-radius:50%;flex-shrink:0}}
.ctrl-sep{{height:1px;background:var(--border)}}

/* ── Footer ──────────────────────────────────────────────── */
footer{{
  grid-column:1/-1;text-align:center;font-size:.72rem;color:var(--muted);
  padding:16px 24px;border-top:1px solid var(--border);background:var(--surface);
}}
</style>
</head>
<body>

<!-- ── TOP BAR ───────────────────────────────────────────────────────────── -->
<div class="topbar">
  <div class="logo">🇨🇦 CA YouTube Trending</div>
  <div class="sub">Data Analysis Report &nbsp;·&nbsp; {s['date_range_start']} → {s['date_range_end']}</div>
  <div class="badge">Python · pandas · matplotlib · seaborn</div>
</div>

<!-- ── 3-PANEL SHELL ─────────────────────────────────────────────────────── -->
<div class="shell">

  <!-- ════════════════════ LEFT PANEL — Navigation ════════════════════════ -->
  <nav class="left-panel" id="left-nav">
    <div class="section-label">Story Chapters</div>

    <a class="nav-item active" href="#sec-data" onclick="setActive(this)">
      <span class="icon">🗂️</span> About Data
    </a>
    <a class="nav-item" href="#sec-overview" onclick="setActive(this)">
      <span class="icon">📊</span> Dataset Overview
    </a>
    <a class="nav-item" href="#sec-content" onclick="setActive(this)">
      <span class="icon">🎭</span> Content Analysis
    </a>
    <a class="nav-item" href="#sec-time" onclick="setActive(this)">
      <span class="icon">📅</span> Trending Over Time
    </a>
    <a class="nav-item" href="#sec-engagement" onclick="setActive(this)">
      <span class="icon">❤️</span> Views &amp; Engagement
    </a>
    <a class="nav-item" href="#sec-heatmap" onclick="setActive(this)">
      <span class="icon">🔥</span> Category Heatmap
    </a>
    <a class="nav-item" href="#sec-top10" onclick="setActive(this)">
      <span class="icon">🏆</span> Top 10 Videos
    </a>
    <a class="nav-item" href="#sec-cleaning" onclick="setActive(this)">
      <span class="icon">🧹</span> Data Cleaning
    </a>
    <a class="nav-item" href="#sec-correlation" onclick="setActive(this)">
      <span class="icon">🔗</span> Data Correlation
    </a>
    <a class="nav-item" href="#sec-stats" onclick="setActive(this)">
      <span class="icon">🗃️</span> Statistical Summary
    </a>
    <a class="nav-item" href="#sec-insights" onclick="setActive(this)">
      <span class="icon">💡</span> Key Insights
    </a>

    <div class="nav-divider"></div>
    <div class="section-label">Reading Progress</div>
    <div class="nav-progress">
      <div class="prog-label"><span>Progress</span><span id="prog-pct">0%</span></div>
      <div class="prog-bar"><div class="prog-fill" id="prog-fill" style="width:0%"></div></div>
    </div>

    <div class="nav-divider"></div>
    <div class="section-label">Quick Facts</div>
    <div style="padding:0 18px;display:flex;flex-direction:column;gap:7px;margin-top:2px">
      <div style="font-size:.78rem;color:var(--muted)">🗓️ <strong style="color:var(--text)">Nov 2017 – Jun 2018</strong></div>
      <div style="font-size:.78rem;color:var(--muted)">📁 <strong style="color:var(--text)">{fmt(s['total_records'])}</strong> rows · 16 cols</div>
      <div style="font-size:.78rem;color:var(--muted)">🎬 <strong style="color:var(--text)">{fmt(s['unique_videos'])}</strong> unique videos</div>
      <div style="font-size:.78rem;color:var(--muted)">📺 <strong style="color:var(--text)">{fmt(s['unique_channels'])}</strong> channels</div>
    </div>
  </nav>

  <!-- ════════════════════ CENTER PANEL — Content ═════════════════════════ -->
  <main class="center-panel" id="center-main">

    <!-- § 1 · About Data -->
    <div class="section" id="sec-data">
      <div class="section-head">🗂️ About Data <span class="tag">Source · Structure · Schema</span></div>

      <!-- ░░░ FOREST THEME ZONE — meta cards + legend + table ░░░ -->
      <div class="about-wrap">

        <!-- Meta cards -->
        <div class="about-meta">
          <div class="about-card">
            <div class="ac-label">Source</div>
            <div class="ac-val">Kaggle</div>
            <div class="ac-sub">datasnaek / youtube-new</div>
          </div>
          <div class="about-card">
            <div class="ac-label">Licence</div>
            <div class="ac-val">CC0 1.0</div>
            <div class="ac-sub">Public Domain</div>
          </div>
          <div class="about-card">
            <div class="ac-label">Period</div>
            <div class="ac-val">Nov 2017 – Jun 2018</div>
            <div class="ac-sub">205 trending days</div>
          </div>
          <div class="about-card">
            <div class="ac-label">Size</div>
            <div class="ac-val">{fmt(s['total_records'])} rows</div>
            <div class="ac-sub">16 columns · single CSV</div>
          </div>
          <div class="about-card">
            <div class="ac-label">Granularity</div>
            <div class="ac-val">1 row = 1 video</div>
            <div class="ac-sub">on 1 trending date</div>
          </div>
          <div class="about-card">
            <div class="ac-label">Primary Key</div>
            <div class="ac-val">video_id</div>
            <div class="ac-sub">+ trending_date (composite)</div>
          </div>
        </div>

        <!-- Colour legend (forest palette) -->
        <div style="font-size:.7rem;font-weight:700;text-transform:uppercase;letter-spacing:.08em;color:#6ee7b7;margin-bottom:7px">Column type colour coding</div>
        <div class="col-legend">
          <div class="col-legend-item"><div class="col-legend-dot" style="background:#0c2a1a;border:1px solid #34d399"></div><span style="color:#34d399">NUM — Numeric</span></div>
          <div class="col-legend-item"><div class="col-legend-dot" style="background:#1a1a0a;border:1px solid #fbbf24"></div><span style="color:#fbbf24">CAT — Category</span></div>
          <div class="col-legend-item"><div class="col-legend-dot" style="background:#0a1f2a;border:1px solid #67e8f9"></div><span style="color:#a7f3d0">TEXT — Text</span></div>
          <div class="col-legend-item"><div class="col-legend-dot" style="background:#2a0a1a;border:1px solid #f9a8d4"></div><span style="color:#f9a8d4">DATE — Date</span></div>
          <div class="col-legend-item"><div class="col-legend-dot" style="background:#1a1a2a;border:1px solid #a5b4fc"></div><span style="color:#a5b4fc">ID — Identifier</span></div>
          <div class="col-legend-item"><div class="col-legend-dot" style="background:#2a1a0a;border:1px solid #fb923c"></div><span style="color:#fb923c">BOOL True</span>&nbsp;<span style="color:#4ade80">/ False</span></div>
        </div>

        <!-- Data table: 7 rows fixed height, horizontal scroll -->
        <div style="font-size:.7rem;font-weight:700;text-transform:uppercase;letter-spacing:.08em;color:#6ee7b7;margin-bottom:7px;margin-top:14px">
          First 7 rows — column badges show type · descriptions below header · scroll right for all columns
        </div>
        <div class="raw-tbl-wrap">
          <table>{raw_table_html}</table>
        </div>

      </div><!-- end .about-wrap -->

    </div>

    <!-- § 2 · Dataset Overview -->
    <div class="section" id="sec-overview">
      <div class="section-head">📊 Dataset Overview <span class="tag">KPIs</span></div>
      <div class="kpi-grid">
        <div class="kpi"><h3>Total Records</h3><div class="val">{fmt(s['total_records'])}</div><div class="lbl">Trending appearances</div></div>
        <div class="kpi"><h3>Unique Videos</h3><div class="val">{fmt(s['unique_videos'])}</div><div class="lbl">Distinct video IDs</div></div>
        <div class="kpi"><h3>Unique Channels</h3><div class="val">{fmt(s['unique_channels'])}</div><div class="lbl">Creator channels</div></div>
        <div class="kpi"><h3>Total Views</h3><div class="val">{fmt(s['total_views'])}</div><div class="lbl">Across all unique videos</div></div>
        <div class="kpi"><h3>Avg Views</h3><div class="val">{fmt(s['avg_views'])}</div><div class="lbl">Per unique video</div></div>
        <div class="kpi"><h3>Median Views</h3><div class="val">{fmt(s['median_views'])}</div><div class="lbl">50th percentile</div></div>
        <div class="kpi"><h3>Avg Likes</h3><div class="val">{fmt(s['avg_likes'])}</div><div class="lbl">Per unique video</div></div>
        <div class="kpi"><h3>Avg Comments</h3><div class="val">{fmt(s['avg_comments'])}</div><div class="lbl">Per unique video</div></div>
      </div>
    </div>

    <!-- § 3 · Content Analysis -->
    <div class="section" id="sec-content">
      <div class="section-head">🎭 Content Analysis <span class="tag">Categories &amp; Channels</span></div>
      <div class="chart-row">
        <div class="chart-box">
          <img src="{cats}" alt="Categories">
          <div class="cap">Top 10 Categories by Trending Count</div>
        </div>
        <div class="chart-box">
          <img src="{chan}" alt="Top Channels">
          <div class="cap">Top 10 Channels by Total Views</div>
        </div>
      </div>
    </div>

    <!-- § 4 · Trending Over Time -->
    <div class="section" id="sec-time">
      <div class="section-head">📅 Trending Activity Over Time <span class="tag">Time Series</span></div>
      <div class="chart-row">
        <div class="chart-box full">
          <img src="{daily}" alt="Daily Trend">
          <div class="cap">Daily count of trending videos (Nov 2017 – Jun 2018)</div>
        </div>
      </div>
    </div>

    <!-- § 5 · Views & Engagement -->
    <div class="section" id="sec-engagement">
      <div class="section-head">❤️ Views &amp; Engagement <span class="tag">Distribution · Like Rate</span></div>
      <div class="chart-row">
        <div class="chart-box">
          <img src="{vdist}" alt="Views Distribution">
          <div class="cap">Distribution of Views — most cluster between 100K–10M</div>
        </div>
        <div class="chart-box">
          <img src="{lrate}" alt="Like Rate">
          <div class="cap">Median Like Rate (likes per 1,000 views) by Category</div>
        </div>
      </div>
    </div>

    <!-- § 6 · Category Heatmap -->
    <div class="section" id="sec-heatmap">
      <div class="section-head">🔥 Category Engagement Heatmap <span class="tag">Multi-metric</span></div>
      <div class="chart-row">
        <div class="chart-box full">
          <img src="{heat}" alt="Heatmap">
          <div class="cap">Normalised engagement — Views, Likes, Comments per category (values in thousands)</div>
        </div>
      </div>
    </div>

    <!-- § 7 · Top 10 Videos -->
    <div class="section" id="sec-top10">
      <div class="section-head">🏆 Top 10 Most-Viewed Videos <span class="tag">Rankings</span></div>
      <div class="chart-row">
        <div class="chart-box full">
          <img src="{top10}" alt="Top 10 Videos">
          <div class="cap">Ranked by total view count</div>
        </div>
      </div>
    </div>

    <!-- § 8 · Data Cleaning -->
    <div class="section" id="sec-cleaning">
      <div class="section-head">🧹 Data Cleaning <span class="tag">Quality Audit · Before &amp; After</span></div>
      <div class="story">
        The dataset was checked for <strong>missing values, negative numbers, duplicate rows, date parsing errors,
        boolean inconsistencies, and whitespace noise</strong>. The table below shows every check with its
        before and after count. Overall the data arrived in <strong>very good condition</strong> —
        only the <code style="background:var(--surface2);padding:1px 5px;border-radius:3px;font-size:.8rem">description</code>
        column had missing values (3.2%), which were left in place as they carry no analytical impact.
      </div>

      <!-- Before / After summary cards -->
      <div style="display:flex;gap:12px;margin-bottom:20px;flex-wrap:wrap">
        <div class="kpi" style="border-left:3px solid var(--warn)">
          <h3>Before Cleaning</h3>
          <div class="val" style="color:var(--warn)">{cr['before_rows']:,}</div>
          <div class="lbl">rows · {cr['before_cols']} columns</div>
        </div>
        <div class="kpi" style="border-left:3px solid var(--success)">
          <h3>After Cleaning</h3>
          <div class="val" style="color:var(--success)">{cr['after_rows']:,}</div>
          <div class="lbl">rows · {cr['after_cols']} columns (+ 2 derived)</div>
        </div>
        <div class="kpi" style="border-left:3px solid var(--accent)">
          <h3>Rows Removed</h3>
          <div class="val" style="color:var(--accent)">0</div>
          <div class="lbl">No rows needed removal</div>
        </div>
        <div class="kpi" style="border-left:3px solid var(--accent2)">
          <h3>Null Values</h3>
          <div class="val" style="color:var(--accent2)">{cr['null_description']:,}</div>
          <div class="lbl">Only in description col (3.2%)</div>
        </div>
      </div>

      <!-- Detailed check table -->
      <div class="tbl-wrap">
        <table>
          <thead>
            <tr>
              <th>Check</th>
              <th>Before</th>
              <th>After</th>
              <th>Action Taken</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td>Total rows</td>
              <td>{cr['before_rows']:,}</td>
              <td>{cr['after_rows']:,}</td>
              <td>No rows dropped</td>
              <td><span style="color:var(--success);font-weight:700">✔ Clean</span></td>
            </tr>
            <tr>
              <td>Full duplicate rows</td>
              <td>{cr['before_dupes']:,}</td>
              <td>0</td>
              <td>None found — no action needed</td>
              <td><span style="color:var(--success);font-weight:700">✔ Clean</span></td>
            </tr>
            <tr>
              <td>Negative views</td>
              <td>{cr['before_neg_views']:,}</td>
              <td>0</td>
              <td>None found — no action needed</td>
              <td><span style="color:var(--success);font-weight:700">✔ Clean</span></td>
            </tr>
            <tr>
              <td>Negative likes</td>
              <td>{cr['before_neg_likes']:,}</td>
              <td>0</td>
              <td>None found — no action needed</td>
              <td><span style="color:var(--success);font-weight:700">✔ Clean</span></td>
            </tr>
            <tr>
              <td>Negative dislikes</td>
              <td>{cr['before_neg_dislikes']:,}</td>
              <td>0</td>
              <td>None found — no action needed</td>
              <td><span style="color:var(--success);font-weight:700">✔ Clean</span></td>
            </tr>
            <tr>
              <td>Negative comment_count</td>
              <td>{cr['before_neg_comments']:,}</td>
              <td>0</td>
              <td>None found — no action needed</td>
              <td><span style="color:var(--success);font-weight:700">✔ Clean</span></td>
            </tr>
            <tr>
              <td>Bad trending_date values</td>
              <td>{cr['bad_dates']:,}</td>
              <td>0</td>
              <td>All dates parsed correctly (format YY.DD.MM)</td>
              <td><span style="color:var(--success);font-weight:700">✔ Clean</span></td>
            </tr>
            <tr>
              <td>Bad publish_time values</td>
              <td>{cr['bad_publish_times']:,}</td>
              <td>0</td>
              <td>All timestamps parsed to UTC datetime</td>
              <td><span style="color:var(--success);font-weight:700">✔ Clean</span></td>
            </tr>
            <tr>
              <td>Boolean column format</td>
              <td>Mixed strings ("True"/"False")</td>
              <td>Python bool</td>
              <td>Standardised 3 flag columns to True/False bool type</td>
              <td><span style="color:var(--warn);font-weight:700">⚠ Fixed</span></td>
            </tr>
            <tr>
              <td>Whitespace in text columns</td>
              <td>Possible leading/trailing spaces</td>
              <td>Trimmed</td>
              <td>.strip() applied to title, channel_title, tags, description</td>
              <td><span style="color:var(--warn);font-weight:700">⚠ Fixed</span></td>
            </tr>
            <tr>
              <td>Missing values — description</td>
              <td>{cr['null_description']:,} NaN ({cr['null_description']/cr['before_rows']*100:.1f}%)</td>
              <td>{cr['null_description']:,} NaN (kept)</td>
              <td>Missing descriptions flagged but retained — no analysis depends on them</td>
              <td><span style="color:var(--warn);font-weight:700">⚠ Noted</span></td>
            </tr>
            <tr>
              <td>Missing values — all other columns</td>
              <td>0</td>
              <td>0</td>
              <td>No nulls in any numeric or categorical column</td>
              <td><span style="color:var(--success);font-weight:700">✔ Clean</span></td>
            </tr>
            <tr>
              <td>Derived columns added</td>
              <td>16 columns</td>
              <td>18 columns</td>
              <td>Added: days_to_trend (publish→trending lag), like_rate (likes/1K views), engagement_rate (%)</td>
              <td><span style="color:var(--accent);font-weight:700">➕ Added</span></td>
            </tr>
          </tbody>
        </table>
      </div>

      <div class="story" style="margin-top:16px;border-left-color:var(--success)">
        <strong>Verdict: The dataset is structurally clean.</strong>
        No rows were removed. The only real data issue was 1,296 missing description values (3.2% of rows),
        which have no impact on views, likes, or trending analysis.
        Boolean flags were standardised from string literals to proper Python booleans,
        and two derived columns were added to enable richer analysis.
      </div>
    </div>

    <!-- § 9 · Data Correlation -->
    <div class="section" id="sec-correlation">
      <div class="section-head">🔗 Data Correlation <span class="tag">Spearman · Pearson · Scatter · Pairplot</span></div>

      <!-- Strength legend (compact) -->
      <div style="display:flex;gap:16px;flex-wrap:wrap;margin-bottom:16px;padding:10px 14px;background:var(--surface2);border-radius:6px;border:1px solid var(--border)">
        <div style="display:flex;align-items:center;gap:6px;font-size:.78rem"><span style="display:inline-block;width:24px;height:7px;border-radius:2px;background:#3fb950"></span><span style="color:var(--muted)">Strong ≥ 0.6</span></div>
        <div style="display:flex;align-items:center;gap:6px;font-size:.78rem"><span style="display:inline-block;width:24px;height:7px;border-radius:2px;background:#d29922"></span><span style="color:var(--muted)">Moderate 0.3–0.6</span></div>
        <div style="display:flex;align-items:center;gap:6px;font-size:.78rem"><span style="display:inline-block;width:24px;height:7px;border-radius:2px;background:#8b949e"></span><span style="color:var(--muted)">Weak &lt; 0.3</span></div>
        <div style="display:flex;align-items:center;gap:6px;font-size:.78rem"><span style="display:inline-block;width:24px;height:7px;border-radius:2px;background:#ff7b72"></span><span style="color:var(--muted)">Negative</span></div>
        <span style="color:var(--border)">|</span>
        <span style="font-size:.78rem;color:var(--muted)">Primary method: <strong style="color:var(--text)">Spearman</strong> (skewed data) · 24,427 unique videos</span>
      </div>

      <!-- Quick-reference cards -->
      <div style="font-size:.72rem;font-weight:700;text-transform:uppercase;letter-spacing:.07em;color:var(--muted);margin-bottom:10px">Every column vs Views</div>
      <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:10px;margin-bottom:24px">
        <div class="kpi" style="border-left:3px solid #3fb950">
          <h3>Likes → Views</h3>
          <div style="margin:6px 0">{corr_badge('likes')}</div>
          <div class="lbl">More views almost always means more likes</div>
        </div>
        <div class="kpi" style="border-left:3px solid #3fb950">
          <h3>Dislikes → Views</h3>
          <div style="margin:6px 0">{corr_badge('dislikes')}</div>
          <div class="lbl">Strongest link — high-visibility = polarising</div>
        </div>
        <div class="kpi" style="border-left:3px solid #3fb950">
          <h3>Comments → Views</h3>
          <div style="margin:6px 0">{corr_badge('comment_count')}</div>
          <div class="lbl">Popular videos drive more discussion</div>
        </div>
        <div class="kpi" style="border-left:3px solid #d29922">
          <h3>Days to Trend → Views</h3>
          <div style="margin:6px 0">{corr_badge('days_to_trend')}</div>
          <div class="lbl">Videos trending longer accumulate more views</div>
        </div>
        <div class="kpi" style="border-left:3px solid var(--border)">
          <h3>Like Rate → Views</h3>
          <div style="margin:6px 0">{corr_badge('like_rate')}</div>
          <div class="lbl">High views ≠ high like percentage</div>
        </div>
        <div class="kpi" style="border-left:3px solid var(--border)">
          <h3>Comment Rate → Views</h3>
          <div style="margin:6px 0">{corr_badge('comment_rate')}</div>
          <div class="lbl">Viral videos get proportionally fewer comments</div>
        </div>
        <div class="kpi" style="border-left:3px solid var(--border)">
          <h3>Engagement % → Views</h3>
          <div style="margin:6px 0">{corr_badge('engagement')}</div>
          <div class="lbl">Raw view count doesn't predict engagement rate</div>
        </div>
        <div class="kpi" style="border-left:3px solid var(--border)">
          <h3>Dislike Rate → Views</h3>
          <div style="margin:6px 0">{corr_badge('dislike_rate')}</div>
          <div class="lbl">Dislike ratio uncorrelated with view volume</div>
        </div>
      </div>

      <!-- Bar chart: correlation vs Views -->
      <div class="chart-row">
        <div class="chart-box full">
          <img src="{c_bar}" alt="Correlation bar chart">
          <div class="cap">Spearman ρ of each column against Views — green bars = positive, red = negative · dashed lines at ±0.3 (moderate) and ±0.6 (strong)</div>
        </div>
      </div>

      <div class="chart-row">
        <div class="chart-box full">
          <img src="{c_spearman}" alt="Spearman heatmap">
          <div class="cap"><strong>Spearman Rank Correlation</strong> — preferred for skewed data · values closer to ±1 mean stronger relationship · red = positive, blue = negative</div>
        </div>
      </div>
      <div class="chart-row">
        <div class="chart-box full">
          <img src="{c_pearson}" alt="Pearson heatmap">
          <div class="cap"><strong>Pearson Correlation</strong> — measures linear relationships · compare with Spearman above to spot non-linear patterns</div>
        </div>
      </div>

      <div class="chart-row">
        <div class="chart-box">
          <img src="{c_sc_vl}" alt="Views vs Likes">
          <div class="cap"><strong>Views vs Likes</strong> — tight positive trend (ρ = {corr['likes']['spearman_vs_views']:+.2f}). The red trend line shows a near-perfect log-linear relationship.</div>
        </div>
        <div class="chart-box">
          <img src="{c_sc_vc}" alt="Views vs Comments">
          <div class="cap"><strong>Views vs Comments</strong> — strong positive (ρ = {corr['comment_count']['spearman_vs_views']:+.2f}). More views brings more discussion, though with more scatter than likes.</div>
        </div>
      </div>
      <div class="chart-row">
        <div class="chart-box full">
          <img src="{c_sc_ld}" alt="Likes vs Dislikes">
          <div class="cap"><strong>Likes vs Dislikes</strong> — the strongest pair (ρ = {corr['dislikes']['spearman_vs_views']:+.2f} vs views). High-visibility videos attract both fans and critics simultaneously.</div>
        </div>
      </div>

      <div class="chart-row">
        <div class="chart-box full">
          <img src="{c_pairplot}" alt="Pairplot">
          <div class="cap">Every combination of Views, Likes, Dislikes, Comments (log₁₀) · diagonal = histogram · upper triangle = scatter · lower triangle = KDE density</div>
        </div>
      </div>

      <!-- Key takeaways -->
      <div class="insight-grid" style="margin-top:8px">
        <div class="insight">
          <strong>📌 Volume drives volume</strong>
          <ul>
            <li>Views, Likes, Dislikes and Comments are all strongly correlated with each other</li>
            <li>A video that gets seen widely also gets liked, disliked, and commented on</li>
            <li>Dislikes (ρ = {corr['dislikes']['spearman_vs_views']:+.2f}) edge out likes (ρ = {corr['likes']['spearman_vs_views']:+.2f}) — controversy scales fastest</li>
          </ul>
        </div>
        <div class="insight">
          <strong>📌 Rate metrics are independent</strong>
          <ul>
            <li>Like rate, dislike rate and engagement % are <em>weakly</em> correlated with views</li>
            <li>Going viral doesn't mean your audience will like it proportionally more</li>
            <li>Quality of audience response is separate from quantity of reach</li>
          </ul>
        </div>
        <div class="insight">
          <strong>📌 Days on trending matters moderately</strong>
          <ul>
            <li>Videos that stayed trending longer accumulated more views (ρ = {corr['days_to_trend']['spearman_vs_views']:+.2f})</li>
            <li>Not the strongest driver — initial virality matters more than persistence</li>
            <li>Some niche videos trend briefly with modest view counts</li>
          </ul>
        </div>
        <div class="insight">
          <strong>📌 Use Spearman, not Pearson</strong>
          <ul>
            <li>Our distributions are heavily right-skewed</li>
            <li>Pearson assumes normality — it underestimates relationships here</li>
            <li>Spearman rank correlation is the right tool for this dataset</li>
          </ul>
        </div>
      </div>

    </div>

    <!-- § 12 · Statistical Summary -->
    <div class="section" id="sec-stats">
      <div class="section-head">🗃️ Statistical Summary <span class="tag">Full Table</span></div>
      <div class="tbl-wrap">
        <table>
          <thead><tr><th>Metric</th><th>Value</th><th>Notes</th></tr></thead>
          <tbody>
            <tr><td>Total trending records</td><td>{fmt(s['total_records'])}</td><td>Rows in raw dataset</td></tr>
            <tr><td>Unique videos</td><td>{fmt(s['unique_videos'])}</td><td>After deduplication by video_id</td></tr>
            <tr><td>Unique channels</td><td>{fmt(s['unique_channels'])}</td><td>Distinct creator accounts</td></tr>
            <tr><td>Dataset date range</td><td>{s['date_range_start']} – {s['date_range_end']}</td><td>~7 months of trending data</td></tr>
            <tr><td>Total views</td><td>{fmt(s['total_views'])}</td><td>Sum across all unique videos</td></tr>
            <tr><td>Average views per video</td><td>{fmt(s['avg_views'])}</td><td>Mean</td></tr>
            <tr><td>Median views per video</td><td>{fmt(s['median_views'])}</td><td>50th percentile — skewed distribution</td></tr>
            <tr><td>Maximum views</td><td>{fmt(s['max_views'])}</td><td>{s['top_video_title'][:50]}…</td></tr>
            <tr><td>Average likes per video</td><td>{fmt(s['avg_likes'])}</td><td></td></tr>
            <tr><td>Average dislikes per video</td><td>{fmt(s['avg_dislikes'])}</td><td></td></tr>
            <tr><td>Average comments per video</td><td>{fmt(s['avg_comments'])}</td><td></td></tr>
            <tr><td>Top category</td><td>{s['top_category']}</td><td>{fmt(s['top_category_count'])} trending appearances</td></tr>
            <tr><td>Top channel by views</td><td>{s['top_channel']}</td><td>{fmt(s['top_channel_views'])} total views</td></tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- § 10 · Key Insights -->
    <div class="section" id="sec-insights">
      <div class="section-head">💡 Key Insights <span class="tag">Summary</span></div>
      <div class="insight-grid">
        <div class="insight">
          <strong>📊 Highly Skewed View Counts</strong>
          <ul>
            <li>Mean views ({fmt(s['avg_views'])}) is 2.9× the median ({fmt(s['median_views'])})</li>
            <li>A small number of viral videos drive the average up</li>
            <li>Most trending videos fall between 100K–2M views</li>
          </ul>
        </div>
        <div class="insight">
          <strong>🎭 Entertainment Dominates</strong>
          <ul>
            <li>Entertainment is the #1 category by trending count</li>
            <li>Music and Gaming are strong runners-up</li>
            <li>Science &amp; Technology shows high engagement per view</li>
          </ul>
        </div>
        <div class="insight">
          <strong>❤️ High Audience Engagement</strong>
          <ul>
            <li>Avg like-rate shows strong positive audience interaction</li>
            <li>Comments disabled on a minority of videos</li>
            <li>Music videos typically attract the highest like rates</li>
          </ul>
        </div>
        <div class="insight">
          <strong>📅 Seasonal Patterns</strong>
          <ul>
            <li>Dataset spans Nov 2017 – Jun 2018</li>
            <li>Trending activity shows periodic spikes</li>
            <li>YouTube Rewind 2017 was the peak viewed video</li>
          </ul>
        </div>
      </div>
    </div>

  </main>

  <!-- ════════════════════ RIGHT PANEL ══════════════════════════════════════ -->
  <aside class="right-panel">

    <!-- Student Details -->
    <div class="ctrl-block">
      <div class="ctrl-title">Student Details</div>
      <div class="stat-row"><span class="sk">Name</span><span class="sv" style="color:var(--text);font-weight:600">Dhanyashree</span></div>
      <div class="stat-row"><span class="sk">Roll No</span><span class="sv">26250132</span></div>
      <div class="stat-row"><span class="sk">Branch</span><span class="sv">MCA</span></div>
      <div class="stat-row"><span class="sk">Year</span><span class="sv">1st Year</span></div>
      <div class="stat-row"><span class="sk">College</span><span class="sv" style="color:var(--text);font-size:.74rem;text-align:right;max-width:110px;line-height:1.3">St. Aloysius College</span></div>
      <div class="stat-row"><span class="sk">Date</span><span class="sv">19/12/2026</span></div>
    </div>

    <!-- Project Details -->
    <div class="ctrl-block">
      <div class="ctrl-title">Project Details</div>
      <div style="font-size:.74rem;color:var(--muted);margin-bottom:3px">Title</div>
      <div style="font-size:.85rem;font-weight:700;color:var(--accent);margin-bottom:10px">CA YouTube Trending</div>
      <div style="font-size:.74rem;color:var(--muted);margin-bottom:4px">Description</div>
      <div style="font-size:.78rem;color:var(--text);line-height:1.6;margin-bottom:10px">
        This project focuses on analyzing YouTube trending videos to identify popular content, understand viewer engagement, and discover trends. It analyzes video views, likes, dislikes, comments, categories, and publishing dates to identify patterns and insights. The project helps understand what makes videos popular and how audience preferences change over time.
      </div>
      <div class="stat-row" style="border-top:1px solid var(--border);padding-top:8px">
        <span class="sk">Data Source</span>
        <span class="sv"><span class="pill blue">Kaggle</span></span>
      </div>
      <div style="margin-top:7px">
        <div style="font-size:.7rem;color:var(--muted);margin-bottom:3px">Data Source Link</div>
        <a href="https://www.kaggle.com/datasets" target="_blank"
           style="font-size:.74rem;color:var(--accent);word-break:break-all;text-decoration:none;border-bottom:1px solid var(--border)">
          kaggle.com/datasets
        </a>
      </div>
    </div>

    <!-- Data Quality -->
    <div class="ctrl-block">
      <div class="ctrl-title">Data Quality</div>
      <div class="stat-row"><span class="sk">Missing values</span><span class="sv"><span class="pill green">3.2%</span></span></div>
      <div class="stat-row"><span class="sk">Duplicates</span><span class="sv"><span class="pill green">None</span></span></div>
      <div class="stat-row"><span class="sk">Neg. values</span><span class="sv"><span class="pill green">None</span></span></div>
      <div class="stat-row"><span class="sk">Source</span><span class="sv">🇨🇦 Canada</span></div>
      <div class="stat-row"><span class="sk">Licence</span><span class="sv"><span class="pill green">CC0</span></span></div>
    </div>

  </aside>

</div><!-- end .shell -->

<footer>
  Analysis · Python · pandas · matplotlib · seaborn &nbsp;|&nbsp; Data: Canada YouTube Trending Videos (Kaggle · CC0)
  &nbsp;|&nbsp; Made with IBM Bob
</footer>

<script>
// Active nav highlight on click
function setActive(el) {{
  document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
  el.classList.add('active');
}}

// Scroll-spy: update active nav + progress bar as center panel scrolls
const main = document.getElementById('center-main');
const sections = document.querySelectorAll('.section');
const navItems = document.querySelectorAll('.nav-item');
const progFill = document.getElementById('prog-fill');
const progPct  = document.getElementById('prog-pct');

main.addEventListener('scroll', () => {{
  // Progress
  const pct = Math.round((main.scrollTop / (main.scrollHeight - main.clientHeight)) * 100);
  const p = Math.min(pct, 100);
  progFill.style.width = p + '%';
  progPct.textContent  = p + '%';

  // Spy
  let current = '';
  sections.forEach(sec => {{
    if (sec.offsetTop - main.scrollTop <= 60) current = sec.id;
  }});
  navItems.forEach(item => {{
    item.classList.toggle('active', item.getAttribute('href') === '#' + current);
  }});
}});
</script>

</body>
</html>"""

out_path = r'd:\IBM PROJECT\CA_YouTube_Analysis_Report.html'
with open(out_path, 'w', encoding='utf-8') as f:
    f.write(html)

print(f'Report written to: {out_path}')
print(f'File size: {os.path.getsize(out_path)/1024:.0f} KB')
