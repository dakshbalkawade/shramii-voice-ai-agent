// Example MongoDB documents. These are inserted by src/persistence.py when MongoDB is configured.
db.call_transcripts.findOne({ customer_id: "C06" });
db.agent_decision_logs.find({ human_handoff: true });
