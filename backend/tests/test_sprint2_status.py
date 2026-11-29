import pytest


def test_change_status_success_by_assignee(client, petrov_token, task_by_boss):
    task_id = task_by_boss["id"]
    headers = {"Authorization": f"Bearer {petrov_token}"}

    r = client.patch(f"/tasks/{task_id}/status", json={"status": "in_progress"}, headers=headers)
    assert r.status_code == 200
    assert r.json()["status"] == "in_progress"


def test_change_status_forbidden_for_boss(client, boss_token, task_by_boss):
    task_id = task_by_boss["id"]
    headers = {"Authorization": f"Bearer {boss_token}"}

    r = client.patch(f"/tasks/{task_id}/status", json={"status": "in_progress"}, headers=headers)
    assert r.status_code == 403


def test_change_status_invalid_transition(client, petrov_token, task_by_boss):
    task_id = task_by_boss["id"]
    headers = {"Authorization": f"Bearer {petrov_token}"}


    r = client.patch(f"/tasks/{task_id}/status", json={"status": "done"}, headers=headers)
    assert r.status_code == 400
    assert "Недопустимое изменение статуса" in r.json()["detail"]


def test_change_status_unknown_status(client, petrov_token, task_by_boss):
    task_id = task_by_boss["id"]
    headers = {"Authorization": f"Bearer {petrov_token}"}

    r = client.patch(f"/tasks/{task_id}/status", json={"status": "super_done"}, headers=headers)
    assert r.status_code == 400
    assert "Неизвестный статус" in r.json()["detail"]


def test_change_status_stranger_forbidden(client, sidorova_token, task_by_boss):
    task_id = task_by_boss["id"]
    headers = {"Authorization": f"Bearer {sidorova_token}"}

    r = client.patch(f"/tasks/{task_id}/status", json={"status": "in_progress"}, headers=headers)
    assert r.status_code == 403