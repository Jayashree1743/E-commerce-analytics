"""
KPI Trustworthiness Scoring System
Calculates trust scores (0-100%) for e-commerce KPIs based on data quality and consistency
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass
import math

@dataclass
class TrustScoreResult:
    """Result of trustworthiness scoring"""
    overall_score: float
    per_kpi_scores: Dict[str, float]
    confidence_level: str  # HIGH, MEDIUM, LOW
    factors: Dict[str, Dict[str, float]]
    recommendations: List[str]

class KPITrustworthinessScorer:
    """Calculates trustworthiness scores for e-commerce KPIs"""
    
    def __init__(self):
        self.kpi_weights = {
            'revenue': 0.25,           # Highest weight - core business metric
            'orders': 0.20,            # High weight - volume metric
            'conversion_rate': 0.15,   # Medium-high weight
            'traffic': 0.15,           # Medium-high weight
            'avg_order_value': 0.10,   # Medium weight
            'bounce_rate': 0.05,       # Lower weight
            'cart_abandonment_rate': 0.05,
            'customer_acquisition_cost': 0.03,
            'return_rate': 0.01,
            'mobile_traffic_percent': 0.01
        }
        
        # Historical baselines for comparison
        self.historical_baselines = {}
        
    def calculate_trust_scores(self, current_data: pd.DataFrame, 
                             historical_data: Optional[pd.DataFrame] = None) -> TrustScoreResult:
        """Calculate comprehensive trust scores for all KPIs"""
        
        per_kpi_scores = {}
        factors = {}
        recommendations = []
        
        # Calculate scores for each KPI
        for kpi in current_data.columns:
            if kpi not in ['timestamp', 'session_id'] and current_data[kpi].dtype in ['float64', 'int64']:
                score_result = self._calculate_single_kpi_score(kpi, current_data, historical_data)
                per_kpi_scores[kpi] = score_result['score']
                factors[kpi] = score_result['factors']
                
                # Generate recommendations for low-scoring KPIs
                if score_result['score'] < 70:
                    recommendations.extend(score_result['recommendations'])
        
        # Calculate overall score
        overall_score = self._calculate_overall_score(per_kpi_scores)
        
        # Determine confidence level
        if overall_score >= 85:
            confidence_level = "HIGH"
        elif overall_score >= 70:
            confidence_level = "MEDIUM"
        else:
            confidence_level = "LOW"
        
        return TrustScoreResult(
            overall_score=overall_score,
            per_kpi_scores=per_kpi_scores,
            confidence_level=confidence_level,
            factors=factors,
            recommendations=recommendations
        )
    
    def _calculate_single_kpi_score(self, kpi: str, current_data: pd.DataFrame, 
                                  historical_data: Optional[pd.DataFrame] = None) -> Dict:
        """Calculate trust score for a single KPI"""
        
        factors = {}
        score = 100.0
        
        # Factor 1: Data Completeness (0-25 points)
        completeness_score = self._calculate_completeness_score(current_data[kpi])
        factors['completeness'] = completeness_score
        score = min(score, completeness_score * 0.25)
        
        # Factor 2: Data Consistency (0-25 points)
        consistency_score = self._calculate_consistency_score(current_data[kpi], kpi)
        factors['consistency'] = consistency_score
        score = min(score, consistency_score * 0.25)
        
        # Factor 3: Historical Alignment (0-20 points)
        historical_score = self._calculate_historical_alignment_score(kpi, current_data[kpi], historical_data)
        factors['historical_alignment'] = historical_score
        score = min(score, historical_score * 0.20)
        
        # Factor 4: Business Logic Validation (0-15 points)
        logic_score = self._calculate_business_logic_score(kpi, current_data)
        factors['business_logic'] = logic_score
        score = min(score, logic_score * 0.15)
        
        # Factor 5: Data Freshness (0-15 points)
        freshness_score = self._calculate_freshness_score(current_data)
        factors['data_freshness'] = freshness_score
        score = min(score, freshness_score * 0.15)
        
        recommendations = self._generate_kpi_recommendations(kpi, factors)
        
        return {
            'score': score,
            'factors': factors,
            'recommendations': recommendations
        }
    
    def _calculate_completeness_score(self, series: pd.Series) -> float:
        """Calculate data completeness score"""
        if len(series) == 0:
            return 0.0
        
        null_percentage = series.isnull().sum() / len(series) * 100
        completeness_score = max(0, 100 - null_percentage)
        return completeness_score
    
    def _calculate_consistency_score(self, series: pd.Series, kpi: str) -> float:
        """Calculate data consistency score based on coefficient of variation"""
        if len(series) < 2 or series.isna().all():
            return 50.0  # Default score for insufficient data
        
        clean_series = series.dropna()
        if len(clean_series) < 2:
            return 50.0
        
        # Calculate coefficient of variation
        mean_val = clean_series.mean()
        std_val = clean_series.std()
        
        if mean_val == 0:
            return 50.0
        
        cv = abs(std_val / mean_val)
        
        # Lower CV indicates higher consistency
        if cv < 0.1:
            consistency_score = 100.0
        elif cv < 0.2:
            consistency_score = 80.0
        elif cv < 0.5:
            consistency_score = 60.0
        elif cv < 1.0:
            consistency_score = 40.0
        else:
            consistency_score = 20.0
        
        return consistency_score
    
    def _calculate_historical_alignment_score(self, kpi: str, series: pd.Series, 
                                            historical_data: Optional[pd.DataFrame] = None) -> float:
        """Calculate how well current data aligns with historical patterns"""
        if historical_data is None or kpi not in historical_data.columns:
            return 70.0  # Default score when no historical data
        
        current_mean = series.mean()
        historical_mean = historical_data[kpi].mean()
        
        if pd.isna(current_mean) or pd.isna(historical_mean) or historical_mean == 0:
            return 50.0
        
        # Calculate percentage difference
        diff_percentage = abs(current_mean - historical_mean) / historical_mean * 100
        
        if diff_percentage < 5:
            alignment_score = 100.0
        elif diff_percentage < 10:
            alignment_score = 85.0
        elif diff_percentage < 20:
            alignment_score = 70.0
        elif diff_percentage < 50:
            alignment_score = 50.0
        else:
            alignment_score = 25.0
        
        return alignment_score
    
    def _calculate_business_logic_score(self, kpi: str, data: pd.DataFrame) -> float:
        """Calculate business logic validation score"""
        if kpi not in data.columns:
            return 0.0
        
        issues = 0
        total_checks = 0
        series = data[kpi].dropna()
        
        # Check for negative values (where inappropriate)
        negative_fields = ['revenue', 'orders', 'traffic', 'avg_order_value', 'customer_acquisition_cost']
        if kpi in negative_fields:
            total_checks += 1
            if (series < 0).any():
                issues += 1
        
        # Check for percentage ranges
        percentage_fields = ['conversion_rate', 'bounce_rate', 'cart_abandonment_rate', 'return_rate', 'mobile_traffic_percent']
        if kpi in percentage_fields:
            total_checks += 2  # Check both lower and upper bounds
            if (series < 0).any():
                issues += 1
            if (series > 100).any():
                issues += 1
        
        # Check for extreme outliers
        if len(series) > 3:
            total_checks += 1
            q75, q25 = np.percentile(series, [75, 25])
            iqr = q75 - q25
            outlier_threshold = q75 + 3 * iqr  # More conservative outlier detection
            if (series > outlier_threshold).any():
                issues += 1
        
        if total_checks == 0:
            return 100.0
        
        logic_score = max(0, 100 - (issues / total_checks) * 100)
        return logic_score
    
    def _calculate_freshness_score(self, data: pd.DataFrame) -> float:
        """Calculate data freshness score based on timestamp"""
        if 'timestamp' not in data.columns:
            return 80.0  # Default score
        
        latest_timestamp = data['timestamp'].max()
        if pd.isna(latest_timestamp):
            return 50.0
        
        # Calculate hours since latest data
        if isinstance(latest_timestamp, str):
            latest_timestamp = pd.to_datetime(latest_timestamp)
        
        hours_old = (datetime.now() - latest_timestamp).total_seconds() / 3600
        
        if hours_old < 1:
            freshness_score = 100.0
        elif hours_old < 6:
            freshness_score = 90.0
        elif hours_old < 24:
            freshness_score = 70.0
        elif hours_old < 72:
            freshness_score = 50.0
        else:
            freshness_score = 20.0
        
        return freshness_score
    
    def _generate_kpi_recommendations(self, kpi: str, factors: Dict[str, float]) -> List[str]:
        """Generate recommendations for improving KPI trust score"""
        recommendations = []
        
        if factors.get('completeness', 100) < 80:
            recommendations.append(f"Improve data completeness for {kpi} - currently {factors['completeness']:.1f}%")
        
        if factors.get('consistency', 100) < 70:
            recommendations.append(f"Review data consistency for {kpi} - high variation detected")
        
        if factors.get('historical_alignment', 100) < 60:
            recommendations.append(f"Analyze {kpi} deviation from historical patterns")
        
        if factors.get('business_logic', 100) < 80:
            recommendations.append(f"Validate business logic for {kpi} - check for anomalies")
        
        if factors.get('data_freshness', 100) < 70:
            recommendations.append(f"Improve data freshness for {kpi}")
        
        return recommendations
    
    def _calculate_overall_score(self, per_kpi_scores: Dict[str, float]) -> float:
        """Calculate weighted overall trust score"""
        weighted_sum = 0.0
        total_weight = 0.0
        
        for kpi, score in per_kpi_scores.items():
            weight = self.kpi_weights.get(kpi, 0.01)  # Default small weight
            weighted_sum += score * weight
            total_weight += weight
        
        if total_weight > 0:
            overall_score = weighted_sum / total_weight
        else:
            overall_score = 0.0
        
        return round(overall_score, 2)
    
    def get_trust_score_explanation(self, trust_score: TrustScoreResult) -> str:
        """Generate human-readable explanation of trust score"""
        explanation = f"Trust Score: {trust_score.overall_score:.1f}% ({trust_score.confidence_level} confidence)\n\n"
        
        explanation += "Key Issues:\n"
        for kpi, score in trust_score.per_kpi_scores.items():
            if score < 70:
                explanation += f"- {kpi}: {score:.1f}% (Low confidence)\n"
        
        if trust_score.recommendations:
            explanation += "\nRecommendations:\n"
            for rec in trust_score.recommendations[:5]:  # Top 5 recommendations
                explanation += f"- {rec}\n"
        
        return explanation