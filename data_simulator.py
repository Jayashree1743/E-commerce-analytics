"""
Data Simulation Engine for E-commerce Analytics
Generates realistic real-time e-commerce data with intentional data quality issues
"""

import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import json

class EcommerceDataSimulator:
    """Simulates real-time e-commerce data with configurable data quality issues"""
    
    def __init__(self):
        self.base_time = datetime.now()
        self.data_quality_issues = {
            'null_probability': 0.05,      # 5% null values
            'duplicate_probability': 0.02,  # 2% duplicates
            'outlier_probability': 0.01,    # 1% outliers
        }
        
        # Base metrics with realistic ranges
        self.base_metrics = {
            'revenue': 100000,              # $100k base daily revenue
            'orders': 1200,                 # 1200 orders
            'conversion_rate': 2.5,         # 2.5% conversion rate
            'avg_order_value': 83.33,       # $83.33 AOV
            'traffic': 48000,               # 48k visitors
            'bounce_rate': 35.0,            # 35% bounce rate
            'cart_abandonment_rate': 68.0,  # 68% abandonment
            'customer_acquisition_cost': 25.0,  # $25 CAC
            'return_rate': 8.5,             # 8.5% return rate
            'mobile_traffic_percent': 65.0, # 65% mobile
        }
        
        # Historical data for trend analysis
        self.historical_data = []
        
    def generate_kpi_data(self, timestamp: Optional[datetime] = None) -> Dict:
        """Generate a single timestamp's worth of KPI data"""
        if timestamp is None:
            timestamp = datetime.now()
            
        # Add some time-based trends and seasonality
        hour_factor = 1 + 0.3 * np.sin(2 * np.pi * timestamp.hour / 24)
        day_of_week_factor = 1 + 0.2 * np.sin(2 * np.pi * timestamp.weekday() / 7)
        
        # Generate base values with trends
        kpis = {}
        for metric, base_value in self.base_metrics.items():
            # Add random variation and trends
            variation = np.random.normal(0, 0.1)  # 10% random variation
            trend_factor = np.random.normal(1, 0.02)  # Slight overall trend
            
            value = base_value * hour_factor * day_of_week_factor * (1 + variation) * trend_factor
            
            # Apply data quality issues
            if np.random.random() < self.data_quality_issues['null_probability']:
                value = None
            elif np.random.random() < self.data_quality_issues['outlier_probability']:
                value *= np.random.choice([0.1, 10])  # Extreme outliers
            
            kpis[metric] = value
            
        # Ensure some consistency between related metrics
        if kpis['traffic'] and kpis['orders']:
            kpis['conversion_rate'] = (kpis['orders'] / kpis['traffic']) * 100
            kpis['avg_order_value'] = kpis['revenue'] / kpis['orders'] if kpis['orders'] != 0 else 0
        
        kpis['timestamp'] = timestamp
        kpis['session_id'] = f"session_{timestamp.strftime('%Y%m%d_%H%M%S')}_{random.randint(1000, 9999)}"
        
        return kpis
    
    def generate_batch_data(self, hours: int = 24, interval_minutes: int = 15) -> pd.DataFrame:
        """Generate a batch of historical data"""
        data = []
        current_time = self.base_time - timedelta(hours=hours)
        
        for _ in range(int(hours * 60 / interval_minutes)):
            kpi_data = self.generate_kpi_data(current_time)
            data.append(kpi_data)
            current_time += timedelta(minutes=interval_minutes)
            
        self.historical_data = data
        return pd.DataFrame(data)
    
    def inject_duplicates(self, df: pd.DataFrame, duplicate_count: int = 5) -> pd.DataFrame:
        """Inject duplicate rows for testing duplicate detection"""
        if df.empty:
            return df
            
        for _ in range(duplicate_count):
            if len(df) > 0:
                duplicate_row = df.sample(1).iloc[0].copy()
                # Slightly modify the timestamp to make it a realistic duplicate scenario
                duplicate_row['timestamp'] = duplicate_row['timestamp'] + timedelta(seconds=np.random.randint(1, 300))
                df = pd.concat([df, duplicate_row.to_frame().T], ignore_index=True)
                
        return df
    
    def get_current_metrics(self) -> Dict:
        """Get current real-time metrics"""
        return self.generate_kpi_data()
    
    def get_historical_summary(self) -> Dict:
        """Get summary statistics from historical data"""
        if not self.historical_data:
            return {}
            
        df = pd.DataFrame(self.historical_data)
        summary = {}
        
        for column in df.columns:
            if column not in ['timestamp', 'session_id'] and df[column].dtype in ['float64', 'int64']:
                summary[column] = {
                    'mean': float(df[column].mean()) if df[column].notna().any() else 0,
                    'std': float(df[column].std()) if df[column].notna().any() else 0,
                    'min': float(df[column].min()) if df[column].notna().any() else 0,
                    'max': float(df[column].max()) if df[column].notna().any() else 0,
                    'null_count': int(df[column].isnull().sum()),
                    'outlier_count': self._count_outliers(df[column])
                }
                
        return summary
    
    def _count_outliers(self, series: pd.Series) -> int:
        """Count outliers using IQR method"""
        if series.empty or series.isna().all():
            return 0
            
        clean_series = series.dropna()
        if len(clean_series) < 4:
            return 0
            
        Q1 = clean_series.quantile(0.25)
        Q3 = clean_series.quantile(0.75)
        IQR = Q3 - Q1
        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR
        
        outliers = clean_series[(clean_series < lower_bound) | (clean_series > upper_bound)]
        return len(outliers)