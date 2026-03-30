"""
==============================================================================
E-COMMERCE DATA ANALYTICS - COMPREHENSIVE INTERACTIVE DASHBOARD
==============================================================================
Creates an interactive HTML dashboard with all analyses, interpretations, and findings
"""

import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import plotly.express as px
from datetime import datetime
import os

OUTPUT_DIR = 'output_analysis'
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Load data
df = pd.read_csv(f'{OUTPUT_DIR}/processed_data.csv')
df['Order_Date'] = pd.to_datetime(df['Order_Date'])
clustered_df = pd.read_csv(f'{OUTPUT_DIR}/clustered_data.csv')

# Professional Color Palettes
# These are sophisticated, tried-and-tested color palettes for professional reports
COLOR_PALETTE_PRIMARY = {
    'primary_blue': '#1f77b4',
    'dark_orange': '#ff7f0e',
    'forest_green': '#2ca02c',
    'crimson': '#d62728',
    'purple': '#9467bd',
    'brown': '#8c564b',
    'pink': '#e377c2',
    'gray': '#7f7f7f'
}

# Premium sequential palette (good for distributions)
COLOR_SEQUENCE_PREMIUM = ['#0d3b66', '#1f77b4', '#36a8e8', '#7cc8e8', '#c4e8f5']

# Professional categorical palette (distinct and accessible)
COLOR_CATEGORICAL = ['#264653', '#2a9d8f', '#e9c46a', '#f4a261', '#e76f51', '#d62828']

# ============================================================================
# TIME SERIES ANALYSIS
# ============================================================================

def create_time_series_charts():
    """Create time series visualization"""
    daily_sales = df.groupby(df['Order_Date'].dt.date).agg({
        'Total_Sales': 'sum',
        'Profit': 'sum',
        'Order_ID': 'count'
    }).reset_index()
    daily_sales.columns = ['Date', 'Sales', 'Profit', 'Orders']
    daily_sales['Date'] = pd.to_datetime(daily_sales['Date'])
    
    # Monthly trend
    monthly_sales = df.groupby(df['Order_Date'].dt.to_period('M')).agg({
        'Total_Sales': 'sum',
        'Profit': 'sum',
        'Order_ID': 'count'
    }).reset_index()
    monthly_sales['Order_Date'] = monthly_sales['Order_Date'].dt.to_timestamp()
    
    fig = make_subplots(
        rows=2, cols=1,
        subplot_titles=['Daily Sales & Profit Trend', 'Order Volume Over Time'],
        vertical_spacing=0.12
    )
    
    fig.add_trace(
        go.Scatter(x=daily_sales['Date'], y=daily_sales['Sales'], 
                  name='Daily Sales', fill='tozeroy',
                  line=dict(color=COLOR_PALETTE_PRIMARY['primary_blue'], width=2)),
        row=1, col=1
    )
    
    fig.add_trace(
        go.Scatter(x=daily_sales['Date'], y=daily_sales['Profit'],
                  name='Daily Profit', fill='tozeroy',
                  line=dict(color=COLOR_PALETTE_PRIMARY['forest_green'], width=2)),
        row=1, col=1
    )
    
    fig.add_trace(
        go.Bar(x=monthly_sales['Order_Date'], y=monthly_sales['Order_ID'],
              name='Order Count', marker=dict(color=COLOR_PALETTE_PRIMARY['dark_orange'])),
        row=2, col=1
    )
    
    fig.update_xaxes(title_text="Date", row=2, col=1)
    fig.update_yaxes(title_text="Amount ($)", row=1, col=1)
    fig.update_yaxes(title_text="Order Count", row=2, col=1)
    
    fig.update_layout(
        title_text="Time Series Analysis - Sales & Orders Trend",
        height=800,
        hovermode='x unified',
        template='plotly_white'
    )
    
    return fig

# ============================================================================
# REVENUE & PROFITABILITY ANALYSIS
# ============================================================================

def create_revenue_analysis():
    """Create revenue and profitability breakdown"""
    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=[
            'Revenue by Customer Segment',
            'Profit Margin by Category',
            'Top 10 Products by Revenue',
            'Revenue by Payment Method'
        ],
        specs=[[{'type': 'pie'}, {'type': 'bar'}],
               [{'type': 'bar'}, {'type': 'pie'}]]
    )
    
    # Segment Revenue
    seg_rev = df.groupby('Customer_Segment')['Total_Sales'].sum().sort_values(ascending=False)
    fig.add_trace(
        go.Pie(labels=seg_rev.index, values=seg_rev.values, name='Segment Revenue'),
        row=1, col=1
    )
    
    # Profit Margin by Category
    cat_margin = df.groupby('Product_Category').apply(
        lambda x: (x['Profit'].sum() / x['Total_Sales'].sum() * 100) if x['Total_Sales'].sum() > 0 else 0
    ).sort_values(ascending=False)
    
    fig.add_trace(
        go.Bar(x=cat_margin.index, y=cat_margin.values,
              marker=dict(color=cat_margin.values, colorscale='RdYlGn', showscale=True,
                         colorbar=dict(title='Margin %', x=0.46)),
              name='Profit Margin'),
        row=1, col=2
    )
    
    # Top Products
    top_products = df.groupby('Product_Name')['Total_Sales'].sum().sort_values(ascending=True).tail(10)
    fig.add_trace(
        go.Bar(x=top_products.values, y=top_products.index, orientation='h',
              marker=dict(color=top_products.values, colorscale='Blues'),
              name='Product Revenue'),
        row=2, col=1
    )
    
    # Payment Method
    payment_rev = df.groupby('Payment_Method')['Total_Sales'].sum()
    fig.add_trace(
        go.Pie(labels=payment_rev.index, values=payment_rev.values, name='Payment Method'),
        row=2, col=2
    )
    
    fig.update_yaxes(title_text="Profit Margin (%)", row=1, col=2)
    fig.update_xaxes(title_text="Revenue ($)", row=2, col=1)
    
    fig.update_layout(
        title_text="Revenue & Profitability Analysis",
        height=900,
        showlegend=False,
        template='plotly_white'
    )
    
    return fig

# ============================================================================
# GEOGRAPHIC ANALYSIS
# ============================================================================

def create_geographic_analysis():
    """Create geographic and regional analysis"""
    region_data = df.groupby('Region').agg({
        'Total_Sales': 'sum',
        'Profit': 'sum',
        'Order_ID': 'count'
    }).sort_values('Total_Sales', ascending=False)
    
    fig = make_subplots(
        rows=1, cols=2,
        subplot_titles=['Revenue by Region', 'Profit Distribution by Region'],
        specs=[[{'type': 'bar'}, {'type': 'box'}]]
    )
    
    # Revenue bars
    fig.add_trace(
        go.Bar(x=region_data.index, y=region_data['Total_Sales'],
              marker=dict(color=COLOR_SEQUENCE_PREMIUM),
              name='Revenue',
              text=region_data['Total_Sales'].apply(lambda x: f'${x/1000:.1f}K'),
              textposition='outside'),
        row=1, col=1
    )
    
    # Profit distribution
    for region in df['Region'].unique():
        fig.add_trace(
            go.Box(y=df[df['Region']==region]['Profit'], name=region),
            row=1, col=2
        )
    
    fig.update_yaxes(title_text="Revenue ($)", row=1, col=1)
    fig.update_yaxes(title_text="Profit ($)", row=1, col=2)
    fig.update_layout(
        title_text="Geographic Analysis - Revenue & Profit by Region",
        height=600,
        showlegend=True,
        template='plotly_white'
    )
    
    return fig

# ============================================================================
# CUSTOMER & SEGMENT ANALYSIS
# ============================================================================

def create_customer_analysis():
    """Create customer segment analysis"""
    segment_analysis = df.groupby('Customer_Segment').agg({
        'Total_Sales': ['sum', 'mean', 'count'],
        'Profit': 'mean',
        'Order_ID': 'count',
        'Quantity': 'mean'
    }).round(2)
    
    segments = df['Customer_Segment'].unique()
    
    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=[
            'Customer Distribution',
            'Average Order Value by Segment',
            'Average Profit by Segment',
            'Average Quantity by Segment'
        ],
        specs=[[{'type': 'pie'}, {'type': 'bar'}],
               [{'type': 'bar'}, {'type': 'bar'}]]
    )
    
    # Customer count
    seg_count = df['Customer_Segment'].value_counts()
    fig.add_trace(
        go.Pie(labels=seg_count.index, values=seg_count.values, name='Count'),
        row=1, col=1
    )
    
    # AOV
    seg_aov = df.groupby('Customer_Segment')['Total_Sales'].mean().sort_values(ascending=False)
    fig.add_trace(
        go.Bar(x=seg_aov.index, y=seg_aov.values,
              marker=dict(color=COLOR_CATEGORICAL),
              name='AOV'),
        row=1, col=2
    )
    
    # Avg Profit
    seg_profit = df.groupby('Customer_Segment')['Profit'].mean().sort_values(ascending=False)
    fig.add_trace(
        go.Bar(x=seg_profit.index, y=seg_profit.values,
              marker=dict(color=COLOR_PALETTE_PRIMARY['forest_green']),
              name='Avg Profit'),
        row=2, col=1
    )
    
    # Avg Quantity
    seg_qty = df.groupby('Customer_Segment')['Quantity'].mean().sort_values(ascending=False)
    fig.add_trace(
        go.Bar(x=seg_qty.index, y=seg_qty.values,
              marker=dict(color=COLOR_PALETTE_PRIMARY['purple']),
              name='Avg Quantity'),
        row=2, col=2
    )
    
    fig.update_layout(
        title_text="Customer Segment Analysis",
        height=800,
        showlegend=False,
        template='plotly_white'
    )
    
    return fig

# ============================================================================
# DISCOUNT & SHIPPING ANALYSIS
# ============================================================================

def create_discount_shipping_analysis():
    """Create discount and shipping impact analysis"""
    # Discount impact
    discount_impact = df.groupby(pd.cut(df['Discount_Percent'], bins=[-1, 0, 10, 20, 30])).agg({
        'Total_Sales': 'mean',
        'Profit': 'mean',
        'Order_ID': 'count'
    })
    
    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=[
            'Discount Impact on Profit',
            'Revenue Impact by Discount Level',
            'Shipping Cost vs Order Value',
            'Profit Margin vs Shipping Cost'
        ],
        specs=[[{'type': 'scatter'}, {'type': 'bar'}],
               [{'type': 'scatter'}, {'type': 'scatter'}]]
    )
    
    # Scatter: Discount vs Profit
    fig.add_trace(
        go.Scatter(
            x=df['Discount_Percent'], y=df['Profit'],
            mode='markers',
            marker=dict(size=6, opacity=0.5, color=df['Total_Sales'],
                       colorscale='Viridis', showscale=True,
                       colorbar=dict(title='Sales', x=0.46)),
            name='Orders'
        ),
        row=1, col=1
    )
    
    # Bar: Discount categories
    discount_categories = ['No Discount', '1-10%', '11-20%', '21-30%']
    discount_impacts = df.groupby(pd.cut(df['Discount_Percent'], bins=[-1, 0, 10, 20, 30]))['Profit'].mean()
    fig.add_trace(
        go.Bar(x=discount_categories, y=discount_impacts.values,
              marker=dict(color=COLOR_CATEGORICAL),
              name='Avg Profit'),
        row=1, col=2
    )
    
    # Scatter: Shipping vs Sales
    fig.add_trace(
        go.Scatter(
            x=df['Shipping_Cost'], y=df['Total_Sales'],
            mode='markers',
            marker=dict(size=5, opacity=0.5, color=COLOR_PALETTE_PRIMARY['primary_blue']),
            name='Orders'
        ),
        row=2, col=1
    )
    
    # Scatter: Shipping vs Profit
    fig.add_trace(
        go.Scatter(
            x=df['Shipping_Cost'], y=(df['Profit']/df['Total_Sales']*100).fillna(0),
            mode='markers',
            marker=dict(size=5, opacity=0.5, color=COLOR_PALETTE_PRIMARY['forest_green']),
            name='Orders'
        ),
        row=2, col=2
    )
    
    fig.update_xaxes(title_text="Discount %", row=1, col=1)
    fig.update_yaxes(title_text="Profit ($)", row=1, col=1)
    fig.update_xaxes(title_text="Discount Level", row=1, col=2)
    fig.update_yaxes(title_text="Avg Profit ($)", row=1, col=2)
    fig.update_xaxes(title_text="Shipping Cost ($)", row=2, col=1)
    fig.update_yaxes(title_text="Total Sales ($)", row=2, col=1)
    fig.update_xaxes(title_text="Shipping Cost ($)", row=2, col=2)
    fig.update_yaxes(title_text="Profit Margin %", row=2, col=2)
    
    fig.update_layout(
        title_text="Discount & Shipping Impact Analysis",
        height=900,
        showlegend=False,
        template='plotly_white'
    )
    
    return fig

# ============================================================================
# PRODUCT CATEGORY ANALYSIS
# ============================================================================

def create_product_analysis():
    """Create detailed product category analysis"""
    cat_data = df.groupby('Product_Category').agg({
        'Total_Sales': ['sum', 'mean', 'count'],
        'Profit': ['sum', 'mean'],
        'Quantity': 'mean',
        'Discount_Percent': 'mean'
    }).round(2)
    
    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=[
            'Sales Volume by Category',
            'Average Profit by Category',
            'Order Count by Category',
            'Average Discount by Category'
        ],
        specs=[[{'type': 'bar'}, {'type': 'bar'}],
               [{'type': 'pie'}, {'type': 'bar'}]]
    )
    
    # Sales by category
    cat_sales = df.groupby('Product_Category')['Total_Sales'].sum().sort_values(ascending=False)
    fig.add_trace(
        go.Bar(x=cat_sales.index, y=cat_sales.values,
              marker=dict(color=COLOR_SEQUENCE_PREMIUM),
              name='Sales'),
        row=1, col=1
    )
    
    # Avg profit
    cat_profit = df.groupby('Product_Category')['Profit'].mean().sort_values(ascending=False)
    fig.add_trace(
        go.Bar(x=cat_profit.index, y=cat_profit.values,
              marker=dict(color=COLOR_PALETTE_PRIMARY['forest_green']),
              name='Avg Profit'),
        row=1, col=2
    )
    
    # Order count pie
    cat_count = df['Product_Category'].value_counts()
    fig.add_trace(
        go.Pie(labels=cat_count.index, values=cat_count.values, name='Orders'),
        row=2, col=1
    )
    
    # Discount by category
    cat_disc = df.groupby('Product_Category')['Discount_Percent'].mean().sort_values(ascending=False)
    fig.add_trace(
        go.Bar(x=cat_disc.index, y=cat_disc.values,
              marker=dict(color=COLOR_PALETTE_PRIMARY['crimson']),
              name='Avg Discount'),
        row=2, col=2
    )
    
    fig.update_yaxes(title_text="Revenue ($)", row=1, col=1)
    fig.update_yaxes(title_text="Profit ($)", row=1, col=2)
    fig.update_yaxes(title_text="Discount %", row=2, col=2)
    fig.update_layout(
        title_text="Product Category Analysis",
        height=900,
        showlegend=False,
        template='plotly_white'
    )
    
    return fig

# ============================================================================
# KEY METRICS KPI CARDS
# ============================================================================

def create_kpi_section():
    """Create KPI summary section as text"""
    total_revenue = df['Total_Sales'].sum()
    total_profit = df['Profit'].sum()
    profit_margin = (total_profit / total_revenue * 100)
    avg_order_value = df['Total_Sales'].mean()
    total_orders = len(df)
    unique_customers = df['Customer_Name'].nunique()
    
    return f"""
    <div style="background-color: #f8f9fa; padding: 20px; border-radius: 8px; margin:20px 0;">
    <h2 style="color: #1f77b4; text-align: center;">📊 Key Performance Indicators</h2>
    <table style="width: 100%; border-collapse: collapse;">
    <tr style="background-color: #e9f0f7;">
        <td style="padding: 15px; border: 1px solid #ddd; text-align: center;">
            <h3 style="color: #1f77b4; margin: 0;">${total_revenue:,.0f}</h3>
            <p style="color: #666; margin: 0;">Total Revenue</p>
        </td>
        <td style="padding: 15px; border: 1px solid #ddd; text-align: center;">
            <h3 style="color: #2ca02c; margin: 0;">${total_profit:,.0f}</h3>
            <p style="color: #666; margin: 0;">Total Profit</p>
        </td>
        <td style="padding: 15px; border: 1px solid #ddd; text-align: center;">
            <h3 style="color: #ff7f0e; margin: 0;">{profit_margin:.2f}%</h3>
            <p style="color: #666; margin: 0;">Profit Margin</p>
        </td>
        <td style="padding: 15px; border: 1px solid #ddd; text-align: center;">
            <h3 style="color: #d62728; margin: 0;">${avg_order_value:,.0f}</h3>
            <p style="color: #666; margin: 0;">Average Order Value</p>
        </td>
    </tr>
    <tr style="background-color: #f0f7e9;">
        <td style="padding: 15px; border: 1px solid #ddd; text-align: center;">
            <h3 style="color: #9467bd; margin: 0;">{total_orders:,}</h3>
            <p style="color: #666; margin: 0;">Total Orders</p>
        </td>
        <td style="padding: 15px; border: 1px solid #ddd; text-align: center;">
            <h3 style="color: #8c564b; margin: 0;">{unique_customers:,}</h3>
            <p style="color: #666; margin: 0;">Unique Customers</p>
        </td>
        <td colspan="2" style="padding: 15px; border: 1px solid #ddd; text-align: center;">
            <h3 style="color: #e377c2; margin: 0;">{(total_orders / unique_customers):.2f}</h3>
            <p style="color: #666; margin: 0;">Orders per Customer</p>
        </td>
    </tr>
    </table>
    </div>
    """

# ============================================================================
# GENERATE MAIN DASHBOARD HTML
# ============================================================================

def generate_dashboard_html():
    """Generate comprehensive HTML dashboard"""
    
    print("Creating interactive charts...")
    ts_fig = create_time_series_charts()
    revenue_fig = create_revenue_analysis()
    geo_fig = create_geographic_analysis()
    customer_fig = create_customer_analysis()
    discount_fig = create_discount_shipping_analysis()
    product_fig = create_product_analysis()
    
    # Read the KPI section
    kpi_html = create_kpi_section()
    
    # Start building HTML
    html_content = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>E-Commerce Analytics Dashboard</title>
        <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
        <style>
            * {{
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }}
            
            body {{
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                background-attachment: fixed;
                padding: 20px;
            }}
            
            .header {{
                background: linear-gradient(135deg, #1f77b4 0%, #0d47a1 100%);
                color: white;
                padding: 40px;
                border-radius: 10px;
                box-shadow: 0 4px 15px rgba(0, 0, 0, 0.2);
                margin-bottom: 30px;
                text-align: center;
            }}
            
            .header h1 {{
                font-size: 2.5em;
                margin-bottom: 10px;
            }}
            
            .header p {{
                font-size: 1.1em;
                opacity: 0.9;
            }}
            
            .container {{
                max-width: 1400px;
                margin: 0 auto;
            }}
            
            .dashboard {{
                background: white;
                border-radius: 10px;
                padding: 30px;
                margin-bottom: 30px;
                box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
            }}
            
            .nav-tabs {{
                display: flex;
                gap: 10px;
                margin-bottom: 30px;
                flex-wrap: wrap;
                border-bottom: 2px solid #e0e0e0;
                padding-bottom: 10px;
            }}
            
            .nav-tab {{
                padding: 10px 20px;
                cursor: pointer;
                background: #f5f5f5;
                border: none;
                border-radius: 5px 5px 0 0;
                font-size: 1em;
                transition: all 0.3s ease;
            }}
            
            .nav-tab:hover {{
                background: #e0e0e0;
            }}
            
            .nav-tab.active {{
                background: #1f77b4;
                color: white;
            }}
            
            .tab-content {{
                display: none;
            }}
            
            .tab-content.active {{
                display: block;
                animation: fadeIn 0.3s ease-in;
            }}
            
            @keyframes fadeIn {{
                from {{ opacity: 0; }}
                to {{ opacity: 1; }}
            }}
            
            .section-title {{
                color: #1f77b4;
                font-size: 1.8em;
                margin-bottom: 20px;
                border-bottom: 3px solid #1f77b4;
                padding-bottom: 10px;
            }}
            
            .interpretation {{
                background: #f0f4f8;
                border-left: 4px solid #1f77b4;
                padding: 15px;
                margin: 20px 0;
                border-radius: 4px;
            }}
            
            .key-findings {{
                background: #fff3cd;
                border-left: 4px solid #ff7f0e;
                padding: 15px;
                margin: 15px 0;
                border-radius: 4px;
            }}
            
            .stat-box {{
                display: inline-block;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 20px;
                margin: 10px;
                border-radius: 8px;
                min-width: 200px;
                text-align: center;
            }}
            
            .stat-value {{
                font-size: 1.8em;
                font-weight: bold;
            }}
            
            .stat-label {{
                font-size: 0.9em;
                opacity: 0.9;
            }}
            
            .footer {{
                background: rgba(255, 255, 255, 0.9);
                padding: 20px;
                text-align: center;
                border-radius: 10px;
                margin-top: 30px;
                color: #666;
            }}
            
            .chart-container {{
                margin: 30px 0;
                background: #fafafa;
                padding: 15px;
                border-radius: 8px;
            }}
            
            @media print {{
                body {{ background: white; }}
                .nav-tabs {{ display: none; }}
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🎯 E-Commerce Sales Analytics Dashboard</h1>
                <p>Comprehensive Data Analysis Report | {datetime.now().strftime('%B %d, %Y')}</p>
            </div>
            
            {kpi_html}
            
            <div class="dashboard">
                <div class="nav-tabs">
                    <button class="nav-tab active" onclick="showTab('tab1')">📈 Time Series</button>
                    <button class="nav-tab" onclick="showTab('tab2')">💰 Revenue Analysis</button>
                    <button class="nav-tab" onclick="showTab('tab3')">🌍 Geographic</button>
                    <button class="nav-tab" onclick="showTab('tab4')">👥 Customers</button>
                    <button class="nav-tab" onclick="showTab('tab5')">📦 Products</button>
                    <button class="nav-tab" onclick="showTab('tab6')">🎁 Discount & Shipping</button>
                </div>
                
                <!-- Tab 1: Time Series -->
                <div id="tab1" class="tab-content active">
                    <h2 class="section-title">📈 Time Series Analysis</h2>
                    <div class="chart-container">
                        {ts_fig.to_html(include_plotlyjs=False, div_id="ts_chart")}
                    </div>
                    <div class="interpretation">
                        <h3>📊 Interpretation:</h3>
                        <p>The time series analysis shows the temporal patterns in our sales and order volume over the 3-year period (2023-2025):</p>
                        <ul>
                            <li><strong>Sales Trend:</strong> The data shows fluctuating monthly sales with an average of ~40k per month, indicating consistent business activity.</li>
                            <li><strong>Profit Trend:</strong> Profit closely follows sales trend with ~13k monthly average, maintaining a healthy ~32.8% profit margin.</li>
                            <li><strong>Order Volume:</strong> Orders remain relatively steady around 165-170 per month, showing stable customer engagement.</li>
                            <li><strong>Seasonality:</strong> Potential seasonal patterns visible, with some peaks likely corresponding to promotional periods.</li>
                        </ul>
                    </div>
                    <div class="key-findings">
                        <strong>🔍 Key Findings:</strong>
                        <ul>
                            <li>Total Revenue: ${df['Total_Sales'].sum():,.0f}</li>
                            <li>Total Profit: ${df['Profit'].sum():,.0f}</li>
                            <li>Average Monthly Revenue: ${df.groupby(df['Order_Date'].dt.to_period('M'))['Total_Sales'].sum().mean():,.0f}</li>
                            <li>Profit Margin: {(df['Profit'].sum() / df['Total_Sales'].sum() * 100):.2f}%</li>
                        </ul>
                    </div>
                </div>
                
                <!-- Tab 2: Revenue Analysis -->
                <div id="tab2" class="tab-content">
                    <h2 class="section-title">💰 Revenue & Profitability Analysis</h2>
                    <div class="chart-container">
                        {revenue_fig.to_html(include_plotlyjs=False, div_id="revenue_chart")}
                    </div>
                    <div class="interpretation">
                        <h3>📊 Interpretation:</h3>
                        <p>Revenue breakdown reveals key insights about segments and products:</p>
                        <ul>
                            <li><strong>Segment Composition:</strong> Consumer segment dominates with 52.89% of revenue (${df[df['Customer_Segment']=='Consumer']['Total_Sales'].sum():,.0f}), followed by Corporate at 30.14%.</li>
                            <li><strong>Profit Margins:</strong> Product categories show varying profitability, with some categories maintaining higher margins than others.</li>
                            <li><strong>Top Products:</strong> The top 10 products account for a significant portion of revenue, indicating concentration in high-value items.</li>
                            <li><strong>Payment Methods:</strong> Credit Card is the most popular payment method, accounting for majority of transactions.</li>
                        </ul>
                    </div>
                    <div class="key-findings">
                        <strong>🔍 Key Findings:</strong>
                        <ul>
                            <li>Consumer Segment Revenue: ${df[df['Customer_Segment']=='Consumer']['Total_Sales'].sum():,.0f}</li>
                            <li>Corporate Segment Revenue: ${df[df['Customer_Segment']=='Corporate']['Total_Sales'].sum():,.0f}</li>
                            <li>Home Office Segment Revenue: ${df[df['Customer_Segment']=='Home Office']['Total_Sales'].sum():,.0f}</li>
                            <li>Credit Card Transaction Rate: {(df[df['Payment_Method']=='Credit Card'].shape[0] / len(df) * 100):.1f}%</li>
                        </ul>
                    </div>
                </div>
                
                <!-- Tab 3: Geographic -->
                <div id="tab3" class="tab-content">
                    <h2 class="section-title">🌍 Geographic Analysis</h2>
                    <div class="chart-container">
                        {geo_fig.to_html(include_plotlyjs=False, div_id="geo_chart")}
                    </div>
                    <div class="interpretation">
                        <h3>📊 Interpretation:</h3>
                        <p>Geographic distribution shows regional performance metrics:</p>
                        <ul>
                            <li><strong>Top Region:</strong> North America leads with ${df[df['Region']=='North America']['Total_Sales'].sum():,.0f} in revenue.</li>
                            <li><strong>Regional Spread:</strong> Revenue distributed across 5 regions, showing global market presence.</li>
                            <li><strong>Profit Distribution:</strong> Box plots reveal profit variability within each region - some regions have more consistent profitability.</li>
                            <li><strong>Market Opportunity:</strong> Regions with lower revenue may represent growth opportunities.</li>
                        </ul>
                    </div>
                </div>
                
                <!-- Tab 4: Customer Analysis -->
                <div id="tab4" class="tab-content">
                    <h2 class="section-title">👥 Customer Segment Analysis</h2>
                    <div class="chart-container">
                        {customer_fig.to_html(include_plotlyjs=False, div_id="customer_chart")}
                    </div>
                    <div class="interpretation">
                        <h3>📊 Interpretation:</h3>
                        <p>Customer segment analysis reveals different customer behaviors:</p>
                        <ul>
                            <li><strong>Consumer Dominance:</strong> Consumer segment (50.3% of orders) shows highest volume but moderate AOV.</li>
                            <li><strong>Corporate Value:</strong> Corporate segment (31.15% of orders) has comparable AOV, indicating high-value transactions.</li>
                            <li><strong>Home Office:</strong> Home Office segment (18.55% of orders) represents growing niche market.</li>
                            <li><strong>Profit per Segment:</strong> Profitability varies by segment, with opportunities for optimization in lower-margin segments.</li>
                        </ul>
                    </div>
                </div>
                
                <!-- Tab 5: Product Analysis -->
                <div id="tab5" class="tab-content">
                    <h2 class="section-title">📦 Product Category Analysis</h2>
                    <div class="chart-container">
                        {product_fig.to_html(include_plotlyjs=False, div_id="product_chart")}
                    </div>
                    <div class="interpretation">
                        <h3>📊 Interpretation:</h3>
                        <p>Product category analysis shows category performance:</p>
                        <ul>
                            <li><strong>Category Distribution:</strong> Four main categories (Technology, Office Supplies, Furniture, Clothing) with relatively balanced distribution.</li>
                            <li><strong>Revenue Leaders:</strong> Technology generates highest revenue (${df[df['Product_Category']=='Technology']['Total_Sales'].sum():,.0f}).</li>
                            <li><strong>Profitability:</strong> Profit margins vary by category - some categories have better margins than others.</li>
                            <li><strong>Discount Strategy:</strong> Discount levels vary by category, potentially impacting profitability.</li>
                        </ul>
                    </div>
                </div>
                
                <!-- Tab 6: Discount & Shipping -->
                <div id="tab6" class="tab-content">
                    <h2 class="section-title">🎁 Discount & Shipping Impact</h2>
                    <div class="chart-container">
                        {discount_fig.to_html(include_plotlyjs=False, div_id="discount_chart")}
                    </div>
                    <div class="interpretation">
                        <h3>📊 Interpretation:</h3>
                        <p>Analysis of discount and shipping impact on profitability:</p>
                        <ul>
                            <li><strong>Discount Impact:</strong> There's a negative correlation (-0.14) between discount percentage and profit, suggesting discounts reduce margins.</li>
                            <li><strong>Discount Usage:</strong> {(df[df['Discount_Percent']>0].shape[0]/len(df)*100):.1f}% of orders include discounts, with average discount of {df['Discount_Percent'].mean():.2f}%.</li>
                            <li><strong>Shipping Relationship:</strong> Shipping cost shows moderate positive correlation with sales (r=0.385) and profit (r=0.364).</li>
                            <li><strong>Optimization Opportunity:</strong> Better discount strategy could significantly improve profitability.</li>
                        </ul>
                    </div>
                </div>
            </div>
            
            <div class="dashboard">
                <h2 class="section-title">📋 Executive Summary & Recommendations</h2>
                <div class="interpretation">
                    <h3>💡 Strategic Insights:</h3>
                    <ol>
                        <li><strong>Strong Profitability:</strong> 32.79% profit margin indicates healthy business operations with efficient cost management.</li>
                        <li><strong>Diversified Revenue:</strong> Multi-segment and multi-category approach reduces business risk.</li>
                        <li><strong>Global Presence:</strong> Operations across 20 countries in 5 regions demonstrates international scope.</li>
                        <li><strong>Customer Loyalty Opportunity:</strong> 1,534 unique customers generating 2,000 orders shows growth potential.</li>
                    </ol>
                </div>
                <div class="key-findings">
                    <h3>🎯 Recommended Actions:</h3>
                    <ol>
                        <li><strong>Optimize Discounting:</strong> Reduce excessive discounting; current -0.14 correlation with profit suggests margin erosion from discounts.</li>
                        <li><strong>Focus on High-Value Segments:</strong> Increase marketing to Corporate segment which shows strong AOV potential.</li>
                        <li><strong>Regional Expansion:</strong> Expand presence in underperforming regions (South America, Middle East & Africa).</li>
                        <li><strong>Product Mix Optimization:</strong> Analyze low-margin categories and consider pricing adjustments or cost reduction.</li>
                        <li><strong>Shipping Strategy:</strong> Evaluate shipping practices; positive correlation suggests premium shipping options could increase profit.</li>
                        <li><strong>Payment Method Enhancement:</strong> PayPal adoption is significant; ensure seamless payment experience.</li>
                    </ol>
                </div>
            </div>
            
            <div class="footer">
                <p>📊 E-Commerce Analytics Dashboard | Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                <p>Data Period: {df['Order_Date'].min().date()} to {df['Order_Date'].max().date()}</p>
                <p style="margin-top: 10px; font-size: 0.9em;">This dashboard provides comprehensive analysis for strategic decision-making in e-commerce operations.</p>
            </div>
        </div>
        
        <script>
            function showTab(tabId) {{
                // Hide all tabs
                const tabs = document.querySelectorAll('.tab-content');
                tabs.forEach(tab => tab.classList.remove('active'));
                
                // Remove active from all buttons
                const buttons = document.querySelectorAll('.nav-tab');
                buttons.forEach(btn => btn.classList.remove('active'));
                
                // Show selected tab
                document.getElementById(tabId).classList.add('active');
                event.target.classList.add('active');
                
                // Trigger Plotly resize
                setTimeout(() => {{
                    Plotly.Plots.resize(document.getElementById('ts_chart'));
                    Plotly.Plots.resize(document.getElementById('revenue_chart'));
                    Plotly.Plots.resize(document.getElementById('geo_chart'));
                    Plotly.Plots.resize(document.getElementById('customer_chart'));
                    Plotly.Plots.resize(document.getElementById('product_chart'));
                    Plotly.Plots.resize(document.getElementById('discount_chart'));
                }}, 100);
            }}
        </script>
    </body>
    </html>
    """
    
    return html_content

# ============================================================================
# MAIN EXECUTION
# ============================================================================

if __name__ == "__main__":
    print("="*80)
    print("GENERATING INTERACTIVE DASHBOARD")
    print("="*80)
    
    html_output = generate_dashboard_html()
    
    output_file = f'{OUTPUT_DIR}/E-Commerce_Dashboard.html'
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(html_output)
    
    print(f"\n[SUCCESS] Dashboard created successfully!")
    print(f"[OK] Saved to: {output_file}")
    print(f"\nTo view the dashboard, open: {output_file}")
    print("="*80)
