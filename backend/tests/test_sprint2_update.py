def test_update_task_success(client, boss_token, task_by_boss):
    task_id = task_by_boss["id"]
    headers = {"Authorization": f"Bearer {boss_token}"}

    payload = {
        "title": "Новое название",
        "description": "Новое описание",
        "assignee_id": 2,
        "deadline": "2026-12-15"
    }
    r = client.put(f"/tasks/{task_id}", json=payload, headers=headers)
    assert r.status_code == 200
    assert r.json()["title"] == "Новое название"


def test_update_task_by_assignee_forbidden(client, petrov_token, task_by_boss):
    task_id = task_by_boss["id"]
    headers = {"Authorization": f"Bearer {petrov_token}"}

    payload = {"title": "Взлом", "description": "", "assignee_id": 2, "deadline": "2026-12-15"}
    r = client.put(f"/tasks/{task_id}", json=payload, headers=headers)
    assert r.status_code == 403


def test_update_task_stranger_forbidden(client, sidorova_token, task_by_boss):
    task_id = task_by_boss["id"]
    headers = {"Authorization": f"Bearer {sidorova_token}"}

    payload = {"title": "Взлом", "description": "", "assignee_id": 3, "deadline": "2026-12-15"}
    r = client.put(f"/tasks/{task_id}", json=payload, headers=headers)
    assert r.status_code == 403


def test_update_done_task_forbidden(client, boss_token, petrov_token, task_by_boss):
    task_id = task_by_boss["id"]
    headers_boss = {"Authorization": f"Bearer {boss_token}"}
    headers_petrov = {"Authorization": f"Bearer {petrov_token}"}


    client.patch(f"/tasks/{task_id}/status", json={"status": "in_progress"}, headers=headers_petrov)
    client.post(f"/tasks/{task_id}/submit", headers=headers_petrov)
    client.post(f"/tasks/{task_id}/approve", json={"comment": "Ок"}, headers=headers_boss)


    payload = {"title": "Новое", "description": "", "assignee_id": 2, "deadline": "2026-12-15"}
    r = client.put(f"/tasks/{task_id}", json=payload, headers=headers_boss)
    assert r.status_code == 400
    assert "Закрытое поручение нельзя редактировать" in r.json()["detail"]