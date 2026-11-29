import pytest

def prepare_task_for_review(client, petrov_token, task_id):
    headers = {"Authorization": f"Bearer {petrov_token}"}
    client.patch(f"/tasks/{task_id}/status", json={"status": "in_progress"}, headers=headers)
    client.post(f"/tasks/{task_id}/submit", headers=headers)


def test_review_scope_only_for_boss(client, boss_token, petrov_token, sidorova_token, task_by_boss):
    task_id = task_by_boss["id"]
    task_title = task_by_boss["title"]

    prepare_task_for_review(client, petrov_token, task_id)

    r = client.get("/tasks?scope=review", headers={"Authorization": f"Bearer {boss_token}"})
    assert r.status_code == 200
    assert any(t["title"] == task_title for t in r.json())

    r = client.get("/tasks?scope=review", headers={"Authorization": f"Bearer {petrov_token}"})
    assert r.status_code == 200
    assert not any(t["title"] == task_title for t in r.json())

    r = client.get("/tasks?scope=review", headers={"Authorization": f"Bearer {sidorova_token}"})
    assert r.status_code == 200
    assert not any(t["title"] == task_title for t in r.json())

def test_assignee_cannot_approve_own_task(client, petrov_token, task_by_boss):
    task_id = task_by_boss["id"]
    prepare_task_for_review(client, petrov_token, task_id)

    r = client.post(f"/tasks/{task_id}/approve", json={"comment": "Хорошо"}, headers={"Authorization": f"Bearer {petrov_token}"})
    assert r.status_code == 403

def test_stranger_cannot_approve_task(client, petrov_token, sidorova_token, task_by_boss):
    task_id = task_by_boss["id"]
    prepare_task_for_review(client, petrov_token, task_id)

    r = client.post(f"/tasks/{task_id}/approve", json={"comment": "Ок"}, headers={"Authorization": f"Bearer {sidorova_token}"})
    assert r.status_code == 403