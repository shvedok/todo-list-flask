from flask import Flask, jsonify, render_template, request

from storage import load_tasks, save_tasks

app = Flask(__name__)


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/api/tasks")
def get_tasks():
    return jsonify(load_tasks())


@app.post("/api/tasks")
def create_task():
    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "").strip()
    if not title:
        return jsonify({"error": "Название задачи обязательно"}), 400

    tasks = load_tasks()
    new_id = max((task["id"] for task in tasks), default=0) + 1
    task = {"id": new_id, "title": title, "done": False}
    tasks.append(task)
    save_tasks(tasks)
    return jsonify(task), 201


@app.patch("/api/tasks/<int:task_id>")
def update_task(task_id: int):
    data = request.get_json(silent=True) or {}
    tasks = load_tasks()
    for task in tasks:
        if task["id"] == task_id:
            if "done" in data:
                task["done"] = bool(data["done"])
            if "title" in data:
                title = str(data["title"]).strip()
                if title:
                    task["title"] = title
            save_tasks(tasks)
            return jsonify(task)
    return jsonify({"error": "Задача не найдена"}), 404


@app.delete("/api/tasks/<int:task_id>")
def delete_task(task_id: int):
    tasks = load_tasks()
    filtered = [task for task in tasks if task["id"] != task_id]
    if len(filtered) == len(tasks):
        return jsonify({"error": "Задача не найдена"}), 404
    save_tasks(filtered)
    return "", 204


if __name__ == "__main__":
    app.run(debug=True)
