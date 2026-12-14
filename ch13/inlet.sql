-- Inlet Reserve Two, 18 Nov 2026. Minutes since midnight UTC.
CREATE TABLE required(kind TEXT PRIMARY KEY);
INSERT INTO required VALUES ('scope'),('H1'),('T1'),('K1');
CREATE TABLE rule(ref TEXT PRIMARY KEY, kind TEXT NOT NULL REFERENCES required(kind),
 start INTEGER NOT NULL, stop INTEGER NOT NULL, arrived INTEGER NOT NULL,
 payload INTEGER NOT NULL, CHECK(start<stop),
 CHECK((kind='scope' AND payload BETWEEN 0 AND 80000)
   OR (kind='T1' AND payload>=0) OR (kind IN ('H1','K1') AND payload=1)));
INSERT INTO rule VALUES ('P1','scope',0,960,900,50000),('P2','scope',960,1440,930,60000),
('H01','H1',0,1440,900,1),('T01','T1',0,1440,900,400),('K01','K1',0,1440,900,1);
-- select
SELECT q.kind, count(r.ref) AS matches,
 CASE WHEN count(r.ref)=1 THEN min(r.payload) END AS accepted,
 group_concat(r.ref) AS candidates
FROM required q LEFT JOIN rule r ON r.kind=q.kind
 AND r.start<=:effective AND :effective<r.stop AND r.arrived<=:cut
GROUP BY q.kind ORDER BY q.kind;
