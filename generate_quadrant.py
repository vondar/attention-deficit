import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import os

def generate_quadrant():
    if not os.path.exists('metrics_summary.csv'):
        print("metrics_summary.csv not found. Run process_metrics.py first.")
        return
        
    df = pd.read_csv('metrics_summary.csv')
    if df.empty:
        print("No data found.")
        return

    # Filter to look at Global data by default, or aggregate. Let's look at Global for the main quadrant.
    # The README highlights regional diffusion lag but the main quadrant categorizes using Z-scores
    # We can plot all points, but it's very dense. Let's plot just Global for clarity.
    global_df = df[df['region'] == 'Global'].copy()
    
    if global_df.empty:
        print("No Global region data found.")
        return

    # Calculate percentiles for the quadrant thresholds on the Z-scored metrics
    # Note: We Z-scored I_p and V_p within the 'Global' region already in process_metrics
    p75_v = global_df['V_p_Z'].quantile(0.75)
    p25_v = global_df['V_p_Z'].quantile(0.25)
    
    p75_i = global_df['I_p_Z'].quantile(0.75)
    p25_i = global_df['I_p_Z'].quantile(0.25)
    
    def classify(row):
        v = row['V_p_Z']
        i = row['I_p_Z']
        # If the curve_fit found a plateau, it's explicitly an anchor
        if pd.notna(row.get('archetype_override')) and row['archetype_override'] == 'Stationary Anchor':
            return 'Cultural Anchor'
            
        if v > p75_v and i < p75_i:
            return 'Supernova'
        elif v < p25_v and i > p75_i:
            return 'Slow Burn'
        elif v > p75_v and i > p75_i:
            return 'Cultural Anchor'
        elif v < p25_v and i < p25_i:
            return 'The Ghost'
        else:
            return 'Unclassified (Middle)'
            
    global_df['archetype'] = global_df.apply(classify, axis=1)

    plt.figure(figsize=(14, 10))
    
    # Adding jitter to visually separate overlapping items
    global_df['V_p_Z_jitter'] = global_df['V_p_Z'] + np.random.normal(0, 0.05, len(global_df))
    global_df['I_p_Z_jitter'] = global_df['I_p_Z'] + np.random.normal(0, 0.05, len(global_df))

    color_map = {
        'Supernova': '#FF5733',
        'Slow Burn': '#33FF57',
        'Cultural Anchor': '#3357FF',
        'The Ghost': '#A0A0A0',
        'Unclassified (Middle)': '#D3D3D3'
    }

    sns.scatterplot(
        data=global_df, 
        x='I_p_Z_jitter', 
        y='V_p_Z_jitter', 
        hue='archetype',
        palette=color_map,
        alpha=0.6,
        s=50,
        edgecolor=None
    )
    
    plt.axvline(x=p75_i, color='gray', linestyle='--', alpha=0.5, label='P75 Persistence')
    plt.axvline(x=p25_i, color='gray', linestyle=':', alpha=0.5, label='P25 Persistence')
    plt.axhline(y=p75_v, color='gray', linestyle='--', alpha=0.5, label='P75 Velocity')
    plt.axhline(y=p25_v, color='gray', linestyle=':', alpha=0.5, label='P25 Velocity')

    # Annotate top examples for the 4 key categories
    for arch in ['Supernova', 'Slow Burn', 'Cultural Anchor', 'The Ghost']:
        arch_df = global_df[global_df['archetype'] == arch]
        if not arch_df.empty:
            # Sort by absolute z-magnitude roughly
            arch_df['magnitude'] = abs(arch_df['V_p_Z']) + abs(arch_df['I_p_Z'])
            top_item = arch_df.sort_values(by='magnitude', ascending=False).iloc[0]
            plt.annotate(
                top_item['title_name'],
                (top_item['I_p_Z_jitter'], top_item['V_p_Z_jitter']),
                xytext=(5, 5), textcoords='offset points',
                fontsize=9, weight='bold', alpha=0.9
            )

    plt.title('The Deterministic Quadrant: Z-Scored Attention Profile (Global Data)', fontsize=16)
    plt.xlabel('Z-Scored Persistence Index ($I_p$)')
    plt.ylabel('Z-Scored Peak Velocity ($V_p$)')
    plt.grid(True, alpha=0.2)
    plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')

    output_file = 'quadrant_v2.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"Generated new Deterministic Quadrant: {output_file}")

if __name__ == "__main__":
    generate_quadrant()
