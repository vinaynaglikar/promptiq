import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_history_workflow():
    # 1. Evaluate prompt creates history row
    eval_resp = client.post("/api/evaluate", json={
        "prompt": "Explain how solar panels generate electricity.",
        "category": "education"
    })
    assert eval_resp.status_code == 200
    eval_id = eval_resp.json()["evaluation_id"]

    # 2. List history contains the row
    hist_resp = client.get("/api/history")
    assert hist_resp.status_code == 200
    hist_data = hist_resp.json()
    assert hist_data["total"] >= 1
    item = next((i for i in hist_data["items"] if i["id"] == eval_id), None)
    assert item is not None
    assert item["original_prompt"] == "Explain how solar panels generate electricity."
    assert item["improved_prompt"] is None

    # 3. Improve with evaluation_id updates the row
    impr_resp = client.post("/api/improve", json={
        "prompt": "Explain how solar panels generate electricity.",
        "category": "education",
        "evaluation_id": eval_id,
        "mode": "rule"
    })
    assert impr_resp.status_code == 200

    # 4. List history reflects updated improved prompt and score
    hist_resp2 = client.get("/api/history")
    item2 = next((i for i in hist_resp2.json()["items"] if i["id"] == eval_id), None)
    assert item2 is not None
    assert item2["improved_prompt"] is not None
    assert item2["improved_score"] is not None

    # 5. Delete row
    del_resp = client.delete(f"/api/history/{eval_id}")
    assert del_resp.status_code == 200
    assert del_resp.json() == {"deleted": True, "id": eval_id}

    # 6. Delete again returns 404 with unified error shape
    del_resp2 = client.delete(f"/api/history/{eval_id}")
    assert del_resp2.status_code == 404
    err = del_resp2.json()
    assert err["error"]["code"] == "NOT_FOUND"
