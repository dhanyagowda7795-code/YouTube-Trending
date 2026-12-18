import pandas as pd
import numpy as np
import sys, io, warnings
warnings.filterwarnings('ignore')

# Force UTF-8 output
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# ── 1. LOAD ───────────────────────────────────────────────────────────────────
df = pd.read_csv(r'd:\IBM PROJECT\CAvideos.csv', encoding='utf-8', on_bad_lines='skip')

print("=" * 70)
print("SEPARATOR & ENCODING DETECTION")
print("=" * 70)
print(f"  Separator : comma (,)  — standard CSV")
print(f"  Encoding  : UTF-8")
print(f"  Source    : single file  (CAvideos.csv)")
print()

# ── 2. SHAPE ──────────────────────────────────────────────────────────────────
print("=" * 70)
print("SHAPE")
print("=" * 70)
print(f"  Rows    : {df.shape[0]:,}")
print(f"  Columns : {df.shape[1]}")
print()

# ── 3. DTYPES + NULL ──────────────────────────────────────────────────────────
print("=" * 70)
print("COLUMN TYPES & MISSING VALUES")
print("=" * 70)
for col in df.columns:
    nulls = df[col].isnull().sum()
    pct   = nulls / len(df) * 100
    print(f"  {col:<30} dtype={str(df[col].dtype):<10}  nulls={nulls:>5} ({pct:.1f}%)")
print()

# ── 4. HEAD ───────────────────────────────────────────────────────────────────
print("=" * 70)
print("HEAD (first 5 rows) — selected readable columns")
print("=" * 70)
view_cols = ['video_id','trending_date','title','channel_title','category_id','views','likes','dislikes','comment_count']
print(df[view_cols].head(5).to_string(index=False))
print()

# ── 5. TAIL ───────────────────────────────────────────────────────────────────
print("=" * 70)
print("TAIL (last 5 rows)")
print("=" * 70)
print(df[view_cols].tail(5).to_string(index=False))
print()

# ── 6. SAMPLE ─────────────────────────────────────────────────────────────────
print("=" * 70)
print("SAMPLE (10 random rows)")
print("=" * 70)
print(df[view_cols].sample(10, random_state=42).to_string(index=False))
print()

# ── 7. PRIMARY KEY CHECK ──────────────────────────────────────────────────────
print("=" * 70)
print("PRIMARY KEY ANALYSIS")
print("=" * 70)
print(f"  video_id unique values      : {df['video_id'].nunique():,}  (out of {len(df):,} rows)")
print(f"  Is video_id alone unique?   : {df['video_id'].nunique() == len(df)}")
print(f"  Max trending days per video : {df.groupby('video_id').size().max()}")
print(f"  Composite key (video_id + trending_date) unique: {df.drop_duplicates(['video_id','trending_date']).shape[0]:,}")
same_as_rows = df.drop_duplicates(['video_id','trending_date']).shape[0] == len(df)
print(f"  Composite key == total rows : {same_as_rows}")
print()

# ── 8. TIME COVERAGE ──────────────────────────────────────────────────────────
df['trending_date_parsed'] = pd.to_datetime(df['trending_date'], format='%y.%d.%m', errors='coerce')
print("=" * 70)
print("TIME & PLACE COVERAGE")
print("=" * 70)
print(f"  Trending date range : {df['trending_date_parsed'].min().date()}  →  {df['trending_date_parsed'].max().date()}")
print(f"  Span                : ~7 months (Nov 2017 – Jun 2018)")
print(f"  Country             : Canada (CA) — one country dataset")
print(f"  Unique trending days: {df['trending_date_parsed'].nunique()}")
print()

# ── 9. CATEGORY BREAKDOWN ─────────────────────────────────────────────────────
cat_map = {1:'Film & Animation',2:'Autos & Vehicles',10:'Music',15:'Pets & Animals',
           17:'Sports',18:'Short Movies',19:'Travel & Events',20:'Gaming',
           21:'Videoblogging',22:'People & Blogs',23:'Comedy',24:'Entertainment',
           25:'News & Politics',26:'Howto & Style',27:'Education',
           28:'Science & Technology',29:'Nonprofits & Activism',43:'Shows',44:'Health'}
df['category'] = df['category_id'].map(cat_map).fillna('Other')
print("=" * 70)
print("CATEGORY BREAKDOWN")
print("=" * 70)
cat_counts = df['category'].value_counts()
for cat, cnt in cat_counts.items():
    bar = '█' * (cnt // 500)
    print(f"  {cat:<30} {cnt:>6,}  {bar}")
print()

# ── 10. NUMERIC SUMMARY ───────────────────────────────────────────────────────
print("=" * 70)
print("NUMERIC COLUMN SUMMARY")
print("=" * 70)
num_cols = ['views','likes','dislikes','comment_count']
summary = df[num_cols].describe().map(lambda x: f'{x:,.0f}')
print(summary.to_string())
print()

# ── 11. BOOLEAN FLAGS ─────────────────────────────────────────────────────────
print("=" * 70)
print("BOOLEAN FLAG COLUMNS")
print("=" * 70)
for col in ['comments_disabled','ratings_disabled','video_error_or_removed']:
    vc = df[col].value_counts()
    print(f"  {col}:")
    for k,v in vc.items():
        print(f"    {str(k):<10} : {v:,} ({v/len(df)*100:.1f}%)")
print()

# ── 12. REPEAT APPEARANCES ────────────────────────────────────────────────────
trend_counts = df.groupby('video_id').size()
print("=" * 70)
print("HOW MANY DAYS DID VIDEOS STAY TRENDING?")
print("=" * 70)
dist = trend_counts.value_counts().sort_index().head(15)
for days, count in dist.items():
    bar = '█' * (count // 100)
    print(f"  {days:>2} day(s) : {count:>5,} videos  {bar}")
print(f"\n  Average days on trending : {trend_counts.mean():.1f}")
print(f"  Max days on trending     : {trend_counts.max()}")
print()

print("=" * 70)
print("COLUMN MEANINGS (plain English)")
print("=" * 70)
meanings = {
    'video_id'              : 'YouTube unique ID for the video (11-char string)',
    'trending_date'         : 'Date the video appeared on the CA Trending page (YY.DD.MM format)',
    'title'                 : 'Video title as shown on YouTube',
    'channel_title'         : 'Name of the YouTube channel that uploaded the video',
    'category_id'           : 'Numeric YouTube category ID (maps to category name)',
    'publish_time'          : 'Exact UTC timestamp when the video was originally published',
    'tags'                  : 'Pipe-separated list of tags the creator added to the video',
    'views'                 : 'Total view count on that trending date',
    'likes'                 : 'Total likes on that trending date',
    'dislikes'              : 'Total dislikes on that trending date',
    'comment_count'         : 'Total number of comments on that trending date',
    'thumbnail_link'        : 'URL to the video thumbnail image',
    'comments_disabled'     : 'True if the channel disabled comments on the video',
    'ratings_disabled'      : 'True if the channel disabled likes/dislikes',
    'video_error_or_removed': 'True if the video was later deleted or had an error',
    'description'           : 'Full text description of the video written by the creator',
}
for col, meaning in meanings.items():
    print(f"  {col:<30} → {meaning}")
print()

print("=" * 70)
print("GRANULARITY")
print("=" * 70)
print("  ONE ROW = ONE VIDEO on ONE TRENDING DATE")
print("  The same video can appear on multiple days → multiple rows per video_id")
print()

print("=" * 70)
print("5 ANALYTICAL QUESTIONS THIS TABLE CAN ANSWER")
print("=" * 70)
questions = [
    "1. Which categories and channels dominate the Canadian YouTube trending page?",
    "2. What is the relationship between views, likes, and comments — do higher-viewed videos also get more engagement?",
    "3. How long do videos typically stay on trending — and do certain categories have longer trending lifespans?",
    "4. How quickly does a video reach trending after publishing — what is the publish-to-trending lag?",
    "5. Do videos with comments or ratings disabled perform differently in terms of views and likes?",
]
for q in questions:
    print(f"  {q}")
print()
