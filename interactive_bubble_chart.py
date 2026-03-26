import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots

# Set font for Chinese characters
import plotly.io as pio
pio.templates.default = "plotly_white"

def load_and_merge_data():
    """Load and merge all three datasets"""
    print("=== Loading and Merging Data ===")
    
    # Load GDP data
    gdp_df = pd.read_excel('GDPperCapita_Compact.xlsx')
    
    # Load Life Expectancy data
    life_df = pd.read_excel('LifeExpectancyatBirth(Total)_Compact.xlsx')
    
    # Load Population data
    pop_df = pd.read_csv('population BC1400 to 2023.csv')
    
    # Create country mapping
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
    
    # Process data to long format
    years = [1990, 2000, 2009]
    all_data = []
    
    for year in years:
        year_str = str(year)
        
        # Get GDP data for the year
        gdp_year = gdp_df[['country name', year_str]].copy()
        gdp_year.columns = ['country', 'gdp']
        gdp_year['year'] = year
        
        # Get life expectancy data for the year
        life_year = life_df[['country name', year_str]].copy()
        life_year.columns = ['country', 'life_expectancy']
        life_year['year'] = year
        
        # Get population data for the year
        pop_year = pop_df[pop_df['Year'] == year][['Entity', 'Population']].copy()
        pop_year.columns = ['country', 'population']
        pop_year['year'] = year
        
        # Merge datasets
        merged = gdp_year.merge(life_year, on=['country', 'year'], how='inner')
        merged = merged.merge(pop_year, on=['country', 'year'], how='inner')
        
        # Remove rows with missing data
        merged = merged.dropna()
        
        # Convert to numeric
        merged['gdp'] = pd.to_numeric(merged['gdp'], errors='coerce')
        merged['life_expectancy'] = pd.to_numeric(merged['life_expectancy'], errors='coerce')
        merged['population'] = pd.to_numeric(merged['population'], errors='coerce')
        
        # Filter out zero/negative values
        merged = merged[(merged['gdp'] > 0) & (merged['life_expectancy'] > 0) & (merged['population'] > 0)]
        
        all_data.append(merged)
    
    # Combine all years
    final_data = pd.concat(all_data, ignore_index=True)
    
    print(f"Final dataset shape: {final_data.shape}")
    print(f"Number of unique countries: {final_data['country'].nunique()}")
    print(f"Years included: {sorted(final_data['year'].unique())}")
    
    return final_data

def create_interactive_bubble_chart(data, year):
    """Create interactive bubble chart for a specific year"""
    print(f"\n=== Creating Interactive Chart for {year} ===")
    
    # Filter for target year
    year_data = data[data['year'] == year].copy()
    
    if year_data.empty:
        print(f"No data available for year {year}")
        return
    
    # Calculate bubble sizes (scale population for visibility), adjusted for better visibility
    year_data['bubble_size'] = np.sqrt(year_data['population'] / 1e6) * 6  # Reduced scaling factor
    
    # Create hover text with detailed information
    hover_text = []
    for _, row in year_data.iterrows():
        hover_text.append(
            f"<b>{row['country']}</b><br>"
            f"GDP: ${row['gdp']:,.0f}<br>"
            f"平均寿命: {row['life_expectancy']:.1f}岁<br>"
            f"总人口: {row['population']/10000:.1f}万"
        )
    year_data['hover_text'] = hover_text
    
    # Create the figure
    fig = go.Figure()
    
    # Add scatter plot
    fig.add_trace(go.Scatter(
        x=year_data['gdp'],
        y=year_data['life_expectancy'],
        mode='markers',
        marker=dict(
            size=year_data['bubble_size'],
            color=year_data['life_expectancy'],
            colorscale='Viridis',
            showscale=True,  # Enable colorbar
            colorbar=dict(
                title="平均寿命（岁）",
                tickmode='linear',
                tick0=30,
                dtick=10,
                len=0.7,  # Height of colorbar
                thickness=20,  # Width of colorbar
                x=1.02,  # Position to the right
                y=0.5,  # Center vertically
                yanchor='middle'
            ),
            line=dict(width=1, color='darkblue')
        ),
        text=year_data['hover_text'],
        hovertemplate='%{text}<extra></extra>',
        name='Countries'
    ))
    
    # Set logarithmic scale for x-axis
    fig.update_xaxes(type="log")
    
    # Set axis limits to better fit actual data
    gdp_min = max(10, year_data['gdp'].min() * 0.8)
    gdp_max = year_data['gdp'].max() * 1.2
    life_min = max(20, year_data['life_expectancy'].min() - 5)
    life_max = min(90, year_data['life_expectancy'].max() + 5)
    
    # Update layout
    fig.update_layout(
        title=dict(
            text=f'各国人均寿命与GDP关系 - {year}年',
            x=0.5,
            font=dict(size=18, family="Arial, sans-serif")
        ),
        xaxis=dict(
            title='GDP (美元)',
            type="log",
            tickprefix='$',
            tickformat=',.0f',
            tickmode='auto',
            nticks=6,  # Further reduce number of ticks
            tickangle=45,  # Rotate ticks for better readability
            tickfont=dict(size=10)  # Smaller font for ticks
        ),
        yaxis=dict(
            title='平均寿命 (岁)',
            range=[life_min, life_max]
        ),
        width=1200,
        height=800,
        showlegend=True,
        font=dict(family="Arial, sans-serif"),
        margin=dict(l=80, r=80, t=80, b=80)  # Increase margins
    )
    
    # Add grid
    fig.update_xaxes(showgrid=True, gridwidth=1, gridcolor='lightgray')
    fig.update_yaxes(showgrid=True, gridwidth=1, gridcolor='lightgray')
    
    # Save as HTML file
    filename = f'interactive_chart_{year}.html'
    fig.write_html(filename)
    print(f"Interactive chart saved as '{filename}'")
    
    # Also save as PNG (static version)
    filename_png = f'interactive_chart_{year}.png'
    fig.write_image(filename_png, width=1000, height=700)
    print(f"Static chart saved as '{filename_png}'")
    
    # Show the figure
    fig.show()
    
    return year_data

def create_three_interactive_charts():
    """Create three separate interactive charts for different years"""
    print("=== Creating Three Interactive Charts ===")
    
    # Load and merge data
    data = load_and_merge_data()
    
    # Create charts for three years
    years = [1990, 2000, 2009]
    
    for year in years:
        create_interactive_bubble_chart(data, year)
    
    print(f"\n=== All Interactive Charts Created Successfully ===")
    print("Charts saved as:")
    for year in years:
        print(f"  - interactive_chart_{year}.html (interactive)")
        print(f"  - interactive_chart_{year}.png (static)")

def main():
    """Main function to run the complete analysis"""
    create_three_interactive_charts()

if __name__ == "__main__":
    main()
