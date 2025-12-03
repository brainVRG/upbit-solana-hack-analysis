import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import seaborn as sns
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timezone
import os
import sys

# ==========================================
# Configuration
# ==========================================
INPUT_CSV = "victim_analysis_stats.csv"
OUTPUT_DIR = "forensic_reports"

# Set visualization style for PNG
sns.set_theme(style="whitegrid")
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['figure.figsize'] = (16, 9)
plt.rcParams['savefig.bbox'] = 'tight'

def ensure_dir(directory):
    if not os.path.exists(directory):
        os.makedirs(directory)

def load_data():
    if not os.path.exists(INPUT_CSV):
        print(f"[FATAL] '{INPUT_CSV}' file not found. Run the extraction script first.")
        sys.exit(1)
    
    df = pd.read_csv(INPUT_CSV)
    df['datetime'] = pd.to_datetime(df['timestamp'], unit='s', utc=True)
    return df

def format_currency(x, pos):
    if x >= 1e6:
        return f'${x*1e-6:1.1f}M'
    elif x >= 1e3:
        return f'${x*1e-3:1.0f}K'
    return f'${x:1.0f}'

def print_clean_statistics(df):
    """
    Prints only the essential statistics requested by the user.
    """
    print("\n" + "="*80)
    print("FORENSIC DATA ANALYSIS REPORT (SUMMARY)")
    print("="*80)

    # ---------------------------------------------------------
    # 1. USD Value Statistics
    # ---------------------------------------------------------
    print("\n[1] TRANSFER VALUE STATISTICS (USD)")
    print("-" * 40)
    
    usd_series = df['usd']
    stats = usd_series.describe()
    
    print(f"  - Total Sum (합계)      : ${usd_series.sum():,.2f}")
    print(f"  - Mean Value (평균)     : ${stats['mean']:,.2f}")
    print(f"  - Median Value (중앙값) : ${stats['50%']:,.2f}")

    # Sort by Value
    df_usd_desc = df.sort_values(by='usd', ascending=False)
    df_usd_asc = df.sort_values(by='usd', ascending=True)

    print(f"\n  [Max 5 Transfers - Largest Value]")
    for i, (_, row) in enumerate(df_usd_desc.head(5).iterrows(), 1):
        print(f"    {i}. ${row['usd']:,.2f} | {row['token']}")

    print(f"\n  [Min 5 Transfers - Smallest Value]")
    for i, (_, row) in enumerate(df_usd_asc.head(5).iterrows(), 1):
        print(f"    {i}. ${row['usd']:,.2f} | {row['token']}")

    # ---------------------------------------------------------
    # 2. Temporal Statistics
    # ---------------------------------------------------------
    print("\n[2] TEMPORAL STATISTICS (TIME)")
    print("-" * 40)

    timestamps = df['timestamp']
    mean_ts = timestamps.mean()
    median_ts = timestamps.median()
    
    mean_dt = datetime.fromtimestamp(mean_ts, tz=timezone.utc)
    median_dt = datetime.fromtimestamp(median_ts, tz=timezone.utc)
    
    # Sort by Time
    df_time_asc = df.sort_values(by='timestamp', ascending=True)  # Earliest first
    df_time_desc = df.sort_values(by='timestamp', ascending=False) # Latest first

    print(f"  - Mean Time (평균)   : {mean_dt} (UTC)")
    print(f"  - Median Time (중앙값) : {median_dt} (UTC)")

    print(f"\n  [Earliest 5 Transactions - Start]")
    for i, (_, row) in enumerate(df_time_asc.head(5).iterrows(), 1):
        print(f"    {i}. {row['datetime']} | ${row['usd']:,.2f}")

    print(f"\n  [Latest 5 Transactions - End]")
    for i, (_, row) in enumerate(df_time_desc.head(5).iterrows(), 1):
        print(f"    {i}. {row['datetime']} | ${row['usd']:,.2f}")
    
    print("="*80)

def generate_static_png(df):
    print("\n[INFO] Generating Static PNGs...")
    
    # 1. Attack Timeline
    fig, ax1 = plt.subplots(figsize=(16, 9))
    df_sorted = df.sort_values('datetime')
    df_sorted['cumulative_usd'] = df_sorted['usd'].cumsum()
    
    sns.scatterplot(data=df_sorted, x='datetime', y='usd', hue='token', 
                    s=120, alpha=0.75, palette='viridis', ax=ax1, edgecolor='w', linewidth=0.5)
    
    ax1.set_yscale('log')
    ax1.set_ylabel('Transaction Value (USD) - Log Scale', fontsize=12, fontweight='bold')
    ax1.set_xlabel('Time (UTC)', fontsize=12)
    ax1.set_title('Attack Timeline: Transaction Distribution & Cumulative Volume', fontsize=18, fontweight='bold')
    ax1.yaxis.set_major_formatter(ticker.FuncFormatter(format_currency))
    
    ax2 = ax1.twinx()
    sns.lineplot(data=df_sorted, x='datetime', y='cumulative_usd', 
                 color='tab:red', linewidth=3, label='Cumulative Stolen Amount', ax=ax2)
    
    ax2.set_ylabel('Cumulative Stolen Amount (USD)', fontsize=12, fontweight='bold', color='tab:red')
    ax2.tick_params(axis='y', labelcolor='tab:red')
    ax2.yaxis.set_major_formatter(ticker.FuncFormatter(format_currency))
    ax2.grid(False)

    max_row = df_sorted.loc[df_sorted['usd'].idxmax()]
    ax1.annotate(f'Max Single Tx: ${max_row["usd"]:,.0f}', 
                 xy=(max_row['datetime'], max_row['usd']), 
                 xytext=(20, 10), textcoords='offset points',
                 arrowprops=dict(facecolor='black', shrink=0.05),
                 fontsize=11, fontweight='bold', bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="black", alpha=0.8))

    handles, labels = ax1.get_legend_handles_labels()
    ax1.legend(handles, labels, loc='upper left', bbox_to_anchor=(1.08, 1), title='Token Type')
    
    ax2.legend(loc='center right', bbox_to_anchor=(0.99, 0.75), title='Metrics',
               frameon=True, fancybox=True, framealpha=0.9, edgecolor='gray')

    plt.subplots_adjust(right=0.80)
    save_path = os.path.join(OUTPUT_DIR, '01_attack_timeline.png')
    plt.savefig(save_path)
    print(f"  - Saved: {save_path}")
    plt.close()

    # 2. Top 10 Source Wallets
    plt.figure(figsize=(14, 10))
    victim_stats = df.groupby('sender')['usd'].sum().sort_values(ascending=False).head(10)
    ax = sns.barplot(x=victim_stats.values, y=victim_stats.index, hue=victim_stats.index, palette='magma', legend=False)
    
    ax.set_title('Top 10 Source Wallets by Stolen Volume', fontsize=16, fontweight='bold')
    ax.set_xlabel('Total Stolen Amount (USD)', fontsize=12)
    ax.set_ylabel('Wallet Address', fontsize=12)
    ax.xaxis.set_major_formatter(ticker.FuncFormatter(format_currency))
    
    for i, v in enumerate(victim_stats.values):
        ax.text(v, i, f' ${v:,.0f}', va='center', fontsize=10, fontweight='bold')

    plt.tight_layout()
    save_path = os.path.join(OUTPUT_DIR, '02_top_victims.png')
    plt.savefig(save_path)
    print(f"  - Saved: {save_path}")
    plt.close()

    # 3. Token Distribution
    plt.figure(figsize=(12, 12))
    token_stats = df.groupby('token')['usd'].sum().sort_values(ascending=False)
    total = token_stats.sum()
    mask = token_stats / total >= 0.02
    main = token_stats[mask]
    others = token_stats[~mask].sum()
    if others > 0:
        main['Others'] = others
    
    wedges, texts, autotexts = plt.pie(main, labels=main.index, autopct='%1.1f%%', 
                                       startangle=140, colors=sns.color_palette('pastel'),
                                       pctdistance=0.85, explode=[0.05] + [0] * (len(main) - 1))
    
    plt.gca().add_artist(plt.Circle((0,0), 0.70, fc='white'))
    plt.setp(autotexts, size=10, weight="bold")
    plt.title('Distribution of Stolen Assets (USD Basis)', fontsize=16, fontweight='bold')
    plt.text(0, 0, f'Total\n{format_currency(total, 0)}', ha='center', va='center', fontsize=14, fontweight='bold')

    plt.tight_layout()
    save_path = os.path.join(OUTPUT_DIR, '03_token_distribution.png')
    plt.savefig(save_path)
    print(f"  - Saved: {save_path}")
    plt.close()

def generate_interactive_html(df):
    print("\n[INFO] Generating Interactive HTML...")
    df_sorted = df.sort_values('datetime')
    df_sorted['cumulative_usd'] = df_sorted['usd'].cumsum()
    df_sorted['time_str'] = df_sorted['datetime'].dt.strftime('%H:%M:%S')

    fig = make_subplots(specs=[[{"secondary_y": True}]])

    fig.add_trace(go.Scatter(
        x=df_sorted['datetime'], y=df_sorted['usd'], mode='markers', name='Transaction', text=df_sorted['token'],
        customdata=df_sorted[['usd', 'token', 'sender', 'time_str', 'hacker']],
        hovertemplate="<b>Time:</b> %{customdata[3]}<br><b>Token:</b> %{customdata[1]}<br><b>Value:</b> $%{customdata[0]:,.2f}<br><b>Sender:</b> %{customdata[2]}<br><b>Hacker:</b> %{customdata[4]}<extra></extra>",
        marker=dict(size=10, color=df_sorted['usd'], colorscale='Viridis', showscale=False)
    ), secondary_y=False)

    fig.add_trace(go.Scatter(
        x=df_sorted['datetime'], y=df_sorted['cumulative_usd'], mode='lines', name='Cumulative Stolen',
        line=dict(color='red', width=3), hovertemplate="<b>Total Stolen:</b> $%{y:,.0f}<extra></extra>"
    ), secondary_y=True)

    fig.update_layout(
        title=dict(text='<b>Interactive Attack Timeline Analysis</b>', font=dict(size=24)),
        template='plotly_white', hovermode='closest', height=700,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )

    fig.update_yaxes(title_text="<b>Transaction Value (Log Scale)</b>", type="log", secondary_y=False)
    fig.update_yaxes(title_text="<b>Cumulative Amount (USD)</b>", secondary_y=True)
    fig.update_xaxes(title_text="<b>Time (UTC)</b>")

    save_path = os.path.join(OUTPUT_DIR, 'interactive_attack_analysis.html')
    fig.write_html(save_path)
    print(f"  - Saved: {save_path}")

def main():
    print("Starting Advanced Forensic Visualization Suite...")
    try:
        ensure_dir(OUTPUT_DIR)
        df = load_data()
        
        # 1. Print Clean & Concise Statistics
        print_clean_statistics(df)
        
        # 2. Generate Visualizations
        generate_static_png(df)
        generate_interactive_html(df)
        
        print("\n[INFO] All tasks completed successfully.")
        
    except Exception as e:
        print(f"\n[ERROR] An unexpected error occurred: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()