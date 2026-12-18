import csv,sqlite3,statistics
from pathlib import Path
from datetime import date
from collections import defaultdict
from decimal import Decimal
db=sqlite3.connect(':memory:')
def read(t):
 with open('data/'+t+'.csv') as f:return list(csv.DictReader(f))
for t in ('clients','transactions'):
 rows=read(t)
 db.execute('CREATE TABLE '+t+' ('+','.join(rows[0])+')')
 db.executemany('INSERT INTO '+t+' VALUES ('+','.join('?'*len(rows[0]))+')',[tuple(r.values()) for r in rows])
db.executescript(Path('analysis.sql').read_text())
db.row_factory=sqlite3.Row
def export(n,q):
 rows=list(db.execute(q))
 with open('results/'+n+'.csv','w') as f:
  w=csv.writer(f);w.writerow(rows[0].keys());w.writerows(rows)
 return rows
s=export('clients_summary','select * from clients_summary order by id')
export('return_curve','select * from return_curve')
for key in ['channel','cohort','frequency','household']:
 export(key,f'''select {key},count(*) clients,sum(is_repeat) repeat_clients,sum(eligible) eligible_90,sum(retained) returns_90,round(100.0*sum(retained)/sum(eligible),1) rate_90,round(sum(collected),2) paid,round(avg(collected),2) observed_value,round(sum(repeat_paid),2) repeat_paid from clients_summary group by {key}''')
d=defaultdict(set);cash=defaultdict(list)
assert len(set(r['Transaction_ID'] for r in rows))==len(rows)==812
for r in rows:
 k=r['Client_ID'];day=date.fromisoformat(r['Service_Date']);d[k].add(day)
 assert r['Payment_Status'] in ['Paid','Pending']
 if r['Payment_Status']=='Paid':cash[k].append((day,Decimal(r['Revenue'])))
end=max(map(max,d.values()))
assert len(s)==len(d)==len(read('clients'))==125
for r in s:
 k=r['id'];days=sorted(d[k]);gap=(days[1]-days[0]).days if len(days)>1 else None
 assert r['is_repeat']==int(len(days)>1)
 assert (len(days),gap)==(r['visits'],r['second_gap'])
 eligible=(end-days[0]).days>=90
 assert r['eligible']==eligible and r['retained']==(int(gap is not None and gap<=90) if eligible else None)
 assert sum(x for day,x in cash[k])==Decimal(str(r['collected']))
 assert sum(x for day,x in cash[k] if day>days[0])==Decimal(str(r['repeat_paid']))
print(tuple(db.execute('select sum(visits),sum(is_repeat),sum(eligible),sum(retained),sum(booked),sum(collected),sum(repeat_paid),avg(collected) from clients_summary').fetchone()),statistics.median(r['second_gap'] for r in s if r['is_repeat']))
with sqlite3.connect('daffodil_client_retention.db') as dest:db.backup(dest)
