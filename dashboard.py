"""
Real-time E-commerce Analytics Dashboard
Live dashboard showing KPIs, data quality, trust scores, anomalies, and audit logs
"""

import dash
from dash import dcc, html, Input, Output, State, dash_table
import dash_bootstrap_components as dbc
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import requests
import json
import time
import threading
from typing import Dict, List, Optional

# API Configuration
API_BASE_URL = "http://localhost:5000"

class DashboardManager:
    """Manages dashboard data and real-time updates"""
    
    def __init__(self):
        self.current_data = {}
        self.historical_data = []
        self.trust_scores = {}
        self.anomalies = {}
        self.audit_logs = []
        self.data_quality = {}
        self.system_status = {}
        self.last_update = None
        
        # Update interval (seconds)
        self.update_interval = 5
        
    def fetch_api_data(self, endpoint: str, params: Dict = None) -> Optional[Dict]:
        """Fetch data from API endpoint"""
        try:
            url = f"{API_BASE_URL}{endpoint}"
            response = requests.get(url, params=params, timeout=5)
            if response.status_code == 200:
                return response.json()
            else:
                print(f"API Error: {response.status_code} - {endpoint}")
                return None
        except Exception as e:
            print(f"API Connection Error: {e}")
            return None
    
    def update_all_data(self):
        """Fetch all dashboard data from API"""
        # Fetch current status
        status = self.fetch_api_data('/status')
        if status:
            self.system_status = status
            
        # Fetch current metrics
        metrics = self.fetch_api_data('/metrics/current')
        if metrics:
            self.current_data = metrics
            
        # Fetch historical data (last 24 hours)
        historical = self.fetch_api_data('/metrics/historical', {'hours': 24, 'limit': 100})
        if historical and 'data' in historical:
            self.historical_data = historical['data']
            
        # Fetch trust scores
        trust = self.fetch_api_data('/trust/scores')
        if trust:
            self.trust_scores = trust
            
        # Fetch anomalies
        anomalies = self.fetch_api_data('/anomalies')
        if anomalies:
            self.anomalies = anomalies
            
        # Fetch data quality
        quality = self.fetch_api_data('/validation/quality')
        if quality:
            self.data_quality = quality
            
        # Fetch recent audit logs
        logs = self.fetch_api_data('/audit/logs', {'hours': 24, 'limit': 50})
        if logs and 'logs' in logs:
            self.audit_logs = logs['logs']
            
        self.last_update = datetime.now()

# Initialize dashboard manager
dashboard_manager = DashboardManager()

# Dash App
app = dash.Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP])
app.title = "E-commerce Analytics Dashboard"

# Dashboard Layout Components
def create_kpi_card(title: str, value: str, subtitle: str = "", color: str = "primary"):
    """Create a KPI card component"""
    return dbc.Card([
        dbc.CardBody([
            html.H4(title, className="card-title"),
            html.H2(value, className=f"text-{color}"),
            html.P(subtitle, className="card-text text-muted")
        ])
    ], className="mb-3")

def create_trust_score_gauge(score: float, title: str = "Overall Trust Score"):
    """Create a gauge chart for trust score"""
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=score,
        domain={'x': [0, 1], 'y': [0, 1]},
        title={'text': title},
        delta={'reference': 70},
        gauge={
            'axis': {'range': [None, 100]},
            'bar': {'color': "darkblue"},
            'steps': [
                {'range': [0, 50], 'color': "lightgray"},
                {'range': [50, 70], 'color': "yellow"},
                {'range': [70, 85], 'color': "lightgreen"},
                {'range': [85, 100], 'color': "green"}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': 90
            }
        }
    ))
    
    fig.update_layout(height=250, margin=dict(l=10, r=10, t=40, b=10))
    return fig

def create_anomaly_alert(anomaly_data: List[Dict]) -> dbc.Alert:
    """Create anomaly alert component"""
    if not anomaly_data:
        return dbc.Alert("No recent anomalies detected", color="success")
    
    # Sort by severity
    severity_order = {"CRITICAL": 4, "HIGH": 3, "MEDIUM": 2, "LOW": 1}
    sorted_anomalies = sorted(anomaly_data, 
                            key=lambda x: severity_order.get(x.get('severity', 'LOW'), 0), 
                            reverse=True)
    
    alert_color = "danger" if any(a.get('severity') == 'CRITICAL' for a in anomaly_data) else "warning"
    
    return dbc.Alert([
        html.H5("🚨 Anomaly Alerts", className="alert-heading"),
        html.Ul([
            html.Li([
                html.Strong(f"{a.get('metric', 'Unknown')}: "),
                f"{a.get('description', 'Unknown issue')} (Severity: {a.get('severity', 'Unknown')})"
            ]) for a in sorted_anomalies[:5]  # Show top 5
        ])
    ], color=alert_color, dismissable=True)

def create_metrics_chart():
    """Create time series chart for key metrics"""
    if not dashboard_manager.historical_data:
        fig = go.Figure()
        fig.add_annotation(text="No historical data available", 
                          xref="paper", yref="paper", x=0.5, y=0.5, showarrow=False)
        fig.update_layout(title="Historical Metrics", height=400)
        return fig
    
    df = pd.DataFrame(dashboard_manager.historical_data)
    
    if 'timestamp' not in df.columns:
        fig = go.Figure()
        fig.add_annotation(text="Invalid data format", 
                          xref="paper", yref="paper", x=0.5, y=0.5, showarrow=False)
        fig.update_layout(title="Historical Metrics", height=400)
        return fig
    
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    
    # Create subplots
    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=('Revenue & Orders', 'Conversion Rate & Traffic', 'AOV & Bounce Rate', 'Key Metrics'),
        specs=[[{"secondary_y": True}, {"secondary_y": True}],
               [{"secondary_y": True}, {"secondary_y": True}]]
    )
    
    # Revenue and Orders
    if 'revenue' in df.columns:
        fig.add_trace(go.Scatter(x=df['timestamp'], y=df['revenue'], 
                               name='Revenue', line=dict(color='blue')), row=1, col=1)
    if 'orders' in df.columns:
        fig.add_trace(go.Scatter(x=df['timestamp'], y=df['orders'], 
                               name='Orders', line=dict(color='red')), row=1, col=1)
    
    # Conversion Rate and Traffic
    if 'conversion_rate' in df.columns:
        fig.add_trace(go.Scatter(x=df['timestamp'], y=df['conversion_rate'], 
                               name='Conversion Rate', line=dict(color='green')), row=1, col=2)
    if 'traffic' in df.columns:
        fig.add_trace(go.Scatter(x=df['timestamp'], y=df['traffic'], 
                               name='Traffic', line=dict(color='orange')), row=1, col=2)
    
    # AOV and Bounce Rate
    if 'avg_order_value' in df.columns:
        fig.add_trace(go.Scatter(x=df['timestamp'], y=df['avg_order_value'], 
                               name='AOV', line=dict(color='purple')), row=2, col=1)
    if 'bounce_rate' in df.columns:
        fig.add_trace(go.Scatter(x=df['timestamp'], y=df['bounce_rate'], 
                               name='Bounce Rate', line=dict(color='brown')), row=2, col=1)
    
    fig.update_layout(height=600, title_text="E-commerce Metrics Over Time", showlegend=True)
    fig.update_xaxes(title_text="Time")
    fig.update_yaxes(title_text="Value")
    
    return fig

def create_data_quality_chart():
    """Create data quality overview chart"""
    if not dashboard_manager.data_quality:
        fig = go.Figure()
        fig.add_annotation(text="No data quality information available", 
                          xref="paper", yref="paper", x=0.5, y=0.5, showarrow=False)
        fig.update_layout(title="Data Quality Assessment", height=300)
        return fig
    
    # Create quality score breakdown
    quality_score = dashboard_manager.data_quality.get('quality_score', 0)
    
    fig = go.Figure(go.Indicator(
        mode="number+progress",
        value=quality_score,
        title={"text": "Data Quality Score"},
        gauge={
            'axis': {'range': [None, 100]},
            'bar': {'color': "darkgreen"},
            'steps': [
                {'range': [0, 60], 'color': "lightgray"},
                {'range': [60, 80], 'color': "yellow"},
                {'range': [80, 95], 'color': "lightgreen"},
                {'range': [95, 100], 'color': "green"}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': 90
            }
        }
    ))
    
    fig.update_layout(height=300)
    return fig

def create_audit_logs_table():
    """Create audit logs table"""
    if not dashboard_manager.audit_logs:
        return html.Div("No audit logs available", className="text-muted")
    
    # Convert to DataFrame for table
    df = pd.DataFrame(dashboard_manager.audit_logs)
    
    # Format timestamp
    if 'timestamp' in df.columns:
        df['timestamp'] = pd.to_datetime(df['timestamp']).dt.strftime('%Y-%m-%d %H:%M:%S')
    
    # Create table
    table = dash_table.DataTable(
        data=df.to_dict('records'),
        columns=[{"name": col.replace('_', ' ').title(), "id": col} for col in df.columns],
        style_table={'height': '400px', 'overflowY': 'auto'},
        style_cell={
            'textAlign': 'left',
            'padding': '10px',
            'fontFamily': 'Arial',
            'fontSize': '12px'
        },
        style_header={
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight': 'bold'
        },
        style_data_conditional=[
            {
                'if': {'filter_query': '{severity} = CRITICAL'},
                'backgroundColor': '#ffebee',
                'color': 'black',
            },
            {
                'if': {'filter_query': '{severity} = HIGH'},
                'backgroundColor': '#fff3e0',
                'color': 'black',
            }
        ],
        page_size=10
    )
    
    return table

# Main Dashboard Layout
app.layout = dbc.Container([
    # Header
    dbc.Row([
        dbc.Col([
            html.H1("E-commerce Analytics Dashboard", className="text-center text-primary mb-3"),
            html.P("Real-time business intelligence with data quality and trust scoring", 
                   className="text-center text-muted mb-4")
        ])
    ]),
    
    # Status Bar
    dbc.Row([
        dbc.Col([
            html.Div(id="system-status", className="alert alert-info")
        ])
    ]),
    
    # Main KPI Cards
    dbc.Row([
        dbc.Col([
            create_kpi_card("Revenue", "-", "$", "primary"),
            html.Div(id="revenue-value")
        ], width=3),
        dbc.Col([
            create_kpi_card("Orders", "-", "Count", "success"),
            html.Div(id="orders-value")
        ], width=3),
        dbc.Col([
            create_kpi_card("Conversion Rate", "-", "%", "info"),
            html.Div(id="conversion-value")
        ], width=3),
        dbc.Col([
            create_kpi_card("Trust Score", "-", "%", "warning"),
            html.Div(id="trust-score")
        ], width=3)
    ], className="mb-4"),
    
    # Trust Score and Data Quality
    dbc.Row([
        dbc.Col([
            dcc.Graph(id="trust-score-gauge")
        ], width=6),
        dbc.Col([
            dcc.Graph(id="data-quality-gauge")
        ], width=6)
    ], className="mb-4"),
    
    # Anomaly Alerts
    dbc.Row([
        dbc.Col([
            html.H4("🚨 Anomaly Detection", className="mb-3"),
            html.Div(id="anomaly-alerts")
        ], width=12)
    ], className="mb-4"),
    
    # Charts
    dbc.Row([
        dbc.Col([
            dcc.Graph(id="metrics-chart")
        ], width=12)
    ], className="mb-4"),
    
    # Audit Logs
    dbc.Row([
        dbc.Col([
            html.H4("📋 Audit Log", className="mb-3"),
            html.Div(id="audit-logs-table")
        ], width=12)
    ]),
    
    # Auto-refresh interval
    dcc.Interval(
        id='interval-component',
        interval=5*1000,  # Update every 5 seconds
        n_intervals=0
    )
], fluid=True)

# Callbacks for real-time updates
@app.callback(
    [Output("system-status", "children"),
     Output("revenue-value", "children"),
     Output("orders-value", "children"),
     Output("conversion-value", "children"),
     Output("trust-score", "children"),
     Output("trust-score-gauge", "figure"),
     Output("data-quality-gauge", "figure"),
     Output("anomaly-alerts", "children"),
     Output("metrics-chart", "figure"),
     Output("audit-logs-table", "children")],
    [Input("interval-component", "n_intervals")]
)
def update_dashboard(n):
    """Update all dashboard components"""
    
    # Update data from API
    dashboard_manager.update_all_data()
    
    # System Status
    status_color = "success" if dashboard_manager.system_status.get('system_health') == 'healthy' else "danger"
    status_text = f"System Status: {dashboard_manager.system_status.get('system_health', 'Unknown').title()}"
    if dashboard_manager.last_update:
        status_text += f" | Last Update: {dashboard_manager.last_update.strftime('%H:%M:%S')}"
    status_component = html.Div(status_text, className=f"alert alert-{status_color}")
    
    # Current Metrics
    current = dashboard_manager.current_data
    
    # Revenue
    revenue = current.get('revenue', 0)
    if revenue:
        revenue_display = f"${revenue:,.2f}" if pd.notna(revenue) else "N/A"
    else:
        revenue_display = "N/A"
    
    # Orders
    orders = current.get('orders', 0)
    orders_display = f"{orders:,.0f}" if pd.notna(orders) else "N/A"
    
    # Conversion Rate
    conv_rate = current.get('conversion_rate', 0)
    conv_display = f"{conv_rate:.2f}%" if pd.notna(conv_rate) else "N/A"
    
    # Trust Score
    trust_overall = dashboard_manager.trust_scores.get('overall_score', 0)
    trust_display = f"{trust_overall:.1f}%" if trust_overall else "N/A"
    
    # Trust Score Gauge
    trust_gauge = create_trust_score_gauge(trust_overall, "KPI Trustworthiness")
    
    # Data Quality Gauge
    quality_score = dashboard_manager.data_quality.get('quality_score', 0)
    quality_gauge = create_data_quality_chart()
    
    # Anomaly Alerts
    anomaly_data = []
    anomalies = dashboard_manager.anomalies.get('anomalies', {})
    for metric, metric_anomalies in anomalies.items():
        for anomaly in metric_anomalies[:1]:  # Take first anomaly per metric
            anomaly_data.append(anomaly)
    
    anomaly_component = create_anomaly_alert(anomaly_data)
    
    # Metrics Chart
    metrics_fig = create_metrics_chart()
    
    # Audit Logs Table
    audit_table = create_audit_logs_table()
    
    return (status_component, 
            revenue_display, 
            orders_display, 
            conv_display, 
            trust_display,
            trust_gauge,
            quality_gauge,
            anomaly_component,
            metrics_fig,
            audit_table)

if __name__ == '__main__':
    print("Starting E-commerce Analytics Dashboard...")
    print("Dashboard will be available at: http://localhost:8050")
    print("Make sure the API server is running at http://localhost:5000")
    
    app.run(debug=True, host='0.0.0.0', port=8050)