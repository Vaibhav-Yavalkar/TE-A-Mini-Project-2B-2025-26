import mysql.connector
import pandas as pd
import os
import random
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Database configuration - YOU MUST UPDATE THESE VALUES
db_config = {
    'host': 'localhost',
    'user': 'root',        # REPLACE WITH YOUR MYSQL USERNAME
    'password': 'NewPassword123',        # REPLACE WITH YOUR MYSQL PASSWORD
    'database': 'lookify_db'
}

def get_db_connection():
    try:
        conn = mysql.connector.connect(**db_config)
        return conn
    except mysql.connector.Error as err:
        print(f"Error connecting to database: {err}")
        return None

@app.route('/signup', methods=['POST'])
def signup():
    data = request.get_json()
    
    name = data.get('name')
    email = data.get('email')
    password = data.get('password')

    if not all([name, email, password]):
        return jsonify({"success": False, "error": "Missing required fields"}), 400

    conn = get_db_connection()
    if not conn:
        return jsonify({"success": False, "error": "Database connection failed"}), 500

    cursor = conn.cursor(dictionary=True)
    
    try:
        # Check if user already exists
        cursor.execute("SELECT id FROM users WHERE email = %s", (email,))
        if cursor.fetchone():
            return jsonify({"success": False, "error": "Email already registered"}), 409

        # Insert new user
        sql = "INSERT INTO users (full_name, email, password_hash) VALUES (%s, %s, %s)"
        cursor.execute(sql, (name, email, password))
        conn.commit()
        
        user_id = cursor.lastrowid
        return jsonify({
            "success": True, 
            "message": "User registered successfully", 
            "user": {"id": user_id, "name": name, "email": email}
        }), 201

    except mysql.connector.Error as err:
        return jsonify({"success": False, "error": str(err)}), 500
    
    finally:
        cursor.close()
        conn.close()

@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')

    if not all([email, password]):
        return jsonify({"success": False, "error": "Missing email or password"}), 400

    conn = get_db_connection()
    if not conn:
        return jsonify({"success": False, "error": "Database connection failed"}), 500

    cursor = conn.cursor(dictionary=True)
    
    try:
        cursor.execute("SELECT * FROM users WHERE email = %s AND password_hash = %s", (email, password))
        user = cursor.fetchone()
        
        if user:
            return jsonify({
                "success": True, 
                "user": {
                    "id": user['id'], 
                    "name": user['full_name'], 
                    "email": user['email']
                }
            })
        else:
            return jsonify({"success": False, "error": "Invalid email or password"}), 401

    except mysql.connector.Error as err:
        return jsonify({"success": False, "error": str(err)}), 500
    
    finally:
        cursor.close()
        conn.close()

# ---------------- PRODUCT RECOMMENDATIONS (NEW) ----------------
STYLES_CSV = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fashion-dataset', 'styles.csv')

@app.route('/images/<path:filename>')
def serve_image(filename):
    return send_from_directory('images', filename)

@app.route('/recommendations', methods=['GET'])
def get_recommendations():
    gender = request.args.get('gender')
    usage = request.args.get('usage')
    category = request.args.get('category')
    article_type = request.args.get('articleType')
    
    # Clean articleType (handle "Premium Jeans" etc)
    if article_type:
        article_type = article_type.replace('Premium', '').replace('premium', '').strip()
    
    try:
        if not os.path.exists(STYLES_CSV):
            print(f"CRITICAL: Dataset not found at {STYLES_CSV}")
            return jsonify({"success": False, "error": "Dataset missing"}), 500
            
        df = pd.read_csv(STYLES_CSV, on_bad_lines='skip')
        print(f"Loaded dataset: {len(df)} rows. Filtering for: gender={gender}, type={article_type}")
        
        # Filtering logic
        if gender and gender != 'null':
            df = df[df['gender'].str.strip().str.lower() == gender.lower()]
        if usage and usage != 'null':
            df = df[df['usage'].str.strip().str.lower() == usage.lower()]
        if category and category != 'null':
            df = df[df['masterCategory'].str.strip().str.lower() == category.lower()]
        if article_type and article_type != 'null':
            # Use contains with case-insensitive for more flexibility
            df = df[df['articleType'].str.contains(article_type, case=False, na=False)]
            
        total_found = len(df)
        if df.empty:
            return jsonify({"success": True, "products": [], "count": 0})

        # Return 100 random items from results
        sample_size = min(total_found, 100)
        df_sample = df.sample(sample_size).fillna("")
        results = df_sample.to_dict(orient='records')
        
        # Add full image path and price
        for item in results:
            item['image_url'] = f"http://127.0.0.1:5000/images/{item['id']}.jpg"
            item['price'] = random.randint(999, 4999)
            
        return jsonify({
            "success": True, 
            "products": results,
            "count": total_found
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

if __name__ == '__main__':
    print("Starting Flask server on http://localhost:5000")
    print("Ensure your MySQL server is running and the 'lookify_db' database exists.")
    app.run(debug=True, port=5000)
