"""
Audit Logging System for E-commerce Analytics
Tracks data quality events, metric changes, and system activities
"""

import json
import sqlite3
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from pathlib import Path
import threading
import time

@dataclass
class AuditLogEntry:
    """Individual audit log entry"""
    id: Optional[int]
    timestamp: datetime
    event_type: str  # DATA_QUALITY, KPI_CHANGE, SYSTEM_EVENT, ANOMALY_DETECTED
    metric_name: str
    event_description: str
    old_value: Optional[float]
    new_value: Optional[float]
    quality_score_before: Optional[float]
    quality_score_after: Optional[float]
    severity: str  # INFO, WARNING, ERROR, CRITICAL
    source: str  # SYSTEM, USER, AUTOMATED
    metadata: Dict[str, Any]
    user_id: Optional[str] = None
    session_id: Optional[str] = None

class AuditLogger:
    """Comprehensive audit logging system for analytics platform"""
    
    def __init__(self, db_path: str = "analytics_audit.db"):
        self.db_path = db_path
        self.lock = threading.Lock()
        self._init_database()
        
        # Event type constants
        self.EVENT_TYPES = {
            'DATA_QUALITY': 'Data quality validation event',
            'KPI_CHANGE': 'KPI value change detected',
            'SYSTEM_EVENT': 'System-level event',
            'ANOMALY_DETECTED': 'Anomaly detection event',
            'TRUST_SCORE_UPDATE': 'Trust score calculation/update',
            'USER_ACTION': 'User-initiated action',
            'DATA_INGESTION': 'Data ingestion event'
        }
        
        # Severity levels
        self.SEVERITY_LEVELS = ['INFO', 'WARNING', 'ERROR', 'CRITICAL']
        
    def _init_database(self):
        """Initialize SQLite database for audit logs"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute('''
                CREATE TABLE IF NOT EXISTS audit_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    event_type TEXT NOT NULL,
                    metric_name TEXT NOT NULL,
                    event_description TEXT NOT NULL,
                    old_value REAL,
                    new_value REAL,
                    quality_score_before REAL,
                    quality_score_after REAL,
                    severity TEXT NOT NULL,
                    source TEXT NOT NULL,
                    metadata TEXT,
                    user_id TEXT,
                    session_id TEXT
                )
            ''')
            
            conn.execute('''
                CREATE INDEX IF NOT EXISTS idx_timestamp ON audit_logs(timestamp)
            ''')
            
            conn.execute('''
                CREATE INDEX IF NOT EXISTS idx_event_type ON audit_logs(event_type)
            ''')
            
            conn.execute('''
                CREATE INDEX IF NOT EXISTS idx_metric ON audit_logs(metric_name)
            ''')
    
    def log_data_quality_event(self, metric_name: str, issue_description: str, 
                             quality_score: float, severity: str = "WARNING",
                             metadata: Optional[Dict] = None):
        """Log data quality validation event"""
        entry = AuditLogEntry(
            id=None,
            timestamp=datetime.now(),
            event_type='DATA_QUALITY',
            metric_name=metric_name,
            event_description=issue_description,
            old_value=None,
            new_value=None,
            quality_score_before=None,
            quality_score_after=quality_score,
            severity=severity,
            source='AUTOMATED',
            metadata=metadata or {},
            session_id=metadata.get('session_id') if metadata else None
        )
        
        self._save_log_entry(entry)
    
    def log_kpi_change(self, metric_name: str, old_value: float, new_value: float,
                      change_percentage: float, metadata: Optional[Dict] = None):
        """Log significant KPI changes"""
        # Determine severity based on change percentage
        if abs(change_percentage) > 50:
            severity = "CRITICAL"
        elif abs(change_percentage) > 25:
            severity = "WARNING"
        else:
            severity = "INFO"
        
        description = f"KPI change: {metric_name} changed by {change_percentage:.2f}% (from {old_value:.2f} to {new_value:.2f})"
        
        entry = AuditLogEntry(
            id=None,
            timestamp=datetime.now(),
            event_type='KPI_CHANGE',
            metric_name=metric_name,
            event_description=description,
            old_value=old_value,
            new_value=new_value,
            quality_score_before=None,
            quality_score_after=None,
            severity=severity,
            source='AUTOMATED',
            metadata=metadata or {},
            session_id=metadata.get('session_id') if metadata else None
        )
        
        self._save_log_entry(entry)
    
    def log_anomaly_detection(self, metric_name: str, anomaly_score: float, 
                            detected_value: float, severity: str, description: str,
                            metadata: Optional[Dict] = None):
        """Log anomaly detection events"""
        entry = AuditLogEntry(
            id=None,
            timestamp=datetime.now(),
            event_type='ANOMALY_DETECTED',
            metric_name=metric_name,
            event_description=description,
            old_value=None,
            new_value=detected_value,
            quality_score_before=None,
            quality_score_after=None,
            severity=severity,
            source='AUTOMATED',
            metadata={
                'anomaly_score': anomaly_score,
                'detected_value': detected_value,
                **(metadata or {})
            },
            session_id=metadata.get('session_id') if metadata else None
        )
        
        self._save_log_entry(entry)
    
    def log_trust_score_update(self, metric_name: str, old_score: float, new_score: float,
                              factors: Optional[Dict] = None, metadata: Optional[Dict] = None):
        """Log trust score updates"""
        score_change = new_score - old_score
        if abs(score_change) > 10:
            severity = "WARNING"
        else:
            severity = "INFO"
        
        description = f"Trust score update: {metric_name} changed from {old_score:.2f}% to {new_score:.2f}%"
        
        entry = AuditLogEntry(
            id=None,
            timestamp=datetime.now(),
            event_type='TRUST_SCORE_UPDATE',
            metric_name=metric_name,
            event_description=description,
            old_value=old_score,
            new_value=new_score,
            quality_score_before=old_score,
            quality_score_after=new_score,
            severity=severity,
            source='AUTOMATED',
            metadata=metadata or {},
            session_id=metadata.get('session_id') if metadata else None
        )
        
        self._save_log_entry(entry)
    
    def log_system_event(self, event_description: str, severity: str = "INFO",
                        metadata: Optional[Dict] = None):
        """Log system-level events"""
        entry = AuditLogEntry(
            id=None,
            timestamp=datetime.now(),
            event_type='SYSTEM_EVENT',
            metric_name="SYSTEM",
            event_description=event_description,
            old_value=None,
            new_value=None,
            quality_score_before=None,
            quality_score_after=None,
            severity=severity,
            source='SYSTEM',
            metadata=metadata or {}
        )
        
        self._save_log_entry(entry)
    
    def _save_log_entry(self, entry: AuditLogEntry):
        """Save audit log entry to database"""
        with self.lock:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute('''
                    INSERT INTO audit_logs (
                        timestamp, event_type, metric_name, event_description,
                        old_value, new_value, quality_score_before, quality_score_after,
                        severity, source, metadata, user_id, session_id
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    entry.timestamp.isoformat(),
                    entry.event_type,
                    entry.metric_name,
                    entry.event_description,
                    entry.old_value,
                    entry.new_value,
                    entry.quality_score_before,
                    entry.quality_score_after,
                    entry.severity,
                    entry.source,
                    json.dumps(entry.metadata),
                    entry.user_id,
                    entry.session_id
                ))
    
    def get_audit_logs(self, start_time: Optional[datetime] = None, 
                      end_time: Optional[datetime] = None,
                      event_type: Optional[str] = None,
                      metric_name: Optional[str] = None,
                      severity: Optional[str] = None,
                      limit: int = 100) -> List[AuditLogEntry]:
        """Retrieve audit logs with filtering"""
        
        # Default time range: last 24 hours
        if start_time is None:
            start_time = datetime.now() - timedelta(hours=24)
        if end_time is None:
            end_time = datetime.now()
        
        query = "SELECT * FROM audit_logs WHERE timestamp BETWEEN ? AND ?"
        params = [start_time.isoformat(), end_time.isoformat()]
        
        if event_type:
            query += " AND event_type = ?"
            params.append(event_type)
        
        if metric_name:
            query += " AND metric_name = ?"
            params.append(metric_name)
        
        if severity:
            query += " AND severity = ?"
            params.append(severity)
        
        query += " ORDER BY timestamp DESC LIMIT ?"
        params.append(limit)
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(query, params)
            rows = cursor.fetchall()
            
            # Get column names
            column_names = [description[0] for description in cursor.description]
            
            entries = []
            for row in rows:
                entry_dict = dict(zip(column_names, row))
                
                # Parse metadata JSON
                if entry_dict['metadata']:
                    try:
                        entry_dict['metadata'] = json.loads(entry_dict['metadata'])
                    except json.JSONDecodeError:
                        entry_dict['metadata'] = {}
                
                # Convert to AuditLogEntry object
                entry = AuditLogEntry(
                    id=entry_dict['id'],
                    timestamp=datetime.fromisoformat(entry_dict['timestamp']),
                    event_type=entry_dict['event_type'],
                    metric_name=entry_dict['metric_name'],
                    event_description=entry_dict['event_description'],
                    old_value=entry_dict['old_value'],
                    new_value=entry_dict['new_value'],
                    quality_score_before=entry_dict['quality_score_before'],
                    quality_score_after=entry_dict['quality_score_after'],
                    severity=entry_dict['severity'],
                    source=entry_dict['source'],
                    metadata=entry_dict['metadata'],
                    user_id=entry_dict['user_id'],
                    session_id=entry_dict['session_id']
                )
                entries.append(entry)
        
        return entries
    
    def get_audit_summary(self, hours: int = 24) -> Dict[str, Any]:
        """Get audit log summary for the specified time period"""
        
        start_time = datetime.now() - timedelta(hours=hours)
        logs = self.get_audit_logs(start_time=start_time, limit=10000)
        
        if not logs:
            return {
                'total_events': 0,
                'event_type_breakdown': {},
                'severity_breakdown': {},
                'metric_breakdown': {},
                'recent_critical_events': [],
                'avg_events_per_hour': 0.0
            }
        
        # Event type breakdown
        event_type_counts = {}
        severity_counts = {}
        metric_counts = {}
        
        recent_critical = []
        
        for log in logs:
            event_type_counts[log.event_type] = event_type_counts.get(log.event_type, 0) + 1
            severity_counts[log.severity] = severity_counts.get(log.severity, 0) + 1
            metric_counts[log.metric_name] = metric_counts.get(log.metric_name, 0) + 1
            
            if log.severity == 'CRITICAL':
                recent_critical.append({
                    'timestamp': log.timestamp.isoformat(),
                    'event_type': log.event_type,
                    'metric_name': log.metric_name,
                    'description': log.event_description
                })
        
        # Sort recent critical events by timestamp
        recent_critical.sort(key=lambda x: x['timestamp'], reverse=True)
        
        return {
            'total_events': len(logs),
            'period_hours': hours,
            'event_type_breakdown': event_type_counts,
            'severity_breakdown': severity_counts,
            'metric_breakdown': dict(sorted(metric_counts.items(), key=lambda x: x[1], reverse=True)),
            'recent_critical_events': recent_critical[:10],  # Top 10 recent critical events
            'avg_events_per_hour': len(logs) / hours if hours > 0 else 0
        }
    
    def export_audit_logs(self, file_path: str, start_time: Optional[datetime] = None,
                         end_time: Optional[datetime] = None) -> bool:
        """Export audit logs to CSV file"""
        
        logs = self.get_audit_logs(start_time=start_time, end_time=end_time, limit=100000)
        
        if not logs:
            return False
        
        # Convert to DataFrame
        data = []
        for log in logs:
            row = {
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
                'user_id': log.user_id,
                'session_id': log.session_id,
                'metadata': json.dumps(log.metadata)
            }
            data.append(row)
        
        df = pd.DataFrame(data)
        df.to_csv(file_path, index=False)
        return True
    
    def clean_old_logs(self, retention_days: int = 30):
        """Clean audit logs older than specified retention period"""
        
        cutoff_time = datetime.now() - timedelta(days=retention_days)
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("DELETE FROM audit_logs WHERE timestamp < ?", 
                                (cutoff_time.isoformat(),))
            deleted_count = cursor.rowcount
            
            if deleted_count > 0:
                self.log_system_event(f"Cleaned {deleted_count} audit log entries older than {retention_days} days", 
                                    severity="INFO")
        
        return deleted_count