# Tag Manager Microservice

CS 361 — Sprint 3, Big Pool (Microservice 9)

A lightweight Flask microservice that provides CRUD operations for tags on any entity. Designed for the Character Lore Tracker (DraftDaemon) but generic enough for any application.

## Endpoints

| Method | Route | Description |
|--------|-------|-------------|
| `POST` | `/tags` | Create a tag on an entity |
| `GET` | `/tags?entity_id=&entity_type=` | Get all tags for an entity |
| `DELETE` | `/tags/<tag_id>` | Remove a tag by ID |
| `GET` | `/tags/all` | List all tags (debug) |

## Quick Start

```bash
pip install flask
python app.py
```

Runs on `http://localhost:5009`

## Example Usage

```bash
# Create a tag
curl -X POST http://localhost:5009/tags \
  -H "Content-Type: application/json" \
  -d '{"entity_id": "Aldric", "entity_type": "character", "tag_name": "warrior"}'

# Get tags for a character
curl "http://localhost:5009/tags?entity_id=Aldric&entity_type=character"

# Delete a tag
curl -X DELETE http://localhost:5009/tags/<tag_id>
```
