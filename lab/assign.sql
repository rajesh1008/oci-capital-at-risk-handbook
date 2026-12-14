WITH wanted AS (SELECT * FROM target WHERE packet=:p),
got AS (SELECT * FROM claims WHERE packet=:p),
all_keys AS (SELECT k FROM wanted UNION SELECT k FROM got)
SELECT a.k,count(g.event_id),sum(CASE WHEN g.worker=w.worker AND g.src=w.src THEN 1 ELSE 0 END)
FROM all_keys a LEFT JOIN wanted w ON a.k=w.k LEFT JOIN got g ON a.k=g.k
GROUP BY a.k ORDER BY a.k
