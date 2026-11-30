import httpx
import sys

BASE_URL = "http://127.0.0.1:8000"
FRONTEND_URL = "http://127.0.0.1:5173"

def run_tests():
    print("=== PromptIQ End-to-End Verification ===")
    client = httpx.Client(timeout=10.0)

    # 1. Health check
    print("\n1. Testing Health Endpoint...")
    r = client.get(f"{BASE_URL}/api/health")
    assert r.status_code == 200, f"Health check failed: {r.status_code}"
    health = r.json()
    print(f"✓ Backend status: {health['status']}, version: {health['version']}, Ollama: {health['ollama']}")

    # 2. Frontend proxy check
    print("\n2. Testing Frontend & Vite Proxy...")
    r_front = client.get(f"{FRONTEND_URL}/")
    assert r_front.status_code == 200, f"Frontend failed: {r_front.status_code}"
    r_proxy = client.get(f"{FRONTEND_URL}/api/health")
    assert r_proxy.status_code == 200, f"Frontend proxy failed: {r_proxy.status_code}"
    print("✓ Frontend serves index.html and Vite proxies /api to port 8000 successfully.")

    # 3. Empty input validation
    print("\n3. Testing Empty Input Validation...")
    r_empty = client.post(f"{BASE_URL}/api/evaluate", json={"prompt": "   ", "category": "general"})
    assert r_empty.status_code == 422, f"Expected 422, got {r_empty.status_code}"
    err_body = r_empty.json()
    assert err_body["error"]["code"] == "VALIDATION_ERROR"
    assert err_body["error"]["message"] == "Please enter a prompt to evaluate."
    print("✓ Empty input correctly rejected with 422 VALIDATION_ERROR and message 'Please enter a prompt to evaluate.'")

    # 4. Calibration prompts
    print("\n4. Testing Calibration Prompts...")
    prompts = [
        (1, "General", "write code", "general", 5, 15),
        (2, "General", "Make it better.", "general", 0, 12),
        (3, "Content Writing", "Write a blog post about healthy eating.", "content_writing", 20, 32),
        (4, "Coding", "Act as a senior Python developer. I am building a REST API for a small bookstore using FastAPI and SQLite, and I need a function that validates ISBN-13 numbers so that bad data never reaches the database. Write the function with type hints and docstrings, include 5 unit tests using pytest, and do not use external libraries. Keep the code under 60 lines. Return the answer as a single Python code block followed by a bulleted explanation of at most 3 points.", "coding", 78, 90),
        (5, "General (Conflicts)", "Write a very short and extremely detailed summary of the article, in under 50 words but at least 500 words, in a formal and casual tone.", "general", 25, 45),
        (6, "Image Generation", "A cozy cabin in a snowy pine forest at dusk, warm light glowing from the windows, cinematic wide-angle shot, soft volumetric fog, muted blue and orange color palette, highly detailed, 16:9, no text, no people.", "image_generation", 50, 70),
        (7, "Education", "Explain photosynthesis to a 10-year-old in under 150 words using a simple analogy, as a short story.", "education", 40, 65),
        (8, "Research", "Summarize recent research on intermittent fasting.", "research", 15, 35),
    ]

    eval_ids = {}
    for num, label, text, cat, min_s, max_s in prompts:
        res = client.post(f"{BASE_URL}/api/evaluate", json={"prompt": text, "category": cat})
        assert res.status_code == 200, f"Prompt {num} failed: {res.text}"
        data = res.json()
        score = data["overall_score"]
        assert min_s <= score <= max_s, f"Prompt {num} score {score} out of expected range {min_s}-{max_s}"
        eval_ids[num] = data["evaluation_id"]
        print(f"✓ Prompt #{num} ({label}): Score {score}/100 [{data['label']}] (Expected range: {min_s}-{max_s})")

    # 5. Improvement flow for prompt 3
    print("\n5. Testing Improvement Engine...")
    impr_res = client.post(f"{BASE_URL}/api/improve", json={
        "prompt": "Write a blog post about healthy eating.",
        "category": "content_writing",
        "evaluation_id": eval_ids[3],
        "mode": "rule"
    })
    assert impr_res.status_code == 200, f"Improve failed: {impr_res.text}"
    impr_data = impr_res.json()
    orig_s = impr_data["original_evaluation"]["overall_score"]
    new_s = impr_data["improved_evaluation"]["overall_score"]
    assert new_s > orig_s, f"Expected improved score {new_s} > {orig_s}"
    assert "Task: Write a blog post about healthy eating." in impr_data["improved_prompt"]
    assert len(impr_data["placeholders"]) > 0
    assert len(impr_data["diff"]) > 0
    print(f"✓ Prompt improved: {orig_s} -> {new_s} (+{new_s - orig_s} pts)")
    print(f"✓ Placeholders created: {impr_data['placeholders']}")
    print(f"✓ Diff segments count: {len(impr_data['diff'])}")

    # 6. History Persistence and Deletion
    print("\n6. Testing History API...")
    hist_res = client.get(f"{BASE_URL}/api/history")
    assert hist_res.status_code == 200
    hist = hist_res.json()
    assert hist["total"] >= len(prompts)
    print(f"✓ History records retrieved: total = {hist['total']}")

    # Check updated record for prompt 3
    p3_record = next(i for i in hist["items"] if i["id"] == eval_ids[3])
    assert p3_record["improved_score"] == new_s
    assert p3_record["improved_prompt"] is not None
    print(f"✓ History item {eval_ids[3]} verified with updated improved score and text")

    # Delete one record
    target_del_id = eval_ids[1]
    del_res = client.delete(f"{BASE_URL}/api/history/{target_del_id}")
    assert del_res.status_code == 200
    assert del_res.json() == {"deleted": True, "id": target_del_id}
    print(f"✓ Successfully deleted evaluation #{target_del_id}")

    # Delete non-existent record
    del_404 = client.delete(f"{BASE_URL}/api/history/{target_del_id}")
    assert del_404.status_code == 404
    assert del_404.json()["error"]["code"] == "NOT_FOUND"
    print("✓ Deleting non-existent record correctly returned 404 NOT_FOUND")

    print("\n=== ALL END-TO-END TESTS PASSED SUCCESSFULLY! ===")

if __name__ == "__main__":
    run_tests()
