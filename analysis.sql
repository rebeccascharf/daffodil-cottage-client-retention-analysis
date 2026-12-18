-- Multiple services on a single day count as one visit. Retain all revenue lines.
CREATE VIEW visits AS
WITH days AS (
 SELECT Client_ID, Service_Date, count(*) lines,
 sum(round(Revenue*100)) cents,
 sum(CASE WHEN Payment_Status='Paid' THEN round(Revenue*100) ELSE 0 END) paid
 FROM transactions GROUP BY Client_ID, Service_Date
)
SELECT *, row_number() OVER w visit_number,
 CAST(julianday(Service_Date)-julianday(lag(Service_Date) OVER w) AS INTEGER) gap
FROM days WINDOW w AS (PARTITION BY Client_ID ORDER BY Service_Date);

CREATE VIEW clients_summary AS
WITH totals AS (
 SELECT Client_ID, min(Service_Date) first_day, max(Service_Date) last_day,
 count(*) visits, sum(lines) line_count, max(CASE WHEN visit_number=2 THEN gap END) second_gap,
 sum(cents)/100.0 booked, sum(paid)/100.0 collected,
 sum(CASE WHEN visit_number>1 THEN paid ELSE 0 END)/100.0 repeat_paid
 FROM visits GROUP BY Client_ID
), spans AS (
 SELECT *, CAST(julianday((SELECT max(Service_Date) FROM visits))-julianday(first_day) AS INTEGER) exposure
 FROM totals
)
SELECT s.Client_ID id, Acquisition_Channel channel, Household_Type household,
 substr(first_day,1,4)||' Q'||((cast(substr(first_day,6,2) as integer)-1)/3+1) cohort,
 first_day,last_day,visits,line_count,second_gap,booked,collected,repeat_paid,
 CASE WHEN visits=1 THEN '1 visit' WHEN visits<=3 THEN '2–3 visits' WHEN visits<=6 THEN '4–6 visits' ELSE '7+ visits' END frequency,
 CASE WHEN second_gap IS NULL THEN 'No return' WHEN second_gap<=30 THEN '01–30 days' WHEN second_gap<=60 THEN '31–60 days' WHEN second_gap<=90 THEN '61–90 days' ELSE '91+ days' END timing,
 visits>1 is_repeat, exposure>=90 eligible, CASE WHEN exposure>=90 THEN coalesce(second_gap<=90,0) END retained
FROM spans s JOIN clients c USING(Client_ID);

CREATE VIEW return_curve AS
WITH horizons(days) AS (VALUES(30),(60),(90))
SELECT days,count(*) eligible,sum(coalesce(second_gap<=days,0)) returns,
 round(100.0*sum(coalesce(second_gap<=days,0))/count(*),1) pct
FROM clients_summary CROSS JOIN horizons WHERE clients_summary.eligible=1 GROUP BY days;
