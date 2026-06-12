# Expense Sharing Service

A REST API to split shared expenses among groups — inspired by Splitwise.

---

## Tech Stack
- **Python 3.12** · **FastAPI** · **SQLAlchemy** · **Pydantic** · **SQLite** · **Uvicorn**
- **Frontend:** Streamlit

---

## Project Structure
```
splitvise/
├── requirements.txt
├── splitwise.db           # auto-created on first run
├── app/
│   ├── main.py            # app entry, route registration
│   ├── database.py        # SQLite engine + session
│   ├── models.py          # ORM models
│   ├── schemas.py         # Pydantic schemas
│   └── routes/
│       ├── user_routes.py
│       ├── group_routes.py
│       ├── expense_routes.py
│       └── balance_routes.py
└── frontend/
    └── streamlit_app.py
```

---

## Database Schema

| Table | Key Columns |
|-------|-------------|
| `users` | `id`, `name` |
| `groups` | `id`, `name` |
| `group_members` | `id`, `group_id`, `user_id` · UNIQUE(group_id, user_id) |
| `expenses` | `id`, `group_id`, `paid_by`, `amount`, `description`, `created_at` |
| `settlements` | `id`, `from_user_id`, `to_user_id`, `amount`, `created_at` |

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/users/` | Create user |
| `GET` | `/users/` | List all users |
| `POST` | `/groups/` | Create group |
| `DELETE` | `/groups/{id}` | Delete group |
| `POST` | `/groups/{id}/members` | Add user to group |
| `DELETE` | `/groups/{id}/members/{uid}` | Remove user from group |
| `GET` | `/groups/{id}/members` | List group members |
| `POST` | `/expenses` | Add expense |
| `GET` | `/groups/{id}/expenses` | List group expenses |
| `GET` | `/balances` | View all balances |

---

## Setup & Run

```bash
# Install dependencies
pip install -r requirements.txt

# Terminal 1 — Backend
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000

# Terminal 2 — Frontend
python -m streamlit run frontend/streamlit_app.py --server.port 8501
```

| Service | URL |
|---------|-----|
| Streamlit UI | http://localhost:8501 |
| Swagger Docs | http://127.0.0.1:8000/docs |

> `GET /` returns 404 — this is normal. No root route is defined.

---

## Balance Calculation Logic

For each expense, `share = amount ÷ group_member_count`. Every non-payer member owes the payer their share. Opposite debts are **netted out**.

**Example:** Dinner ₹1200 paid by Mohit (3 members → ₹400/person)
```json
{
  "Rahul": { "owes": { "Mohit": 400 } },
  "Ankit": { "owes": { "Mohit": 400 } }
}
```
Balances are computed on-the-fly — no separate balance table needed.

---

## Validation Rules

- Name / description cannot be empty or whitespace
- Amount must be `> 0`
- Group and payer user must exist
- Payer must be a member of the group
- Duplicate group membership is prevented (DB unique constraint)

---

## Assumptions

- Equal splits only (no custom splits)
- `/balances` is global — across all groups
- No authentication
- No soft deletes for users or expenses
- All amounts in the same currency (₹)

---

## Future Improvements

- Settle Up (`POST /settle`) — settlements table already in schema
- Unequal / percentage-based splits
- Per-group balance view
- JWT authentication
- Pagination on list endpoints
- Docker support
- Unit tests (pytest + in-memory SQLite)
