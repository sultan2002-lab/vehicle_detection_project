from flask import Flask, render_template
import mysql.connector
from datetime import datetime

app = Flask(__name__, template_folder='../templates', static_folder='../static')

# MySQL Database Configuration
DB_CONFIG = {
    'host': 'localhost',
    'user': 'mohdsultan',          # Tumhara MySQL username
    'password': 'lucknow',          # Tumhara MySQL password (agar hai to)
    'database': 'traffic_detection'
}

# Test route - Check if Flask is working
@app.route('/')
def home():
    return render_template('index.html')

# Route to fetch all sessions from database
@app.route('/sessions')
def sessions():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor(dictionary=True)
        
        query = "SELECT * FROM detection_sessions ORDER BY start_time DESC"
        cursor.execute(query)
        sessions_data = cursor.fetchall()
        
        cursor.close()
        conn.close()
        
        return {"status": "success", "data": sessions_data}
    
    except Exception as e:
        return {"status": "error", "message": str(e)}

if __name__ == '__main__':
    app.run(debug=True, port=5000)
