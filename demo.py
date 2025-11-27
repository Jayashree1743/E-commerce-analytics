#!/usr/bin/env python3
"""
E-commerce Analytics Platform Demo Script
Demonstrates the complete functionality of the analytics product
"""

import requests
import json
import time
import pandas as pd
from datetime import datetime
import os

class AnalyticsDemo:
    """Demonstration script for the E-commerce Analytics Platform"""
    
    def __init__(self, base_url="http://localhost:5000"):
        self.base_url = base_url
        
    def print_header(self, title):
        """Print formatted header"""
        print("\n" + "="*60)
        print(f"  {title}")
        print("="*60)
    
    def print_section(self, title):
        """Print formatted section"""
        print(f"\n📊 {title}")
        print("-" * 40)
    
    def demo_api_status(self):
        """Demo 1: API Status and Health"""
        self.print_header("DEMO 1: API Status & System Health")
        
        try:
            response = requests.get(f"{self.base_url}/status")
            data = response.json()
            
            print(f"✅ System Health: {data.get('system_health', 'Unknown')}")
            print(f"🔄 Engine Running: {data.get('is_running', False)}")
            print(f"📈 Data Points: {data.get('data_points', 0)}")
            print(f"🚨 Current Anomalies: {data.get('anomaly_count', 0)}")
            print(f"📊 Trust Score: {data.get('trust_scores', {}).get('overall_score', 0):.1f}%")
            print(f"⏰ Last Update: {data.get('last_update', 'Never')}")
            
        except requests.exceptions.RequestException as e:
            print(f"❌ API Error: {e}")
            print("💡 Make sure the API server is running: python3 app.py")
    
    def demo_current_metrics(self):
        """Demo 2: Real-time Current Metrics"""
        self.print_header("DEMO 2: Real-time E-commerce Metrics")
        
        try:
            response = requests.get(f"{self.base_url}/metrics/current")
            data = response.json()
            
            print("💰 Core Business Metrics:")
            print(f"   Revenue:     ${data.get('revenue', 0):,.2f}")
            print(f"   Orders:      {data.get('orders', 0):,.0f}")
            print(f"   Traffic:     {data.get('traffic', 0):,.0f} visitors")
            print(f"   Conv. Rate:  {data.get('conversion_rate', 0):.2f}%")
            print(f"   AOV:         ${data.get('avg_order_value', 0):.2f}")
            
            print("\n📱 Engagement Metrics:")
            print(f"   Bounce Rate:     {data.get('bounce_rate', 0):.1f}%")
            print(f"   Cart Abandon:    {data.get('cart_abandonment_rate', 0):.1f}%")
            print(f"   Mobile Traffic:  {data.get('mobile_traffic_percent', 0):.1f}%")
            print(f"   CAC:             ${data.get('customer_acquisition_cost', 0):.2f}")
            
        except requests.exceptions.RequestException as e:
            print(f"❌ API Error: {e}")
    
    def demo_data_quality(self):
        """Demo 3: Data Quality Validation"""
        self.print_header("DEMO 3: Data Quality Validation")
        
        try:
            response = requests.get(f"{self.base_url}/validation/quality")
            data = response.json()
            
            print(f"🎯 Overall Quality Score: {data.get('quality_score', 0):.1f}%")
            print(f"✅ Data Valid: {data.get('is_valid', False)}")
            print(f"🔍 Issues Found: {len(data.get('issues', []))}")
            
            if data.get('issues'):
                print("\n⚠️  Quality Issues:")
                for issue in data.get('issues', [])[:5]:  # Show first 5
                    print(f"   • {issue}")
            else:
                print("✅ No data quality issues detected!")
            
            # Show column statistics for key metrics
            stats = data.get('summary', {}).get('column_stats', {})
            if stats:
                print("\n📊 Data Completeness by Metric:")
                for metric in ['revenue', 'orders', 'conversion_rate']:
                    if metric in stats:
                        column_stats = stats[metric]
                        null_pct = column_stats.get('null_percentage', 0)
                        print(f"   {metric.replace('_', ' ').title():15}: {null_pct:.1f}% nulls")
                        
        except requests.exceptions.RequestException as e:
            print(f"❌ API Error: {e}")
    
    def demo_trust_scores(self):
        """Demo 4: KPI Trustworthiness Scoring"""
        self.print_header("DEMO 4: KPI Trustworthiness Scores (0-100%)")
        
        try:
            response = requests.get(f"{self.base_url}/trust/scores")
            data = response.json()
            
            overall_score = data.get('overall_score', 0)
            confidence = data.get('confidence_level', 'UNKNOWN')
            
            print(f"🎯 Overall Trust Score: {overall_score:.1f}%")
            print(f"📈 Confidence Level: {confidence}")
            
            print("\n📊 Per-KPI Trust Scores:")
            kpi_scores = data.get('per_kpi_scores', {})
            for kpi, score in kpi_scores.items():
                bar = "█" * int(score / 5)  # Visual bar
                empty = "░" * (20 - int(score / 5))
                print(f"   {kpi.replace('_', ' ').title():20} [{bar}{empty}] {score:.1f}%")
            
            recommendations = data.get('recommendations', [])
            if recommendations:
                print(f"\n💡 Recommendations ({len(recommendations)} items):")
                for rec in recommendations[:3]:  # Show first 3
                    print(f"   • {rec}")
                    
        except requests.exceptions.RequestException as e:
            print(f"❌ API Error: {e}")
    
    def demo_anomaly_detection(self):
        """Demo 5: Anomaly Detection"""
        self.print_header("DEMO 5: Real-time Anomaly Detection")
        
        try:
            response = requests.get(f"{self.base_url}/anomalies")
            data = response.json()
            
            summary = data.get('summary', {})
            total_anomalies = summary.get('total_anomalies', 0)
            
            print(f"🚨 Total Anomalies Detected: {total_anomalies}")
            
            if total_anomalies == 0:
                print("✅ No anomalies detected - data patterns are normal")
            else:
                severity = summary.get('severity_breakdown', {})
                print(f"   🔴 Critical: {severity.get('CRITICAL', 0)}")
                print(f"   🟠 High:     {severity.get('HIGH', 0)}")
                print(f"   🟡 Medium:   {severity.get('MEDIUM', 0)}")
                print(f"   🔵 Low:      {severity.get('LOW', 0)}")
            
            anomalies = data.get('anomalies', {})
            if anomalies:
                print("\n🔍 Active Anomalies:")
                for metric, metric_anomalies in anomalies.items():
                    if metric_anomalies:
                        latest = metric_anomalies[0]  # Most recent
                        severity = latest.get('severity', 'Unknown')
                        score = latest.get('anomaly_score', 0)
                        print(f"   {metric.replace('_', ' ').title()}: {severity} (Score: {score:.2f})")
            
        except requests.exceptions.RequestException as e:
            print(f"❌ API Error: {e}")
    
    def demo_audit_logs(self):
        """Demo 6: Audit Trail and Logging"""
        self.print_header("DEMO 6: Audit Trail & Event Logging")
        
        try:
            response = requests.get(f"{self.base_url}/audit/logs")
            data = response.json()
            
            logs = data.get('logs', [])
            total_logs = len(logs)
            
            print(f"📋 Total Audit Entries: {total_logs}")
            
            if logs:
                print("\n📝 Recent Events:")
                for log in logs[:5]:  # Show last 5
                    timestamp = log.get('timestamp', '')[:19]  # Remove microseconds
                    event_type = log.get('event_type', 'Unknown')
                    description = log.get('event_description', 'No description')
                    severity = log.get('severity', 'INFO')
                    print(f"   {timestamp} | {event_type:15} | {severity:8} | {description[:50]}...")
            
            # Get audit summary
            summary_response = requests.get(f"{self.base_url}/audit/summary")
            if summary_response.status_code == 200:
                summary_data = summary_response.json()
                event_breakdown = summary_data.get('event_type_breakdown', {})
                
                print("\n📊 Event Type Breakdown:")
                for event_type, count in event_breakdown.items():
                    print(f"   {event_type:20}: {count:3} events")
                    
        except requests.exceptions.RequestException as e:
            print(f"❌ API Error: {e}")
    
    def demo_historical_data(self):
        """Demo 7: Historical Data Trends"""
        self.print_header("DEMO 7: Historical Data & Trends")
        
        try:
            # Get historical data for last 24 hours
            response = requests.get(f"{self.base_url}/metrics/historical", 
                                  params={'hours': 24, 'limit': 50})
            data = response.json()
            
            historical_records = data.get('data', [])
            
            print(f"📈 Historical Data Points: {len(historical_records)}")
            
            if len(historical_records) > 1:
                # Calculate trend for key metrics
                df = pd.DataFrame(historical_records)
                if 'timestamp' in df.columns:
                    df['timestamp'] = pd.to_datetime(df['timestamp'])
                    df = df.sort_values('timestamp')
                    
                    print("\n📊 Trend Analysis:")
                    
                    # Revenue trend
                    if 'revenue' in df.columns:
                        rev_start = df['revenue'].iloc[0]
                        rev_end = df['revenue'].iloc[-1]
                        rev_change = ((rev_end - rev_start) / rev_start) * 100 if rev_start > 0 else 0
                        print(f"   Revenue Trend:     {rev_change:+.1f}% ({rev_start:,.0f} → {rev_end:,.0f})")
                    
                    # Orders trend
                    if 'orders' in df.columns:
                        ord_start = df['orders'].iloc[0]
                        ord_end = df['orders'].iloc[-1]
                        ord_change = ((ord_end - ord_start) / ord_start) * 100 if ord_start > 0 else 0
                        print(f"   Orders Trend:      {ord_change:+.1f}% ({ord_start:,.0f} → {ord_end:,.0f})")
                    
                    # Conversion rate trend
                    if 'conversion_rate' in df.columns:
                        cr_start = df['conversion_rate'].iloc[0]
                        cr_end = df['conversion_rate'].iloc[-1]
                        cr_change = cr_end - cr_start
                        print(f"   Conv. Rate Trend:  {cr_change:+.2f}pp ({cr_start:.2f}% → {cr_end:.2f}%)")
            else:
                print("💡 Not enough historical data for trend analysis")
                print("   The system generates new data every 30 seconds")
                
        except requests.exceptions.RequestException as e:
            print(f"❌ API Error: {e}")
    
    def demo_business_value(self):
        """Demo 8: Business Value Demonstration"""
        self.print_header("DEMO 8: Business Value & Trust Indicators")
        
        print("🎯 How This Solves Your Business Problems:")
        print()
        print("1. 📊 DATA TRUST ISSUES → AUTOMATED VALIDATION")
        print("   • Detects null values and duplicates automatically")
        print("   • Provides 0-100% trust scores for each KPI")
        print("   • Flags data quality issues before they affect decisions")
        print()
        print("2. 🚨 KPI ANOMALIES → REAL-TIME MONITORING")
        print("   • Detects unusual patterns using statistical methods")
        print("   • Provides severity levels (Critical, High, Medium, Low)")
        print("   • Immediate alerts for business-impacting changes")
        print()
        print("3. 📋 AUDIT TRAIL → COMPLETE VISIBILITY")
        print("   • Tracks all metric changes and data quality events")
        print("   • Provides timestamped audit log for compliance")
        print("   • Enables root cause analysis of data issues")
        print()
        print("4. ⚖️ CONFIDENCE SCORING → DATA-DRIVEN DECISIONS")
        print("   • 85-100%: HIGH confidence - Proceed with decisions")
        print("   • 70-84%:  MEDIUM confidence - Monitor closely")
        print("   • 50-69%:  LOW confidence - Investigate issues")
        print("   • <50%:    CRITICAL - Immediate action required")
        
    def run_complete_demo(self):
        """Run the complete demonstration"""
        print("\n" + "🚀" * 20)
        print("   E-COMMERCE ANALYTICS PLATFORM DEMO")
        print("   Real-time Data Quality & Trust Monitoring")
        print("🚀" * 20)
        
        # Check if API is accessible
        try:
            requests.get(f"{self.base_url}/status", timeout=2)
        except requests.exceptions.RequestException:
            print("❌ Cannot connect to API server!")
            print("💡 Start the server with: python3 app.py")
            return
        
        # Run all demonstrations
        self.demo_api_status()
        self.demo_current_metrics()
        self.demo_data_quality()
        self.demo_trust_scores()
        self.demo_anomaly_detection()
        self.demo_audit_logs()
        self.demo_historical_data()
        self.demo_business_value()
        
        # Final summary
        print("\n" + "="*60)
        print("  ✅ DEMO COMPLETE - Platform Successfully Deployed!")
        print("="*60)
        print("\n🌐 Access Points:")
        print(f"   • API Server:     {self.base_url}")
        print(f"   • Web Dashboard:  http://localhost:8050")
        print(f"   • Status Check:   {self.base_url}/status")
        print()
        print("🎯 Next Steps:")
        print("   1. Open http://localhost:8050 in your browser")
        print("   2. Watch real-time data updates every 5 seconds")
        print("   3. Monitor trust scores and anomaly alerts")
        print("   4. Review audit logs for complete visibility")
        print()
        print("💡 This platform addresses your three main concerns:")
        print("   ✅ Automated data quality validation")
        print("   ✅ KPI trustworthiness scoring (0-100%)")
        print("   ✅ Comprehensive audit trail")
        print("\n" + "🚀" * 20)

if __name__ == "__main__":
    demo = AnalyticsDemo()
    demo.run_complete_demo()