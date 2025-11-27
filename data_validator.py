"""
Data Validation Pipeline for E-commerce Analytics
Validates data quality, detects nulls, duplicates, and other issues
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional
from datetime import datetime
import logging
from dataclasses import dataclass

@dataclass
class ValidationResult:
    """Result of data validation"""
    is_valid: bool
    issues_found: List[str]
    quality_score: float  # 0-100
    details: Dict

class DataValidator:
    """Validates e-commerce data quality"""
    
    def __init__(self):
        self.validation_rules = {
            'revenue': {'min': 0, 'max': 1000000, 'required': True},
            'orders': {'min': 0, 'max': 50000, 'required': True},
            'conversion_rate': {'min': 0, 'max': 100, 'required': True},
            'avg_order_value': {'min': 0, 'max': 10000, 'required': True},
            'traffic': {'min': 0, 'max': 1000000, 'required': True},
            'bounce_rate': {'min': 0, 'max': 100, 'required': False},
            'cart_abandonment_rate': {'min': 0, 'max': 100, 'required': False},
            'customer_acquisition_cost': {'min': 0, 'max': 1000, 'required': False},
            'return_rate': {'min': 0, 'max': 100, 'required': False},
            'mobile_traffic_percent': {'min': 0, 'max': 100, 'required': False},
        }
        
    def validate_dataframe(self, df: pd.DataFrame) -> ValidationResult:
        """Validate a dataframe of e-commerce data"""
        issues = []
        total_issues = 0
        total_checks = 0
        
        # Check for missing data
        missing_issues = self._check_missing_data(df)
        issues.extend(missing_issues)
        total_issues += len(missing_issues)
        total_checks += len(df.columns)
        
        # Check for duplicates
        duplicate_issues = self._check_duplicates(df)
        issues.extend(duplicate_issues)
        total_issues += len(duplicate_issues)
        total_checks += 1
        
        # Check data ranges
        range_issues = self._check_data_ranges(df)
        issues.extend(range_issues)
        total_issues += len(range_issues)
        total_checks += len(self.validation_rules)
        
        # Check business logic consistency
        logic_issues = self._check_business_logic(df)
        issues.extend(logic_issues)
        total_issues += len(logic_issues)
        total_checks += 5  # 5 business logic checks
        
        # Calculate quality score
        if total_checks > 0:
            quality_score = max(0, 100 - (total_issues / total_checks) * 100)
        else:
            quality_score = 100
            
        is_valid = len(issues) == 0
        
        return ValidationResult(
            is_valid=is_valid,
            issues_found=issues,
            quality_score=quality_score,
            details={
                'total_issues': total_issues,
                'total_checks': total_checks,
                'data_shape': df.shape,
                'columns_checked': list(df.columns)
            }
        )
    
    def validate_single_record(self, record: Dict) -> ValidationResult:
        """Validate a single data record"""
        # Convert to dataframe for validation
        df = pd.DataFrame([record])
        return self.validate_dataframe(df)
    
    def _check_missing_data(self, df: pd.DataFrame) -> List[str]:
        """Check for missing/null data"""
        issues = []
        
        for column in df.columns:
            if column in self.validation_rules:
                rule = self.validation_rules[column]
                null_count = df[column].isnull().sum()
                
                if rule['required'] and null_count > 0:
                    issues.append(f"Required field '{column}' has {null_count} null values ({null_count/len(df)*100:.1f}%)")
                elif null_count > len(df) * 0.1:  # More than 10% nulls
                    issues.append(f"Field '{column}' has excessive null values: {null_count}/{len(df)} ({null_count/len(df)*100:.1f}%)")
                    
        return issues
    
    def _check_duplicates(self, df: pd.DataFrame) -> List[str]:
        """Check for duplicate records"""
        issues = []
        
        # Check for exact duplicates
        duplicates = df.duplicated().sum()
        if duplicates > 0:
            issues.append(f"Found {duplicates} exact duplicate records ({duplicates/len(df)*100:.1f}%)")
        
        # Check for duplicates based on key fields (excluding timestamp)
        key_columns = [col for col in df.columns if col not in ['timestamp', 'session_id']]
        if key_columns:
            # Create a subset for duplicate checking
            subset_df = df[key_columns].copy()
            
            # Handle null values for duplicate checking
            subset_df = subset_df.fillna('NULL')
            
            duplicate_subset = subset_df.duplicated().sum()
            if duplicate_subset > 0:
                issues.append(f"Found {duplicate_subset} records with duplicate key metrics ({duplicate_subset/len(df)*100:.1f}%)")
                
        return issues
    
    def _check_data_ranges(self, df: pd.DataFrame) -> List[str]:
        """Check if values are within expected ranges"""
        issues = []
        
        for column, rules in self.validation_rules.items():
            if column in df.columns:
                series = df[column].dropna()
                if len(series) == 0:
                    continue
                    
                min_val = series.min()
                max_val = series.max()
                
                if 'min' in rules and min_val < rules['min']:
                    issues.append(f"Field '{column}' has values below minimum: {min_val} < {rules['min']}")
                    
                if 'max' in rules and max_val > rules['max']:
                    issues.append(f"Field '{column}' has values above maximum: {max_val} > {rules['max']}")
                    
        return issues
    
    def _check_business_logic(self, df: pd.DataFrame) -> List[str]:
        """Check business logic consistency"""
        issues = []
        
        # Check if conversion rate is consistent with orders and traffic
        if all(col in df.columns for col in ['conversion_rate', 'orders', 'traffic']):
            for idx, row in df.iterrows():
                if pd.notna(row['conversion_rate']) and pd.notna(row['orders']) and pd.notna(row['traffic']) and row['traffic'] > 0:
                    calculated_cr = (row['orders'] / row['traffic']) * 100
                    if abs(calculated_cr - row['conversion_rate']) > 1:  # Allow 1% difference
                        issues.append(f"Row {idx}: Conversion rate inconsistent with orders/traffic")
        
        # Check if AOV is consistent with revenue and orders
        if all(col in df.columns for col in ['avg_order_value', 'revenue', 'orders']):
            for idx, row in df.iterrows():
                if pd.notna(row['avg_order_value']) and pd.notna(row['revenue']) and pd.notna(row['orders']) and row['orders'] > 0:
                    calculated_aov = row['revenue'] / row['orders']
                    if abs(calculated_aov - row['avg_order_value']) > row['avg_order_value'] * 0.1:  # Allow 10% difference
                        issues.append(f"Row {idx}: AOV inconsistent with revenue/orders")
        
        # Check if percentages are between 0 and 100
        percentage_fields = ['conversion_rate', 'bounce_rate', 'cart_abandonment_rate', 'return_rate', 'mobile_traffic_percent']
        for field in percentage_fields:
            if field in df.columns:
                invalid_percentages = df[(df[field] < 0) | (df[field] > 100)].shape[0]
                if invalid_percentages > 0:
                    issues.append(f"Field '{field}' has {invalid_percentages} values outside 0-100% range")
        
        # Check for negative values where they shouldn't exist
        non_negative_fields = ['revenue', 'orders', 'traffic', 'avg_order_value', 'customer_acquisition_cost']
        for field in non_negative_fields:
            if field in df.columns:
                negative_values = (df[field] < 0).sum()
                if negative_values > 0:
                    issues.append(f"Field '{field}' has {negative_values} negative values")
        
        return issues
    
    def get_data_quality_summary(self, df: pd.DataFrame) -> Dict:
        """Get a comprehensive data quality summary"""
        result = self.validate_dataframe(df)
        
        summary = {
            'overall_quality_score': result.quality_score,
            'is_valid': result.is_valid,
            'total_records': len(df),
            'issues': result.issues_found,
            'column_stats': {}
        }
        
        for column in df.columns:
            if df[column].dtype in ['float64', 'int64', 'int32', 'float32']:
                summary['column_stats'][column] = {
                    'null_count': int(df[column].isnull().sum()),
                    'null_percentage': float(df[column].isnull().sum() / len(df) * 100),
                    'min_value': float(df[column].min()) if df[column].notna().any() else None,
                    'max_value': float(df[column].max()) if df[column].notna().any() else None,
                    'unique_values': int(df[column].nunique())
                }
        
        return summary