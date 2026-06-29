# Инструкция: настройка GitHub Projects

Пошаговое руководство для выполнения практического задания.

## Шаг 1. Репозиторий на GitHub

1. Войдите на [github.com](https://github.com) под своей учётной записью.
2. Нажмите **+ → New repository**.
3. Заполните:
   - **Repository name:** `todo-list-flask` (или другое имя)
   - **Description:** «Учебный проект — веб-приложение Todo List на Flask»
   - **Public**
   - Не добавляйте README (он уже есть локально)
4. Нажмите **Create repository**.

### Загрузка локального кода

В терминале из папки проекта:

```powershell
cd "c:\Users\Andrey Dovksha\Desktop\folder cursor"
git init
git add .
git commit -m "Initial commit: Todo List Flask app"
git branch -M main
git remote add origin https://github.com/ВАШ_ЛОГИН/todo-list-flask.git
git push -u origin main
```

> Замените `ВАШ_ЛОГИН` на свой логин GitHub.

**Скриншот 1:** страница созданного репозитория (вкладка Code).

---

## Шаг 2. Создание Project (доска)

1. Откройте репозиторий → вкладка **Projects**.
2. Нажмите **Link a project → New project**.
3. Выберите шаблон **Board** (канбан-доска).
4. Название: `Todo List — Development Board`.

### Столбцы (Status)

По умолчанию GitHub Projects v2 использует поле **Status**. Настройте значения:

| Status       | Назначение                          |
|--------------|-------------------------------------|
| **Todo**     | Задачи в очереди                    |
| **In Progress** | Задачи в работе                  |
| **Done**     | Завершённые задачи                  |

Для добавления/редактирования: **Project settings → Fields → Status → Edit options**.

**Скриншот 2:** доска Projects с тремя столбцами.

---

## Шаг 3. Настройка полей (Fields)

В **Project settings → Fields** добавьте или включите:

| Поле        | Тип        | Значения / назначение                    |
|-------------|------------|------------------------------------------|
| **Status**  | Single select | Todo, In Progress, Done               |
| **Priority**| Single select | Low, Medium, High                       |
| **Effort**  | Number     | Оценка трудозатрат (1–5 story points)    |
| **Iteration** | Iteration | Sprint 1, Sprint 2 (спринты по 1 неделе) |

**Скриншот 3:** список настроенных полей проекта.

---

## Шаг 4. Milestones (итерации)

1. Репозиторий → **Issues → Milestones → New milestone**.
2. Создайте:
   - **Sprint 1** — due date: через 7 дней
   - **Sprint 2** — due date: через 14 дней

**Скриншот 4:** страница Milestones с двумя спринтами.

---

## Шаг 5. Создание Issues

1. **Issues → New issue** для каждой задачи из файла `docs/ISSUES.md`.
2. Заполните:
   - **Title** — название задачи
   - **Description** — чек-лист из ISSUES.md
   - **Labels** — `backend`, `frontend`, `setup`, и т.д.
   - **Milestone** — Sprint 1 или Sprint 2
3. После создания issue автоматически появится на доске (если проект привязан к репозиторию).

Либо добавьте вручную: на доске **+ Add item → search issues**.

**Скриншот 5:** список Issues (9 задач).

**Скриншот 6:** одна заполненная задача с полями Priority, Effort, Status.

---

## Шаг 6. Приоритизация и распределение

Перетащите карточки по столбцам:

| Столбец       | Задачи (номера)   |
|---------------|-------------------|
| **Done**      | #1, #2, #3, #4    |
| **In Progress** | #5, #6          |
| **Todo**      | #7, #8, #9        |

Установите **Effort** и **Priority** согласно `docs/ISSUES.md`.

**Скриншот 7:** доска с распределёнными задачами и заполненными полями.

---

## Шаг 7. Labels (метки)

**Issues → Labels → New label:**

| Label        | Цвет    |
|--------------|---------|
| `setup`      | #0075ca |
| `backend`    | #d73a4a |
| `frontend`   | #0e8a16 |
| `api`        | #fbca04 |
| `testing`    | #e99695 |
| `docs`       | #5319e7 |
| `priority: high` | #b60205 |
| `priority: medium` | #fbca04 |
| `priority: low` | #0e8a16 |

---

## Полезные ссылки

- [GitHub Projects documentation](https://docs.github.com/en/issues/planning-and-tracking-with-projects)
- [About milestones](https://docs.github.com/en/issues/using-labels-and-milestones-to-track-work/about-milestones)
