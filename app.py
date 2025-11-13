from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import os
import psycopg2
import boto3
import json

app = FastAPI(title="Practice AWS Integration")

# Simple in-memory sample for quick tests
SAMPLE = [
    {"id": 1, "name": "Alice", "role": "tester"},
    {"id": 2, "name": "Bob", "role": "devops"}
]

class Item(BaseModel):
    id: int
    name: str
    role: str

@app.get("/")
def root():
    return {"status": "ok", "app": "practice-aws-integration"}

@app.get("/items")
def list_items():
    return SAMPLE

@app.get("/items/{item_id}")
def get_item(item_id: int):
    for it in SAMPLE:
        if it["id"] == item_id:
            return it
    raise HTTPException(status_code=404, detail="Item not found")

# Endpoint to test DB (Postgres) connection
@app.get("/db-status")
def db_status():
    db_url = os.environ.get("DATABASE_URL")
    if not db_url:
        return {"db": "no DATABASE_URL set"}
    try:
        conn = psycopg2.connect(db_url)
        cur = conn.cursor()
        cur.execute("SELECT 1")
        val = cur.fetchone()
        cur.close()
        conn.close()
        return {"db_ok": val}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Endpoint to test DynamoDB (optional)
@app.get("/dynamo-test")
def dynamo_test():
    table_name = os.environ.get("DYNAMO_TABLE")
    if not table_name:
        return {"dynamo": "no DYNAMO_TABLE set"}
    client = boto3.client("dynamodb")
    resp = client.list_tables(Limit=10)
    return {"tables_count": len(resp.get("TableNames", []))}
