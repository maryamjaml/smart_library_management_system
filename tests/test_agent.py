"""Tests for Agentic AI Orchestrator, Multi-Step Tool Selection, and Activity Logging."""


def test_agent_multi_step_search_and_availability(client, student_headers):
    res = client.post(
        "/api/agent/chat",
        headers=student_headers,
        json={"message": "Find Python Crash Course and check whether it is available."},
    )
    assert res.status_code == 200
    data = res.get_json()
    assert "search_books" in data["tools_used"]
    assert "check_book_availability" in data["tools_used"]
    assert len(data["steps"]) >= 4
    assert len(data["books"]) >= 1


def test_agent_personalized_recommendations_pipeline(client, student_headers):
    res = client.post(
        "/api/agent/chat",
        headers=student_headers,
        json={"message": "Recommend books based on my previous borrowing history."},
    )
    assert res.status_code == 200
    data = res.get_json()
    assert data["tools_used"] == [
        "get_student_profile",
        "get_borrowing_history",
        "recommend_books",
    ]
    assert len(data["books"]) >= 1


def test_agent_borrowing_history_and_unavailable_books(client, student_headers):
    h_res = client.post(
        "/api/agent/chat",
        headers=student_headers,
        json={"message": "Show my borrowing history."},
    )
    assert h_res.status_code == 200
    assert "get_borrowing_history" in h_res.get_json()["tools_used"]

    u_res = client.post(
        "/api/agent/chat",
        headers=student_headers,
        json={"message": "Which books are currently unavailable?"},
    )
    assert u_res.status_code == 200
    assert u_res.get_json()["intent"] == "unavailable_books"
    assert all(b["available_copies"] == 0 for b in u_res.get_json()["books"])


def test_agent_activity_logging_and_invalid_request(client, student_headers):
    bad = client.post("/api/agent/chat", headers=student_headers, json={"message": "   "})
    assert bad.status_code == 400

    acts = client.get("/api/agent/activities", headers=student_headers)
    assert acts.status_code == 200
    assert len(acts.get_json()["activities"]) >= 3
