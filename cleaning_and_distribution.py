"""
Step 1: Data quality audit + cleaning
Step 2: Distribution charts (histograms + box plots) for all numeric columns
Writes JSON summary + PNG charts into ./output/
"""
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import json, os, sys, io, warnings
warnings.filterwarnings('ignore')
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

OUT = r'd:\IBM PROJECT\output'
os.makedirs(OUT, exist_ok=True)

sns.set_theme(style='darkgrid', font_scale=1.0)
DARK_BG   = '#0d1117'
SURFACE   = '#161b22'
SURFACE2  = '#1c2128'
BORDER    = '#30363d'
TEXT      = '#e6edf3'
MUTED     = '#8b949e'

# ── matplotlib global dark style ──────────────────────────────────────────────
plt.rcParams.update({
    'figure.facecolor':  DARK_BG,
    'axes.facecolor':    SURFACE,
    'axes.edgecolor':    BORDER,
    'axes.labelcolor':   MUTED,
    'xtick.color':       MUTED,
    'ytick.color':       MUTED,
    'text.color':        TEXT,
    'grid.color':        BORDER,
    'grid.linewidth':    0.6,
    'axes.titlecolor':   TEXT,
    'axes.titlesize':    11,
    'axes.labelsize':    9,
})

def savefig(fig, name):
    fig.savefig(os.path.join(OUT, name), dpi=100, bbox_inches='tight',
                facecolor=DARK_BG)
    plt.close(fig)

# ═══════════════════════════════════════════════════════════════════
# 1. LOAD RAW DATA
# ═══════════════════════════════════════════════════════════════════
raw = pd.read_csv(r'd:\IBM PROJECT\CAvideos.csv', encoding='utf-8', on_bad_lines='skip')
audit = {}   # collect before/after stats

# ── Snapshot: before ──────────────────────────────────────────────
audit['before_rows']    = len(raw)
audit['before_cols']    = raw.shape[1]
audit['before_nulls']   = int(raw.isnull().sum().sum())
audit['before_dupes']   = int(raw.duplicated().sum())
audit['before_neg_views']    = int((raw['views'] < 0).sum())
audit['before_neg_likes']    = int((raw['likes'] < 0).sum())
audit['before_neg_dislikes'] = int((raw['dislikes'] < 0).sum())
audit['before_neg_comments'] = int((raw['comment_count'] < 0).sum())

# ── Boolean coercion issues ───────────────────────────────────────
for col in ['comments_disabled','ratings_disabled','video_error_or_removed']:
    raw[col] = raw[col].astype(str).str.strip().str.lower().map(
        {'true': True, 'false': False, '1': True, '0': False}
    )
audit['bool_coercion'] = "Standardised True/False strings → Python bool for 3 flag columns"

# ── Date parsing ─────────────────────────────────────────────────
raw['trending_date_parsed'] = pd.to_datetime(
    raw['trending_date'], format='%y.%d.%m', errors='coerce')
bad_dates = raw['trending_date_parsed'].isna().sum()
audit['bad_dates'] = int(bad_dates)

raw['publish_time_parsed'] = pd.to_datetime(
    raw['publish_time'], errors='coerce', utc=True)
bad_pub = raw['publish_time_parsed'].isna().sum()
audit['bad_publish_times'] = int(bad_pub)

# ── Remove negative engagement values ────────────────────────────
mask_neg = (raw['views'] < 0) | (raw['likes'] < 0) | \
           (raw['dislikes'] < 0) | (raw['comment_count'] < 0)
df = raw[~mask_neg].copy()
audit['removed_neg_rows'] = int(mask_neg.sum())

# ── Remove true full duplicates (all 16 cols identical) ──────────
before_dedup = len(df)
df.drop_duplicates(inplace=True)
audit['removed_full_dupes'] = before_dedup - len(df)

# ── Trim whitespace from text columns ────────────────────────────
for col in ['title','channel_title','tags','description']:
    if col in df.columns:
        df[col] = df[col].astype(str).str.strip()
audit['whitespace_trimmed'] = "title, channel_title, tags, description"

# ── Missing values ────────────────────────────────────────────────
null_before = df.isnull().sum()
# Only description has NaN in practice — flag but do not drop
audit['null_description'] = int(df['description'].isnull().sum())

# ── After snapshot ────────────────────────────────────────────────
audit['after_rows']  = len(df)
audit['after_cols']  = df.shape[1]
audit['after_nulls'] = int(df.isnull().sum().sum())

# ── Derived columns ───────────────────────────────────────────────
df['days_to_trend'] = (
    df['trending_date_parsed'] -
    df['publish_time_parsed'].dt.tz_localize(None)
).dt.days
df['like_rate']  = df['likes'] / df['views'].replace(0, np.nan) * 1_000
df['engagement'] = (df['likes'] + df['dislikes'] + df['comment_count']) / \
                   df['views'].replace(0, np.nan) * 100

audit['derived_cols'] = "days_to_trend, like_rate, engagement_rate"

# Save cleaning report
with open(os.path.join(OUT, 'cleaning_report.json'), 'w', encoding='utf-8') as f:
    json.dump(audit, f, indent=2, default=str)

print("=== CLEANING REPORT ===")
for k, v in audit.items():
    print(f"  {k}: {v}")

# ═══════════════════════════════════════════════════════════════════
# 2. DISTRIBUTION CHARTS
# ═══════════════════════════════════════════════════════════════════
# Use unique-video subset for distribution (no repeated rows inflating counts)
df_u = df.sort_values('views', ascending=False).drop_duplicates('video_id').copy()

ACCENT   = '#58a6ff'
ACCENT2  = '#bc8cff'
SUCCESS  = '#3fb950'
WARN     = '#d29922'
DANGER   = '#ff7b72'
TEAL     = '#39d353'

num_cols = {
    'views':         ('Views',         ACCENT,   True),
    'likes':         ('Likes',         ACCENT2,  True),
    'dislikes':      ('Dislikes',      WARN,     True),
    'comment_count': ('Comments',      SUCCESS,  True),
    'like_rate':     ('Like Rate\n(likes/1K views)', TEAL, False),
    'engagement':    ('Engagement %\n(interactions/views)', DANGER, False),
}

# ── 2a. Individual histogram + boxplot per column ─────────────────
for col, (label, color, do_log) in num_cols.items():
    data = df_u[col].dropna()
    data = data[data > 0] if do_log else data[data.notna()]
    if len(data) == 0:
        continue
    plot_data = np.log10(data) if do_log else data
    # clip engagement at 99th pct for readability
    if col == 'engagement':
        p99 = plot_data.quantile(0.99)
        plot_data = plot_data[plot_data <= p99]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 3.8),
                                    gridspec_kw={'width_ratios': [2, 1]})
    fig.patch.set_facecolor(DARK_BG)
    fig.suptitle(f'{label} — Distribution', color=TEXT,
                 fontsize=11, fontweight='bold', y=1.01)

    # Histogram
    ax1.hist(plot_data, bins=40, color=color, edgecolor=DARK_BG, linewidth=0.3,
             alpha=0.9)
    ax1.set_facecolor(SURFACE)
    ax1.set_xlabel(f'{"log₁₀(" + label.split(chr(10))[0] + ")" if do_log else label}',
                   color=MUTED)
    ax1.set_ylabel('Video Count', color=MUTED)
    ax1.set_title('Histogram', color=TEXT, fontsize=9)
    if do_log:
        ticks = [t for t in range(2, 9) if plot_data.min() <= t <= plot_data.max()]
        ax1.set_xticks(ticks)
        ax1.set_xticklabels([f'10^{t}' for t in ticks], fontsize=8)

    # Box plot
    bp = ax2.boxplot(plot_data, patch_artist=True, vert=True,
                     medianprops=dict(color='white', linewidth=2),
                     whiskerprops=dict(color=MUTED),
                     capprops=dict(color=MUTED),
                     flierprops=dict(marker='.', color=color, alpha=0.3,
                                     markersize=3))
    bp['boxes'][0].set_facecolor(color)
    bp['boxes'][0].set_alpha(0.7)
    ax2.set_facecolor(SURFACE)
    ax2.set_xticks([])
    ax2.set_title('Box Plot', color=TEXT, fontsize=9)
    ax2.set_ylabel(f'{"log₁₀ scale" if do_log else "value"}', color=MUTED,
                   fontsize=8)

    # Stats annotation on histogram
    q1, med, q3 = plot_data.quantile([0.25, 0.5, 0.75])
    mn, mx = plot_data.min(), plot_data.max()
    skew = plot_data.skew()
    ax1.axvline(med, color='white', linestyle='--', linewidth=1, alpha=0.7,
                label=f'Median: {10**med/1e6:.1f}M' if do_log and med > 5
                       else f'Median: {med:.2f}')
    ax1.legend(fontsize=8, labelcolor=TEXT,
               facecolor=SURFACE2, edgecolor=BORDER)

    txt = (f'Skewness: {skew:.2f}\n'
           f'IQR: {q3-q1:.2f}\n'
           f'Min–Max: {mn:.1f}–{mx:.1f}')
    ax2.text(0.5, 0.01, txt, transform=ax2.transAxes,
             fontsize=7.5, color=MUTED, ha='center', va='bottom',
             bbox=dict(facecolor=SURFACE2, edgecolor=BORDER,
                       boxstyle='round,pad=0.4'))

    plt.tight_layout()
    savefig(fig, f'dist_{col}.png')
    print(f"  Saved dist_{col}.png")

# ── 2b. Combined overview: all 4 main numeric box plots ───────────
fig, axes = plt.subplots(1, 4, figsize=(14, 4))
fig.patch.set_facecolor(DARK_BG)
fig.suptitle('Numeric Columns — Box Plot Overview (log₁₀ scale)',
             color=TEXT, fontsize=11, fontweight='bold')

for ax, (col, (label, color, do_log)) in zip(
        axes, {k: v for k, v in num_cols.items()
               if k in ['views','likes','dislikes','comment_count']}.items()):
    data = df_u[col].dropna()
    data = data[data > 0]
    plot_data = np.log10(data) if do_log else data
    bp = ax.boxplot(plot_data, patch_artist=True, vert=True,
                    medianprops=dict(color='white', linewidth=2.5),
                    whiskerprops=dict(color=MUTED, linewidth=1.2),
                    capprops=dict(color=MUTED, linewidth=1.2),
                    flierprops=dict(marker='.', color=color, alpha=0.25,
                                    markersize=2.5))
    bp['boxes'][0].set_facecolor(color)
    bp['boxes'][0].set_alpha(0.75)
    ax.set_facecolor(SURFACE)
    ax.set_title(label.split('\n')[0], color=TEXT, fontsize=9, fontweight='bold')
    ax.set_xticks([])
    ax.set_ylabel('log₁₀ scale', color=MUTED, fontsize=8)
    med = np.median(plot_data)
    ax.text(1, med, f' {10**med/1e3:.0f}K', va='center',
            color='white', fontsize=8, fontweight='bold')

plt.tight_layout()
savefig(fig, 'dist_boxplot_overview.png')
print("  Saved dist_boxplot_overview.png")

# ── 2c. Combined histograms overview ─────────────────────────────
fig, axes = plt.subplots(2, 3, figsize=(14, 7))
fig.patch.set_facecolor(DARK_BG)
fig.suptitle('All Numeric Columns — Histogram Overview',
             color=TEXT, fontsize=12, fontweight='bold')
axes_flat = axes.flatten()

for ax, (col, (label, color, do_log)) in zip(axes_flat, num_cols.items()):
    data = df_u[col].dropna()
    data = data[data > 0] if do_log else data[data.notna()]
    if col == 'engagement':
        data = data[data <= data.quantile(0.99)]
    plot_data = np.log10(data) if do_log else data
    ax.hist(plot_data, bins=35, color=color, edgecolor=DARK_BG,
            linewidth=0.3, alpha=0.88)
    ax.set_facecolor(SURFACE)
    ax.set_title(label.split('\n')[0], color=TEXT, fontsize=9, fontweight='bold')
    if do_log:
        ticks = [t for t in range(2, 9) if plot_data.min() <= t <= plot_data.max()]
        ax.set_xticks(ticks)
        ax.set_xticklabels([f'10^{t}' for t in ticks], fontsize=7)
    skew = plot_data.skew()
    ax.text(0.97, 0.95, f'skew={skew:.2f}', transform=ax.transAxes,
            ha='right', va='top', fontsize=8, color=MUTED,
            bbox=dict(facecolor=SURFACE2, edgecolor=BORDER,
                      boxstyle='round,pad=0.3'))
    med = plot_data.median()
    ax.axvline(med, color='white', linestyle='--', linewidth=1, alpha=0.6)

plt.tight_layout()
savefig(fig, 'dist_histograms_overview.png')
print("  Saved dist_histograms_overview.png")

# ── 2d. days_to_trend distribution ───────────────────────────────
dtt = df_u['days_to_trend'].dropna()
dtt = dtt[(dtt >= 0) & (dtt <= 60)]

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 3.8),
                                gridspec_kw={'width_ratios': [2, 1]})
fig.patch.set_facecolor(DARK_BG)
fig.suptitle('Days from Publish → Trending — Distribution',
             color=TEXT, fontsize=11, fontweight='bold', y=1.01)
ax1.hist(dtt, bins=40, color='#f97583', edgecolor=DARK_BG,
         linewidth=0.3, alpha=0.9)
ax1.set_facecolor(SURFACE)
ax1.set_xlabel('Days', color=MUTED)
ax1.set_ylabel('Video Count', color=MUTED)
ax1.set_title('Histogram', color=TEXT, fontsize=9)
ax1.axvline(dtt.median(), color='white', linestyle='--', linewidth=1,
            label=f'Median: {dtt.median():.0f} days')
ax1.legend(fontsize=8, labelcolor=TEXT,
           facecolor=SURFACE2, edgecolor=BORDER)

bp = ax2.boxplot(dtt, patch_artist=True,
                 medianprops=dict(color='white', linewidth=2),
                 whiskerprops=dict(color=MUTED),
                 capprops=dict(color=MUTED),
                 flierprops=dict(marker='.', color='#f97583', alpha=0.3,
                                  markersize=3))
bp['boxes'][0].set_facecolor('#f97583')
bp['boxes'][0].set_alpha(0.7)
ax2.set_facecolor(SURFACE)
ax2.set_xticks([])
ax2.set_title('Box Plot', color=TEXT, fontsize=9)
skew = dtt.skew()
ax2.text(0.5, 0.01, f'Skewness: {skew:.2f}\nMedian: {dtt.median():.0f}d',
         transform=ax2.transAxes, fontsize=8, color=MUTED,
         ha='center', va='bottom',
         bbox=dict(facecolor=SURFACE2, edgecolor=BORDER,
                   boxstyle='round,pad=0.4'))
plt.tight_layout()
savefig(fig, 'dist_days_to_trend.png')
print("  Saved dist_days_to_trend.png")

print("\nAll distribution charts saved.")
