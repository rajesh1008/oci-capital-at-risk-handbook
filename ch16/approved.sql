-- One Birch instrument and Friday chain. Select authority before retrieving terms.
SELECT d.ref, o.price FROM decision d
LEFT JOIN observation o ON o.ref=d.price_ref AND o.received<=d.signed AND o.market='2026-09-11T16:00Z'
WHERE d.signed<=:cut AND NOT EXISTS
(SELECT 1 FROM decision n WHERE n.supersedes=d.ref AND n.signed<=:cut);
