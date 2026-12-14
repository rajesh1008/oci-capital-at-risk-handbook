-- AUD thousands. Single period, no new hedges or additions. Trusted teaching data.
CREATE TABLE opening(id TEXT PRIMARY KEY, balance INTEGER NOT NULL) STRICT;
INSERT INTO opening VALUES ('FEE',1800),('INT',2000),('REC',-900);
CREATE TABLE live(id TEXT PRIMARY KEY, asset INTEGER NOT NULL) STRICT;
INSERT INTO live VALUES ('INT',2000);
CREATE TABLE decision(ref TEXT PRIMARY KEY,id TEXT NOT NULL,kind TEXT NOT NULL,
 amount INTEGER,received INTEGER NOT NULL) STRICT;
INSERT INTO decision VALUES ('fee1','FEE','retain',0,8),('earned','INT','earn',1000,7),
 ('recovery','REC','loss',-300,6);
CREATE TABLE review(cut INTEGER NOT NULL) STRICT;
CREATE VIEW selected AS SELECT d.* FROM decision d CROSS JOIN review r WHERE received<=cut;
CREATE VIEW audit AS
WITH grouped AS (
 SELECT o.id,o.balance,l.asset,count(s.ref) n, min(s.kind) kind,min(s.amount) movement
 FROM opening o LEFT JOIN live l ON l.id=o.id LEFT JOIN selected s ON s.id=o.id
 GROUP BY o.id,o.balance,l.asset
), judged AS (
 SELECT *, CASE WHEN n=0 THEN 'missing' WHEN n>1 THEN 'conflict'
 WHEN movement IS NULL THEN 'unknown'
 WHEN kind='retain' AND movement=0 THEN 'ok'
 WHEN kind='cancel' AND movement=balance THEN 'ok'
 WHEN kind='earn' AND movement BETWEEN 0 AND balance THEN 'ok'
 WHEN kind='loss' AND movement BETWEEN balance AND 0 THEN 'ok'
 ELSE 'unsupported' END AS status FROM grouped)
SELECT id,balance,asset,status,CASE WHEN status='ok' THEN movement END transfer,
 CASE WHEN status='ok' THEN balance-movement END closing FROM judged;
CREATE VIEW extra AS SELECT id FROM selected EXCEPT SELECT id FROM opening;
