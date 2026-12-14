WITH finished AS (SELECT k, count(*) AS n FROM jobs GROUP BY k),
allkeys AS (SELECT k FROM inventory UNION SELECT k FROM jobs)
SELECT k,coalesce(state,'outside'),coalesce(n,0)
FROM allkeys LEFT JOIN inventory USING(k) LEFT JOIN finished USING(k)
WHERE (state='approved' AND coalesce(n,0)<>1)
OR (coalesce(state,'outside')<>'approved' AND n IS NOT NULL)
ORDER BY k
