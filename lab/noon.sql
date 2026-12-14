-- Dunlin, 10 Dec 2026 UTC seconds relative to noon.
CREATE TABLE lot(id TEXT PRIMARY KEY,owner TEXT NOT NULL,loss INTEGER NOT NULL);
INSERT INTO lot VALUES ('Gull','North',620),('Tern','North',310),('Skua','South',260);
CREATE TABLE member(ref TEXT PRIMARY KEY,lot TEXT NOT NULL REFERENCES lot(id),
 book TEXT NOT NULL,first INTEGER NOT NULL,last INTEGER NOT NULL,arrived INTEGER NOT NULL,
 CHECK(first<last), CHECK(book IN ('Pier','Shoal')));
INSERT INTO member VALUES ('G1','Gull','Shoal',-43200,43200,-1800),
 ('K1','Skua','Shoal',-43200,43200,-1800),('T1','Tern','Pier',-43200,0,-1800),
 ('T2','Tern','Shoal',0,43200,240);
CREATE TABLE schedule(ref TEXT PRIMARY KEY,level INTEGER NOT NULL,
 first INTEGER NOT NULL,last INTEGER NOT NULL,arrived INTEGER NOT NULL,CHECK(first<last));
INSERT INTO schedule VALUES ('S4',850,-43200,0,-1800),('S6',1100,0,43200,-1800);
-- select
WITH members AS (
 SELECT l.id,l.owner,l.loss,count(m.ref) AS n,min(m.book) AS book
 FROM lot l LEFT JOIN member m ON l.id=m.lot AND m.first<=:effective
 AND :effective<m.last AND m.arrived<=:cut GROUP BY l.id,l.owner,l.loss
), amounts AS (
 SELECT sum(CASE WHEN owner='North' THEN loss ELSE 0 END) AS north,
 CASE WHEN sum(n<>1)=0 THEN sum(CASE WHEN book='Shoal' THEN loss ELSE 0 END) END AS shoal,
 group_concat(CASE WHEN n<>1 THEN id END) AS uncertain FROM members
), selected AS (
 SELECT count(*) AS matches,CASE WHEN count(*)=1 THEN min(level) END AS level,
 CASE WHEN count(*)=1 THEN min(ref) END AS version FROM schedule
 WHERE first<=:effective AND :effective<last AND arrived<=:cut
)
SELECT *,north>=1000 AS refer,shoal>=level AS explain FROM amounts CROSS JOIN selected;
