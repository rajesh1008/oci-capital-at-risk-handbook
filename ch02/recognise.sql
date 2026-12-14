WITH universe AS (SELECT entity,lot FROM required UNION SELECT entity,lot FROM position),
facts AS (
SELECT u.entity,u.lot,p.mark-p.prior AS economic,count(a.ref) AS matches,
 group_concat(a.ref) AS refs,
 CASE WHEN r.lot IS NULL THEN 'UNEXPECTED' WHEN p.lot IS NULL THEN 'ABSENT'
 WHEN p.security<>r.security THEN 'POSITION MISMATCH'
 WHEN count(a.ref)=0 THEN 'MISSING'
 WHEN count(a.ref)>1 THEN 'CONFLICT'
 WHEN max(a.security)<>r.security THEN 'SECURITY MISMATCH'
 ELSE max(a.basis) END AS status
FROM universe u LEFT JOIN required r USING(entity,lot)
LEFT JOIN position p ON p.entity=u.entity AND p.lot=u.lot
LEFT JOIN approval a ON a.entity=u.entity AND a.lot=u.lot
 AND a.starts<=:obs AND :obs<a.ends AND a.known<=:cut
GROUP BY u.entity,u.lot)
SELECT *,CASE status WHEN 'AFS' THEN economic WHEN 'TRADING' THEN 0 WHEN 'HTM' THEN 0 END AS oci,
 CASE status WHEN 'TRADING' THEN economic WHEN 'AFS' THEN 0 WHEN 'HTM' THEN 0 END AS earnings
FROM facts ORDER BY entity,lot;
