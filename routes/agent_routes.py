"""AI Agent Chat, Conversation History, and Activity Monitor routes."""

from datetime import datetime
from bson import ObjectId
from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt, get_jwt_identity, jwt_required
from pymongo import ASCENDING, DESCENDING
from agent.orchestrator import run_agent
from database.connection import get_db
from routes.decorators import get_authenticated_user

agent_bp = Blueprint("agent", __name__, url_prefix="/api/agent")


@agent_bp.post("/chat")
@jwt_required()
def chat():
    user = get_authenticated_user()
    if not user:
        return jsonify({"error": "Authenticated user not found."}), 401

    data = request.get_json(silent=True) or {}
    message = str(data.get("message", "")).strip()
    if not message:
        return jsonify({"error": "Message cannot be empty."}), 400
    if len(message) > 1000:
        return jsonify({"error": "Message is too long (max 1000 characters)."}), 400

    result = run_agent(
        message=message,
        user_id=user["id"],
        user_name=user["full_name"],
        user_role=user["role"],
    )
    return jsonify(result), 200


@agent_bp.get("/history")
@jwt_required()
def get_history():
    user_id = get_jwt_identity()
    db = get_db()
    user_oid = ObjectId(user_id) if ObjectId.is_valid(user_id) else user_id
    docs = list(
        db.agent_conversations.find({"user_id": user_oid}).sort("created_at", ASCENDING).limit(50)
    )
    history = []
    for d in docs:
        dt = d.get("created_at")
        history.append(
            {
                "id": str(d["_id"]),
                "user_message": d.get("user_message", ""),
                "agent_reply": d.get("agent_reply", ""),
                "intent": d.get("intent"),
                "tools_used": d.get("tools_used", []),
                "books": d.get("books", []),
                "created_at": dt.isoformat() if isinstance(dt, datetime) else dt,
            }
        )
    return jsonify({"history": history}), 200


@agent_bp.delete("/history")
@jwt_required()
def clear_history():
    user_id = get_jwt_identity()
    db = get_db()
    user_oid = ObjectId(user_id) if ObjectId.is_valid(user_id) else user_id
    db.agent_conversations.delete_many({"user_id": user_oid})
    return jsonify({"message": "Conversation history cleared."}), 200


@agent_bp.get("/activities")
@jwt_required()
def get_activities():
    user_id = get_jwt_identity()
    role = get_jwt().get("role", "student")
    limit = min(100, max(1, int(request.args.get("limit", 30))))

    db = get_db()
    query = {} if role == "admin" else {"user_id": ObjectId(user_id) if ObjectId.is_valid(user_id) else user_id}
    docs = list(db.agent_activities.find(query).sort("created_at", DESCENDING).limit(limit))
    activities = []
    for d in docs:
        dt = d.get("created_at")
        activities.append(
            {
                "id": str(d["_id"]),
                "user_name": d.get("user_name", "Student"),
                "query": d.get("query", ""),
                "intent": d.get("intent", ""),
                "operation": d.get("operation", ""),
                "provider": d.get("provider", "rule_based"),
                "tools_used": d.get("tools_used", []),
                "steps": d.get("steps", []),
                "status": d.get("status", "completed"),
                "duration_ms": d.get("duration_ms", 0),
                "created_at": dt.isoformat() if isinstance(dt, datetime) else dt,
            }
        )
    return jsonify({"activities": activities}), 200
