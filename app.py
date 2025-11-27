"""
Flask REST API Backend for E-commerce Analytics Platform
Integrates all analytics components and provides real-time API endpoints
"""

from flask import Flask, jsonify, request
from flask_socketio import SocketIO, emit
from flask_cors import CORS
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import threading
import time
import json
from typing import Dict, List, Optional
import os

# Import our custom modules
from data_simulator import EcommerceDataSimulator
from data_validator import DataValidator
from trustworthiness_scorer import KPITrustworthinessScorer
from anomaly_detector import AnomalyDetector
from audit_logger import AuditLogger

app = Flask(__name__)
app.config['SECRET_KEY'] = 'ecommerce_analytics_secret_key_2025'
CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*")

# Initialize components
data_simulator = EcommerceDataSimulator()
data_validator = DataValidator()
trust_scorer = KPITrustworthinessScorer()
anomaly_detector = AnomalyDetector()
audit_logger = AuditLogger()

# Global data storage
current_data = pd.DataFrame()
historical_data = pd.DataFrame()
recent_anomalies = {}
current_trust_scores = {}
last_update_time = datetime.now()

# Threading for real-time updates
update_thread = None
stop_updates = False

class AnalyticsEngine:
    """Main analytics engine that orchestrates all components"""
    
    def __init__(self):
        self.is_running = False
        self.update_interval = 30  # seconds
        
    def start(self):
        """Start the analytics engine"""
        if not self.is_running:
            self.is_running = True
            global update_thread
            update_thread = threading.Thread(target=self._update_loop, daemon=True)
            update_thread.start()
            audit_logger.log_system_event("Analytics engine started", severity="INFO")
    
    def stop(self):
        """Stop the analytics engine"""
        self.is_running = False
        global stop_updates
        stop_updates = True
        audit_logger.log_system_event("Analytics engine stopped", severity="INFO")
    
    def _update_loop(self):
        """Main update loop for real-time analytics"""
        global current_data, historical_data, recent_anomalies, current_trust_scores, stop_updates
        
        while self.is_running and not stop_updates:
            try:
                # Generate new data point
                new_data = data_simulator.get_current_metrics()
                
                # Convert to DataFrame
                new_row_df = pd.DataFrame([new_data])
                
                # Update current data (keep last 100 records)
                global current_data
                current_data = pd.concat([current_data, new_row_df], ignore_index=True)
                if len(current_data) > 100:
                    current_data = current_data.tail(100).reset_index(drop=True)
                
                # Periodically update historical data (every 10th update)
                if len(current_data) % 10 == 0:
                    global historical_data
                    historical_data = pd.concat([historical_data, current_data], ignore_index=True)
                    # Keep only last 1000 records for performance
                    if len(historical_data) > 1000:
                        historical_data = historical_data.tail(1000).reset_index(drop=True)
                
                # Validate data quality
                validation_result = data_validator.validate_dataframe(current_data)
                
                # Calculate trust scores
                trust_scores = trust_scorer.calculate_trust_scores(current_data, historical_data)
                global current_trust_scores
                current_trust_scores = {
                    'overall_score': trust_scores.overall_score,
                    'confidence_level': trust_scores.confidence_level,
                    'per_kpi_scores': trust_scores.per_kpi_scores
                }
                
                # Detect anomalies
                anomalies = anomaly_detector.detect_anomalies(current_data, historical_data)
                global recent_anomalies
                recent_anomalies = anomalies
                
                # Log important events
                self._log_analytics_events(validation_result, trust_scores, anomalies)
                
                # Emit real-time update via WebSocket
                self._emit_real_time_update()
                
                global last_update_time
                last_update_time = datetime.now()
                
                time.sleep(self.update_interval)
                
            except Exception as e:
                audit_logger.log_system_event(f"Error in analytics update loop: {str(e)}", severity="ERROR")
                time.sleep(5)  # Wait before retrying
    
    def _log_analytics_events(self, validation_result, trust_scores, anomalies):
        """Log important analytics events to audit trail"""
        
        # Log data quality issues
        for issue in validation_result.issues_found:
            metric_name = "unknown"
            if "field" in issue.lower():
                # Extract metric name from issue description
                parts = issue.split("'")
                if len(parts) >= 2:
                    metric_name = parts[1]
            audit_logger.log_data_quality_event(metric_name, issue, validation_result.quality_score)
        
        # Log significant trust score changes
        if hasattr(self, '_last_trust_score'):
            score_change = trust_scores.overall_score - self._last_trust_score
            if abs(score_change) > 5:  # Log changes > 5%
                audit_logger.log_trust_score_update("OVERALL", self._last_trust_score, 
                                                   trust_scores.overall_score, 
                                                   {'score_change': score_change})
        self._last_trust_score = trust_scores.overall_score
        
        # Log anomalies
        for metric, metric_anomalies in anomalies.items():
            for anomaly in metric_anomalies:
                audit_logger.log_anomaly_detection(metric, anomaly.anomaly_score, 
                                                 anomaly.value, anomaly.severity, 
                                                 anomaly.description)
    
    def _emit_real_time_update(self):
        """Emit real-time update via WebSocket"""
        try:
            update_data = {
                'timestamp': datetime.now().isoformat(),
                'current_metrics': current_data.tail(1).iloc[0].to_dict() if not current_data.empty else {},
                'trust_scores': current_trust_scores,
                'anomaly_count': sum(len(anomalies) for anomalies in recent_anomalies.values()),
                'data_quality_score': data_validator.validate_dataframe(current_data).quality_score,
                'system_status': 'healthy'
            }
            socketio.emit('analytics_update', update_data)
        except Exception as e:
            audit_logger.log_system_event(f"Error emitting real-time update: {str(e)}", severity="ERROR")
    
    def get_current_status(self) -> Dict:
        """Get current analytics status"""
        return {
            'timestamp': datetime.now().isoformat(),
            'is_running': self.is_running,
            'last_update': last_update_time.isoformat(),
            'data_points': len(current_data),
            'anomaly_count': sum(len(anomalies) for anomalies in recent_anomalies.values()),
            'trust_scores': current_trust_scores,
            'system_health': 'healthy' if self.is_running else 'stopped'
        }

# Initialize analytics engine
analytics_engine = AnalyticsEngine()

# API Routes

@app.route('/')
def home():
    """API home page"""
    return jsonify({
        'message': 'E-commerce Analytics Platform API',
        'version': '1.0.0',
        'endpoints': {
            '/status': 'System status and health check',
            '/metrics/current': 'Current metrics data',
            '/metrics/historical': 'Historical metrics data',
            '/validation/quality': 'Data quality validation results',
            '/trust/scores': 'KPI trustworthiness scores',
            '/anomalies': 'Detected anomalies',
            '/audit/logs': 'Audit log entries',
            '/audit/summary': 'Audit log summary',
            '/analytics/start': 'Start analytics engine',
            '/analytics/stop': 'Stop analytics engine'
        }
    })

@app.route('/status')
def get_status():
    """Get system status"""
    return jsonify(analytics_engine.get_current_status())

@app.route('/metrics/current')
def get_current_metrics():
    """Get current metrics"""
    if current_data.empty:
        return jsonify({'error': 'No current data available'}), 404
    
    latest = current_data.tail(1).iloc[0].to_dict()
    # Convert timestamp to string for JSON serialization
    if 'timestamp' in latest and hasattr(latest['timestamp'], 'isoformat'):
        latest['timestamp'] = latest['timestamp'].isoformat()
    
    return jsonify(latest)

@app.route('/metrics/historical')
def get_historical_metrics():
    """Get historical metrics data"""
    if historical_data.empty:
        return jsonify({'error': 'No historical data available'}), 404
    
    # Get query parameters
    hours = request.args.get('hours', 24, type=int)
    limit = request.args.get('limit', 100, type=int)
    
    cutoff_time = datetime.now() - timedelta(hours=hours)
    
    # Filter data by time range
    if 'timestamp' in historical_data.columns:
        historical_data['timestamp'] = pd.to_datetime(historical_data['timestamp'])
        filtered_data = historical_data[historical_data['timestamp'] >= cutoff_time]
    else:
        filtered_data = historical_data.tail(limit)
    
    # Convert to dict for JSON serialization
    data_dict = filtered_data.tail(limit).to_dict('records')
    
    # Convert timestamps to strings
    for record in data_dict:
        if 'timestamp' in record and hasattr(record['timestamp'], 'isoformat'):
            record['timestamp'] = record['timestamp'].isoformat()
    
    return jsonify({
        'data': data_dict,
        'total_records': len(data_dict),
        'time_range_hours': hours
    })

@app.route('/validation/quality')
def get_data_quality():
    """Get data quality validation results"""
    if current_data.empty:
        return jsonify({'error': 'No data available for validation'}), 404
    
    validation_result = data_validator.validate_dataframe(current_data)
    quality_summary = data_validator.get_data_quality_summary(current_data)
    
    return jsonify({
        'is_valid': validation_result.is_valid,
        'quality_score': validation_result.quality_score,
        'issues': validation_result.issues_found,
        'summary': quality_summary,
        'timestamp': datetime.now().isoformat()
    })

@app.route('/trust/scores')
def get_trust_scores():
    """Get KPI trustworthiness scores"""
    if current_data.empty:
        return jsonify({'error': 'No data available for trust score calculation'}), 404
    
    trust_scores = trust_scorer.calculate_trust_scores(current_data, historical_data)
    
    return jsonify({
        'overall_score': trust_scores.overall_score,
        'confidence_level': trust_scores.confidence_level,
        'per_kpi_scores': trust_scores.per_kpi_scores,
        'factors': trust_scores.factors,
        'recommendations': trust_scores.recommendations,
        'explanation': trust_scorer.get_trust_score_explanation(trust_scores),
        'timestamp': datetime.now().isoformat()
    })

@app.route('/anomalies')
def get_anomalies():
    """Get detected anomalies"""
    if not recent_anomalies:
        return jsonify({
            'anomalies': {},
            'summary': {
                'total_anomalies': 0,
                'severity_breakdown': {'CRITICAL': 0, 'HIGH': 0, 'MEDIUM': 0, 'LOW': 0}
            }
        })
    
    # Convert anomalies to JSON-serializable format
    anomalies_dict = {}
    for metric, metric_anomalies in recent_anomalies.items():
        anomalies_dict[metric] = []
        for anomaly in metric_anomalies:
            anomalies_dict[metric].append({
                'timestamp': anomaly.timestamp.isoformat(),
                'value': anomaly.value,
                'anomaly_score': anomaly.anomaly_score,
                'severity': anomaly.severity,
                'description': anomaly.description,
                'expected_range': anomaly.expected_range,
                'confidence': anomaly.confidence
            })
    
    summary = anomaly_detector.get_anomaly_summary(recent_anomalies)
    
    return jsonify({
        'anomalies': anomalies_dict,
        'summary': summary,
        'timestamp': datetime.now().isoformat()
    })

@app.route('/audit/logs')
def get_audit_logs():
    """Get audit log entries"""
    # Get query parameters
    hours = request.args.get('hours', 24, type=int)
    event_type = request.args.get('event_type')
    metric_name = request.args.get('metric')
    severity = request.args.get('severity')
    limit = request.args.get('limit', 100, type=int)
    
    start_time = datetime.now() - timedelta(hours=hours)
    logs = audit_logger.get_audit_logs(
        start_time=start_time,
        event_type=event_type,
        metric_name=metric_name,
        severity=severity,
        limit=limit
    )
    
    # Convert to JSON-serializable format
    logs_list = []
    for log in logs:
        logs_list.append({
            'id': log.id,
            'timestamp': log.timestamp.isoformat(),
            'event_type': log.event_type,
            'metric_name': log.metric_name,
            'event_description': log.event_description,
            'old_value': log.old_value,
            'new_value': log.new_value,
            'quality_score_before': log.quality_score_before,
            'quality_score_after': log.quality_score_after,
            'severity': log.severity,
            'source': log.source,
            'metadata': log.metadata,
            'user_id': log.user_id,
            'session_id': log.session_id
        })
    
    return jsonify({
        'logs': logs_list,
        'total_logs': len(logs_list),
        'query_params': {
            'hours': hours,
            'event_type': event_type,
            'metric_name': metric_name,
            'severity': severity,
            'limit': limit
        }
    })

@app.route('/audit/summary')
def get_audit_summary():
    """Get audit log summary"""
    hours = request.args.get('hours', 24, type=int)
    summary = audit_logger.get_audit_summary(hours=hours)
    
    return jsonify(summary)

@app.route('/analytics/start', methods=['POST'])
def start_analytics():
    """Start the analytics engine"""
    analytics_engine.start()
    return jsonify({
        'status': 'started',
        'message': 'Analytics engine started successfully',
        'timestamp': datetime.now().isoformat()
    })

@app.route('/analytics/stop', methods=['POST'])
def stop_analytics():
    """Stop the analytics engine"""
    analytics_engine.stop()
    return jsonify({
        'status': 'stopped',
        'message': 'Analytics engine stopped successfully',
        'timestamp': datetime.now().isoformat()
    })

@app.route('/simulation/regenerate', methods=['POST'])
def regenerate_historical_data():
    """Regenerate historical data for testing"""
    try:
        # Generate new historical data
        hours = request.json.get('hours', 24) if request.json else 24
        historical_df = data_simulator.generate_batch_data(hours=hours)
        
        # Inject some duplicates for testing
        historical_df = data_simulator.inject_duplicates(historical_df, duplicate_count=5)
        
        global historical_data
        historical_data = historical_df
        
        audit_logger.log_system_event(f"Regenerated {len(historical_df)} historical data points for {hours} hours", 
                                    severity="INFO")
        
        return jsonify({
            'status': 'success',
            'message': f'Generated {len(historical_df)} historical data points',
            'data_points': len(historical_df),
            'time_range_hours': hours
        })
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

# WebSocket events
@socketio.on('connect')
def handle_connect():
    """Handle client connection"""
    emit('connected', {'message': 'Connected to analytics stream'})

@socketio.on('disconnect')
def handle_disconnect():
    """Handle client disconnection"""
    pass

if __name__ == '__main__':
    print("Starting E-commerce Analytics Platform API...")
    print("API will be available at: http://localhost:5000")
    print("WebSocket endpoint for real-time updates: ws://localhost:5000")
    print("\nAvailable endpoints:")
    print("- GET /status - System status")
    print("- GET /metrics/current - Current metrics")
    print("- GET /metrics/historical - Historical data")
    print("- GET /validation/quality - Data quality")
    print("- GET /trust/scores - Trust scores")
    print("- GET /anomalies - Anomaly detection")
    print("- GET /audit/logs - Audit logs")
    print("- POST /analytics/start - Start analytics")
    print("- POST /analytics/stop - Stop analytics")
    
    # Start analytics engine
    analytics_engine.start()
    
    # Run the application
    socketio.run(app, debug=True, host='0.0.0.0', port=5000)