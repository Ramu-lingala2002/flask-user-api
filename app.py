from flask import Flask, jsonify, request

app = Flask(__name__)

# In-memory "database"
users = {}
next_id = 1

def get_next_id():
    global next_id
    nid = next_id
    next_id += 1
    return nid

@app.route("/", methods=["GET"])
def index():
    return jsonify({"message": "Flask Users API is running"}), 200

@app.route("/users", methods=["GET"])
def get_users():
    return jsonify(list(users.values())), 200

@app.route("/users/<int:user_id>", methods=["GET"])
def get_user(user_id):
    user = users.get(user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404
    return jsonify(user), 200

@app.route("/users", methods=["POST"])
def create_user():
    if not request.is_json:
        return jsonify({"error": "Request must be JSON"}), 400
    data = request.get_json()
    name = data.get("name")
    email = data.get("email")
    if not name or not email:
        return jsonify({"error": "name and email required"}), 400

    for u in users.values():
        if u["email"] == email:
            return jsonify({"error": "Email already exists"}), 409

    uid = get_next_id()
    user = {"id": uid, "name": name, "email": email}
    users[uid] = user
    return jsonify(user), 201

@app.route("/users/<int:user_id>", methods=["PUT"])
def update_user(user_id):
    if not request.is_json:
        return jsonify({"error": "Request must be JSON"}), 400
    user = users.get(user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404

    data = request.get_json()
    name = data.get("name", user["name"])
    email = data.get("email", user["email"])

    if email != user["email"]:
        for uid, u in users.items():
            if u["email"] == email and uid != user_id:
                return jsonify({"error": "Email already exists"}), 409

    user["name"] = name
    user["email"] = email
    users[user_id] = user
    return jsonify(user), 200

@app.route("/users/<int:user_id>", methods=["DELETE"])
def delete_user(user_id):
    if user_id not in users:
        return jsonify({"error": "User not found"}), 404
    deleted = users.pop(user_id)
    return jsonify({"message": f"Deleted user {user_id}", "user": deleted}), 200

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
