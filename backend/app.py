"""
API REST de gestion des taches (Gestion des taches).
Flask + mysql-connector-python.
Une connexion MySQL est ouverte par requete, avec retry : 30 essais, 2 s d'intervalle.
Ecoute sur 0.0.0.0:5000.
"""
import os
import time

import mysql.connector
from flask import Flask, jsonify, request

app = Flask(__name__)

# Configuration lue depuis les variables d'environnement.
# DB_HOST par defaut = "db" (nom du service Docker), jamais "localhost".
DB_HOST = os.environ.get("DB_HOST", "db")
DB_USER = os.environ.get("DB_USER", "appuser")
DB_PASSWORD = os.environ.get("DB_PASSWORD", "apppass")
DB_NAME = os.environ.get("DB_NAME", "tasksdb")
DB_PORT = int(os.environ.get("DB_PORT", "3306"))

MAX_RETRIES = 30
RETRY_DELAY_SECONDS = 2


def get_connection():
    """Ouvre une connexion MySQL par requete, avec retry (30 essais, 2 s d'attente)."""
    last_error = None
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            return mysql.connector.connect(
                host=DB_HOST,
                port=DB_PORT,
                user=DB_USER,
                password=DB_PASSWORD,
                database=DB_NAME,
            )
        except mysql.connector.Error as exc:
            last_error = exc
            app.logger.warning(
                "Tentative %d/%d : connexion MySQL impossible (%s)",
                attempt,
                MAX_RETRIES,
                exc,
            )
            time.sleep(RETRY_DELAY_SECONDS)
    raise last_error


def row_to_dict(row):
    """Convertit une ligne SQL en dictionnaire JSON serialisable."""
    return {
        "id": row[0],
        "title": row[1],
        "description": row[2],
        "done": bool(row[3]),
        "created_at": row[4].isoformat() if row[4] else None,
    }


@app.get("/api/health")
def health():
    """Verifie que l'API et la connexion MySQL fonctionnent."""
    try:
        conn = get_connection()
        try:
            cur = conn.cursor()
            cur.execute("SELECT 1")
            cur.fetchone()
            cur.close()
        finally:
            conn.close()
        return jsonify({"status": "ok", "database": "up"}), 200
    except mysql.connector.Error:
        return jsonify({"status": "degraded", "database": "down"}), 503


@app.get("/api/tasks")
def list_tasks():
    """Retourne la liste complete des taches."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT id, title, description, done, created_at FROM tasks ORDER BY id")
        rows = cur.fetchall()
        cur.close()
    finally:
        conn.close()
    return jsonify([row_to_dict(r) for r in rows]), 200


@app.get("/api/tasks/<int:task_id>")
def get_task(task_id):
    """Retourne une tache par son identifiant."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT id, title, description, done, created_at FROM tasks WHERE id = %s", (task_id,))
        row = cur.fetchone()
        cur.close()
    finally:
        conn.close()
    if row is None:
        return jsonify({"error": "Tache introuvable"}), 404
    return jsonify(row_to_dict(row)), 200


@app.post("/api/tasks")
def create_task():
    """Cree une nouvelle tache (JSON: title, description optionnel)."""
    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "").strip()
    description = (data.get("description") or "").strip()
    if not title:
        return jsonify({"error": "Le champ 'title' est obligatoire"}), 400

    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO tasks (title, description) VALUES (%s, %s)",
            (title, description),
        )
        conn.commit()
        new_id = cur.lastrowid
        cur.execute("SELECT id, title, description, done, created_at FROM tasks WHERE id = %s", (new_id,))
        row = cur.fetchone()
        cur.close()
    finally:
        conn.close()
    return jsonify(row_to_dict(row)), 201


@app.put("/api/tasks/<int:task_id>")
def update_task(task_id):
    """Met a jour une tache (JSON: title, description, done - champs partiels acceptes)."""
    data = request.get_json(silent=True) or {}
    if not data:
        return jsonify({"error": "Corps JSON vide"}), 400

    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT id FROM tasks WHERE id = %s", (task_id,))
        if cur.fetchone() is None:
            cur.close()
            return jsonify({"error": "Tache introuvable"}), 404

        fields, values = [], []
        if "title" in data:
            title = (data.get("title") or "").strip()
            if not title:
                cur.close()
                return jsonify({"error": "Le champ 'title' ne peut pas etre vide"}), 400
            fields.append("title = %s")
            values.append(title)
        if "description" in data:
            fields.append("description = %s")
            values.append((data.get("description") or "").strip())
        if "done" in data:
            fields.append("done = %s")
            values.append(bool(data.get("done")))

        values.append(task_id)
        cur.execute("UPDATE tasks SET " + ", ".join(fields) + " WHERE id = %s", tuple(values))
        conn.commit()
        cur.execute("SELECT id, title, description, done, created_at FROM tasks WHERE id = %s", (task_id,))
        row = cur.fetchone()
        cur.close()
    finally:
        conn.close()
    return jsonify(row_to_dict(row)), 200


@app.delete("/api/tasks/<int:task_id>")
def delete_task(task_id):
    """Supprime une tache par son identifiant."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("DELETE FROM tasks WHERE id = %s", (task_id,))
        conn.commit()
        deleted = cur.rowcount
        cur.close()
    finally:
        conn.close()
    if deleted == 0:
        return jsonify({"error": "Tache introuvable"}), 404
    return jsonify({"deleted": task_id}), 200


if __name__ == "__main__":
    # Ecoute sur toutes les interfaces, requis dans un conteneur Docker.
    app.run(host="0.0.0.0", port=5000)
