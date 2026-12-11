"""Agent Orchestrator: coordinates NLU, planning, tool execution, and activity logging."""

import time
from datetime import datetime, timezone
from typing import Any, Dict, List
from bson import ObjectId
from config import Config
from database.connection import get_db
from agent.intent_detector import understand_request
from agent.planner import create_execution_plan
from agent.response_generator import generate_final_response
from agent.tools import (
    search_books,
    check_book_availability,
    recommend_books,
    get_borrowing_history,
    get_student_profile,
    get_popular_books,
    borrow_book,
    return_book,
    search_by_category,
    get_overdue_books,
)

TOOL_REGISTRY = {
    "search_books": search_books,
    "check_book_availability": check_book_availability,
    "recommend_books": recommend_books,
    "get_borrowing_history": get_borrowing_history,
    "get_student_profile": get_student_profile,
    "get_popular_books": get_popular_books,
    "borrow_book": borrow_book,
    "return_book": return_book,
    "search_by_category": search_by_category,
    "get_overdue_books": get_overdue_books,
}


def _summarize_output(tool_name: str, result: Dict[str, Any]) -> str:
    if not result.get("success"):
        return f"Failed: {result.get('error')}"
    data = result.get("data") or {}
    if "books" in data:
        return f"Retrieved {len(data['books'])} book(s)"
    if "records" in data:
        return f"Retrieved {len(data['records'])} borrowing record(s)"
    if "available_copies" in data:
        return f"{data.get('title')}: {data.get('available_copies')}/{data.get('total_copies')} available"
    if "student_id" in data:
        return f"Loaded profile for {data.get('full_name')} ({data.get('student_id')})"
    if "book_title" in data:
        return f"Updated borrowing for '{data.get('book_title')}' ({data.get('status')})"
    return "Completed successfully"


def run_agent(
    message: str,
    user_id: str,
    user_name: str = "Student",
    user_role: str = "student",
) -> Dict[str, Any]:
    """
    Execute the full Agentic AI pipeline:
    1. Request received
    2. Understand user intent & entities
    3. Create execution plan
    4. Execute tools with loop control (Config.AGENT_MAX_STEPS)
    5. Decide if follow-up tool execution is needed
    6. Generate grounded final response
    7. Persist real execution timeline to MongoDB agent_activities & agent_conversations
    """
    start_total = time.perf_counter()
    steps_log: List[Dict[str, Any]] = []
    tool_results: List[Dict[str, Any]] = []
    tools_used: List[str] = []
    collected_books: List[Dict[str, Any]] = []

    def _add_step(step_name: str, status: str, duration_ms: float, input_summary: str, output_summary: str, error: str | None = None):
        steps_log.append(
            {
                "step": step_name,
                "status": status,
                "duration_ms": round(duration_ms, 2),
                "input_summary": input_summary,
                "output_summary": output_summary,
                "error": error,
            }
        )

    # Step 1: Request received
    _add_step(
        "Request Received",
        "completed",
        0.5,
        f"User ({user_role}): {message[:100]}",
        "Authenticated request accepted",
    )

    # Step 2: Understand Intent
    t0 = time.perf_counter()
    understanding = understand_request(message)
    _add_step(
        "Understand User Intent",
        "completed",
        (time.perf_counter() - t0) * 1000,
        f"Message length: {len(message)} chars",
        f"Intent: {understanding['intent']} ({understanding.get('provider', 'rule_based')})",
    )

    # Step 3: Create Execution Plan
    t1 = time.perf_counter()
    plan = create_execution_plan(understanding, user_role=user_role)
    plan_summary = ", ".join(p["tool"] for p in plan) if plan else "Direct response (no DB tool needed)"
    _add_step(
        "Agent Planner",
        "completed",
        (time.perf_counter() - t1) * 1000,
        f"Intent={understanding['intent']}",
        f"Plan: {plan_summary}",
    )

    # Step 4: Execute planned tools (bounded by AGENT_MAX_STEPS)
    max_steps = max(1, Config.AGENT_MAX_STEPS)
    executed_count = 0
    for item in plan:
        if executed_count >= max_steps:
            _add_step(
                "Execution Limit Guard",
                "completed",
                0.1,
                f"Max steps={max_steps}",
                "Stopped further tool calls to prevent infinite loop",
            )
            break

        tool_name = item["tool"]
        tool_fn = TOOL_REGISTRY.get(tool_name)
        args = dict(item.get("args", {}))

        # Inject authenticated user_id for user-scoped tools (never trust frontend user_id)
        if tool_name in ("recommend_books", "get_borrowing_history", "get_student_profile", "borrow_book", "return_book"):
            args["user_id"] = user_id
        if tool_name == "return_book":
            args["is_admin"] = user_role == "admin"

        # If search_books already found a concrete book, pass its ID/title to check_book_availability or borrow_book
        if tool_name == "check_book_availability" and collected_books and not args.get("book_id"):
            args["book_id"] = collected_books[0]["id"]
            args["title"] = collected_books[0]["title"]
        if tool_name == "borrow_book":
            # Abort borrow if prior availability check failed
            prev_avail = next((r for r in tool_results if r["tool"] == "check_book_availability"), None)
            if prev_avail and not prev_avail["success"]:
                continue
            if prev_avail and prev_avail["success"]:
                args["book_id"] = prev_avail["data"]["book_id"]

        t_tool = time.perf_counter()
        if not tool_fn:
            res = {"success": False, "data": None, "error": f"Unknown tool: {tool_name}"}
        else:
            res = tool_fn(**args)

        dur = (time.perf_counter() - t_tool) * 1000
        executed_count += 1
        tools_used.append(tool_name)
        tool_results.append({"tool": tool_name, **res})

        _add_step(
            f"{tool_name}()",
            "completed" if res.get("success") else "failed",
            dur,
            str({k: v for k, v in args.items() if k != "user_id"}),
            _summarize_output(tool_name, res),
            res.get("error"),
        )

        # Collect book cards for frontend rendering
        if res.get("success") and isinstance(res.get("data"), dict):
            if "books" in res["data"]:
                for b in res["data"]["books"]:
                    if b["id"] not in {x["id"] for x in collected_books}:
                        collected_books.append(b)
            elif "book" in res["data"] and res["data"]["book"]:
                b = res["data"]["book"]
                if b["id"] not in {x["id"] for x in collected_books}:
                    collected_books.append(b)

    # Step 5: Generate Final Response
    t_resp = time.perf_counter()
    reply = generate_final_response(message, understanding, tool_results)
    _add_step(
        "Generate Final Response",
        "completed",
        (time.perf_counter() - t_resp) * 1000,
        f"Tools executed: {len(tool_results)}",
        f"Response generated ({len(reply)} chars)",
    )

    total_duration_ms = round((time.perf_counter() - start_total) * 1000, 2)
    overall_status = "completed"
    if tool_results and all(not r.get("success") for r in tool_results):
        overall_status = "failed"

    # Step 6: Persist real activity & conversation records in MongoDB
    activity_id = None
    try:
        db = get_db()
        now = datetime.now(timezone.utc)
        user_oid = ObjectId(user_id) if ObjectId.is_valid(user_id) else user_id
        act_doc = {
            "user_id": user_oid,
            "user_name": user_name,
            "query": message,
            "intent": understanding.get("intent", "unknown"),
            "operation": understanding.get("operation", ""),
            "entities": understanding.get("entities", {}),
            "provider": understanding.get("provider", "rule_based"),
            "tools_used": tools_used,
            "steps": steps_log,
            "status": overall_status,
            "duration_ms": total_duration_ms,
            "created_at": now,
        }
        ins = db.agent_activities.insert_one(act_doc)
        activity_id = str(ins.inserted_id)

        db.agent_conversations.insert_one(
            {
                "user_id": user_oid,
                "user_message": message,
                "agent_reply": reply,
                "intent": understanding.get("intent"),
                "tools_used": tools_used,
                "books": collected_books[:6],
                "activity_id": activity_id,
                "created_at": now,
                "updated_at": now,
            }
        )
    except Exception:
        pass

    return {
        "reply": reply,
        "intent": understanding.get("intent"),
        "operation": understanding.get("operation"),
        "entities": understanding.get("entities"),
        "provider": understanding.get("provider", "rule_based"),
        "tools_used": tools_used,
        "steps": steps_log,
        "books": collected_books[:6],
        "duration_ms": total_duration_ms,
        "activity_id": activity_id,
    }
