"""One-time setup: labels, milestones, issues, and GitHub Project board."""
from __future__ import annotations

import json
import subprocess
import urllib.error
import urllib.request
from datetime import date, timedelta

OWNER = "shvedok"
REPO = "todo-list-flask"
API = "https://api.github.com"


def get_token() -> str:
    payload = "protocol=https\nhost=github.com\n\n"
    result = subprocess.run(
        ["git", "credential", "fill"],
        input=payload,
        text=True,
        capture_output=True,
        check=True,
    )
    for line in result.stdout.splitlines():
        if line.startswith("password="):
            return line.split("=", 1)[1]
    raise RuntimeError("GitHub token not found in credential manager")


def request(method: str, url: str, token: str, data: dict | None = None) -> dict | list:
    body = None if data is None else json.dumps(data).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        method=method,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "Content-Type": "application/json",
            "User-Agent": "todo-list-setup-script",
        },
    )
    try:
        with urllib.request.urlopen(req) as response:
            raw = response.read().decode("utf-8")
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"{method} {url} failed: {exc.code} {detail}") from exc


def graphql(token: str, query: str, variables: dict | None = None) -> dict:
    payload = {"query": query}
    if variables:
        payload["variables"] = variables
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=body,
        method="POST",
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "todo-list-setup-script",
        },
    )
    with urllib.request.urlopen(req) as response:
        result = json.loads(response.read().decode("utf-8"))
    if result.get("errors"):
        raise RuntimeError(json.dumps(result["errors"], ensure_ascii=False))
    return result["data"]


def ensure_label(token: str, name: str, color: str) -> None:
    try:
        request("POST", f"{API}/repos/{OWNER}/{REPO}/labels", token, {"name": name, "color": color})
        print(f"label created: {name}")
    except RuntimeError as exc:
        if "already_exists" in str(exc) or "422" in str(exc):
            print(f"label exists: {name}")
        else:
            raise


def ensure_milestone(token: str, title: str, description: str, due_on: str) -> int:
    milestones = request("GET", f"{API}/repos/{OWNER}/{REPO}/milestones?state=all", token)
    for milestone in milestones:
        if milestone["title"] == title:
            print(f"milestone exists: {title} (#{milestone['number']})")
            return milestone["number"]
    created = request(
        "POST",
        f"{API}/repos/{OWNER}/{REPO}/milestones",
        token,
        {"title": title, "description": description, "due_on": due_on},
    )
    print(f"milestone created: {title} (#{created['number']})")
    return created["number"]


def create_issue(token: str, title: str, body: str, labels: list[str], milestone: int) -> int:
    issue = request(
        "POST",
        f"{API}/repos/{OWNER}/{REPO}/issues",
        token,
        {"title": title, "body": body, "labels": labels, "milestone": milestone},
    )
    print(f"issue created: #{issue['number']} {title}")
    return issue["number"]


def get_repo_node_id(token: str) -> str:
    data = graphql(
        token,
        """
        query($owner: String!, $name: String!) {
          repository(owner: $owner, name: $name) { id }
        }
        """,
        {"owner": OWNER, "name": REPO},
    )
    return data["repository"]["id"]


def get_user_id(token: str) -> str:
    data = graphql(token, "query { viewer { id login } }")
    print(f"authenticated as: {data['viewer']['login']}")
    return data["viewer"]["id"]


def create_project(token: str, owner_id: str) -> str:
    existing = graphql(
        token,
        """
        query($login: String!) {
          user(login: $login) {
            projectsV2(first: 20) {
              nodes { id title url }
            }
          }
        }
        """,
        {"login": OWNER},
    )
    for project in existing["user"]["projectsV2"]["nodes"]:
        if project["title"] == "Todo List — Development Board":
            print(f"project exists: {project['url']}")
            return project["id"]

    created = graphql(
        token,
        """
        mutation($ownerId: ID!, $title: String!) {
          createProjectV2(input: {ownerId: $ownerId, title: $title}) {
            projectV2 { id url }
          }
        }
        """,
        {"ownerId": owner_id, "title": "Todo List — Development Board"},
    )
    project = created["createProjectV2"]["projectV2"]
    print(f"project created: {project['url']}")
    return project["id"]


def link_repo_to_project(token: str, project_id: str, repo_node_id: str) -> None:
    try:
        graphql(
            token,
            """
            mutation($projectId: ID!, $repositoryId: ID!) {
              linkProjectV2ToRepository(input: {projectId: $projectId, repositoryId: $repositoryId}) {
                repository { nameWithOwner }
              }
            }
            """,
            {"projectId": project_id, "repositoryId": repo_node_id},
        )
        print("project linked to repository")
    except RuntimeError as exc:
        if "already exists" in str(exc).lower():
            print("project already linked to repository")
        else:
            raise


def get_issue_node_id(token: str, number: int) -> str:
    data = graphql(
        token,
        """
        query($owner: String!, $name: String!, $number: Int!) {
          repository(owner: $owner, name: $name) {
            issue(number: $number) { id title }
          }
        }
        """,
        {"owner": OWNER, "name": REPO, "number": number},
    )
    return data["repository"]["issue"]["id"]


def add_issues_to_project(token: str, project_id: str, issue_numbers: list[int]) -> dict[int, str]:
    mapping: dict[int, str] = {}
    for number in issue_numbers:
        issue_id = get_issue_node_id(token, number)
        data = graphql(
            token,
            """
            mutation($projectId: ID!, $contentId: ID!) {
              addProjectV2ItemById(input: {projectId: $projectId, contentId: $contentId}) {
                item { id }
              }
            }
            """,
            {"projectId": project_id, "contentId": issue_id},
        )
        mapping[number] = data["addProjectV2ItemById"]["item"]["id"]
    print(f"added {len(mapping)} issues to project")
    return mapping


def get_project_fields(token: str, project_id: str) -> dict[str, dict]:
    data = graphql(
        token,
        """
        query($projectId: ID!) {
          node(id: $projectId) {
            ... on ProjectV2 {
              fields(first: 30) {
                nodes {
                  ... on ProjectV2FieldCommon { id name }
                  ... on ProjectV2SingleSelectField { id name options { id name } }
                  ... on ProjectV2IterationField { id name configuration { iterations { id title } } }
                }
              }
            }
          }
        }
        """,
        {"projectId": project_id},
    )
    fields = {}
    for field in data["node"]["fields"]["nodes"]:
        if field and field.get("name"):
            fields[field["name"]] = field
    return fields


def set_single_select(token: str, project_id: str, item_id: str, field: dict, value: str) -> None:
    option_id = next(opt["id"] for opt in field["options"] if opt["name"].lower() == value.lower())
    graphql(
        token,
        """
        mutation($projectId: ID!, $itemId: ID!, $fieldId: ID!, $optionId: String!) {
          updateProjectV2ItemFieldValue(
            input: {
              projectId: $projectId
              itemId: $itemId
              fieldId: $fieldId
              value: { singleSelectOptionId: $optionId }
            }
          ) { projectV2Item { id } }
        }
        """,
        {
            "projectId": project_id,
            "itemId": item_id,
            "fieldId": field["id"],
            "optionId": option_id,
        },
    )


def main() -> None:
    token = get_token()
    labels = [
        ("setup", "0075ca"),
        ("backend", "d73a4a"),
        ("frontend", "0e8a16"),
        ("api", "fbca04"),
        ("testing", "e99695"),
        ("docs", "5319e7"),
        ("priority: high", "b60205"),
        ("priority: medium", "fbca04"),
        ("priority: low", "0e8a16"),
    ]
    for name, color in labels:
        ensure_label(token, name, color)

    sprint1_due = (date.today() + timedelta(days=7)).isoformat()
    sprint2_due = (date.today() + timedelta(days=14)).isoformat()
    sprint1 = ensure_milestone(token, "Sprint 1", "Backend и инициализация проекта", sprint1_due)
    sprint2 = ensure_milestone(token, "Sprint 2", "Frontend, тестирование и документация", sprint2_due)

    issues_spec = [
        (
            "Создать структуру репозитория",
            "- [x] Создать README с описанием проекта\n- [x] Добавить `.gitignore`\n- [x] Настроить виртуальное окружение Python",
            ["setup", "priority: high"],
            sprint1,
            "Done",
        ),
        (
            "Настроить Flask-приложение",
            "- [x] Создать `app.py` с базовым маршрутом `/`\n- [x] Подключить шаблон `index.html`\n- [x] Проверить запуск сервера на порту 5000",
            ["backend", "priority: high"],
            sprint1,
            "Done",
        ),
        (
            "Реализовать хранение задач в JSON",
            "- [x] Модуль `storage.py` для чтения/записи\n- [x] Автосоздание файла `data/tasks.json`\n- [x] Обработка пустого списка задач",
            ["backend", "priority: high"],
            sprint1,
            "Done",
        ),
        (
            "REST API: получение и создание задач",
            "- [x] `GET /api/tasks` — список всех задач\n- [x] `POST /api/tasks` — создание задачи с валидацией title\n- [x] Возврат корректных HTTP-кодов (201, 400)",
            ["backend", "api", "priority: high"],
            sprint1,
            "Done",
        ),
        (
            "REST API: обновление и удаление задач",
            "- [x] `PATCH /api/tasks/<id>` — отметка выполнения\n- [x] `DELETE /api/tasks/<id>` — удаление задачи\n- [x] Обработка ошибки 404",
            ["backend", "api", "priority: medium"],
            sprint2,
            "In Progress",
        ),
        (
            "Вёрстка главной страницы",
            "- [x] Форма добавления задачи\n- [x] Список задач с чекбоксами\n- [ ] Улучшить адаптивную вёрстку (CSS)",
            ["frontend", "priority: medium"],
            sprint2,
            "In Progress",
        ),
        (
            "JavaScript: взаимодействие с API",
            "- [ ] Загрузка задач при открытии страницы\n- [ ] Добавление задачи без перезагрузки\n- [ ] Переключение статуса и удаление",
            ["frontend", "priority: medium"],
            sprint2,
            "Todo",
        ),
        (
            "Ручное тестирование приложения",
            "- [ ] Проверить CRUD-операции через UI\n- [ ] Проверить сохранение данных после перезапуска\n- [ ] Зафиксировать найденные баги в Issues",
            ["testing", "priority: low"],
            sprint2,
            "Todo",
        ),
        (
            "Финализировать README и инструкцию по развёртыванию",
            "- [ ] Добавить скриншот интерфейса\n- [ ] Описать требования (Python 3.10+)\n- [ ] Добавить раздел «Возможные улучшения»",
            ["docs", "priority: low"],
            sprint2,
            "Todo",
        ),
    ]

    existing_issues = request("GET", f"{API}/repos/{OWNER}/{REPO}/issues?state=all", token)
    if len(existing_issues) >= 9:
        issue_numbers = [issue["number"] for issue in sorted(existing_issues, key=lambda x: x["number"])[:9]]
        print("issues already exist, reusing existing numbers")
    else:
        issue_numbers = []
        for title, body, issue_labels, milestone, _status in issues_spec:
            issue_numbers.append(create_issue(token, title, body, issue_labels, milestone))

    owner_id = get_user_id(token)
    repo_node_id = get_repo_node_id(token)
    project_id = create_project(token, owner_id)
    link_repo_to_project(token, project_id, repo_node_id)
    item_map = add_issues_to_project(token, project_id, issue_numbers)
    fields = get_project_fields(token, project_id)

    status_field = fields.get("Status")
    if not status_field:
        raise RuntimeError("Status field not found on project")

    for index, (_, _, _, _, status) in enumerate(issues_spec):
        number = issue_numbers[index]
        set_single_select(token, project_id, item_map[number], status_field, status)
        print(f"issue #{number} -> {status}")

    project_url = graphql(
        token,
        "query($id: ID!) { node(id: $id) { ... on ProjectV2 { url } } }",
        {"id": project_id},
    )["node"]["url"]
    print("DONE")
    print(f"Repository: https://github.com/{OWNER}/{REPO}")
    print(f"Project: {project_url}")


if __name__ == "__main__":
    main()
