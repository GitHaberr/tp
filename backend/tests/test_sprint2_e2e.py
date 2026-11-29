import pytest


def test_employee_submits_and_boss_gets_notification(client, petrov_token, boss_token, task_by_boss):
    task_id = task_by_boss["id"]
    headers_petrov = {"Authorization": f"Bearer {petrov_token}"}
    headers_boss = {"Authorization": f"Bearer {boss_token}"}

    r = client.patch(f"/tasks/{task_id}/status", json={"status": "in_progress"}, headers=headers_petrov)
    assert r.status_code == 200

    r = client.post(f"/tasks/{task_id}/submit", headers=headers_petrov)
    assert r.status_code == 200
    assert r.json()["status"] == "review"

    r = client.get("/notifications", headers=headers_boss)
    assert r.status_code == 200
    notifs = r.json()
    assert len(notifs) >= 1
    assert "отметил поручение" in notifs[0]["text"]
    assert notifs[0]["read"] is False

    notif_id = notifs[0]["id"]
    r = client.post(f"/notifications/{notif_id}/read", headers=headers_boss)
    assert r.status_code == 200
    assert r.json()["read"] is True

    r = client.get(f"/tasks/{task_id}/history", headers=headers_boss)
    assert r.status_code == 200
    history = r.json()

    assert len(history) == 3
    assert history[0]["action"] == "submitted"
    assert history[1]["action"] == "status_changed"
    assert history[2]["action"] == "created"


def test_boss_approves_task_and_closes_it(client, boss_token, petrov_token, task_by_boss):
    task_id = task_by_boss["id"]
    headers_petrov = {"Authorization": f"Bearer {petrov_token}"}
    headers_boss = {"Authorization": f"Bearer {boss_token}"}

    client.patch(f"/tasks/{task_id}/status", json={"status": "in_progress"}, headers=headers_petrov)
    client.post(f"/tasks/{task_id}/submit", headers=headers_petrov)

    r = client.post(f"/tasks/{task_id}/approve", json={"comment": "Отлично сделано!"}, headers=headers_boss)
    assert r.status_code == 200
    assert r.json()["status"] == "done"

    r = client.get(f"/tasks/{task_id}/history", headers=headers_boss)
    history = r.json()
    assert history[0]["action"] == "approved"
    assert history[0]["comment"] == "Отлично сделано!"
    assert history[0]["old_status"] == "review"
    assert history[0]["new_status"] == "done"

    r = client.get("/notifications", headers=headers_petrov)
    assert any("подтверждено и закрыто" in n["text"] for n in r.json())