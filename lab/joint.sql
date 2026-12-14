-- Trusted exercise records. All prices are cents per hundred.
CREATE TABLE book(id TEXT PRIMARY KEY,principal INTEGER NOT NULL CHECK(principal>0));
INSERT INTO book VALUES('Orchard',10000000),('Mill',8000000);
CREATE TABLE state(id TEXT PRIMARY KEY);
INSERT INTO state VALUES('C1'),('R1'),('S1');
CREATE TABLE approved(pack TEXT,asset TEXT REFERENCES book(id),sid TEXT REFERENCES state(id),
 price INTEGER NOT NULL,PRIMARY KEY(pack,asset,sid));
INSERT INTO approved VALUES
('P7','Orchard','C1',9400),('P7','Orchard','R1',10200),('P7','Orchard','S1',9600),
('P7','Mill','C1',10300),('P7','Mill','R1',9200),('P7','Mill','S1',9500),
('P8','Orchard','C1',9100),('P8','Orchard','R1',10100),('P8','Orchard','S1',9700),
('P8','Mill','C1',10200),('P8','Mill','R1',8700),('P8','Mill','S1',9500);
CREATE TABLE delivery(receipt INTEGER PRIMARY KEY, pack TEXT NOT NULL, asset TEXT NOT NULL,
 sid TEXT NOT NULL, source TEXT NOT NULL, price INTEGER NOT NULL, accepted INTEGER NOT NULL);
-- query
WITH expected AS (
 SELECT b.id AS asset,b.principal,s.id AS sid,a.price AS target
 FROM book b CROSS JOIN state s LEFT JOIN approved a
 ON a.pack=:pack AND a.asset=b.id AND a.sid=s.id
), claims AS (
 SELECT DISTINCT asset,sid,source,price FROM delivery WHERE pack=:pack AND accepted<=:cut
), counted AS (
 SELECT e.*,count(d.source) AS n,min(d.price) AS price,group_concat(d.source) AS sources
 FROM expected e LEFT JOIN claims d USING(asset,sid)
 GROUP BY e.asset,e.principal,e.sid,e.target
)
SELECT *,CASE WHEN target IS NULL THEN 'missing authority' WHEN n=0 THEN 'missing'
 WHEN n>1 THEN 'conflict' WHEN price<>target THEN 'disagrees' ELSE 'accepted' END AS status
 FROM counted ORDER BY sid,asset;
