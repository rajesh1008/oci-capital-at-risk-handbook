-- Chapter 20 SQLite register: immutable bi-temporal valuation revisions, policy versions,
-- signed issued report snapshots, and restatement lineage DAG.

CREATE TABLE price_revision (
    data_ver    TEXT    NOT NULL,
    lot_id      TEXT    NOT NULL,
    gross_k     INTEGER NOT NULL,
    accepted_at TEXT    NOT NULL,
    reason      TEXT    NOT NULL,
    PRIMARY KEY (data_ver, lot_id)
) STRICT;

CREATE TABLE policy_version (
    policy_ver      TEXT    PRIMARY KEY,
    limit_k         INTEGER NOT NULL CHECK (limit_k > 0),
    tax_rate_bp     INTEGER NOT NULL CHECK (tax_rate_bp BETWEEN 0 AND 10000),
    effective_from  TEXT    NOT NULL,
    approved_at     TEXT    NOT NULL,
    retro_auth_id   TEXT    -- NULL unless board explicitly authorised retrospective pro-forma restatement
) STRICT;

CREATE TABLE issued_report (
    report_id       TEXT    PRIMARY KEY,
    parent_id       TEXT    REFERENCES issued_report(report_id),
    report_date     TEXT    NOT NULL,
    run_kind        TEXT    NOT NULL CHECK (run_kind IN ('original_issued', 'price_restatement', 'pro_forma_retrospective')),
    data_ver        TEXT    NOT NULL,
    policy_ver      TEXT    NOT NULL REFERENCES policy_version(policy_ver),
    after_tax_k     INTEGER NOT NULL,
    limit_k         INTEGER NOT NULL,
    headroom_k      INTEGER NOT NULL,
    breach          INTEGER NOT NULL CHECK (breach IN (0, 1)),
    signed_by       TEXT    NOT NULL,
    signed_at       TEXT    NOT NULL,
    payload_sha256  TEXT    NOT NULL
) STRICT;

-- query
SELECT
    r.report_id,
    r.parent_id,
    r.run_kind,
    r.data_ver,
    r.policy_ver,
    r.after_tax_k,
    r.limit_k,
    r.headroom_k,
    r.breach,
    r.signed_by,
    r.payload_sha256
FROM issued_report r
ORDER BY r.signed_at, r.report_id;
