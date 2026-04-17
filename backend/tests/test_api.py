import io
import json

import pytest


VALID_WORKFLOW = {
    "id": "test-1",
    "name": "Test Workflow",
    "nodes": [
        {"id": "1", "name": "Start", "type": "n8n-nodes-base.webhook", "position": [250, 300], "parameters": {}},
        {"id": "2", "name": "End", "type": "n8n-nodes-base.httpRequest", "position": [450, 300], "parameters": {"url": "https://example.com"}},
    ],
    "connections": {
        "Start": {"main": [[{"node": "End", "type": "main", "index": 0}]]}
    },
    "active": True,
    "settings": {},
}


class TestAuth:
    def test_register_success(self, client):
        resp = client.post("/auth/register", json={"username": "newuser", "password": "pass123456"})
        assert resp.status_code == 201
        assert resp.json()["username"] == "newuser"

    def test_register_duplicate(self, client):
        client.post("/auth/register", json={"username": "dup", "password": "pass123456"})
        resp = client.post("/auth/register", json={"username": "dup", "password": "pass123456"})
        assert resp.status_code == 409

    def test_login_success(self, client):
        client.post("/auth/register", json={"username": "loginuser", "password": "pass123456"})
        resp = client.post("/auth/login", json={"username": "loginuser", "password": "pass123456"})
        assert resp.status_code == 200
        assert "access_token" in resp.json()

    def test_login_wrong_password(self, client):
        client.post("/auth/register", json={"username": "user2", "password": "pass123456"})
        resp = client.post("/auth/login", json={"username": "user2", "password": "wrongpass"})
        assert resp.status_code == 401

    def test_protected_endpoint_without_token(self, client):
        resp = client.get("/workflows")
        assert resp.status_code == 403


class TestWorkflowUpload:
    def _make_upload(self, client, headers, data, filename="test.json"):
        content = json.dumps(data).encode()
        return client.post(
            "/workflows/upload",
            headers=headers,
            files={"files": (filename, io.BytesIO(content), "application/json")},
        )

    def test_upload_single_valid_workflow(self, client, auth_headers):
        resp = self._make_upload(client, auth_headers, [VALID_WORKFLOW])
        assert resp.status_code == 200
        body = resp.json()
        assert body["saved_count"] == 1
        assert body["error_count"] == 0
        assert body["results"][0]["status"] == "saved"

    def test_upload_invalid_json(self, client, auth_headers):
        resp = client.post(
            "/workflows/upload",
            headers=auth_headers,
            files={"files": ("bad.json", io.BytesIO(b"not json{{{"), "application/json")},
        )
        assert resp.status_code == 200
        body = resp.json()
        assert body["error_count"] == 1
        assert "Invalid JSON" in body["results"][0]["errors"][0]

    def test_upload_partial_failure(self, client, auth_headers):
        mixed = [
            VALID_WORKFLOW,
            {"id": "bad-1", "name": "Missing Nodes", "connections": {}, "active": True},
        ]
        resp = self._make_upload(client, auth_headers, mixed)
        body = resp.json()
        assert body["saved_count"] == 1
        assert body["error_count"] == 1

    def test_upsert_updates_existing(self, client, auth_headers):
        self._make_upload(client, auth_headers, [VALID_WORKFLOW])
        updated = {**VALID_WORKFLOW, "name": "Updated Name"}
        resp = self._make_upload(client, auth_headers, [updated])
        body = resp.json()
        assert body["results"][0]["status"] == "updated"
        assert body["results"][0]["diff"] is not None

        detail = client.get(f"/workflows/{VALID_WORKFLOW['id']}", headers=auth_headers)
        assert detail.json()["name"] == "Updated Name"


class TestWorkflowCRUD:
    def _seed(self, client, headers):
        content = json.dumps([VALID_WORKFLOW]).encode()
        client.post(
            "/workflows/upload",
            headers=headers,
            files={"files": ("seed.json", io.BytesIO(content), "application/json")},
        )

    def test_list_workflows(self, client, auth_headers):
        self._seed(client, auth_headers)
        resp = client.get("/workflows", headers=auth_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) == 1
        assert data[0]["name"] == "Test Workflow"

    def test_list_with_search(self, client, auth_headers):
        self._seed(client, auth_headers)
        resp = client.get("/workflows?search=nonexistent", headers=auth_headers)
        assert resp.json() == []

        resp = client.get("/workflows?search=Test", headers=auth_headers)
        assert len(resp.json()) == 1

    def test_get_workflow_detail(self, client, auth_headers):
        self._seed(client, auth_headers)
        resp = client.get(f"/workflows/{VALID_WORKFLOW['id']}", headers=auth_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert data["definition"]["nodes"] is not None
        assert data["node_count"] == 2

    def test_get_nonexistent_workflow(self, client, auth_headers):
        resp = client.get("/workflows/does-not-exist", headers=auth_headers)
        assert resp.status_code == 404

    def test_delete_workflow(self, client, auth_headers):
        self._seed(client, auth_headers)
        resp = client.delete(f"/workflows/{VALID_WORKFLOW['id']}", headers=auth_headers)
        assert resp.status_code == 204
        resp = client.get(f"/workflows/{VALID_WORKFLOW['id']}", headers=auth_headers)
        assert resp.status_code == 404

    def test_delete_nonexistent(self, client, auth_headers):
        resp = client.delete("/workflows/nope", headers=auth_headers)
        assert resp.status_code == 404
