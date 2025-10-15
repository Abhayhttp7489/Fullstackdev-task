from flask import Blueprint, current_app, jsonify, request
from bson.objectid import ObjectId
import uuid

overlays_bp = Blueprint("overlays", __name__)


def serialize(doc):
    # Convert _id to string id for responses
    d = dict(doc)
    d["id"] = str(d.get("_id"))
    if "_id" in d:
        del d["_id"]
    return d

def db_available():
    return getattr(current_app, "db", None) is not None


@overlays_bp.route("/", methods=["GET"])
def list_overlays():
    user_id = request.args.get("userId")
    if db_available():
        try:
            query = {"userId": user_id} if user_id else {}
            docs = list(current_app.db.overlays.find(query))
            return jsonify([serialize(d) for d in docs])
        except Exception:
            pass
    # Fallback: in-memory store
    mem = getattr(current_app, "overlays_mem", [])
    if user_id:
        mem = [d for d in mem if d.get("userId") == user_id]
    return jsonify([serialize(d) for d in mem])


@overlays_bp.route("/", methods=["POST"])
def create_overlay():
    data = request.get_json(force=True)
    required = ["name", "type", "content", "position", "size"]
    if any(k not in data for k in required):
        return jsonify({"error": "Missing required fields."}), 400
    doc = {
        "name": data["name"],
        "type": data["type"],  # 'text' | 'image'
        "content": data["content"],  # text content or image URL
        "position": data.get("position", {"x": 0, "y": 0}),
        "size": data.get("size", {"width": 100, "height": 50}),
        "opacity": data.get("opacity", 1.0),
        "rotation": data.get("rotation", 0),
        "zIndex": data.get("zIndex", 1),
        "userId": data.get("userId"),
    }
    if db_available():
        try:
            res = current_app.db.overlays.insert_one(doc)
            doc["_id"] = res.inserted_id
            return jsonify(serialize(doc)), 201
        except Exception:
            pass
    # Fallback: in-memory store
    doc["_id"] = str(uuid.uuid4())
    current_app.overlays_mem.append(doc)
    return jsonify(serialize(doc)), 201


@overlays_bp.route("/<overlay_id>", methods=["GET"])
def get_overlay(overlay_id):
    if db_available():
        try:
            doc = current_app.db.overlays.find_one({"_id": ObjectId(overlay_id)})
        except Exception:
            return jsonify({"error": "Invalid id"}), 400
        if not doc:
            return jsonify({"error": "Not found"}), 404
        return jsonify(serialize(doc))
    # Fallback: in-memory store
    mem = getattr(current_app, "overlays_mem", [])
    for d in mem:
        if str(d.get("_id")) == overlay_id:
            return jsonify(serialize(d))
    return jsonify({"error": "Not found"}), 404


@overlays_bp.route("/<overlay_id>", methods=["PUT"])
def update_overlay(overlay_id):
    data = request.get_json(force=True)
    update = {k: v for k, v in data.items() if k in {
        "name", "type", "content", "position", "size", "opacity", "rotation", "zIndex", "userId"
    }}
    if not update:
        return jsonify({"error": "No updatable fields provided"}), 400
    if db_available():
        try:
            oid = ObjectId(overlay_id)
        except Exception:
            return jsonify({"error": "Invalid id"}), 400
        res = current_app.db.overlays.update_one({"_id": oid}, {"$set": update})
        if res.matched_count == 0:
            return jsonify({"error": "Not found"}), 404
        doc = current_app.db.overlays.find_one({"_id": oid})
        return jsonify(serialize(doc))
    # Fallback: in-memory store
    mem = getattr(current_app, "overlays_mem", [])
    for i, d in enumerate(mem):
        if str(d.get("_id")) == overlay_id:
            mem[i] = {**d, **update}
            return jsonify(serialize(mem[i]))
    return jsonify({"error": "Not found"}), 404


@overlays_bp.route("/<overlay_id>", methods=["DELETE"])
def delete_overlay(overlay_id):
    if db_available():
        try:
            oid = ObjectId(overlay_id)
        except Exception:
            return jsonify({"error": "Invalid id"}), 400
        res = current_app.db.overlays.delete_one({"_id": oid})
        if res.deleted_count == 0:
            return jsonify({"error": "Not found"}), 404
        return jsonify({"status": "deleted"})
    # Fallback: in-memory store
    mem = getattr(current_app, "overlays_mem", [])
    for i, d in enumerate(mem):
        if str(d.get("_id")) == overlay_id:
            mem.pop(i)
            return jsonify({"status": "deleted"})
    return jsonify({"error": "Not found"}), 404