# ClawHunt #2570 - Lead Assignee Five-Factor Ranker

Five-factor weighted ranking algorithm (`rank_assignees`) backed by PostgreSQL 16 (`sai_assign_weight`) and Alembic migrations, with CRM/IAM/Taxonomy stubs and a 12-rep fictional dataset.

## Run Locally

```bash
export DATABASE_URL=postgresql+psycopg://postgres:postgres@127.0.0.1:5432/clawhunt_2570_test
alembic upgrade head
python -m pytest -v
```

## Test Output

```text
1 passed in 0.70s
```
