SELECT v.*,h.legal_owner,h.book_id,h.as_of,h.lot,h.face_m,h.cost,h.security,i.currency,
 q.source base_id,q.quote base,q.units bu,s.source stress_id,s.quote shock,s.units su,
 m.map_id,m.recognition_basis,t.tax_basis,t.benefit,p.limit_version,p.limit_m,p.inclusive,w.exception_expiry
 FROM variant v
 LEFT JOIN holding h ON v.snapshot=h.snapshot AND h.as_of=:day AND h.known_at<=:cut
 LEFT JOIN instrument i ON h.security=i.security
 LEFT JOIN price q ON q.security=h.security AND q.kind='close' AND q.observed_at=:close AND q.known_at<=:cut
 LEFT JOIN price s ON s.security=h.security AND s.kind=v.scenario_id AND s.observed_at=:close AND s.known_at<=:cut
 LEFT JOIN mapping m ON m.lot=h.lot AND m.legal_owner=h.legal_owner AND m.valid_from<=:day AND :day<m.valid_to AND m.known_at<=:cut
 LEFT JOIN tax t ON t.variant_id=v.id AND t.valid_from<=:day AND :day<t.valid_to AND t.known_at<=:cut
 LEFT JOIN policy p ON p.variant_id=v.id AND p.valid_from<=:day AND :day<p.valid_to AND p.known_at<=:cut AND p.approved=1
 LEFT JOIN waiver w ON w.variant_id=v.id AND w.effective<=:cut AND :cut<w.exception_expiry AND w.known_at<=:cut
 WHERE v.id=:key AND v.valid_from<=:day AND :day<v.valid_to AND v.known_at<=:cut;
