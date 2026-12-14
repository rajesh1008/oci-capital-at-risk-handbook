-- Single UTC day, integer minute offsets relative to 16:00 on 2026-09-24.
CREATE TABLE required(series TEXT PRIMARY KEY, unit TEXT NOT NULL) STRICT;
INSERT INTO required VALUES ('G','annual'),('I','annual'),('X','EUR_per_USD');
CREATE TABLE feed(message TEXT PRIMARY KEY, series TEXT NOT NULL,
 observed INTEGER NOT NULL, received INTEGER NOT NULL CHECK(received>=observed),
 unit TEXT NOT NULL, quote TEXT NOT NULL) STRICT;
INSERT INTO feed VALUES ('g1','G',0,2,'annual','1/100'),('i1','I',0,5,'annual','1/49'),
 ('x1','X',3,4,'EUR_per_USD','39/50'),('x2','X',0,12,'EUR_per_USD','4/5');
CREATE TABLE decision(cut INTEGER NOT NULL) STRICT;
CREATE VIEW audit AS
 SELECT r.series,f.message,f.quote,CASE
 WHEN f.message IS NULL THEN 'missing'
 WHEN f.received>d.cut THEN 'late'
 WHEN f.observed<>0 THEN 'different instant'
 WHEN r.unit<>f.unit THEN 'wrong unit'
 ELSE 'candidate' END status
 FROM required r CROSS JOIN decision d LEFT JOIN feed f ON f.series=r.series;
CREATE VIEW selected AS
 SELECT series, count(*) FILTER(WHERE status='candidate') AS hits,
 CASE WHEN count(*) FILTER(WHERE status='candidate')=1 THEN
 max(quote) FILTER(WHERE status='candidate') END accepted
 FROM audit GROUP BY series;
