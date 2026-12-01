def test_auth_project_membership_task_workflow(client, register_user, login):
    register_user("Owner", "owner@example.com")
    register_user("Member", "member@example.com")
    owner = login("owner@example.com")
    member = login("member@example.com")

    project = client.post("/api/projects", headers=owner, json={"name": "Launch Plan", "description": "Release work"})
    assert project.status_code == 201, project.text
    project_id = project.json()["data"]["id"]

    added = client.post(f"/api/projects/{project_id}/members", headers=owner, json={"email": "member@example.com"})
    assert added.status_code == 201, added.text
    assert client.get(f"/api/projects/{project_id}", headers=member).status_code == 200

    task = client.post(f"/api/projects/{project_id}/tasks", headers=member, json={"title": "Write release notes", "description": "Prepare and review notes", "priority": "High", "assignee_id": 2})
    assert task.status_code == 201, task.text
    task_id = task.json()["data"]["id"]
    completed = client.patch(f"/api/tasks/{task_id}", headers=member, json={"status": "Completed"})
    assert completed.status_code == 200, completed.text
    assert completed.json()["data"]["status"] == "Completed"

    stats = client.get("/api/dashboard/stats", headers=member)
    assert stats.status_code == 200
    assert stats.json()["data"]["completed_tasks"] == 1


def test_project_visibility_and_owner_update_policy(client, register_user, login):
    register_user("Owner", "owner@example.com")
    register_user("Stranger", "stranger@example.com")
    owner = login("owner@example.com")
    stranger = login("stranger@example.com")
    project = client.post("/api/projects", headers=owner, json={"name": "Private", "description": ""}).json()["data"]
    project_id = project["id"]
    assert client.get(f"/api/projects/{project_id}", headers=stranger).status_code == 403
    assert client.put(f"/api/projects/{project_id}", headers=stranger, json={"name": "Intrusion"}).status_code == 403


def test_task_delete_policy_requires_owner_and_todo(client, register_user, login):
    register_user("Owner", "owner@example.com")
    owner = login("owner@example.com")
    project = client.post("/api/projects", headers=owner, json={"name": "Plan", "description": ""}).json()["data"]
    task = client.post(f"/api/projects/{project['id']}/tasks", headers=owner, json={"title": "Draft", "description": "Draft content"}).json()["data"]
    assert client.delete(f"/api/tasks/{task['id']}", headers=owner).status_code == 200


def test_task_completion_requires_assignee_and_description(client, register_user, login):
    register_user("Owner", "owner@example.com")
    owner = login("owner@example.com")
    project = client.post("/api/projects", headers=owner, json={"name": "Plan", "description": ""}).json()["data"]
    task = client.post(f"/api/projects/{project['id']}/tasks", headers=owner, json={"title": "Draft", "description": ""}).json()["data"]
    response = client.patch(f"/api/tasks/{task['id']}", headers=owner, json={"status": "Completed"})
    assert response.status_code == 422  # no assignee
    assigned_incomplete = client.post(f"/api/projects/{project['id']}/tasks", headers=owner, json={"title": "Assigned but incomplete", "description": "", "assignee_id": 1}).json()["data"]
    response = client.patch(f"/api/tasks/{assigned_incomplete['id']}", headers=owner, json={"status": "Completed"})
    assert response.status_code == 422  # description is required even when assigned


def test_members_can_create_but_not_update_or_delete_project(client, register_user, login):
    register_user("Owner", "owner@example.com")
    register_user("Member", "member@example.com")
    owner = login("owner@example.com")
    member = login("member@example.com")
    project = client.post("/api/projects", headers=owner, json={"name": "Collaboration", "description": ""}).json()["data"]
    pid = project["id"]
    assert client.post(f"/api/projects/{pid}/members", headers=owner, json={"email": "member@example.com"}).status_code == 201
    assert client.put(f"/api/projects/{pid}", headers=member, json={"name": "Member edit"}).status_code == 403
    assert client.delete(f"/api/projects/{pid}", headers=member).status_code == 403
    assert client.put(f"/api/projects/{pid}", headers=owner, json={"name": "Owner edit"}).status_code == 200


def test_only_project_members_can_create_tasks(client, register_user, login):
    register_user("Owner", "owner@example.com")
    register_user("Stranger", "stranger@example.com")
    owner = login("owner@example.com")
    stranger = login("stranger@example.com")
    project = client.post("/api/projects", headers=owner, json={"name": "Members", "description": ""}).json()["data"]
    denied = client.post(f"/api/projects/{project['id']}/tasks", headers=stranger, json={"title": "No access", "description": ""})
    assert denied.status_code == 403


def test_task_creator_and_assignee_can_update_but_unrelated_user_cannot(client, register_user, login):
    register_user("Owner", "owner@example.com")
    register_user("Creator", "creator@example.com")
    register_user("Assignee", "assignee@example.com")
    register_user("Outsider", "outsider@example.com")
    owner = login("owner@example.com"); creator = login("creator@example.com")
    assignee = login("assignee@example.com"); outsider = login("outsider@example.com")
    project = client.post("/api/projects", headers=owner, json={"name": "Work", "description": ""}).json()["data"]
    pid = project["id"]
    for email in ["creator@example.com", "assignee@example.com"]:
        assert client.post(f"/api/projects/{pid}/members", headers=owner, json={"email": email}).status_code == 201
    task = client.post(f"/api/projects/{pid}/tasks", headers=creator, json={"title": "Prepare report", "description": "First draft", "assignee_id": 3}).json()["data"]
    tid = task["id"]
    assert client.patch(f"/api/tasks/{tid}", headers=creator, json={"description": "Creator edit"}).status_code == 200
    assert client.patch(f"/api/tasks/{tid}", headers=assignee, json={"description": "Assignee edit"}).status_code == 200
    assert client.patch(f"/api/tasks/{tid}", headers=outsider, json={"description": "Forbidden edit"}).status_code == 403


def test_task_delete_requires_todo_and_project_owner(client, register_user, login):
    register_user("Owner", "owner@example.com")
    register_user("Member", "member@example.com")
    owner = login("owner@example.com"); member = login("member@example.com")
    project = client.post("/api/projects", headers=owner, json={"name": "Deletion", "description": ""}).json()["data"]
    pid = project["id"]
    client.post(f"/api/projects/{pid}/members", headers=owner, json={"email": "member@example.com"})
    task = client.post(f"/api/projects/{pid}/tasks", headers=member, json={"title": "Review", "description": "Review content"}).json()["data"]
    tid = task["id"]
    assert client.delete(f"/api/tasks/{tid}", headers=member).status_code == 403
    assert client.patch(f"/api/tasks/{tid}", headers=member, json={"status": "In Progress"}).status_code == 200
    assert client.delete(f"/api/tasks/{tid}", headers=owner).status_code == 403


def test_owner_can_delete_project(client, register_user, login):
    register_user("Owner", "owner@example.com")
    owner = login("owner@example.com")
    project = client.post("/api/projects", headers=owner, json={"name": "Temporary", "description": ""}).json()["data"]
    assert client.delete(f"/api/projects/{project['id']}", headers=owner).status_code == 200
    assert client.get(f"/api/projects/{project['id']}", headers=owner).status_code == 404


def test_removing_member_clears_project_task_assignments(client, register_user, login):
    register_user("Owner", "owner@example.com")
    register_user("Member", "member@example.com")
    owner = login("owner@example.com"); member = login("member@example.com")
    project = client.post("/api/projects", headers=owner, json={"name": "Team", "description": ""}).json()["data"]
    pid = project["id"]
    client.post(f"/api/projects/{pid}/members", headers=owner, json={"email": "member@example.com"})
    task = client.post(f"/api/projects/{pid}/tasks", headers=member, json={"title": "Assigned work", "description": "Some task", "assignee_id": 2}).json()["data"]
    assert task["assignee_id"] == 2
    removed = client.delete(f"/api/projects/{pid}/members/2", headers=owner)
    assert removed.status_code == 200
    remaining = client.get(f"/api/projects/{pid}/tasks", headers=owner).json()["data"]["items"]
    assert remaining[0]["assignee_id"] is None


def test_task_search_filter_and_pagination(client, register_user, login):
    register_user("Owner", "owner@example.com")
    owner = login("owner@example.com")
    project = client.post("/api/projects", headers=owner, json={"name": "Search", "description": ""}).json()["data"]
    pid = project["id"]
    for title, priority in [("Release notes", "High"), ("Fix typo", "Low"), ("Release checklist", "High")]:
        response = client.post(f"/api/projects/{pid}/tasks", headers=owner, json={"title": title, "description": "Description", "priority": priority})
        assert response.status_code == 201
    result = client.get(f"/api/tasks?search=release&priority=High&page=1&limit=1", headers=owner)
    assert result.status_code == 200
    data = result.json()["data"]
    assert data["total"] == 2
    assert len(data["items"]) == 1
    assert data["total_pages"] == 2


def test_duplicate_registration_conflict(client, register_user):
    register_user("First", "same@example.com")
    response = client.post("/api/auth/register", json={"name": "Second", "email": "same@example.com", "password": "Password123!"})
    assert response.status_code == 409
