import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend for file saving
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import json, os, sys, warnings
warnings.filterwarnings('ignore')

# ── Output directory ──────────────────────────────────────────────────────────
OUT = r'd:\IBM PROJECT\output'
os.makedirs(OUT, exist_ok=True)

# ── 1. LOAD ───────────────────────────────────────────────────────────────────
df = pd.read_csv(r'd:\IBM PROJECT\CAvideos.csv', encoding='utf-8', on_bad_lines='skip')

# ── 2. CLEAN ──────────────────────────────────────────────────────────────────
# Parse dates
df['trending_date'] = pd.to_datetime(df['trending_date'], format='%y.%d.%m', errors='coerce')
df['publish_time']  = pd.to_datetime(df['publish_time'],  errors='coerce', utc=True)

# Derived columns
df['publish_date'] = df['publish_time'].dt.date
df['days_to_trend'] = (df['trending_date'] - df['publish_time'].dt.tz_localize(None)).dt.days

# Remove negative / impossible engagement numbers
df = df[(df['views'] >= 0) & (df['likes'] >= 0) & (df['dislikes'] >= 0) & (df['comment_count'] >= 0)]

# Engagement ratio (likes per 1000 views)
df['like_rate'] = df['likes'] / df['views'].replace(0, np.nan) * 1000

# Like-to-dislike ratio
df['like_dislike_ratio'] = df['likes'] / df['dislikes'].replace(0, np.nan)

# Category map (YouTube standard category IDs)
cat_map = {
    1:'Film & Animation', 2:'Autos & Vehicles', 10:'Music', 15:'Pets & Animals',
    17:'Sports', 18:'Short Movies', 19:'Travel & Events', 20:'Gaming',
    21:'Videoblogging', 22:'People & Blogs', 23:'Comedy', 24:'Entertainment',
    25:'News & Politics', 26:'Howto & Style', 27:'Education', 28:'Science & Technology',
    29:'Nonprofits & Activism', 43:'Shows', 44:'Health'
}
df['category'] = df['category_id'].map(cat_map).fillna('Other')

# Deduplicate: keep the row with the highest views for each video_id
df_unique = df.sort_values('views', ascending=False).drop_duplicates(subset='video_id').copy()

stats = {}

# ── 3. OVERVIEW STATS ─────────────────────────────────────────────────────────
stats['total_records']   = int(len(df))
stats['unique_videos']   = int(df['video_id'].nunique())
stats['unique_channels'] = int(df['channel_title'].nunique())
stats['date_range_start']= str(df['trending_date'].min().date())
stats['date_range_end']  = str(df['trending_date'].max().date())
stats['total_views']     = int(df_unique['views'].sum())
stats['avg_views']       = int(df_unique['views'].mean())
stats['median_views']    = int(df_unique['views'].median())
stats['max_views']       = int(df_unique['views'].max())
stats['avg_likes']       = int(df_unique['likes'].mean())
stats['avg_dislikes']    = int(df_unique['dislikes'].mean())
stats['avg_comments']    = int(df_unique['comment_count'].mean())

# Top video by views
top_vid = df_unique.loc[df_unique['views'].idxmax()]
stats['top_video_title']   = str(top_vid['title'])[:80]
stats['top_video_channel'] = str(top_vid['channel_title'])
stats['top_video_views']   = int(top_vid['views'])

# ── 4. CHARTS ─────────────────────────────────────────────────────────────────
PALETTE = '#3b82d4'
sns.set_theme(style='whitegrid', font_scale=1.1)

def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=100, bbox_inches='tight')
    plt.close(fig)
    return path

# ── 4a. Top 10 Categories by Trending Count ───────────────────────────────────
cat_counts = df['category'].value_counts().head(10)
fig, ax = plt.subplots(figsize=(9, 5))
bars = ax.barh(cat_counts.index[::-1], cat_counts.values[::-1], color=PALETTE)
ax.set_xlabel('Number of Trending Appearances')
ax.set_title('Top 10 Categories by Trending Count')
for bar, val in zip(bars, cat_counts.values[::-1]):
    ax.text(bar.get_width() + 100, bar.get_y() + bar.get_height()/2,
            f'{val:,}', va='center', fontsize=9)
save(fig, 'chart_categories.png')
stats['top_category'] = str(cat_counts.index[0])
stats['top_category_count'] = int(cat_counts.iloc[0])

# ── 4b. Top 10 Channels by Total Views ────────────────────────────────────────
top_channels = (df_unique.groupby('channel_title')['views']
                .sum().sort_values(ascending=False).head(10))
fig, ax = plt.subplots(figsize=(9, 5))
bars = ax.barh(top_channels.index[::-1], top_channels.values[::-1] / 1e6, color='#7c5cd8')
ax.set_xlabel('Total Views (Millions)')
ax.set_title('Top 10 Channels by Total Views')
for bar, val in zip(bars, top_channels.values[::-1]):
    ax.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height()/2,
            f'{val/1e6:.1f}M', va='center', fontsize=9)
save(fig, 'chart_top_channels.png')
stats['top_channel'] = str(top_channels.index[0])
stats['top_channel_views'] = int(top_channels.iloc[0])

# ── 4c. Daily Trending Count Over Time ────────────────────────────────────────
daily = df.groupby('trending_date').size().reset_index(name='count')
daily = daily.dropna(subset=['trending_date'])
fig, ax = plt.subplots(figsize=(11, 4))
ax.plot(daily['trending_date'], daily['count'], color=PALETTE, linewidth=1.5)
ax.fill_between(daily['trending_date'], daily['count'], alpha=0.15, color=PALETTE)
ax.set_xlabel('Date')
ax.set_ylabel('Videos Trending')
ax.set_title('Daily Trending Video Count Over Time')
ax.xaxis.set_major_locator(matplotlib.dates.MonthLocator())
ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter('%b %Y'))
plt.xticks(rotation=45)
save(fig, 'chart_daily_trend.png')

# ── 4d. Views Distribution (log scale histogram) ─────────────────────────────
views_data = df_unique['views'].dropna()
views_data = views_data[views_data > 0]
fig, ax = plt.subplots(figsize=(8, 4))
ax.hist(np.log10(views_data), bins=40, color=PALETTE, edgecolor='white', linewidth=0.4)
ax.set_xlabel('Views (log₁₀ scale)')
ax.set_ylabel('Number of Videos')
ax.set_title('Distribution of Views (Log Scale)')
ticks = [3, 4, 5, 6, 7, 8]
ax.set_xticks(ticks)
ax.set_xticklabels([f'10^{t}' for t in ticks])
save(fig, 'chart_views_dist.png')

# ── 4e. Category avg views heatmap ────────────────────────────────────────────
cat_stats = df_unique.groupby('category').agg(
    avg_views=('views','mean'),
    avg_likes=('likes','mean'),
    avg_comments=('comment_count','mean'),
    count=('video_id','count')
).reset_index()
cat_stats = cat_stats[cat_stats['count'] >= 20].sort_values('avg_views', ascending=False).head(12)

heat_data = cat_stats[['avg_views','avg_likes','avg_comments']].copy()
heat_data.index = cat_stats['category']
# Normalise per column 0-1
heat_norm = (heat_data - heat_data.min()) / (heat_data.max() - heat_data.min())
heat_norm.columns = ['Avg Views','Avg Likes','Avg Comments']

fig, ax = plt.subplots(figsize=(7, 6))
sns.heatmap(heat_norm, annot=heat_data.map(lambda x: f'{x/1e3:.0f}K'),
            fmt='', cmap='Blues', ax=ax, linewidths=0.5, cbar_kws={'label':'Normalised Score'})
ax.set_title('Category Engagement Heatmap\n(values in thousands)')
ax.set_xlabel('')
ax.set_ylabel('')
plt.tight_layout()
save(fig, 'chart_heatmap.png')

# ── 4f. Like Rate by Category (top 10) ────────────────────────────────────────
like_rate_cat = (df_unique[df_unique['like_rate'].notna()]
                 .groupby('category')['like_rate'].median()
                 .sort_values(ascending=False).head(10))
fig, ax = plt.subplots(figsize=(9, 5))
bars = ax.barh(like_rate_cat.index[::-1], like_rate_cat.values[::-1], color='#2a9d8f')
ax.set_xlabel('Median Likes per 1,000 Views')
ax.set_title('Like Rate by Category (Top 10)')
for bar, val in zip(bars, like_rate_cat.values[::-1]):
    ax.text(bar.get_width() + 0.1, bar.get_y() + bar.get_height()/2,
            f'{val:.1f}', va='center', fontsize=9)
save(fig, 'chart_like_rate.png')

# ── 4g. Comments Disabled / Ratings Disabled pie ──────────────────────────────
fig, axes = plt.subplots(1, 2, figsize=(9, 4))
for ax, col, title in zip(axes,
                           ['comments_disabled','ratings_disabled'],
                           ['Comments Disabled','Ratings Disabled']):
    counts = df_unique[col].value_counts()
    ax.pie(counts.values, labels=['No','Yes'] if counts.index[0]==False else ['Yes','No'],
           autopct='%1.1f%%', colors=['#3b82d4','#e76f51'],
           startangle=90, wedgeprops={'edgecolor':'white'})
    ax.set_title(title)
fig.suptitle('Video Restriction Analysis', fontsize=13, fontweight='bold')
save(fig, 'chart_restrictions.png')

# ── 4h. Top 10 Most Trending Videos (by view count) ──────────────────────────
top10 = df_unique.nlargest(10, 'views')[['title','channel_title','views','likes']].copy()
top10['title_short'] = top10['title'].str[:45] + '...'
fig, ax = plt.subplots(figsize=(10, 5))
bars = ax.barh(range(10), top10['views'].values / 1e6, color=PALETTE)
ax.set_yticks(range(10))
ax.set_yticklabels(top10['title_short'].values, fontsize=8)
ax.set_xlabel('Views (Millions)')
ax.set_title('Top 10 Most-Viewed Trending Videos')
for bar, val in zip(bars, top10['views'].values):
    ax.text(bar.get_width() + 0.2, bar.get_y() + bar.get_height()/2,
            f'{val/1e6:.1f}M', va='center', fontsize=8)
plt.tight_layout()
save(fig, 'chart_top10_videos.png')

# ── 5. SAVE STATS JSON ────────────────────────────────────────────────────────
with open(os.path.join(OUT, 'stats.json'), 'w', encoding='utf-8') as f:
    json.dump(stats, f, indent=2, default=str)

print('DONE')
print(json.dumps(stats, indent=2, default=str))
