-- Select the latest signed version first. Then inspect that version's receipt.
WITH eligible AS (
 SELECT * FROM revision WHERE incident=:case_id AND signed_minute<=:minute
 ORDER BY signed_minute DESC LIMIT 1
)
SELECT v.version,v.loss_m,a.request_id FROM eligible v
LEFT JOIN acceptance a ON a.version=v.version AND a.accepted_minute<=:minute;
