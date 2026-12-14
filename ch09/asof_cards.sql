WITH seen AS (
 SELECT DISTINCT book,slot,doc,revision,start_day,end_day,allowance,op
 FROM delivery WHERE received<=:cut
), candidates AS (
 SELECT * FROM seen WHERE start_day<=:day AND :day<end_day
)
SELECT e.book,e.slot,x.loss,count(c.doc) AS candidates,
 CASE WHEN count(c.doc)=1 THEN max(c.allowance) END AS allowed,
 CASE WHEN count(c.doc)=1 THEN max(c.op) END AS comparison
FROM expected e LEFT JOIN exposure x USING(book)
LEFT JOIN candidates c ON c.book=e.book AND c.slot=e.slot
GROUP BY e.book,e.slot,x.loss ORDER BY e.book,e.slot;
