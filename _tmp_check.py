from dotenv import load_dotenv
import os, psycopg
load_dotenv('.env')
conn = psycopg.connect(host=os.getenv('PGHOST'), port=os.getenv('PGPORT'), dbname=os.getenv('PGDATABASE'), user=os.getenv('PGUSER'), password=os.getenv('PGPASSWORD'))
cur = conn.cursor()
cur.execute("SELECT table_schema,table_name FROM information_schema.tables WHERE table_schema in ('public','warehouse') ORDER BY 1,2")
print('tables', cur.fetchall())
for t in ['warehouse.dim_movies','warehouse.dim_users','warehouse.dim_time','warehouse.fact_ratings']:
    cur.execute(f'SELECT COUNT(*) FROM {t}')
    print(t, cur.fetchone()[0])
cur.execute("SELECT indexname,indexdef FROM pg_indexes WHERE schemaname='public' AND tablename='ratings' ORDER BY indexname")
print('ratings_indexes', cur.fetchall())
cur.execute("""SELECT conname, contype, pg_get_constraintdef(c.oid)
FROM pg_constraint c JOIN pg_class t ON t.oid=c.conrelid JOIN pg_namespace n ON n.oid=t.relnamespace
WHERE n.nspname='public' AND t.relname='ratings' ORDER BY conname""")
print('ratings_constraints', cur.fetchall())
conn.close()
