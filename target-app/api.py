#!/usr/bin/env python3
"""
Simple Flask API for load testing with Locust
"""
from flask import Flask, jsonify, request
import time
import random
import uuid

app = Flask(__name__)

# In-memory storage for demo purposes
users = {}

@app.route('/')
def home():
    return app.send_static_file('index.html')

@app.route('/api/health')
def health():
    return jsonify({"status": "healthy", "timestamp": time.time()})

@app.route('/api/users', methods=['GET'])
def get_users():
    return jsonify({"users": list(users.values())})

@app.route('/api/users', methods=['POST'])
def create_user():
    data = request.get_json() or {}
    user_id = str(uuid.uuid4())
    user = {
        "id": user_id,
        "name": data.get("name", f"User {user_id[:8]}"),
        "email": data.get("email", f"user{user_id[:8]}@example.com"),
        "created_at": time.time()
    }
    users[user_id] = user
    return jsonify(user), 201

@app.route('/api/users/<user_id>', methods=['GET'])
def get_user(user_id):
    if user_id not in users:
        return jsonify({"error": "User not found"}), 404
    return jsonify(users[user_id])

@app.route('/api/users/<user_id>', methods=['PUT'])
def update_user(user_id):
    if user_id not in users:
        return jsonify({"error": "User not found"}), 404
    
    data = request.get_json() or {}
    users[user_id].update(data)
    return jsonify(users[user_id])

@app.route('/api/users/<user_id>', methods=['DELETE'])
def delete_user(user_id):
    if user_id not in users:
        return jsonify({"error": "User not found"}), 404
    
    del users[user_id]
    return jsonify({"message": "User deleted"}), 200

@app.route('/api/slow')
def slow_endpoint():
    # Simulate slow response (2-5 seconds)
    delay = random.uniform(2, 5)
    time.sleep(delay)
    return jsonify({"message": f"Slow response after {delay:.2f}s"})

@app.route('/api/error')
def error_endpoint():
    # Simulate server error
    return jsonify({"error": "Internal server error"}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=80, debug=True)
