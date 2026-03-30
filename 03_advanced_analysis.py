"""
==============================================================================
E-COMMERCE DATA ANALYSIS - UNIVARIATE, BIVARIATE, MULTIVARIATE & STATISTICAL ANALYSIS
==============================================================================
"""

import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from scipy import stats
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans
import warnings
warnings.filterwarnings('ignore')

# Configuration
OUTPUT_DIR = 'output_analysis'
import os
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ============================================================================
# LOAD DATA
# ============================================================================

def load_processed_data():
    """Load processed data"""
    df = pd.read_csv(f'{OUTPUT_DIR}/processed_data.csv')
    df['Order_Date'] = pd.to_datetime(df['Order_Date'])
    return df

# ============================================================================
# UNIVARIATE ANALYSIS
# ============================================================================

def univariate_analysis(df):
    """
    Univariate Analysis - Analyzing single variables
    """
    print("\n" + "="*80)
    print("UNIVARIATE ANALYSIS - Single Variable Analysis")
    print("="*80)
    
    numeric_cols = ['Quantity', 'Unit_Price', 'Total_Sales', 'Discount_Percent', 
                   'Shipping_Cost', 'Profit']
    
    # Statistics for each numeric column
    stats_summary = pd.DataFrame({
        'Variable': numeric_cols,
        'Mean': [df[col].mean() for col in numeric_cols],
        'Median': [df[col].median() for col in numeric_cols],
        'Std Dev': [df[col].std() for col in numeric_cols],
        'Min': [df[col].min() for col in numeric_cols],
        'Max': [df[col].max() for col in numeric_cols],
        'Q1': [df[col].quantile(0.25) for col in numeric_cols],
        'Q3': [df[col].quantile(0.75) for col in numeric_cols],
        'Skewness': [df[col].skew() for col in numeric_cols],
        'Kurtosis': [df[col].kurtosis() for col in numeric_cols]
    })
    
    print("\nUnivariate Statistics Summary:")
    print(stats_summary.to_string())
    
    # Save to CSV
    stats_summary.to_csv(f'{OUTPUT_DIR}/univariate_statistics.csv', index=False)
    
    # Create visualizations for each variable
    fig_uni = make_subplots(rows=2, cols=3, subplot_titles=numeric_cols)
    
    for idx, col in enumerate(numeric_cols):
        row = idx // 3 + 1
        col_pos = idx % 3 + 1
        
        fig_uni.add_trace(
            go.Histogram(x=df[col], nbinsx=50, name=col,
                        marker=dict(color=f'rgba({(idx+1)*40}, {(idx+1)*30}, {(idx+1)*50}, 0.7)')),
            row=row, col=col_pos
        )
    
    fig_uni.update_layout(
        title_text="Univariate Analysis - Distribution of Key Variables",
        height=800,
        showlegend=False
    )
    fig_uni.write_html(f'{OUTPUT_DIR}/05_univariate_analysis.html')
    print("\n✓ Univariate analysis saved to 05_univariate_analysis.html")
    
    return stats_summary

# ============================================================================
# BIVARIATE ANALYSIS
# ============================================================================

def bivariate_analysis(df):
    """
    Bivariate Analysis - Analyzing relationship between two variables
    """
    print("\n" + "="*80)
    print("BIVARIATE ANALYSIS - Two Variable Relationship Analysis")
    print("="*80)
    
    # Correlation Analysis
    numeric_cols = ['Quantity', 'Unit_Price', 'Total_Sales', 'Discount_Percent',
                   'Shipping_Cost', 'Profit']
    
    # Calculate key correlations with Profit
    correlations_with_profit = df[numeric_cols].corr()['Profit'].sort_values(ascending=False)
    print("\nCorrelation with Profit:")
    print(correlations_with_profit)
    
    # T-tests for group differences
    print("\n\nBivariate T-Test Analysis:")
    print("-" * 80)
    
    # Test: Revenue difference between customer segments
    corporate_sales = df[df['Customer_Segment'] == 'Corporate']['Total_Sales']
    consumer_sales = df[df['Customer_Segment'] == 'Consumer']['Total_Sales']
    
    t_stat, p_val = stats.ttest_ind(corporate_sales, consumer_sales)
    print(f"\nCorporate vs Consumer Sales Revenue:")
    print(f"  t-statistic: {t_stat:.4f}")
    print(f"  p-value: {p_val:.6f}")
    print(f"  Significant Difference: {'Yes' if p_val < 0.05 else 'No'}")
    print(f"  Corporate Mean: ${corporate_sales.mean():,.2f}")
    print(f"  Consumer Mean: ${consumer_sales.mean():,.2f}")
    
    # Multi-group comparison (ANOVA)
    print(f"\n\nANOVA - Revenue across Product Categories:")
    print("-" * 80)
    groups = [df[df['Product_Category'] == cat]['Total_Sales'].values 
              for cat in df['Product_Category'].unique()]
    f_stat, p_val_anova = stats.f_oneway(*groups)
    print(f"  F-statistic: {f_stat:.4f}")
    print(f"  p-value: {p_val_anova:.6f}")
    print(f"  Significant Difference: {'Yes' if p_val_anova < 0.05 else 'No'}")
    
    # Create bivariate visualizations
    fig_biv = make_subplots(
        rows=2, cols=2,
        subplot_titles=[
            'Profit by Payment Method',
            'Average Order Value by Segment',
            'Shipping Cost vs Total Sales',
            'Discount Impact on Profit'
        ]
    )
    
    # Profit by Payment Method (Box plot)
    for method in df['Payment_Method'].unique():
        fig_biv.add_trace(
            go.Box(y=df[df['Payment_Method']==method]['Profit'], 
                   name=method, boxmean='sd'),
            row=1, col=1
        )
    
    # AOV by Segment (Bar)
    seg_aov = df.groupby('Customer_Segment')['Total_Sales'].mean()
    fig_biv.add_trace(
        go.Bar(x=seg_aov.index, y=seg_aov.values, name='AOV'),
        row=1, col=2
    )
    
    # Shipping Cost vs Sales (Scatter)
    fig_biv.add_trace(
        go.Scatter(x=df['Shipping_Cost'], y=df['Total_Sales'], mode='markers',
                  marker=dict(size=5, opacity=0.5, color=df['Profit']),
                  name='Orders'),
        row=2, col=1
    )
    
    # Discount Impact (Scatter)
    fig_biv.add_trace(
        go.Scatter(x=df['Discount_Percent'], y=df['Profit'], mode='markers',
                  marker=dict(size=5, opacity=0.5, color=df['Total_Sales']),
                  name='Orders'),
        row=2, col=2
    )
    
    fig_biv.update_layout(
        title_text="Bivariate Analysis - Two Variable Relationships",
        height=900,
        showlegend=False
    )
    fig_biv.write_html(f'{OUTPUT_DIR}/06_bivariate_analysis.html')
    print("\n✓ Bivariate analysis saved to 06_bivariate_analysis.html")

# ============================================================================
# MULTIVARIATE ANALYSIS
# ============================================================================

def multivariate_analysis(df):
    """
    Multivariate Analysis - Analyzing multiple variables simultaneously
    Includes: PCA, Clustering, Feature interactions
    """
    print("\n" + "="*80)
    print("MULTIVARIATE ANALYSIS - Multiple Variable Analysis")
    print("="*80)
    
    # Prepare data for PCA
    numeric_cols = ['Quantity', 'Unit_Price', 'Total_Sales', 'Discount_Percent',
                   'Shipping_Cost', 'Profit']
    
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(df[numeric_cols])
    
    # Apply PCA
    pca = PCA()
    X_pca = pca.fit_transform(X_scaled)
    
    # Explained variance
    print("\nPCA - Explained Variance Ratio:")
    cumsum_var = np.cumsum(pca.explained_variance_ratio_)
    for i, (var, cum_var) in enumerate(zip(pca.explained_variance_ratio_, cumsum_var)):
        print(f"  PC{i+1}: {var*100:.2f}% (Cumulative: {cum_var*100:.2f}%)")
    
    # Create PCA visualization
    fig_pca = go.Figure()
    
    # 2D PCA plot
    fig_pca.add_trace(go.Scatter(
        x=X_pca[:, 0], y=X_pca[:, 1],
        mode='markers',
        marker=dict(
            size=8,
            color=df['Profit'],
            colorscale='Viridis',
            showscale=True,
            colorbar=dict(title="Profit")
        ),
        text=[f"Profit: ${p:,.0f}" for p in df['Profit']],
        hoverinfo='text',
        name='Orders'
    ))
    
    fig_pca.update_layout(
        title='PCA - Dimensionality Reduction (2D Projection)',
        xaxis_title=f'PC1 ({pca.explained_variance_ratio_[0]*100:.2f}%)',
        yaxis_title=f'PC2 ({pca.explained_variance_ratio_[1]*100:.2f}%)',
        height=700,
        hovermode='closest'
    )
    fig_pca.write_html(f'{OUTPUT_DIR}/07a_multivariate_pca.html')
    print("\n✓ PCA analysis saved to 07a_multivariate_pca.html")
    
    # K-Means Clustering
    kmeans = KMeans(n_clusters=4, random_state=42, n_init=10)
    df['Cluster'] = kmeans.fit_predict(X_scaled)
    
    print("\n\nK-Means Clustering Results (k=4):")
    print("-" * 80)
    cluster_stats = df.groupby('Cluster').agg({
        'Total_Sales': ['sum', 'mean', 'count'],
        'Profit': ['sum', 'mean'],
        'Quantity': 'mean',
        'Discount_Percent': 'mean'
    })
    print(cluster_stats)
    
    # Cluster visualization
    fig_cluster = go.Figure()
    
    for cluster in sorted(df['Cluster'].unique()):
        cluster_data = df[df['Cluster'] == cluster]
        fig_cluster.add_trace(go.Scatter3d(
            x=cluster_data['Total_Sales'],
            y=cluster_data['Profit'],
            z=cluster_data['Quantity'],
            mode='markers',
            marker=dict(size=5, opacity=0.7),
            name=f'Cluster {cluster}',
            text=cluster_data['Customer_Segment']
        ))
    
    fig_cluster.update_layout(
        title='K-Means Clustering - 3D View (Sales vs Profit vs Quantity)',
        scene=dict(
            xaxis_title='Total Sales ($)',
            yaxis_title='Profit ($)',
            zaxis_title='Quantity'
        ),
        height=700
    )
    fig_cluster.write_html(f'{OUTPUT_DIR}/07b_multivariate_clustering.html')
    print("\n✓ Clustering analysis saved to 07b_multivariate_clustering.html")
    
    # Save cluster assignments
    df.to_csv(f'{OUTPUT_DIR}/clustered_data.csv', index=False)

# ============================================================================
# STATISTICAL ANALYSIS
# ============================================================================

def statistical_analysis(df):
    """
    Perform comprehensive statistical tests and comparisons
    """
    print("\n" + "="*80)
    print("STATISTICAL ANALYSIS - Comprehensive Tests")
    print("="*80)
    
    results = []
    
    # 1. Normality Tests
    print("\n1. NORMALITY TESTS (Shapiro-Wilk Test):")
    print("-" * 80)
    numeric_cols = ['Quantity', 'Unit_Price', 'Total_Sales', 'Profit']
    for col in numeric_cols:
        stat, p_val = stats.shapiro(df[col].sample(min(5000, len(df))))
        is_normal = "Yes" if p_val > 0.05 else "No"
        print(f"{col}: p-value = {p_val:.6f} (Normal: {is_normal})")
        results.append({'Test': f'{col} - Normality', 'Statistic': stat, 'P-Value': p_val})
    
    # 2. Variance Homogeneity (Levene's Test)
    print("\n2. VARIANCE HOMOGENEITY TEST (Levene's Test):")
    print("-" * 80)
    groups = [df[df['Customer_Segment']==seg]['Total_Sales'].values 
              for seg in df['Customer_Segment'].unique()]
    stat, p_val = stats.levene(*groups)
    is_equal = "Yes" if p_val > 0.05 else "No"
    print(f"Segment Variance Equality: p-value = {p_val:.6f} (Equal Variance: {is_equal})")
    results.append({'Test': 'Segment Revenue - Variance Equality', 'Statistic': stat, 'P-Value': p_val})
    
    # 3. ANOVA Tests
    print("\n3. ANOVA - ANALYSIS OF VARIANCE:")
    print("-" * 80)
    
    # ANOVA across segments
    seg_groups = [df[df['Customer_Segment']==seg]['Total_Sales'].values 
                  for seg in df['Customer_Segment'].unique()]
    f_stat, p_val_seg = stats.f_oneway(*seg_groups)
    print(f"Revenue across Segments: F={f_stat:.4f}, p-value={p_val_seg:.6f}")
    results.append({'Test': 'Revenue - Segment ANOVA', 'Statistic': f_stat, 'P-Value': p_val_seg})
    
    # ANOVA across regions
    reg_groups = [df[df['Region']==reg]['Total_Sales'].values 
                  for reg in df['Region'].unique()]
    f_stat_reg, p_val_reg = stats.f_oneway(*reg_groups)
    print(f"Revenue across Regions: F={f_stat_reg:.4f}, p-value={p_val_reg:.6f}")
    results.append({'Test': 'Revenue - Region ANOVA', 'Statistic': f_stat_reg, 'P-Value': p_val_reg})
    
    # 4. Correlation Significance Tests
    print("\n4. CORRELATION SIGNIFICANCE TESTS:")
    print("-" * 80)
    pairs = [('Total_Sales', 'Profit'), ('Unit_Price', 'Quantity'), 
             ('Discount_Percent', 'Profit'), ('Shipping_Cost', 'Profit')]
    for var1, var2 in pairs:
        corr_coef, p_val_corr = stats.pearsonr(df[var1], df[var2])
        print(f"{var1} vs {var2}: r={corr_coef:.4f}, p-value={p_val_corr:.6f}")
        results.append({'Test': f'{var1} vs {var2} - Correlation', 'Statistic': corr_coef, 'P-Value': p_val_corr})
    
    # Save results
    results_df = pd.DataFrame(results)
    results_df.to_csv(f'{OUTPUT_DIR}/statistical_test_results.csv', index=False)
    print("\n✓ Statistical results saved to statistical_test_results.csv")

# ============================================================================
# MAIN EXECUTION
# ============================================================================

if __name__ == "__main__":
    df = load_processed_data()
    
    univariate_analysis(df)
    bivariate_analysis(df)
    multivariate_analysis(df)
    statistical_analysis(df)
    
    print("\n" + "="*80)
    print("✓ All Univariate, Bivariate, Multivariate & Statistical Analysis Complete!")
    print("="*80)
