import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, LogLocator
import matplotlib.patches as patches
from matplotlib.offsetbox import AnnotationBbox, OffsetImage
import matplotlib.font_manager as fm

# Set font for Chinese characters
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

def process_gdp_data():
    """Process GDP data to get clean long format"""
    gdp_df = pd.read_excel('GDPperCapita_Compact.xlsx')
    
    # Melt the data to long format
    gdp_long = pd.melt(gdp_df, 
                       id_vars=['ccode', 'country name'], 
                       var_name='year', 
                       value_name='gdp_per_capita')
    
    # Convert year to numeric and filter valid years
    gdp_long['year'] = pd.to_numeric(gdp_long['year'])
    gdp_long = gdp_long[gdp_long['year'] >= 1960]  # Start from 1960 like reference
    
    # Remove NaN values
    gdp_long = gdp_long.dropna(subset=['gdp_per_capita'])
    
    return gdp_long

def process_life_expectancy_data():
    """Process Life Expectancy data to get clean long format"""
    life_df = pd.read_excel('LifeExpectancyatBirth(Total)_Compact.xlsx')
    
    # Melt the data to long format
    life_long = pd.melt(life_df, 
                        id_vars=['ccode', 'country name'], 
                        var_name='year', 
                        value_name='life_expectancy')
    
    # Convert year to numeric and filter valid years
    life_long['year'] = pd.to_numeric(life_long['year'])
    life_long = life_long[life_long['year'] >= 1960]
    
    # Remove NaN values
    life_long = life_long.dropna(subset=['life_expectancy'])
    
    return life_long

def process_population_data():
    """Process Population data to get clean format"""
    pop_df = pd.read_csv('population BC1400 to 2023.csv')
    
    # Filter for years >= 1960
    pop_df = pop_df[pop_df['Year'] >= 1960]
    
    # Rename columns for consistency
    pop_df = pop_df.rename(columns={'Entity': 'country name', 'Year': 'year', 'Population': 'population'})
    
    # Remove NaN values
    pop_df = pop_df.dropna(subset=['population'])
    
    return pop_df

def create_country_mapping():
    """Create a mapping between different country name formats"""
    country_mapping = {
        'United States': ['United States', 'USA', 'US', 'United States of America'],
        'United Kingdom': ['United Kingdom', 'UK', 'Great Britain'],
        'China': ['China', "People's Republic of China", 'PRC'],
        'Russia': ['Russia', 'Russian Federation', 'USSR'],
        'Germany': ['Germany', 'Federal Republic of Germany'],
        'South Korea': ['South Korea', 'Korea, Republic of', 'Republic of Korea'],
        'North Korea': ['North Korea', "Korea, Democratic People's Republic of"],
        'Taiwan': ['Taiwan', 'Republic of China'],
        'Czech Republic': ['Czech Republic', 'Czechia'],
        'Turkey': ['Turkey', 'Türkiye'],
        'Iran': ['Iran', "Islamic Republic of Iran"],
        'Syria': ['Syria', 'Syrian Arab Republic'],
        'Venezuela': ['Venezuela', 'Bolivarian Republic of Venezuela'],
        'Bolivia': ['Bolivia', 'Plurinational State of Bolivia'],
        'Tanzania': ['Tanzania', 'United Republic of Tanzania'],
        'Moldova': ['Moldova', 'Republic of Moldova'],
        'Congo': ['Congo', 'Republic of the Congo'],
        'DR Congo': ['DR Congo', 'Democratic Republic of the Congo', 'Congo, Democratic Republic of'],
        'Ivory Coast': ['Ivory Coast', "Côte d'Ivoire"],
        'Brunei': ['Brunei', 'Brunei Darussalam'],
        'East Timor': ['East Timor', 'Timor-Leste'],
        'Cape Verde': ['Cape Verde', 'Cabo Verde'],
        'Swaziland': ['Swaziland', 'Eswatini'],
        'Macedonia': ['Macedonia', 'North Macedonia'],
        'Myanmar': ['Myanmar', 'Burma'],
        'Laos': ['Laos', "Lao People's Democratic Republic"],
        'Cambodia': ['Cambodia', 'Kampuchea'],
        'Vietnam': ['Vietnam', 'Viet Nam'],
        'Slovakia': ['Slovakia', 'Slovak Republic'],
        'Belarus': ['Belarus', 'Byelorussia'],
        'Ukraine': ['Ukraine', 'Ukrainian SSR'],
        'Kazakhstan': ['Kazakhstan', 'Kazakh SSR'],
        'Uzbekistan': ['Uzbekistan', 'Uzbek SSR'],
        'Georgia': ['Georgia', 'Georgian SSR'],
        'Armenia': ['Armenia', 'Armenian SSR'],
        'Azerbaijan': ['Azerbaijan', 'Azerbaijani SSR'],
        'Mongolia': ['Mongolia', 'Mongolian People\'s Republic'],
        'Yemen': ['Yemen', 'Yemen Arab Republic', 'People\'s Democratic Republic of Yemen'],
        'Eritrea': ['Eritrea', 'Ethiopia'],
        'South Sudan': ['South Sudan', 'Sudan'],
    }
    
    # Create reverse mapping
    reverse_mapping = {}
    for standard_name, variations in country_mapping.items():
        for variation in variations:
            reverse_mapping[variation] = standard_name
    
    return reverse_mapping

def standardize_country_names(df, mapping):
    """Standardize country names using the mapping"""
    df['country_standard'] = df['country name'].map(mapping).fillna(df['country name'])
    return df

def merge_datasets():
    """Merge datasets with flexible country name matching"""
    print("=== Merging Datasets ===")
    
    # Process all datasets
    gdp_long = process_gdp_data()
    life_long = process_life_expectancy_data()
    pop_long = process_population_data()
    
    # Create country mapping
    country_mapping = create_country_mapping()
    
    # Standardize country names
    gdp_long = standardize_country_names(gdp_long, country_mapping)
    life_long = standardize_country_names(life_long, country_mapping)
    pop_long = standardize_country_names(pop_long, country_mapping)
    
    # Start with GDP data as base
    merged = gdp_long[['country_standard', 'year', 'gdp_per_capita']].copy()
    
    # Merge with life expectancy data
    life_temp = life_long[['country_standard', 'year', 'life_expectancy']].copy()
    merged = pd.merge(merged, life_temp, 
                      on=['country_standard', 'year'], 
                      how='inner')
    
    # Merge with population data
    pop_temp = pop_long[['country_standard', 'year', 'population']].copy()
    merged = pd.merge(merged, pop_temp, 
                      on=['country_standard', 'year'], 
                      how='inner')
    
    # Rename country_standard back to country name
    merged = merged.rename(columns={'country_standard': 'country name'})
    
    print(f"Merged dataset shape: {merged.shape}")
    print(f"Number of unique countries: {merged['country name'].nunique()}")
    print(f"Year range: {merged['year'].min()} - {merged['year'].max()}")
    
    return merged

def create_reference_style_bubble_chart(data, target_year=2017):
    """Create bubble chart in reference style"""
    print(f"\n=== Creating Reference Style Bubble Chart for {target_year} ===")
    
    # Filter for target year
    year_data = data[data['year'] == target_year].copy()
    
    if year_data.empty:
        # Find closest year with data
        available_years = sorted(data['year'].unique())
        target_year = min(available_years, key=lambda x: abs(x - 2017))
        year_data = data[data['year'] == target_year].copy()
        print(f"Using closest available year: {target_year}")
    
    # Calculate bubble sizes (scale population for visibility)
    # Use square root for better visual scaling, scale to match reference
    year_data['bubble_size'] = np.sqrt(year_data['population'] / 1e6) * 20  # Scale to match reference
    
    # Create figure
    fig, ax = plt.subplots(figsize=(14, 10))
    
    # Create scatter plot with logarithmic x-axis
    scatter = ax.scatter(year_data['gdp_per_capita'], 
                        year_data['life_expectancy'],
                        s=year_data['bubble_size'],
                        alpha=0.7,
                        c='lightblue',  # Light blue color like reference
                        edgecolors='darkblue',
                        linewidth=1)
    
    # Set logarithmic scale for x-axis
    ax.set_xscale('log')
    
    # Set axis limits to better fit the actual data
    gdp_min = max(10, year_data['gdp_per_capita'].min() * 0.8)  # Don't go below 10
    gdp_max = year_data['gdp_per_capita'].max() * 1.2
    life_min = max(20, year_data['life_expectancy'].min() - 5)  # Don't go below 20
    life_max = min(90, year_data['life_expectancy'].max() + 5)  # Don't exceed 90
    
    ax.set_xlim(gdp_min, gdp_max)
    ax.set_ylim(life_min, life_max)
    
    # Set labels and title in Chinese
    ax.set_xlabel('GDP (美元)', fontsize=14, fontweight='bold')
    ax.set_ylabel('平均寿命 (岁)', fontsize=14, fontweight='bold')
    ax.set_title('各国人均寿命与GDP关系演变', fontsize=18, fontweight='bold', pad=20)
    
    # Add grid
    ax.grid(True, alpha=0.3)
    
    # Format x-axis with logarithmic scale
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, p: f'${x:,.0f}'))
    
    # Add year number in center like reference
    ax.text(0.5, 0.5, str(target_year), 
            transform=ax.transAxes,
            fontsize=120, fontweight='bold', 
            alpha=0.2, ha='center', va='center')
    
    # Create timeline on the right side
    timeline_years = list(range(1960, 2019))
    timeline_ax = fig.add_axes([0.92, 0.1, 0.02, 0.8])  # Position on right side
    
    # Highlight the current year
    colors = ['lightgray' if year != target_year else 'red' for year in timeline_years]
    timeline_ax.barh(range(len(timeline_years)), 1, color=colors, alpha=0.7)
    
    # Set timeline properties
    timeline_ax.set_yticks(range(0, len(timeline_years), 5))
    timeline_ax.set_yticklabels(timeline_years[::5])
    timeline_ax.set_xticks([])
    timeline_ax.set_ylim(-0.5, len(timeline_years)-0.5)
    timeline_ax.set_title('年份', fontsize=12, fontweight='bold')
    timeline_ax.spines['top'].set_visible(False)
    timeline_ax.spines['right'].set_visible(False)
    timeline_ax.spines['bottom'].set_visible(False)
    timeline_ax.spines['left'].set_visible(False)
    
    # Add tooltip-like annotations for major countries
    major_countries = ['United States', 'China', 'India', 'Japan', 'Germany', 'United Kingdom', 'France', 'Brazil', 'Russia', 'Brunei']
    
    for country in major_countries:
        country_data = year_data[year_data['country name'] == country]
        if not country_data.empty:
            x = country_data['gdp_per_capita'].iloc[0]
            y = country_data['life_expectancy'].iloc[0]
            pop = country_data['population'].iloc[0]
            
            # Create annotation box like in reference
            if country == 'Brunei':  # Highlight Brunei like in reference
                ax.annotate(f'{country}\nGDP: ${x:,.0f}\n平均寿命: {y:.1f}岁\n总人口: {pop/10000:.1f}万',
                           xy=(x, y), xytext=(20, 20),
                           textcoords='offset points',
                           bbox=dict(boxstyle='round,pad=0.3', facecolor='yellow', alpha=0.8),
                           arrowprops=dict(arrowstyle='->', connectionstyle='arc3,rad=0'),
                           fontsize=10, fontweight='bold')
            else:
                ax.annotate(country, 
                           xy=(x, y), xytext=(5, 5),
                           textcoords='offset points',
                           fontsize=8, alpha=0.8)
    
    plt.tight_layout()
    
    # Save the chart
    plt.savefig('reference_style_bubble_chart.png', dpi=300, bbox_inches='tight', facecolor='white')
    print(f"Reference style bubble chart saved as 'reference_style_bubble_chart.png'")
    
    plt.show()
    
    return year_data

def create_three_separate_charts(data):
    """Create three separate charts for different years - each on its own page"""
    print("\n=== Creating Three Separate Charts ===")
    
    # Use years with good data coverage based on our analysis
    years_to_show = [1990, 2000, 2009]
    
    # Filter for available years
    available_years = sorted(data['year'].unique())
    years_to_show = [year for year in years_to_show if year in available_years]
    
    # If exact years not available, find closest available years
    if len(years_to_show) < 3:
        # Spread across the available time range
        min_year, max_year = min(available_years), max(available_years)
        years_to_show = [
            available_years[0],  # earliest
            available_years[len(available_years)//2],  # middle
            available_years[-1]  # latest
        ]
    
    print(f"Creating separate charts for years: {years_to_show}")
    
    for i, year in enumerate(years_to_show):
        print(f"\n--- Creating Chart {i+1}: Year {year} ---")
        create_single_year_chart(data, year, i+1)
    
    print(f"\n=== All Three Charts Created Successfully ===")
    print("Charts saved as:")
    for i, year in enumerate(years_to_show):
        print(f"  - chart_{i+1}_year_{year}.png")

def create_single_year_chart(data, target_year, chart_num):
    """Create a single chart for one year"""
    # Filter for target year
    year_data = data[data['year'] == target_year].copy()
    
    if year_data.empty:
        print(f"No data available for year {target_year}")
        return
    
    # Calculate bubble sizes (scale population for visibility)
    year_data['bubble_size'] = np.sqrt(year_data['population'] / 1e6) * 20
    
    # Create figure
    fig, ax = plt.subplots(figsize=(14, 10))
    
    # Create scatter plot with logarithmic x-axis
    scatter = ax.scatter(year_data['gdp_per_capita'], 
                        year_data['life_expectancy'],
                        s=year_data['bubble_size'],
                        alpha=0.7,
                        c='lightblue',
                        edgecolors='darkblue',
                        linewidth=1)
    
    # Set logarithmic scale for x-axis
    ax.set_xscale('log')
    
    # Set axis limits to better fit the actual data
    gdp_min = max(10, year_data['gdp_per_capita'].min() * 0.8)  # Don't go below 10
    gdp_max = year_data['gdp_per_capita'].max() * 1.2
    life_min = max(20, year_data['life_expectancy'].min() - 5)  # Don't go below 20
    life_max = min(90, year_data['life_expectancy'].max() + 5)  # Don't exceed 90
    
    ax.set_xlim(gdp_min, gdp_max)
    ax.set_ylim(life_min, life_max)
    
    # Set labels and title in Chinese
    ax.set_xlabel('GDP (美元)', fontsize=14, fontweight='bold')
    ax.set_ylabel('平均寿命 (岁)', fontsize=14, fontweight='bold')
    ax.set_title(f'各国人均寿命与GDP关系 - {target_year}年', fontsize=18, fontweight='bold', pad=20)
    
    # Add grid
    ax.grid(True, alpha=0.3)
    
    # Format x-axis with logarithmic scale
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, p: f'${x:,.0f}'))
    
    # Add year number in center like reference
    ax.text(0.5, 0.5, str(target_year), 
            transform=ax.transAxes,
            fontsize=120, fontweight='bold', 
            alpha=0.2, ha='center', va='center')
    
    # Create timeline on the right side
    timeline_years = list(range(1960, 2019))
    timeline_ax = fig.add_axes([0.92, 0.1, 0.02, 0.8])
    
    # Highlight the current year
    colors = ['lightgray' if year != target_year else 'red' for year in timeline_years]
    timeline_ax.barh(range(len(timeline_years)), 1, color=colors, alpha=0.7)
    
    # Set timeline properties
    timeline_ax.set_yticks(range(0, len(timeline_years), 5))
    timeline_ax.set_yticklabels(timeline_years[::5])
    timeline_ax.set_xticks([])
    timeline_ax.set_ylim(-0.5, len(timeline_years)-0.5)
    timeline_ax.set_title('年份', fontsize=12, fontweight='bold')
    timeline_ax.spines['top'].set_visible(False)
    timeline_ax.spines['right'].set_visible(False)
    timeline_ax.spines['bottom'].set_visible(False)
    timeline_ax.spines['left'].set_visible(False)
    
    # Add tooltip-like annotations for major countries
    major_countries = ['United States', 'China', 'India', 'Japan', 'Germany', 'United Kingdom', 'France', 'Brazil', 'Russia']
    
    for country in major_countries:
        country_data = year_data[year_data['country name'] == country]
        if not country_data.empty:
            x = country_data['gdp_per_capita'].iloc[0]
            y = country_data['life_expectancy'].iloc[0]
            pop = country_data['population'].iloc[0]
            
            # Create annotation box for highlighted countries
            if country in ['China', 'United States']:  # Highlight major countries
                ax.annotate(f'{country}\nGDP: ${x:,.0f}\n平均寿命: {y:.1f}岁\n总人口: {pop/10000:.1f}万',
                           xy=(x, y), xytext=(20, 20),
                           textcoords='offset points',
                           bbox=dict(boxstyle='round,pad=0.3', facecolor='yellow', alpha=0.8),
                           arrowprops=dict(arrowstyle='->', connectionstyle='arc3,rad=0'),
                           fontsize=10, fontweight='bold')
            else:
                ax.annotate(country, 
                           xy=(x, y), xytext=(5, 5),
                           textcoords='offset points',
                           fontsize=8, alpha=0.8)
    
    plt.tight_layout()
    
    # Save the chart with unique filename
    filename = f'chart_{chart_num}_year_{target_year}.png'
    plt.savefig(filename, dpi=300, bbox_inches='tight', facecolor='white')
    print(f"Chart {chart_num} saved as '{filename}'")
    
    plt.show()
    
    return year_data

def main():
    """Main function to run the complete analysis"""
    # Merge datasets
    merged_data = merge_datasets()
    
    # Create three separate charts for different years
    create_three_separate_charts(merged_data)
    
    # Save processed data
    merged_data.to_csv('reference_style_data.csv', index=False)
    print(f"\nProcessed data saved to 'reference_style_data.csv'")
    
    # Show summary
    print(f"\nDataset summary:")
    print(f"- Total countries: {merged_data['country name'].nunique()}")
    print(f"- Year range: {merged_data['year'].min()} - {merged_data['year'].max()}")
    print(f"- Total data points: {len(merged_data)}")

if __name__ == "__main__":
    main()
