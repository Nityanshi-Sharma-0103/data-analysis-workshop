"""
==============================================================================
E-COMMERCE DATA ANALYSIS - EXPLORATORY DATA ANALYSIS
==============================================================================
This script performs comprehensive exploratory data analysis on e-commerce data
"""

import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import warnings
warnings.filterwarnings('ignore')

# Configure styles
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")

# ============================================================================
# FILE PATHS AND DATA LOADING
# ============================================================================

DATA_FILE = 'global_ecommerce_sales.csv'
OUTPUT_DIR = 'output_analysis'

# Create output directory
import os
os.makedirs(OUTPUT_DIR, exist_ok=True)

def load_data():
    """Load and preprocess the data"""
    df = pd.read_csv(DATA_FILE)
    
    # Convert Order_Date to datetime
    df['Order_Date'] = pd.to_datetime(df['Order_Date'])
    
    # Extract temporal features
    df['Year'] = df['Order_Date'].dt.year
    df['Month'] = df['Order_Date'].dt.month
    df['Quarter'] = df['Order_Date'].dt.quarter
    df['Day_of_Week'] = df['Order_Date'].dt.day_name()
    df['Week_Number'] = df['Order_Date'].dt.isocalendar().week
    
    # Clean string columns
    for col in ['Customer_Segment', 'Country', 'Region', 'Product_Category', 'Payment_Method']:
        if col in df.columns:
            df[col] = df[col].str.strip()
    
    return df

# ============================================================================
# EXPLORATORY DATA ANALYSIS
# ============================================================================

def perform_eda(df):
    """Perform comprehensive exploratory data analysis"""
    print("\n" + "="*80)
    print("EXPLORATORY DATA ANALYSIS - E-COMMERCE SALES")
    print("="*80)
    
    # Dataset Overview
    print("\n1. DATASET OVERVIEW")
    print("-" * 80)
    print(f"Dataset Shape: {df.shape}")
    print(f"Total Records: {df.shape[0]:,}")
    print(f"Total Features: {df.shape[1]}")
    print(f"\nDate Range: {df['Order_Date'].min().date()} to {df['Order_Date'].max().date()}")
    print(f"Total Days Covered: {(df['Order_Date'].max() - df['Order_Date'].min()).days} days")
    
    # Data Types
    print("\n\n2. DATA TYPES AND INFO")
    print("-" * 80)
    print(df.dtypes)
    
    # Missing Values
    print("\n\n3. MISSING VALUES")
    print("-" * 80)
    missing = df.isnull().sum()
    if missing.sum() == 0:
        print("No missing values detected ✓")
    else:
        print(missing[missing > 0])
    
    # Statistical Summary
    print("\n\n4. STATISTICAL SUMMARY")
    print("-" * 80)
    print(df.describe())
    
    # Categorical Summary
    print("\n\n5. CATEGORICAL FEATURES SUMMARY")
    print("-" * 80)
    for col in ['Customer_Segment', 'Country', 'Region', 'Product_Category', 'Payment_Method']:
        if col in df.columns:
            print(f"\n{col}:")
            print(df[col].value_counts().head(10))
    
    # Key Metrics
    print("\n\n6. KEY E-COMMERCE METRICS")
    print("-" * 80)
    print(f"Total Revenue: ${df['Total_Sales'].sum():,.2f}")
    print(f"Total Profit: ${df['Profit'].sum():,.2f}")
    print(f"Total Shipping Cost: ${df['Shipping_Cost'].sum():,.2f}")
    print(f"Average Order Value: ${df['Total_Sales'].mean():,.2f}")
    print(f"Average Profit Per Order: ${df['Profit'].mean():,.2f}")
    print(f"Profit Margin: {(df['Profit'].sum() / df['Total_Sales'].sum() * 100):.2f}%")
    print(f"Number of Unique Customers: {df['Customer_Name'].nunique():,}")
    print(f"Number of Unique Products: {df['Product_Name'].nunique():,}")
    print(f"Number of Countries: {df['Country'].nunique()}")
    print(f"Average Quantity Per Order: {df['Quantity'].mean():.2f}")
    
    # Discount Analysis
    print("\n\n7. DISCOUNT ANALYSIS")
    print("-" * 80)
    discounted_orders = df[df['Discount_Percent'] > 0].shape[0]
    print(f"Total Orders with Discount: {discounted_orders:,} ({discounted_orders/len(df)*100:.2f}%)")
    print(f"Average Discount: {df['Discount_Percent'].mean():.2f}%")
    print(f"Max Discount: {df['Discount_Percent'].max():.2f}%")
    
    # Outliers Detection
    print("\n\n8. OUTLIERS DETECTION (Using IQR Method)")
    print("-" * 80)
    numeric_cols = ['Quantity', 'Unit_Price', 'Total_Sales', 'Profit', 'Shipping_Cost']
    for col in numeric_cols:
        Q1 = df[col].quantile(0.25)
        Q3 = df[col].quantile(0.75)
        IQR = Q3 - Q1
        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR
        outliers = df[(df[col] < lower_bound) | (df[col] > upper_bound)].shape[0]
        print(f"{col}: {outliers} outliers detected ({outliers/len(df)*100:.2f}%)")
    
    return df

# ============================================================================
# DATA DISTRIBUTION ANALYSIS
# ============================================================================

def analyze_distribution(df):
    """Analyze data distribution"""
    print("\n" + "="*80)
    print("DATA DISTRIBUTION ANALYSIS")
    print("="*80)
    
    numeric_cols = ['Quantity', 'Unit_Price', 'Total_Sales', 'Profit', 'Shipping_Cost']
    
    for col in numeric_cols:
        print(f"\n{col}:")
        print(f"  Skewness: {df[col].skew():.4f}")
        print(f"  Kurtosis: {df[col].kurtosis():.4f}")
        print(f"  Coefficient of Variation: {(df[col].std() / df[col].mean() * 100):.2f}%")

# ============================================================================
# SAVE ANALYSIS RESULTS
# ============================================================================

def save_eda_results(df):
    """Save EDA results to file"""
    with open(f'{OUTPUT_DIR}/EDA_Report.txt', 'w') as f:
        f.write("="*80 + "\n")
        f.write("EXPLORATORY DATA ANALYSIS REPORT\n")
        f.write("="*80 + "\n\n")
        
        f.write("Dataset Overview:\n")
        f.write(f"Shape: {df.shape}\n")
        f.write(f"Date Range: {df['Order_Date'].min().date()} to {df['Order_Date'].max().date()}\n\n")
        
        f.write("Key Metrics:\n")
        f.write(f"Total Revenue: ${df['Total_Sales'].sum():,.2f}\n")
        f.write(f"Total Profit: ${df['Profit'].sum():,.2f}\n")
        f.write(f"Average Order Value: ${df['Total_Sales'].mean():,.2f}\n")
        f.write(f"Profit Margin: {(df['Profit'].sum() / df['Total_Sales'].sum() * 100):.2f}%\n")

# ============================================================================
# MAIN EXECUTION
# ============================================================================

if __name__ == "__main__":
    # Load data
    df = load_data()
    
    # Perform EDA
    perform_eda(df)
    analyze_distribution(df)
    save_eda_results(df)
    
    # Save processed data for next scripts
    df.to_csv(f'{OUTPUT_DIR}/processed_data.csv', index=False)
    print(f"\n✓ Data saved to {OUTPUT_DIR}/processed_data.csv")
    print("\nEDA Phase Complete! Move to next analysis script.")
