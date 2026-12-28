import os
from datetime import date

def save_call_postgres(customer_id, response_key, outcome):
    dsn = os.getenv("POSTGRES_DSN")
    if not dsn: return False
    import psycopg
    with psycopg.connect(dsn) as conn:
        conn.execute("""INSERT INTO call_responses(customer_id,response_key,outcome,called_on)
                        VALUES (%s,%s,%s,%s)""", (customer_id,response_key,outcome,date.today()))
    return True

def save_mongo_event(document):
    uri = os.getenv("MONGODB_URI")
    if not uri: return False
    from pymongo import MongoClient
    db = MongoClient(uri)[os.getenv("MONGODB_DATABASE","shramii")]
    db.call_transcripts.insert_one(document)
    db.extracted_details.insert_one({"customer_id":document["customer_id"],"details":document.get("details")})
    db.agent_decision_logs.insert_one({"customer_id":document["customer_id"],"decision":document["decision"],"reason":document["reason"],"human_handoff":document["human_handoff"]})
    return True
