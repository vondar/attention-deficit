import pandas as pd
import hashlib
from models import init_db, ContentRank

NETFLIX_GLOBAL_URL = "https://www.netflix.com/tudum/top10/data/all-weeks-global.tsv"
NETFLIX_REGIONAL_URL = "https://www.netflix.com/tudum/top10/data/all-weeks-countries.tsv"

def generate_title_id(title, category):
    # Create a stable ID based on title and category
    return hashlib.md5(f"{title}_{category}".encode('utf-8')).hexdigest()

def map_type(cat):
    if 'Films' in cat:
        return 'Movie'
    return 'Show'

def ingest_data():
    print("Fetching Netflix Data...")
    try:
        global_df = pd.read_csv(NETFLIX_GLOBAL_URL, sep='\t')
        regional_df = pd.read_csv(NETFLIX_REGIONAL_URL, sep='\t')
    except Exception as e:
        print(f"Failed to fetch data: {e}")
        return
    
    global_df['region'] = 'Global'
    # Regional columns: country_name, country_iso2, week, category, weekly_rank, show_title, season_title, cumulative_weeks_in_top_10
    regional_df.rename(columns={'country_name': 'region'}, inplace=True)

    # Combine the dataframes (keep relevant columns)
    cols_to_keep = ['week', 'category', 'weekly_rank', 'show_title', 'season_title', 'region']
    df = pd.concat([global_df[cols_to_keep], regional_df[cols_to_keep]], ignore_index=True)
    
    print(f"Loaded {len(df)} total rows. Cleaning...")
    
    engine, SessionLocal = init_db()
    session = SessionLocal()
    
    # Drop existing table contents entirely to re-ingest clean.
    session.query(ContentRank).delete()
    
    # Calculate synthetic "release date" based on first global/regional appearance for each title/region pair
    df['week_date'] = pd.to_datetime(df['week'])
    first_appearance = df.groupby(['show_title', 'category', 'region'])['week_date'].min().reset_index()
    first_appearance.rename(columns={'week_date': 'first_week'}, inplace=True)
    df = df.merge(first_appearance, on=['show_title', 'category', 'region'])
    
    records = []
    
    for _, row in df.iterrows():
        title = row['show_title'] if pd.notna(row['show_title']) else ""
        if 'season_title' in row and pd.notna(row['season_title']) and row['season_title'] != title:
             title = f"{title} - {row['season_title']}"
             
        category = row['category']
        title_id = generate_title_id(title, category)
        content_type = map_type(category)
        obs_date = row['week_date'].date()
        
        days_since_release = (obs_date - row['first_week'].date()).days
        
        record = ContentRank(
            title_id=title_id,
            observation_date=obs_date,
            rank=int(row['weekly_rank']),
            region=row['region'],
            title_name=title,
            type=content_type,
            days_since_release=days_since_release
        )
        records.append(record)
        
    print(f"Inserting {len(records)} records into the database. This might take a moment...")
    session.bulk_save_objects(records)
    session.commit()
    session.close()
    print("Data ingestion complete.")

if __name__ == "__main__":
    ingest_data()
