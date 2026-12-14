-- Local Sound exercise in seconds from noon UTC 10 December 2026.
CREATE TABLE wanted(t INTEGER PRIMARY KEY);
INSERT INTO wanted VALUES(899),(900),(1500),(1800),(2100);
CREATE TABLE permitted(id TEXT PRIMARY KEY,first INTEGER NOT NULL,last INTEGER NOT NULL,
 received INTEGER NOT NULL,level INTEGER NOT NULL,CHECK(first<last));
INSERT INTO permitted VALUES('G8',900,2100,840,275),('G9',1320,1800,1300,255);
-- query
SELECT w.t,count(g.id) AS claims,group_concat(g.id) AS grants,
 CASE count(g.id) WHEN 0 THEN 250 WHEN 1 THEN min(g.level) END AS selected
FROM wanted w LEFT JOIN permitted g ON g.first<=w.t AND w.t<g.last AND g.received<=:cut
GROUP BY w.t ORDER BY w.t;
