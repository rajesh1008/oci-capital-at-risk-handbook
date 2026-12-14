-- One Willow book (South, 10 September 2026), AUD thousands.
CREATE TABLE received (
 message TEXT PRIMARY KEY, leg TEXT NOT NULL,
 amount INTEGER NOT NULL, day TEXT NOT NULL
) STRICT;
CREATE TABLE expected (leg TEXT PRIMARY KEY) STRICT;
INSERT INTO expected VALUES ('price'),('sale17'),('price_tax'),('sale17_tax');
CREATE VIEW anomalies AS
 SELECT e.leg, count(r.message) AS n FROM expected e LEFT JOIN received r
 ON r.leg=e.leg AND r.day='2026-09-10' GROUP BY e.leg HAVING count(r.message)<>1
 UNION ALL
 SELECT r.leg, -1 FROM received r LEFT JOIN expected e ON r.leg=e.leg
 WHERE e.leg IS NULL OR r.day<>'2026-09-10';
CREATE TABLE snapshots (version TEXT PRIMARY KEY, gross INTEGER NOT NULL, tax INTEGER NOT NULL, net INTEGER NOT NULL CHECK(net=gross+tax)) STRICT;
