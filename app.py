"""
Tag Manager Microservice (MS9)
CS 361 - Sprint 3, Big Pool
Author: Devin Gaughan

Provides CRUD operations for tags on any entity.
Designed for the Character Lore Tracker (DraftDaemon) but
generic enough for any teammate's main program to use.

Endpoints:
    POST   /tags                    - Create a tag
    GET    /tags?entity_id=&entity_type=  - Get tags for an entity
    DELETE /tags/<tag_id>           - Remove a tag
    GET    /tags/all                - List every tag (admin/debug)
"""

from flask import Flask, request, jsonify
import sqlite3
import uuid

app = Flask(__name__)
DB_PATH = "tags.db"


# -- Database helpers --

def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_conn()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS tags (
            tag_id     TEXT PRIMARY KEY,
            entity_id  TEXT NOT NULL,
            entity_type TEXT NOT NULL,
            tag_name   TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()


# -- Routes --

@app.route("/tags", methods=["POST"])
def create_tag():
    """Create a new tag on an entity."""

    if not request.is_json:
        return jsonify({
            "error_code": "INVALID_CONTENT_TYPE",
            "message": "Request must be JSON"
        }), 400

    body = request.get_json()

    # Validate required fields
    missing = [f for f in ("entity_id", "entity_type", "tag_name") if f not in body or not str(body[f]).strip()]
    if missing:
        return jsonify({
            "error_code": "MISSING_FIELDS",
            "message": f"Missing required field(s): {', '.join(missing)}"
        }), 400

    tag_id = str(uuid.uuid4())[:8]
    entity_id = str(body["entity_id"]).strip()
    entity_type = str(body["entity_type"]).strip()
    tag_name = str(body["tag_name"]).strip().lower()

    conn = get_conn()

    # Prevent duplicate tags on the same entity
    existing = conn.execute(
        "SELECT tag_id FROM tags WHERE entity_id=? AND entity_type=? AND tag_name=?",
        (entity_id, entity_type, tag_name)
    ).fetchone()

    if existing:
        conn.close()
        return jsonify({
            "error_code": "DUPLICATE_TAG",
            "message": f"Tag '{tag_name}' already exists on this entity"
        }), 409

    conn.execute(
        "INSERT INTO tags (tag_id, entity_id, entity_type, tag_name) VALUES (?, ?, ?, ?)",
        (tag_id, entity_id, entity_type, tag_name)
    )
    conn.commit()
    conn.close()

    return jsonify({
        "tag_id": tag_id,
        "entity_id": entity_id,
        "entity_type": entity_type,
        "tag_name": tag_name
    }), 201


@app.route("/tags", methods=["GET"])
def get_tags():
    """Retrieve tags for a specific entity."""

    entity_id = request.args.get("entity_id")
    entity_type = request.args.get("entity_type")

    if not entity_id or not entity_type:
        return jsonify({
            "error_code": "MISSING_PARAMS",
            "message": "Both entity_id and entity_type query parameters are required"
        }), 400

    conn = get_conn()
    rows = conn.execute(
        "SELECT tag_id, entity_id, entity_type, tag_name, created_at FROM tags WHERE entity_id=? AND entity_type=?",
        (entity_id.strip(), entity_type.strip())
    ).fetchall()
    conn.close()

    return jsonify([dict(row) for row in rows]), 200


@app.route("/tags/<tag_id>", methods=["DELETE"])
def delete_tag(tag_id):
    """Remove a tag by its ID."""

    conn = get_conn()
    cursor = conn.execute("DELETE FROM tags WHERE tag_id=?", (tag_id,))
    conn.commit()
    deleted = cursor.rowcount
    conn.close()

    if deleted == 0:
        return jsonify({
            "error_code": "NOT_FOUND",
            "message": f"No tag found with id '{tag_id}'"
        }), 404

    return jsonify({"deleted": True, "tag_id": tag_id}), 200


@app.route("/tags/all", methods=["GET"])
def all_tags():
    """List every tag (useful for debugging / admin)."""

    conn = get_conn()
    rows = conn.execute(
        "SELECT tag_id, entity_id, entity_type, tag_name, created_at FROM tags ORDER BY created_at DESC"
    ).fetchall()
    conn.close()

    return jsonify([dict(row) for row in rows]), 200


# -- Startup --

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5009, debug=True)
