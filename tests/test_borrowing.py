"""Tests for Registration, Auth, Borrowing, Returning, and Business Rules."""


def test_student_registration_and_login(client):
    reg = client.post(
        "/api/auth/register",
        json={
            "full_name": "Test Student",
            "email": "test.student@university.edu",
            "password": "Password123",
            "interests": ["Python", "AI"],
        },
    )
    assert reg.status_code == 201
    assert reg.get_json()["user"]["role"] == "student"

    login = client.post(
        "/api/auth/login",
        json={"email": "test.student@university.edu", "password": "Password123"},
    )
    assert login.status_code == 200
    assert "access_token" in login.get_json()


def test_borrow_prevent_duplicate_and_double_return(client, student_headers):
    # Find an available book
    books = client.get("/api/books?q=Eloquent JavaScript", headers=student_headers).get_json()["items"]
    book_id = books[0]["id"]
    initial_avail = books[0]["available_copies"]

    # Borrow once
    r1 = client.post("/api/borrowing/borrow", headers=student_headers, json={"book_id": book_id})
    assert r1.status_code == 201
    borrowing_id = r1.get_json()["record"]["id"]

    # Duplicate active borrow must fail
    r2 = client.post("/api/borrowing/borrow", headers=student_headers, json={"book_id": book_id})
    assert r2.status_code == 400

    # Return once
    ret1 = client.post(f"/api/borrowing/return/{borrowing_id}", headers=student_headers)
    assert ret1.status_code == 200
    assert ret1.get_json()["record"]["status"] == "returned"

    # Double return must fail
    ret2 = client.post(f"/api/borrowing/return/{borrowing_id}", headers=student_headers)
    assert ret2.status_code == 400

    # Verify available copies restored exactly once
    after = client.get(f"/api/books/{book_id}", headers=student_headers).get_json()["book"]
    assert after["available_copies"] == initial_avail


def test_admin_only_overdue_endpoint(client, student_headers, admin_headers):
    s_res = client.get("/api/borrowing/overdue", headers=student_headers)
    assert s_res.status_code == 403

    a_res = client.get("/api/borrowing/overdue", headers=admin_headers)
    assert a_res.status_code == 200
    assert len(a_res.get_json()["records"]) >= 1
