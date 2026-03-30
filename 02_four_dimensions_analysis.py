"""
==============================================================================
E-COMMERCE DATA ANALYSIS - FOUR DIMENSIONS OF DATA ANALYTICS
==============================================================================
1. Data Distribution - How is data spread?
2. Data Composition - What are the parts/segments?
3. Data Relationship - How do variables correlate?
4. Data Comparison - How do metrics compare across categories?
"""

import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from scipy import stats
import warnings
warnings.filterwarnings('ignore')

# Configuration
plt.style.use('seaborn-v0_8-whitegrid')
OUTPUT_DIR = 'output_analysis'
import os
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ============================================================================
# LOAD DATA
# ============================================================================

def load_processed_data():
    """Load processed data from EDA phase"""
    df = pd.read_csv(f'{OUTPUT_DIR}/processed_data.csv')
    df['Order_Date'] = pd.to_datetime(df['Order_Date'])
    return df

# ============================================================================
# 1. DATA DISTRIBUTION ANALYSIS
# ============================================================================

def analyze_data_distribution(df):
    """
    Analyze how data is distributed across dimensions
    Shows: Histograms, KDE plots, Box plots, Q-Q plots
    """
    print("\n" + "="*80)
    print("1. DATA DISTRIBUTION ANALYSIS")
    print("="*80)
    
    numeric_cols = ['Quantity', 'Unit_Price', 'Total_Sales', 'Profit', 'Shipping_Cost']
    
    # Interactive Distribution Plot using Plotly
    fig = make_subplots(
        rows=3, cols=2,
        subplot_titles=[f'Distribution of {col}' for col in numeric_cols] + [''],
        specs=[[{'type': 'histogram'}, {'type': 'histogram'}],
               [{'type': 'histogram'}, {'type': 'histogram'}],
               [{'type': 'histogram'}, {'type': 'box'}]]
    )
    
    for idx, col in enumerate(numeric_cols):
        row = idx // 2 + 1
        col_pos = idx % 2 + 1
        
        fig.add_trace(
            go.Histogram(x=df[col], name=col, nbinsx=50, 
                        marker=dict(opacity=0.7)),
            row=row, col=col_pos
        )
    
    # Add box plot for all numeric columns
    for col in numeric_cols:
        fig.add_trace(
            go.Box(y=df[col], name=col, boxmean='sd'),
            row=3, col=2
        )
    
    fig.update_layout(
        title_text="Data Distribution Analysis - E-Commerce Sales",
        height=1200,
        showlegend=False,
        hovermode='x unified'
    )
    fig.write_html(f'{OUTPUT_DIR}/01_distribution_analysis.html')
    print("✓ Distribution analysis saved to 01_distribution_analysis.html")
    
    # Statistical Tests
    print("\nDistribution Statistics:")
    for col in numeric_cols:
        stat, p_value = stats.normaltest(df[col])
        skewness = df[col].skew()
        kurtosis = df[col].kurtosis()
        print(f"\n{col}:")
        print(f"  Normality Test p-value: {p_value:.6f} {'(Normal)' if p_value > 0.05 else '(Not Normal)'}")
        print(f"  Skewness: {skewness:.4f}")
        print(f"  Kurtosis: {kurtosis:.4f}")

# ============================================================================
# 2. DATA COMPOSITION ANALYSIS
# ============================================================================

def analyze_data_composition(df):
    """
    Analyze composition - Part-to-whole relationships
    Shows: Pie charts, Sunburst, Stacked bars, Treemaps
    """
    print("\n" + "="*80)
    print("2. DATA COMPOSITION ANALYSIS")
    print("="*80)
    
    # Composition by Customer Segment
    segment_sales = df.groupby('Customer_Segment')['Total_Sales'].sum().sort_values(ascending=False)
    segment_profit = df.groupby('Customer_Segment')['Profit'].sum().sort_values(ascending=False)
    segment_count = df.groupby('Customer_Segment').size()
    
    print("\nSales Composition by Customer Segment:")
    for seg, val in segment_sales.items():
        pct = (val / segment_sales.sum()) * 100
        print(f"  {seg}: ${val:,.2f} ({pct:.2f}%)")
    
    # Create Sunburst Chart for nested composition
    df_summary = df.groupby(['Region', 'Product_Category']).agg({
        'Total_Sales': 'sum',
        'Profit': 'sum',
        'Order_ID': 'count'
    }).reset_index()
    df_summary.columns = ['Region', 'Product_Category', 'Sales', 'Profit', 'Orders']
    
    fig = px.sunburst(
        df_summary,
        labels=['All'] + df_summary['Region'].tolist() + df_summary['Product_Category'].tolist(),
        parents=[''] + ['All']*df_summary['Region'].nunique() + df_summary['Region'].tolist(),
        values=[df_summary['Sales'].sum()] + [df_summary[df_summary['Region']==r]['Sales'].sum() 
                                             for r in df_summary['Region'].unique()] + df_summary['Sales'].tolist(),
        title='Sales Composition: Region → Product Category',
        height=700
    )
    
    # Simpler approach: Pie charts
    fig_pie = make_subplots(
        rows=2, cols=2,
        specs=[[{'type': 'pie'}, {'type': 'pie'}],
               [{'type': 'pie'}, {'type': 'pie'}]],
        subplot_titles=['Sales by Customer Segment', 'Profit by Customer Segment',
                       'Orders by Region', 'Sales by Product Category']
    )
    
    # Segment Sales
    fig_pie.add_trace(
        go.Pie(labels=segment_sales.index, values=segment_sales.values, 
               name='Sales by Segment'),
        row=1, col=1
    )
    
    # Segment Profit
    fig_pie.add_trace(
        go.Pie(labels=segment_profit.index, values=segment_profit.values,
               name='Profit by Segment'),
        row=1, col=2
    )
    
    # Region Orders
    region_orders = df['Region'].value_counts()
    fig_pie.add_trace(
        go.Pie(labels=region_orders.index, values=region_orders.values,
               name='Orders by Region'),
        row=2, col=1
    )
    
    # Product Category Sales
    category_sales = df.groupby('Product_Category')['Total_Sales'].sum().sort_values(ascending=False)
    fig_pie.add_trace(
        go.Pie(labels=category_sales.index, values=category_sales.values,
               name='Sales by Category'),
        row=2, col=2
    )
    
    fig_pie.update_layout(
        title_text="Data Composition Analysis - E-Commerce Sales",
        height=900
    )
    fig_pie.write_html(f'{OUTPUT_DIR}/02_composition_analysis.html')
    print("✓ Composition analysis saved to 02_composition_analysis.html")

# ============================================================================
# 3. DATA RELATIONSHIP ANALYSIS
# ============================================================================

def analyze_data_relationship(df):
    """
    Analyze relationships between variables
    Shows: Scatter plots, Correlation heatmaps, Bubble charts
    """
    print("\n" + "="*80)
    print("3. DATA RELATIONSHIP ANALYSIS")
    print("="*80)
    
    # Correlation Analysis
    numeric_cols = ['Quantity', 'Unit_Price', 'Total_Sales', 'Discount_Percent', 'Shipping_Cost', 'Profit']
    correlation_matrix = df[numeric_cols].corr()
    
    print("\nCorrelation Matrix:")
    print(correlation_matrix)
    
    # Create correlation heatmap
    fig_corr = go.Figure(data=go.Heatmap(
        z=correlation_matrix.values,
        x=correlation_matrix.columns,
        y=correlation_matrix.columns,
        colorscale='RdBu',
        zmid=0,
        text=np.round(correlation_matrix.values, 3),
        texttemplate='%{text}',
        textfont={"size": 10}
    ))
    
    fig_corr.update_layout(
        title='Correlation Matrix - Numeric Variables',
        height=700,
        width=700
    )
    fig_corr.write_html(f'{OUTPUT_DIR}/03a_correlation_heatmap.html')
    print("✓ Correlation heatmap saved to 03a_correlation_heatmap.html")
    
    # Scatter plots for key relationships
    fig_scatter = make_subplots(
        rows=2, cols=2,
        subplot_titles=[
            'Unit Price vs Quantity',
            'Total Sales vs Discount',
            'Profit vs Shipping Cost',
            'Total Sales vs Profit'
        ]
    )
    
    # Unit Price vs Quantity
    fig_scatter.add_trace(
        go.Scatter(x=df['Unit_Price'], y=df['Quantity'], mode='markers',
                  marker=dict(size=5, opacity=0.5, color=df['Profit'], 
                             colorscale='Viridis', showscale=True),
                  name='Orders'),
        row=1, col=1
    )
    
    # Total Sales vs Discount
    fig_scatter.add_trace(
        go.Scatter(x=df['Discount_Percent'], y=df['Total_Sales'], mode='markers',
                  marker=dict(size=5, opacity=0.5, color=df['Profit']),
                  name='Orders'),
        row=1, col=2
    )
    
    # Profit vs Shipping Cost
    fig_scatter.add_trace(
        go.Scatter(x=df['Shipping_Cost'], y=df['Profit'], mode='markers',
                  marker=dict(size=5, opacity=0.5),
                  name='Orders'),
        row=2, col=1
    )
    
    # Total Sales vs Profit
    fig_scatter.add_trace(
        go.Scatter(x=df['Total_Sales'], y=df['Profit'], mode='markers',
                  marker=dict(size=5, opacity=0.5),
                  name='Orders'),
        row=2, col=2
    )
    
    fig_scatter.update_xaxes(title_text="Unit Price ($)", row=1, col=1)
    fig_scatter.update_yaxes(title_text="Quantity", row=1, col=1)
    
    fig_scatter.update_xaxes(title_text="Discount (%)", row=1, col=2)
    fig_scatter.update_yaxes(title_text="Total Sales ($)", row=1, col=2)
    
    fig_scatter.update_xaxes(title_text="Shipping Cost ($)", row=2, col=1)
    fig_scatter.update_yaxes(title_text="Profit ($)", row=2, col=1)
    
    fig_scatter.update_xaxes(title_text="Total Sales ($)", row=2, col=2)
    fig_scatter.update_yaxes(title_text="Profit ($)", row=2, col=2)
    
    fig_scatter.update_layout(
        title_text="Data Relationship Analysis - Scatter Plots",
        height=900,
        showlegend=False
    )
    fig_scatter.write_html(f'{OUTPUT_DIR}/03b_relationship_scatter.html')
    print("✓ Relationship scatter plots saved to 03b_relationship_scatter.html")

# ============================================================================
# 4. DATA COMPARISON ANALYSIS
# ============================================================================

def analyze_data_comparison(df):
    """
    Compare metrics across categories
    Shows: Grouped bar charts, Box plots, Violin plots
    """
    print("\n" + "="*80)
    print("4. DATA COMPARISON ANALYSIS")
    print("="*80)
    
    # Sales Comparison by Segment
    segment_stats = df.groupby('Customer_Segment').agg({
        'Total_Sales': ['sum', 'mean', 'median'],
        'Profit': ['sum', 'mean', 'median'],
        'Order_ID': 'count',
        'Quantity': 'mean'
    }).round(2)
    
    print("\nSales Metrics by Customer Segment:")
    print(segment_stats)
    
    # Create comparison charts
    fig_comp = make_subplots(
        rows=2, cols=2,
        subplot_titles=[
            'Average Revenue by Segment',
            'Average Profit by Region',
            'Order Volume by Product Category',
            'Average Order Value by Segment'
        ],
        specs=[[{'type': 'bar'}, {'type': 'bar'}],
               [{'type': 'bar'}, {'type': 'bar'}]]
    )
    
    # Revenue by Segment
    seg_revenue = df.groupby('Customer_Segment')['Total_Sales'].mean().sort_values(ascending=False)
    fig_comp.add_trace(
        go.Bar(x=seg_revenue.index, y=seg_revenue.values, 
               marker=dict(color='#1f77b4'), name='Avg Revenue'),
        row=1, col=1
    )
    
    # Profit by Region
    reg_profit = df.groupby('Region')['Profit'].mean().sort_values(ascending=False)
    fig_comp.add_trace(
        go.Bar(x=reg_profit.index, y=reg_profit.values,
               marker=dict(color='#ff7f0e'), name='Avg Profit'),
        row=1, col=2
    )
    
    # Order Volume by Category
    cat_orders = df['Product_Category'].value_counts()
    fig_comp.add_trace(
        go.Bar(x=cat_orders.index, y=cat_orders.values,
               marker=dict(color='#2ca02c'), name='Orders'),
        row=2, col=1
    )
    
    # AOV by Segment
    seg_aov = df.groupby('Customer_Segment')['Total_Sales'].mean().sort_values(ascending=False)
    fig_comp.add_trace(
        go.Bar(x=seg_aov.index, y=seg_aov.values,
               marker=dict(color='#d62728'), name='AOV'),
        row=2, col=2
    )
    
    fig_comp.update_yaxes(title_text="Amount ($)", row=1, col=1)
    fig_comp.update_yaxes(title_text="Amount ($)", row=1, col=2)
    fig_comp.update_yaxes(title_text="Count", row=2, col=1)
    fig_comp.update_yaxes(title_text="Amount ($)", row=2, col=2)
    
    fig_comp.update_layout(
        title_text="Data Comparison Analysis - Key Metrics by Categories",
        height=900,
        showlegend=False
    )
    fig_comp.write_html(f'{OUTPUT_DIR}/04_comparison_analysis.html')
    print("✓ Comparison analysis saved to 04_comparison_analysis.html")
    
    # Box plot comparison
    fig_box = make_subplots(
        rows=1, cols=2,
        subplot_titles=['Profit Distribution by Segment', 'Revenue Distribution by Region']
    )
    
    for segment in df['Customer_Segment'].unique():
        fig_box.add_trace(
            go.Box(y=df[df['Customer_Segment']==segment]['Profit'], name=segment),
            row=1, col=1
        )
    
    for region in df['Region'].unique():
        fig_box.add_trace(
            go.Box(y=df[df['Region']==region]['Total_Sales'], name=region),
            row=1, col=2
        )
    
    fig_box.update_layout(
        title_text="Distribution Comparison - Box Plots",
        height=500
    )
    fig_box.write_html(f'{OUTPUT_DIR}/04b_comparison_boxplots.html')
    print("✓ Comparison box plots saved to 04b_comparison_boxplots.html")

# ============================================================================
# MAIN EXECUTION
# ============================================================================

if __name__ == "__main__":
    df = load_processed_data()
    
    analyze_data_distribution(df)
    analyze_data_composition(df)
    analyze_data_relationship(df)
    analyze_data_comparison(df)
    
    print("\n" + "="*80)
    print("✓ All Four Dimensions Analysis Complete!")
    print("="*80)
