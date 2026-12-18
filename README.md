# Daffodil Cottage | Client retention and repeat visits

**Rebecca Scharf** · SQLite · Tableau · Python · Synthetic pet services data

How quickly do clients return, and how much paid revenue comes after their first visit?

**[Explore the live Tableau Public dashboard](https://public.tableau.com/app/profile/rebecca.scharf/viz/DaffodilCottageClientRetentionLoyaltyAnalysis/DaffodilCottageClientretention)**

[![Offline dashboard preview](Daffodil_Retention.png)](https://public.tableau.com/app/profile/rebecca.scharf/viz/DaffodilCottageClientRetentionLoyaltyAnalysis/DaffodilCottageClientretention)

[Earlier desktop workbook](Daffodil_Retention_Desktop.twbx) · [Offline interactive dashboard](Daffodil_Retention.html) · [SQL](analysis.sql) · [SQLite database](daffodil_client_retention.db)

For the latest workbook, open the live dashboard above and choose **Download → Tableau Workbook**. The live version displays repeat and eligible client counts on separate lines beneath the two main figures. The earlier desktop copy uses the same data and calculations with single-line labels.

Download the HTML file and open it in a browser to filter by acquisition channel, household type and quarter of first visit. The screenshot shows the browser version. The Tableau workbook has its own desktop and phone layouts.

## Findings

- **110 of 125 clients (88%)** visited on at least two distinct dates. The median time to a second visit was 31.5 days among those 110 clients.
- **77 of 112 eligible clients (68.8%)** returned within 90 days. Of the 35 who missed that window, 26 came back later. A missed 90-day window alone is a poor reason to classify a client as lost.
- **$59,248.23 of $72,317.05 paid revenue (81.9%)** came after the first visit. Average paid revenue was $578.54 per client over the observed period. No lifetime forecast was made.
- Clients with seven or more visits accounted for $47,682.93 in payments across 48 clients. Longer observation periods give some clients more opportunities to accumulate visits.

| Days since first visit | Returned by then | Share of the same 112 eligible clients |
|---|---:|---:|
| 30 | 47 | 42.0% |
| 60 | 69 | 61.6% |
| 90 | 77 | 68.8% |

## What to test

Among clients still without a second visit on day 30, randomly offer half a relevant follow-up reminder. Compare the share returning by day 90 with the usual-care group. Track opt-outs and paid revenue per eligible client. The historical pattern alone cannot tell us whether reminders work.

## Method and limits

The [financial project](https://github.com/rebeccascharf/daffodil-cottage-business-analytics) and this study share synthetic source records. Here the unit of analysis is the client. The two input files retain only the fields needed for this study.

- The observation window runs from January 29, 2025 through May 31, 2026. The earliest observed service date anchors each client's quarter. Earlier activity is unknown.
- Grouping 812 transactions by client and date gives 795 visits. All same-day line items contribute to revenue. A later service date qualifies as a return regardless of payment status.
- Gross recorded charges were $91,005.17. The 172 pending lines totaling $18,688.12 are excluded from paid metrics. Payments are grouped by service date because settlement dates are unavailable.
- All 13 clients without 90 days of follow-up are excluded from the fixed-window rate, including early returners. The timing chart uses all clients. A blank rate means no eligible clients. Small groups are descriptive only. The source category “Retention” may already identify loyal clients and should be excluded from new-channel performance comparisons.

## Reproduce

From this directory run `python rebuild.py` with Python 3.10 or later and SQLite 3.25 or later. No external packages are required. The script rebuilds the database and [result tables](results), verifies client counts and checks each client's dates, eligibility, repeat status and payments independently against the inputs. Use `SELECT * FROM return_curve` for cumulative rates or `SELECT * FROM clients_summary` for client-level data.

The dashboard files are snapshots. After input changes, update the packaged CSV and refresh the Hyper extract in Tableau and regenerate the browser view before comparing versions. The browser version was checked against SQLite for all 336 filter combinations. The workbook was checked for data integrity, worksheet references and layout bounds. All 125 rows and 17 fields were read back from the packaged Hyper extract and matched the SQLite export. The packaged workbook opens in Tableau Public Desktop.
