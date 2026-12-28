import os
from datetime import date, timedelta
from dotenv import load_dotenv
import psycopg
load_dotenv()
dsn=os.getenv("POSTGRES_DSN")
if not dsn: raise SystemExit("Set POSTGRES_DSN in .env")
appliances=["washing_machine","refrigerator","microwave","air_conditioner"]
with psycopg.connect(dsn) as conn:
    for i in range(1,11):
        cid=f"C{i:02d}"
        conn.execute("INSERT INTO customers(customer_id,full_name,phone,language) VALUES (%s,%s,%s,%s) ON CONFLICT DO NOTHING",
                     (cid,f"Mock Customer {i}",f"+91000000{i:04d}","English" if i%2 else "Hindi"))
        conn.execute("""INSERT INTO visits(visit_id,customer_id,appliance,visit_date,slot_start,slot_end,status)
                        VALUES (%s,%s,%s,%s,%s,%s,'booked') ON CONFLICT DO NOTHING""",
                     (f"V{i:02d}",cid,appliances[(i-1)%4],date.today()+timedelta(days=1),
                      f"{9+(i-1)%8:02d}:00",f"{10+(i-1)%8:02d}:00"))
    for i in range(1,4):
        conn.execute("INSERT INTO technicians(technician_id,full_name,skills) VALUES (%s,%s,ARRAY['general']) ON CONFLICT DO NOTHING",
                     (f"TECH-0{i}",f"Mock Technician {i}"))
    for i in range(1,5):
        cid=f"W{i:02d}"
        conn.execute("INSERT INTO customers(customer_id,full_name,phone,language) VALUES (%s,%s,%s,'Unknown') ON CONFLICT DO NOTHING",
                     (cid,f"Waiting Customer {i}",f"+91999999{i:04d}"))
        conn.execute("INSERT INTO waiting_list(customer_id,appliance,preferred_date) VALUES (%s,'general',%s) ON CONFLICT DO NOTHING",
                     (cid,date.today()+timedelta(days=1)))
print("Seeded 10 visits, 3 technicians and 4 waiting-list customers.")
