#!/usr/bin/env python3
"""Apply supabase/migrations to an empty Postgres and check the result matches the SQLAlchemy models.

Usage: DATABASE_URL=postgresql://... python scripts/check_migrations.py   (use a throwaway database)
"""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "backend"))
from sqlalchemy import inspect, text  # noqa: E402
from sqlalchemy.dialects import postgresql  # noqa: E402

from app import models  # noqa: E402,F401
from app.db import Base, make_engine  # noqa: E402

engine = make_engine(os.environ["DATABASE_URL"])
if inspect(engine).get_table_names():
    sys.exit("Refusing to run: the database is not empty.")
for f in sorted((ROOT / "supabase" / "migrations").glob("*.sql")):
    with engine.begin() as c:
        c.connection.driver_connection.execute(f.read_text())
    print("applied", f.name)

insp, errors = inspect(engine), []
want = set(Base.metadata.tables)
if (have := set(insp.get_table_names())) != want:
    errors.append(f"tables differ: {have ^ want}")
kind = lambda t: str(t.compile(dialect=postgresql.dialect()))  # noqa: E731
for name in want & have:
    t = Base.metadata.tables[name]
    m = {c.name: (kind(c.type).replace("FLOAT", "DOUBLE PRECISION"), bool(c.nullable)) for c in t.columns}
    d = {c["name"]: (kind(c["type"]), c["nullable"]) for c in insp.get_columns(name)}
    if m != d:
        errors.append(f"{name} columns differ: model {m} database {d}")
    mi = {tuple(c.name for c in i.columns) for i in t.indexes}
    di = {tuple(i["column_names"]) for i in insp.get_indexes(name) if not i.get("duplicates_constraint")}
    if mi != di:
        errors.append(f"{name} indexes differ: {mi ^ di}")
    mu = {tuple(c.name for c in k.columns) for k in t.constraints if k.__class__.__name__ == "UniqueConstraint"}
    if mu != (du := {tuple(u["column_names"]) for u in insp.get_unique_constraints(name)}):
        errors.append(f"{name} unique constraints differ: {mu ^ du}")
    with engine.connect() as c:
        if not c.scalar(text("select relrowsecurity from pg_class where oid = to_regclass(:n)"), {"n": name}):
            errors.append(f"{name}: row-level security is off")
print("\n".join(errors) or f"{len(want)} tables match the models, row-level security on")
sys.exit(bool(errors))
