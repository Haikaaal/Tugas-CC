from flask import Flask, jsonify, render_template_string
import mysql.connector
import time
import random
import os
from influxdb_client import InfluxDBClient, Point
from influxdb_client.client.write_api import SYNCHRONOUS
from datetime import datetime

app = Flask(__name__)

DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'mysql'),
    'database': os.getenv('DB_NAME', 'monitoring'),
    'user': os.getenv('DB_USER', 'monitor'),
    'password': os.getenv('DB_PASS', 'monitorpass')
}

INFLUX_URL = os.getenv('INFLUX_URL', 'http://influxdb:8086')
INFLUX_TOKEN = os.getenv('INFLUX_TOKEN', 'my-super-secret-auth-token')
INFLUX_ORG = os.getenv('INFLUX_ORG', 'monitoring')
INFLUX_BUCKET = os.getenv('INFLUX_BUCKET', 'metrics')

def init_database():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS system_logs (
                id INT AUTO_INCREMENT PRIMARY KEY,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                service VARCHAR(100),
                status VARCHAR(50),
                message TEXT,
                response_time DECIMAL(10,3)
            )
        """)
        
        conn.commit()
        conn.close()
        print("Database initialized successfully")
    except Exception as e:
        print(f"Database initialization error: {e}")

def write_to_influx(measurement, fields, tags=None):
    try:
        client = InfluxDBClient(url=INFLUX_URL, token=INFLUX_TOKEN, org=INFLUX_ORG)
        write_api = client.write_api(write_options=SYNCHRONOUS)
        
        point = Point(measurement)
        if tags:
            for key, value in tags.items():
                point = point.tag(key, value)
        for key, value in fields.items():
            point = point.field(key, value)
            
        write_api.write(bucket=INFLUX_BUCKET, org=INFLUX_ORG, record=point)
        client.close()
    except Exception as e:
        print(f"InfluxDB write error: {e}")

def log_to_mysql(service, status, message, response_time):
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        query = """
            INSERT INTO system_logs (service, status, message, response_time)
            VALUES (%s, %s, %s, %s)
        """
        cursor.execute(query, (service, status, message, response_time))
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"MySQL log error: {e}")

@app.route('/')
def home():
    html_template = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>DevOps Monitoring</title>
        <meta http-equiv="refresh" content="30">
        <style>
            body { font-family: Arial, sans-serif; margin: 40px; background-color: #f5f5f5; }
            .header { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                     color: white; padding: 20px; border-radius: 10px; margin-bottom: 30px; }
            .card { background: white; padding: 20px; margin: 15px 0; border-radius: 8px; 
                   box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
            .metric { display: inline-block; margin: 10px; padding: 15px; 
                     background: #e3f2fd; border-radius: 8px; min-width: 150px; text-align: center; }
            .status-ok { color: #4caf50; }
            .status-warn { color: #ff9800; }
            .btn { background: #2196f3; color: white; padding: 10px 20px; 
                  border: none; border-radius: 5px; cursor: pointer; margin: 5px; }
            .btn:hover { background: #1976d2; }
        </style>
    </head>
    <body>
        <div class="header">
            <h1>Simple DevOps Monitoring Stack</h1>
            <p>Real-time monitoring dashboard for your applications</p>
        </div>
        
        <div class="card">
            <h2>System Health</h2>
            <div class="metric">
                <h3>Web App</h3>
                <span class="status-ok">✅ Healthy</span>
            </div>
            <div class="metric">
                <h3>Database</h3>
                <span class="status-ok">✅ Connected</span>
            </div>
            <div class="metric">
                <h3>InfluxDB</h3>
                <span class="status-ok">✅ Active</span>
            </div>
        </div>
        
        <div class="card">
            <h2>Quick Actions</h2>
            <button class="btn" onclick="location.href='/health'">Health Check</button>
            <button class="btn" onclick="location.href='/metrics'">View Metrics</button>
            <button class="btn" onclick="location.href='/logs'">View Logs</button>
            <button class="btn" onclick="window.open('http://localhost:8086', '_blank')">InfluxDB Admin</button>
        </div>
        
        <div class="card">
            <h2>Application Info</h2>
            <p><strong>Version:</strong> 1.0.1</p>
            <p><strong>Last Updated:</strong> {{ timestamp }}</p>
            <p><strong>Services:</strong> Flask + MySQL + InfluxDB + Nginx</p>
        </div>
    </body>
    </html>
    """
    return render_template_string(html_template, timestamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S'))

@app.route('/health')
def health_check():
    start_time = time.time()
    
    health_status = {
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'services': {}
    }
    
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        conn.close()
        health_status['services']['mysql'] = 'healthy'
        mysql_status = 'healthy'
    except:
        health_status['services']['mysql'] = 'unhealthy'
        mysql_status = 'unhealthy'

    health_status['services']['influxdb'] = 'healthy'
    
    response_time = round((time.time() - start_time) * 1000, 2)
    health_status['response_time_ms'] = response_time
    
    log_to_mysql('health_check', 'success', 'Health check completed', response_time)
    write_to_influx('health_check', 
                   {'response_time': response_time, 'status': 1},
                   {'service': 'webapp'})
    
    return jsonify(health_status)

@app.route('/metrics')
def get_metrics():
    cpu_usage = round(random.uniform(10, 90), 2)
    memory_usage = round(random.uniform(30, 80), 2)
    disk_usage = round(random.uniform(20, 70), 2)
    
    write_to_influx('system_metrics', {
        'cpu_usage': cpu_usage,
        'memory_usage': memory_usage,
        'disk_usage': disk_usage
    }, {'host': 'webapp'})
    
    return jsonify({
        'timestamp': datetime.now().isoformat(),
        'cpu_usage_percent': cpu_usage,
        'memory_usage_percent': memory_usage,
        'disk_usage_percent': disk_usage,
        'active_connections': random.randint(10, 50)
    })

@app.route('/logs')
def get_logs():
    """Get recent logs from MySQL"""
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute("""
            SELECT * FROM system_logs 
            ORDER BY timestamp DESC 
            LIMIT 10
        """)
        
        logs = cursor.fetchall()
        conn.close()
        
        return jsonify({'logs': logs})
    except Exception as e:
        return jsonify({'error': str(e)})

if __name__ == '__main__':
    time.sleep(10)
    init_database()
    app.run(host='0.0.0.0', port=5000, debug=True)
