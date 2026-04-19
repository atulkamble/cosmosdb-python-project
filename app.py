from flask import Flask, render_template, request, jsonify
from flask_socketio import SocketIO, emit

from cosmos import runDemo, create_item, read_item, update_item, delete_item, list_items

import os

app = Flask(__name__)

socket = SocketIO(
    app,
    cors_allowed_origins="*",
    transports=["websocket", "polling"]
)

@app.route("/")
def index():
    return render_template("index.html")


# --- CRUD API Endpoints ---

@app.route("/api/items", methods=["GET"])
def api_list_items():
    category = request.args.get("category")
    try:
        items = list_items(category=category if category else None)
        return jsonify({"success": True, "items": items})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/items", methods=["POST"])
def api_create_item():
    data = request.get_json()
    if not data:
        return jsonify({"success": False, "error": "No JSON body provided"}), 400
    try:
        item = create_item(data)
        return jsonify({"success": True, "item": item}), 201
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/items/<item_id>", methods=["GET"])
def api_read_item(item_id):
    partition_key = request.args.get("partitionKey", "")
    if not partition_key:
        return jsonify({"success": False, "error": "partitionKey query param required"}), 400
    try:
        item = read_item(item_id, partition_key)
        if item is None:
            return jsonify({"success": False, "error": "Item not found"}), 404
        return jsonify({"success": True, "item": item})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/items/<item_id>", methods=["PUT"])
def api_update_item(item_id):
    data = request.get_json()
    if not data:
        return jsonify({"success": False, "error": "No JSON body provided"}), 400
    data["id"] = item_id
    try:
        item = update_item(data)
        return jsonify({"success": True, "item": item})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/items/<item_id>", methods=["DELETE"])
def api_delete_item(item_id):
    partition_key = request.args.get("partitionKey", "")
    if not partition_key:
        return jsonify({"success": False, "error": "partitionKey query param required"}), 400
    try:
        result = delete_item(item_id, partition_key)
        if not result:
            return jsonify({"success": False, "error": "Item not found"}), 404
        return jsonify({"success": True, "message": "Item deleted"})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@socket.on("start", namespace="/cosmos-db-nosql")
def start(data):
    emitOutput("Current Status:\tStarting...")
    runDemo(emitOutput)


def emitOutput(message, isCode=False):
    emit("new_message", {"message": message, "code": isCode})


if __name__ == "__main__":
    socket.run(
        app,
        port=os.getenv("PORT", default=5000),
        debug=os.getenv("DEBUG", default=True),
    )
