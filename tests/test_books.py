"""Tests for Book Management, Search, Filtering, and Admin RBAC."""


def test_search_books_and_filter(client, student_headers):
    res = client.get("/api/books?q=Python", headers=student_headers)
    assert res.status_code == 200
    data = res.get_json()
    assert data["total"] >= 1
    assert any("Python" in b["title"] for b in data["items"])


def test_student_cannot_create_book(client, student_headers):
    res = client.post(
        "/api/books",
        headers=student_headers,
        json={"title": "Unauthorized", "author": "Test", "isbn": "999-000", "category": "Databases"},
    )
    assert res.status_code == 403


def test_admin_create_update_and_prevent_active_delete(client, admin_headers, student_headers):
    # Create book
    res = client.post(
        "/api/books",
        headers=admin_headers,
        json={
            "title": "Test Driven Flask",
            "author": "Test Author",
            "isbn": "978-0000000001",
            "category": "Web Development",
            "total_copies": 2,
        },
    )
    assert res.status_code == 201
    book_id = res.get_json()["book"]["id"]

    # Update book
    upd = client.put(
        f"/api/books/{book_id}",
        headers=admin_headers,
        json={"total_copies": 3, "available_copies": 3},
    )
    assert upd.status_code == 200
    assert upd.get_json()["book"]["total_copies"] == 3

    # Borrow book as student
    brw = client.post("/api/borrowing/borrow", headers=student_headers, json={"book_id": book_id})
    assert brw.status_code == 201
    borrowing_id = brw.get_json()["record"]["id"]

    # Prevent deleting book with active borrowing
    del_fail = client.delete(f"/api/books/{book_id}", headers=admin_headers)
    assert del_fail.status_code == 400

    # Return book and then delete succeeds
    ret = client.post(f"/api/borrowing/return/{borrowing_id}", headers=student_headers)
    assert ret.status_code == 200
    del_ok = client.delete(f"/api/books/{book_id}", headers=admin_headers)
    assert del_ok.status_code == 200
