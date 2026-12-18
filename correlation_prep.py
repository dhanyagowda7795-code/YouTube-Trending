"""
Correlation Analysis — Pre-computation
Runs all correlation work in Python and saves:
  - output/correlation_matrix.csv
  - output/correlation_report.json
  - output/corr_*.png  (all charts)
Ready to drop into the report in the next session.
"""
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import json, os, warnings
warnings.filterwarnings('ignore')

OUT = r'd:\IBM PROJECT\output'
os.makedirs(OUT, exist_ok=True)

DARK_BG  = '#0d1117'
SURFACE  = '#161b22'
SURFACE2 = '#1c2128'
BORDER   = '#30363d'
TEXT     = '#e6edf3'
MUTED    = '#8b949e'

plt.rcParams.update({
    'figure.facecolor': DARK_BG, 'axes.facecolor': SURFACE,
    'axes.edgecolor': BORDER, 'axes.labelcolor': MUTED,
    'xtick.color': MUTED, 'ytick.color': MUTED,
    'text.color': TEXT, 'grid.color': BORDER,
    'grid.linewidth': 0.5, 'axes.titlecolor': TEXT,
    'axes.titlesize': 11, 'axes.labelsize': 9,
})

def savefig(fig, name):
    fig.savefig(os.path.join(OUT, name), dpi=100,
                bbox_inches='tight', facecolor=DARK_BG)
    plt.close(fig)
    print(f'  Saved {name}')

# ── Load & clean ──────────────────────────────────────────────────
raw = pd.read_csv(r'd:\IBM PROJECT\CAvideos.csv',
                  encoding='utf-8', on_bad_lines='skip')

raw['trending_date_parsed'] = pd.to_datetime(
    raw['trending_date'], format='%y.%d.%m', errors='coerce')
raw['publish_time_parsed'] = pd.to_datetime(
    raw['publish_time'], errors='coerce', utc=True)

# Unique video snapshot
df = (raw.sort_values('views', ascending=False)
         .drop_duplicates('video_id').copy())

df['days_to_trend'] = (
    df['trending_date_parsed'] -
    df['publish_time_parsed'].dt.tz_localize(None)
).dt.days

df['like_rate']   = df['likes']  / df['views'].replace(0, np.nan) * 1000
df['dislike_rate']= df['dislikes']/ df['views'].replace(0, np.nan) * 1000
df['comment_rate']= df['comment_count']/ df['views'].replace(0, np.nan) * 1000
df['engagement']  = (df['likes'] + df['dislikes'] + df['comment_count']) \
                    / df['views'].replace(0, np.nan) * 100

NUM_COLS = ['views','likes','dislikes','comment_count',
            'like_rate','dislike_rate','comment_rate',
            'engagement','days_to_trend']

LABELS = {
    'views':        'Views',
    'likes':        'Likes',
    'dislikes':     'Dislikes',
    'comment_count':'Comments',
    'like_rate':    'Like Rate\n(/1K views)',
    'dislike_rate': 'Dislike Rate\n(/1K views)',
    'comment_rate': 'Comment Rate\n(/1K views)',
    'engagement':   'Engagement %',
    'days_to_trend':'Days to Trend',
}

corr_df = df[NUM_COLS].dropna()

# ── 1. Pearson correlation matrix ─────────────────────────────────
pearson = corr_df.corr(method='pearson')
pearson.to_csv(os.path.join(OUT, 'correlation_matrix_pearson.csv'))

# ── 2. Spearman (rank) correlation matrix ─────────────────────────
spearman = corr_df.corr(method='spearman')
spearman.to_csv(os.path.join(OUT, 'correlation_matrix_spearman.csv'))

# ── Save report JSON ──────────────────────────────────────────────
report = {}
for col in NUM_COLS:
    if col == 'views': continue
    r_p = pearson.loc['views', col]
    r_s = spearman.loc['views', col]
    report[col] = {
        'pearson_vs_views':  round(r_p, 4),
        'spearman_vs_views': round(r_s, 4),
        'strength': 'strong' if abs(r_s) >= 0.6 else
                    'moderate' if abs(r_s) >= 0.3 else 'weak',
        'direction': 'positive' if r_s > 0 else 'negative',
    }

with open(os.path.join(OUT, 'correlation_report.json'),
          'w', encoding='utf-8') as f:
    json.dump(report, f, indent=2)

print("=== CORRELATION SUMMARY (Spearman vs Views) ===")
for col, v in report.items():
    print(f"  {col:<20} r={v['spearman_vs_views']:+.3f}  "
          f"({v['strength']} {v['direction']})")

# ── Chart 1: Pearson heatmap ───────────────────────────────────────
tick_labels = [LABELS[c] for c in NUM_COLS]
mask = np.triu(np.ones_like(pearson, dtype=bool), k=1)

fig, ax = plt.subplots(figsize=(10, 8))
fig.patch.set_facecolor(DARK_BG)
sns.heatmap(pearson, mask=~np.triu(np.ones_like(pearson, dtype=bool)),
            annot=True, fmt='.2f', cmap='RdBu_r', center=0,
            vmin=-1, vmax=1, linewidths=0.5, linecolor=SURFACE2,
            ax=ax, annot_kws={'size': 8, 'color': TEXT},
            xticklabels=tick_labels, yticklabels=tick_labels,
            cbar_kws={'label': 'Pearson r', 'shrink': 0.8})
ax.set_title('Pearson Correlation Matrix — All Numeric Columns',
             color=TEXT, fontsize=12, fontweight='bold', pad=14)
ax.tick_params(axis='x', rotation=30, labelsize=8)
ax.tick_params(axis='y', rotation=0,  labelsize=8)
ax.collections[0].colorbar.ax.tick_params(labelcolor=MUTED)
ax.collections[0].colorbar.ax.yaxis.label.set_color(MUTED)
plt.tight_layout()
savefig(fig, 'corr_pearson_heatmap.png')

# ── Chart 2: Spearman heatmap ─────────────────────────────────────
fig, ax = plt.subplots(figsize=(10, 8))
fig.patch.set_facecolor(DARK_BG)
sns.heatmap(spearman, mask=~np.triu(np.ones_like(spearman, dtype=bool)),
            annot=True, fmt='.2f', cmap='RdBu_r', center=0,
            vmin=-1, vmax=1, linewidths=0.5, linecolor=SURFACE2,
            ax=ax, annot_kws={'size': 8, 'color': TEXT},
            xticklabels=tick_labels, yticklabels=tick_labels,
            cbar_kws={'label': 'Spearman ρ', 'shrink': 0.8})
ax.set_title('Spearman Rank Correlation Matrix — All Numeric Columns',
             color=TEXT, fontsize=12, fontweight='bold', pad=14)
ax.tick_params(axis='x', rotation=30, labelsize=8)
ax.tick_params(axis='y', rotation=0,  labelsize=8)
ax.collections[0].colorbar.ax.tick_params(labelcolor=MUTED)
ax.collections[0].colorbar.ax.yaxis.label.set_color(MUTED)
plt.tight_layout()
savefig(fig, 'corr_spearman_heatmap.png')

# ── Chart 3: Views vs Likes scatter ───────────────────────────────
sample = df[['views','likes']].dropna()
sample = sample[(sample['views'] > 0) & (sample['likes'] > 0)].sample(
    min(5000, len(sample)), random_state=42)

fig, ax = plt.subplots(figsize=(8, 5))
fig.patch.set_facecolor(DARK_BG)
ax.scatter(np.log10(sample['views']), np.log10(sample['likes']),
           alpha=0.35, s=12, color='#58a6ff', edgecolors='none')
m, b = np.polyfit(np.log10(sample['views']),
                  np.log10(sample['likes']), 1)
x_line = np.linspace(np.log10(sample['views']).min(),
                     np.log10(sample['views']).max(), 100)
ax.plot(x_line, m * x_line + b, color='#ff7b72',
        linewidth=2, label=f'Trend line  r={pearson.loc["views","likes"]:.2f}')
ax.set_xlabel('Views (log₁₀)', color=MUTED)
ax.set_ylabel('Likes (log₁₀)', color=MUTED)
ax.set_title('Views vs Likes — Scatter Plot', color=TEXT, fontweight='bold')
ax.legend(fontsize=9, labelcolor=TEXT,
          facecolor=SURFACE2, edgecolor=BORDER)
ticks = [4, 5, 6, 7, 8]
ax.set_xticks(ticks); ax.set_xticklabels([f'10^{t}' for t in ticks])
ax.set_yticks([3,4,5,6,7]); ax.set_yticklabels([f'10^{t}' for t in [3,4,5,6,7]])
plt.tight_layout()
savefig(fig, 'corr_scatter_views_likes.png')

# ── Chart 4: Views vs Comments scatter ────────────────────────────
sample2 = df[['views','comment_count']].dropna()
sample2 = sample2[(sample2['views'] > 0) & (sample2['comment_count'] > 0)].sample(
    min(5000, len(sample2)), random_state=42)

fig, ax = plt.subplots(figsize=(8, 5))
fig.patch.set_facecolor(DARK_BG)
ax.scatter(np.log10(sample2['views']), np.log10(sample2['comment_count']),
           alpha=0.35, s=12, color='#3fb950', edgecolors='none')
m2, b2 = np.polyfit(np.log10(sample2['views']),
                    np.log10(sample2['comment_count']), 1)
ax.plot(x_line, m2 * x_line + b2, color='#ff7b72',
        linewidth=2, label=f'Trend line  r={pearson.loc["views","comment_count"]:.2f}')
ax.set_xlabel('Views (log₁₀)', color=MUTED)
ax.set_ylabel('Comments (log₁₀)', color=MUTED)
ax.set_title('Views vs Comments — Scatter Plot', color=TEXT, fontweight='bold')
ax.legend(fontsize=9, labelcolor=TEXT, facecolor=SURFACE2, edgecolor=BORDER)
ax.set_xticks(ticks); ax.set_xticklabels([f'10^{t}' for t in ticks])
plt.tight_layout()
savefig(fig, 'corr_scatter_views_comments.png')

# ── Chart 5: Likes vs Dislikes scatter ────────────────────────────
sample3 = df[['likes','dislikes']].dropna()
sample3 = sample3[(sample3['likes'] > 0) & (sample3['dislikes'] > 0)].sample(
    min(5000, len(sample3)), random_state=42)

fig, ax = plt.subplots(figsize=(8, 5))
fig.patch.set_facecolor(DARK_BG)
ax.scatter(np.log10(sample3['likes']), np.log10(sample3['dislikes']),
           alpha=0.35, s=12, color='#d29922', edgecolors='none')
m3, b3 = np.polyfit(np.log10(sample3['likes']),
                    np.log10(sample3['dislikes']), 1)
x3 = np.linspace(np.log10(sample3['likes']).min(),
                 np.log10(sample3['likes']).max(), 100)
ax.plot(x3, m3 * x3 + b3, color='#ff7b72',
        linewidth=2, label=f'Trend line  r={pearson.loc["likes","dislikes"]:.2f}')
ax.set_xlabel('Likes (log₁₀)', color=MUTED)
ax.set_ylabel('Dislikes (log₁₀)', color=MUTED)
ax.set_title('Likes vs Dislikes — Scatter Plot', color=TEXT, fontweight='bold')
ax.legend(fontsize=9, labelcolor=TEXT, facecolor=SURFACE2, edgecolor=BORDER)
plt.tight_layout()
savefig(fig, 'corr_scatter_likes_dislikes.png')

# ── Chart 6: Pairplot (Views, Likes, Dislikes, Comments) ──────────
pair_df = df[['views','likes','dislikes','comment_count']].dropna()
pair_df = pair_df[(pair_df > 0).all(axis=1)].sample(
    min(2000, len(pair_df)), random_state=42)
log_pair = np.log10(pair_df)
log_pair.columns = ['Views', 'Likes', 'Dislikes', 'Comments']

with plt.style.context('dark_background'):
    g = sns.PairGrid(log_pair, diag_sharey=False)
    g.map_upper(sns.scatterplot, alpha=0.3, s=8, color='#58a6ff')
    g.map_lower(sns.kdeplot, fill=True, alpha=0.5, color='#58a6ff')
    g.map_diag(sns.histplot, color='#58a6ff', bins=25, alpha=0.8)
    g.figure.patch.set_facecolor(DARK_BG)
    for ax in g.axes.flatten():
        ax.set_facecolor(SURFACE)
        for spine in ax.spines.values():
            spine.set_edgecolor(BORDER)
    g.figure.suptitle('Pairplot — Views, Likes, Dislikes, Comments (log₁₀)',
                       color=TEXT, fontsize=11, fontweight='bold', y=1.01)
    g.figure.savefig(os.path.join(OUT, 'corr_pairplot.png'),
                     dpi=100, bbox_inches='tight', facecolor=DARK_BG)
    plt.close()
    print('  Saved corr_pairplot.png')

# ── Chart 7: Bar chart — Spearman r vs Views ──────────────────────
cols_vs_views = [c for c in NUM_COLS if c != 'views']
r_vals = [spearman.loc['views', c] for c in cols_vs_views]
labels_vs = [LABELS[c].replace('\n', ' ') for c in cols_vs_views]
colors_bar = ['#3fb950' if r > 0 else '#ff7b72' for r in r_vals]

fig, ax = plt.subplots(figsize=(9, 4))
fig.patch.set_facecolor(DARK_BG)
bars = ax.barh(labels_vs, r_vals, color=colors_bar, edgecolor=DARK_BG,
               linewidth=0.4)
ax.axvline(0, color=MUTED, linewidth=0.8)
ax.axvline(0.6,  color='#3fb950', linewidth=0.6, linestyle='--', alpha=0.5)
ax.axvline(-0.6, color='#ff7b72', linewidth=0.6, linestyle='--', alpha=0.5)
ax.axvline(0.3,  color=MUTED, linewidth=0.4, linestyle=':', alpha=0.4)
ax.axvline(-0.3, color=MUTED, linewidth=0.4, linestyle=':', alpha=0.4)
ax.set_xlabel('Spearman ρ  (correlation with Views)', color=MUTED)
ax.set_title('How Strongly Does Each Column Correlate with Views?',
             color=TEXT, fontweight='bold')
for bar, val in zip(bars, r_vals):
    ax.text(val + (0.02 if val >= 0 else -0.02),
            bar.get_y() + bar.get_height() / 2,
            f'{val:+.2f}', va='center',
            ha='left' if val >= 0 else 'right',
            fontsize=8.5, color=TEXT, fontweight='bold')
ax.set_xlim(-1.1, 1.1)
ax.text(0.65, -0.9, 'Strong +', color='#3fb950', fontsize=7.5, alpha=0.7)
ax.text(-1.05, -0.9, 'Strong −', color='#ff7b72', fontsize=7.5, alpha=0.7)
plt.tight_layout()
savefig(fig, 'corr_bar_vs_views.png')

print('\nAll correlation charts saved.')
print('\nREADY for next session — correlation section can be built immediately.')
