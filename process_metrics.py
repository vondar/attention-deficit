import pandas as pd
from models import init_db
import numpy as np
from scipy.optimize import curve_fit

def exponential_decay(t, s_peak, lam):
    return s_peak * np.exp(-lam * t)

def calculate_metrics():
    engine, _ = init_db()
    
    print("Reading from database...")
    try:
        df = pd.read_sql("SELECT * FROM content_rank", engine)
    except Exception as e:
        print(f"Failed to read from db: {e}")
        return
        
    if df.empty:
        print("No data found in database.")
        return
        
    print(f"Loaded {len(df)} records. Calculating foundational metrics...")
    
    metrics = []
    
    # Pre-calculate global peak times to calculate Diffusion Lag (\Delta L)
    # The Global peak date per title
    global_df = df[df['region'] == 'Global']
    global_peaks = {}
    for title_id, grp in global_df.groupby('title_id'):
        peak_rank = grp['rank'].min()
        peak_date = grp[grp['rank'] == peak_rank]['observation_date'].iloc[0]
        global_peaks[title_id] = pd.to_datetime(peak_date)
    
    # Group by title and region
    grouped = df.groupby(['title_id', 'title_name', 'type', 'region'])
    
    for (title_id, title_name, type_, region), group in grouped:
        group = group.copy().sort_values('observation_date')
        
        # 2. Attention Score ($S_t$)
        group['S_t'] = 11 - group['rank']
        
        S_initial = group['S_t'].iloc[0]
        
        # Calculate Peak
        S_peak = group['S_t'].max()
        peak_idx = group['S_t'].idxmax()
        peak_date = pd.to_datetime(group.loc[peak_idx, 'observation_date'])
        
        T_peak_days = (peak_date - pd.to_datetime(group['observation_date'].iloc[0])).days
        
        # 3A. Peak Velocity ($V_p$)
        if T_peak_days == 0:
            V_p = 10.0
        else:
            V_p = (S_peak - S_initial) / (T_peak_days / 7.0) # V_p by week to scale it properly if days are 7, 14, etc. Or just use days.
            # Let's stick to weekly intervals since data is weekly
            V_p = (S_peak - S_initial) / max(1, (T_peak_days / 7.0))
            
        # 3B. Persistence Index ($I_p$)
        I_p = (1.0 / group['rank']).sum()
        
        # 3C. Decay: Half-Life and Plateau Detection
        # Isolate post-peak data
        post_peak = group[group['observation_date'] >= group.loc[peak_idx, 'observation_date']].copy()
        
        half_life_days = 0.0
        archetype_override = None
        
        if len(post_peak) >= 3:
            # Fit exponential decay
            post_peak['t_days'] = (pd.to_datetime(post_peak['observation_date']) - peak_date).dt.days
            
            try:
                # bounds: s_peak constrained around actual S_peak, lam between 0 and 2
                popt, _ = curve_fit(exponential_decay, post_peak['t_days'], post_peak['S_t'], 
                                   p0=(S_peak, 0.1), bounds=([S_peak*0.9, 0], [S_peak*1.1, 2]), maxfev=1000)
                lam = popt[1]
                
                if lam > 0:
                    half_life_days = np.log(2) / lam
                
                # Check R^2
                y_pred = exponential_decay(post_peak['t_days'], *popt)
                ss_res = np.sum((post_peak['S_t'] - y_pred)**2)
                ss_tot = np.sum((post_peak['S_t'] - np.mean(post_peak['S_t']))**2)
                r_squared = 1 - (ss_res / ss_tot) if ss_tot > 0 else 0
                
                # Plateau Detection
                if r_squared < 0.7:
                    # Check if slope is flat for > 14 days
                    if post_peak['t_days'].max() > 14:
                        # simple slope check of the last 3 points
                        tail = post_peak.tail(3)
                        slope = np.polyfit(tail['t_days'], tail['S_t'], 1)[0]
                        if abs(slope) < 0.1: # epsilon
                            archetype_override = 'Stationary Anchor'
            except RuntimeError:
                pass # curve_fit failed to converge
        else:
            # Not enough data to fit curve
            pass
            
        # 5. Diffusion Lag (\Delta L)
        diffusion_lag = 0
        if title_id in global_peaks:
            diffusion_lag = (peak_date - global_peaks[title_id]).days
        
        metrics.append({
            'title_id': title_id,
            'title_name': title_name,
            'type': type_,
            'region': region,
            'V_p': V_p,
            'I_p': I_p,
            'half_life': half_life_days,
            'diffusion_lag': diffusion_lag,
            'archetype_override': archetype_override
        })

    metrics_df = pd.DataFrame(metrics)
    
    print("Normalizing Cross-Regional metrics...")
    # 4. Cross-Regional Normalization (Z-Scores)
    
    # Calculate regional means and stds
    def z_score(x):
        if len(x) > 1 and x.std() > 0:
            return (x - x.mean()) / x.std()
        return np.zeros(len(x))
        
    metrics_df['V_p_Z'] = metrics_df.groupby('region')['V_p'].transform(z_score)
    metrics_df['I_p_Z'] = metrics_df.groupby('region')['I_p'].transform(z_score)

    output_file = 'metrics_summary.csv'
    metrics_df.to_csv(output_file, index=False)
    print(f"Calculated metrics for {len(metrics_df)} regional title-instances. Saved to {output_file}.")

if __name__ == "__main__":
    calculate_metrics()
