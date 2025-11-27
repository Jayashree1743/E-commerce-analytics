"""
Anomaly Detection System for E-commerce Analytics
Detects anomalies in KPIs using statistical methods and machine learning
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional, Any
from datetime import datetime, timedelta
from dataclasses import dataclass
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
import warnings
warnings.filterwarnings('ignore')

@dataclass
class AnomalyAlert:
    """Anomaly alert with details"""
    metric: str
    timestamp: datetime
    value: float
    anomaly_score: float
    severity: str  # CRITICAL, HIGH, MEDIUM, LOW
    description: str
    expected_range: Tuple[float, float]
    confidence: float

class AnomalyDetector:
    """Multi-method anomaly detection system for e-commerce KPIs"""
    
    def __init__(self):
        self.detection_methods = [
            'statistical_outliers',
            'isolation_forest',
            'z_score',
            'interquartile_range',
            'trend_deviation'
        ]
        
        # Store historical baselines
        self.baselines = {}
        self.scalers = {}
        
        # Anomaly thresholds
        self.severity_thresholds = {
            'CRITICAL': 0.95,  # Top 5% of anomaly scores
            'HIGH': 0.85,      # Top 15% of anomaly scores
            'MEDIUM': 0.70,    # Top 30% of anomaly scores
            'LOW': 0.50        # Top 50% of anomaly scores
        }
        
    def detect_anomalies(self, data: pd.DataFrame, 
                        historical_data: Optional[pd.DataFrame] = None) -> Dict[str, List[AnomalyAlert]]:
        """Detect anomalies in all metrics using multiple methods"""
        
        anomalies = {}
        
        # Detect anomalies for each numeric column
        for column in data.columns:
            if column not in ['timestamp', 'session_id'] and data[column].dtype in ['float64', 'int64']:
                column_anomalies = self._detect_column_anomalies(column, data, historical_data)
                if column_anomalies:
                    anomalies[column] = column_anomalies
        
        return anomalies
    
    def _detect_column_anomalies(self, column: str, data: pd.DataFrame, 
                               historical_data: Optional[pd.DataFrame]) -> List[AnomalyAlert]:
        """Detect anomalies for a specific column using multiple methods"""
        
        series = data[column].dropna()
        anomalies = []
        
        if len(series) < 10:  # Need sufficient data
            return anomalies
        
        # Method 1: Statistical Outliers (Z-score)
        z_score_anomalies = self._detect_z_score_anomalies(column, series, data)
        anomalies.extend(z_score_anomalies)
        
        # Method 2: Interquartile Range
        iqr_anomalies = self._detect_iqr_anomalies(column, series, data)
        anomalies.extend(iqr_anomalies)
        
        # Method 3: Isolation Forest
        isolation_anomalies = self._detect_isolation_forest_anomalies(column, series, data)
        anomalies.extend(isolation_anomalies)
        
        # Method 4: Trend Deviation
        trend_anomalies = self._detect_trend_anomalies(column, series, data, historical_data)
        anomalies.extend(trend_anomalies)
        
        # Remove duplicates and merge similar anomalies
        merged_anomalies = self._merge_similar_anomalies(anomalies)
        
        return merged_anomalies
    
    def _detect_z_score_anomalies(self, column: str, series: pd.Series, data: pd.DataFrame) -> List[AnomalyAlert]:
        """Detect anomalies using Z-score method"""
        anomalies = []
        
        mean_val = series.mean()
        std_val = series.std()
        
        if std_val == 0:
            return anomalies
        
        # Calculate Z-scores
        z_scores = (series - mean_val) / std_val
        
        # Flag values with |z-score| > 3 as anomalies
        for idx, (idx_val, z_score) in enumerate(zip(series.index, z_scores)):
            if abs(z_score) > 3:
                anomaly_score = min(1.0, abs(z_score) / 5.0)  # Normalize to 0-1
                severity = self._get_severity(anomaly_score)
                
                # Find the original timestamp
                original_idx = data.index[data.index == idx_val][0]
                timestamp = data.loc[original_idx, 'timestamp'] if 'timestamp' in data.columns else datetime.now()
                
                anomaly = AnomalyAlert(
                    metric=column,
                    timestamp=timestamp,
                    value=series.loc[idx_val],
                    anomaly_score=anomaly_score,
                    severity=severity,
                    description=f"Z-score anomaly detected: {z_score:.2f} std deviations from mean",
                    expected_range=(mean_val - 3*std_val, mean_val + 3*std_val),
                    confidence=min(0.9, anomaly_score)
                )
                anomalies.append(anomaly)
        
        return anomalies
    
    def _detect_iqr_anomalies(self, column: str, series: pd.Series, data: pd.DataFrame) -> List[AnomalyAlert]:
        """Detect anomalies using Interquartile Range method"""
        anomalies = []
        
        q1 = series.quantile(0.25)
        q3 = series.quantile(0.75)
        iqr = q3 - q1
        
        lower_bound = q1 - 1.5 * iqr
        upper_bound = q3 + 1.5 * iqr
        
        # Find outliers
        outliers = series[(series < lower_bound) | (series > upper_bound)]
        
        for idx, value in outliers.items():
            # Calculate anomaly score based on distance from bounds
            if value < lower_bound:
                distance = lower_bound - value
                anomaly_score = min(1.0, distance / (iqr * 2))
            else:
                distance = value - upper_bound
                anomaly_score = min(1.0, distance / (iqr * 2))
            
            severity = self._get_severity(anomaly_score)
            
            # Find the original timestamp
            original_idx = data.index[data.index == idx][0]
            timestamp = data.loc[original_idx, 'timestamp'] if 'timestamp' in data.columns else datetime.now()
            
            anomaly = AnomalyAlert(
                metric=column,
                timestamp=timestamp,
                value=value,
                anomaly_score=anomaly_score,
                severity=severity,
                description=f"IQR outlier detected: outside [{lower_bound:.2f}, {upper_bound:.2f}] range",
                expected_range=(lower_bound, upper_bound),
                confidence=min(0.8, anomaly_score + 0.3)  # IQR is generally reliable
            )
            anomalies.append(anomaly)
        
        return anomalies
    
    def _detect_isolation_forest_anomalies(self, column: str, series: pd.Series, data: pd.DataFrame) -> List[AnomalyAlert]:
        """Detect anomalies using Isolation Forest ML algorithm"""
        anomalies = []
        
        if len(series) < 20:  # Need more data for ML methods
            return anomalies
        
        try:
            # Prepare data for Isolation Forest
            X = series.values.reshape(-1, 1)
            
            # Train Isolation Forest
            iso_forest = IsolationForest(contamination=0.1, random_state=42)
            anomaly_labels = iso_forest.fit_predict(X)
            anomaly_scores = iso_forest.decision_function(X)
            
            # Find anomalies (labeled as -1)
            anomaly_indices = np.where(anomaly_labels == -1)[0]
            
            for idx in anomaly_indices:
                actual_idx = series.index[idx]
                value = series.iloc[idx]
                score = abs(anomaly_scores[idx])  # Convert to positive score
                normalized_score = min(1.0, score / 0.5)  # Normalize score
                
                severity = self._get_severity(normalized_score)
                
                # Find the original timestamp
                original_idx = data.index[data.index == actual_idx][0]
                timestamp = data.loc[original_idx, 'timestamp'] if 'timestamp' in data.columns else datetime.now()
                
                anomaly = AnomalyAlert(
                    metric=column,
                    timestamp=timestamp,
                    value=value,
                    anomaly_score=normalized_score,
                    severity=severity,
                    description=f"Isolation Forest anomaly: ML-detected outlier",
                    expected_range=(series.quantile(0.1), series.quantile(0.9)),
                    confidence=min(0.85, normalized_score + 0.2)
                )
                anomalies.append(anomaly)
                
        except Exception as e:
            print(f"Isolation Forest failed for {column}: {e}")
        
        return anomalies
    
    def _detect_trend_anomalies(self, column: str, series: pd.Series, data: pd.DataFrame, 
                              historical_data: Optional[pd.DataFrame]) -> List[AnomalyAlert]:
        """Detect anomalies based on deviation from historical trends"""
        anomalies = []
        
        if historical_data is None or column not in historical_data.columns:
            return anomalies
        
        hist_series = historical_data[column].dropna()
        if len(hist_series) < 20:
            return anomalies
        
        # Calculate historical statistics
        hist_mean = hist_series.mean()
        hist_std = hist_series.std()
        
        # For each current value, check if it deviates significantly from historical norm
        for idx, value in series.items():
            deviation = abs(value - hist_mean)
            
            if hist_std > 0:
                z_score = deviation / hist_std
                
                if z_score > 2.5:  # Significant deviation
                    anomaly_score = min(1.0, z_score / 5.0)
                    severity = self._get_severity(anomaly_score)
                    
                    # Find the original timestamp
                    original_idx = data.index[data.index == idx][0]
                    timestamp = data.loc[original_idx, 'timestamp'] if 'timestamp' in data.columns else datetime.now()
                    
                    anomaly = AnomalyAlert(
                        metric=column,
                        timestamp=timestamp,
                        value=value,
                        anomaly_score=anomaly_score,
                        severity=severity,
                        description=f"Historical trend deviation: {z_score:.2f} std from historical mean",
                        expected_range=(hist_mean - 2*hist_std, hist_mean + 2*hist_std),
                        confidence=min(0.75, anomaly_score + 0.1)
                    )
                    anomalies.append(anomaly)
        
        return anomalies
    
    def _merge_similar_anomalies(self, anomalies: List[AnomalyAlert]) -> List[AnomalyAlert]:
        """Merge similar anomalies to reduce noise"""
        if len(anomalies) <= 1:
            return anomalies
        
        # Sort by timestamp and score
        anomalies.sort(key=lambda x: (x.timestamp, -x.anomaly_score))
        
        merged = []
        for anomaly in anomalies:
            # Check if this anomaly is similar to an existing one
            similar_found = False
            for existing in merged:
                if (anomaly.metric == existing.metric and 
                    abs((anomaly.timestamp - existing.timestamp).total_seconds()) < 300 and  # Within 5 minutes
                    anomaly.severity == existing.severity):
                    # Merge by taking the higher score and more detailed description
                    if anomaly.anomaly_score > existing.anomaly_score:
                        existing.anomaly_score = anomaly.anomaly_score
                        existing.confidence = anomaly.confidence
                    existing.description += f"; {anomaly.description}"
                    similar_found = True
                    break
            
            if not similar_found:
                merged.append(anomaly)
        
        return merged
    
    def _get_severity(self, anomaly_score: float) -> str:
        """Determine severity based on anomaly score"""
        if anomaly_score >= self.severity_thresholds['CRITICAL']:
            return 'CRITICAL'
        elif anomaly_score >= self.severity_thresholds['HIGH']:
            return 'HIGH'
        elif anomaly_score >= self.severity_thresholds['MEDIUM']:
            return 'MEDIUM'
        else:
            return 'LOW'
    
    def get_anomaly_summary(self, anomalies: Dict[str, List[AnomalyAlert]]) -> Dict[str, Any]:
        """Get summary of all detected anomalies"""
        if not anomalies:
            return {
                'total_anomalies': 0,
                'severity_breakdown': {'CRITICAL': 0, 'HIGH': 0, 'MEDIUM': 0, 'LOW': 0},
                'most_affected_metrics': [],
                'avg_anomaly_score': 0.0,
                'latest_anomaly': None
            }
        
        all_anomalies = []
        for metric_anomalies in anomalies.values():
            all_anomalies.extend(metric_anomalies)
        
        # Severity breakdown
        severity_count = {'CRITICAL': 0, 'HIGH': 0, 'MEDIUM': 0, 'LOW': 0}
        for anomaly in all_anomalies:
            severity_count[anomaly.severity] += 1
        
        # Most affected metrics
        metric_counts = {}
        for anomaly in all_anomalies:
            metric_counts[anomaly.metric] = metric_counts.get(anomaly.metric, 0) + 1
        
        most_affected = sorted(metric_counts.items(), key=lambda x: x[1], reverse=True)[:5]
        
        # Average anomaly score
        avg_score = sum(a.anomaly_score for a in all_anomalies) / len(all_anomalies) if all_anomalies else 0
        
        # Latest anomaly
        latest_anomaly = max(all_anomalies, key=lambda x: x.timestamp) if all_anomalies else None
        
        return {
            'total_anomalies': len(all_anomalies),
            'severity_breakdown': severity_count,
            'most_affected_metrics': most_affected,
            'avg_anomaly_score': avg_score,
            'latest_anomaly': {
                'metric': latest_anomaly.metric,
                'timestamp': latest_anomaly.timestamp.isoformat() if latest_anomaly else None,
                'value': latest_anomaly.value,
                'severity': latest_anomaly.severity
            } if latest_anomaly else None
        }