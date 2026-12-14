-- Chapter 18 SQLite state register: deliveries, observations, episodes, notices, replies, exceptions
-- Exercises STRICT tables, PRIMARY KEY / UNIQUE constraints, explicit transactions, and conflict handling.

CREATE TABLE observation_version (
    obs_id      INTEGER NOT NULL,
    version_no  INTEGER NOT NULL,
    obs_time    TEXT    NOT NULL,
    loss_k      INTEGER NOT NULL,
    state_name  TEXT    NOT NULL,
    is_complete INTEGER NOT NULL CHECK (is_complete IN (0, 1)),
    accepted_at TEXT    NOT NULL,
    PRIMARY KEY (obs_id, version_no)
) STRICT;

CREATE TABLE delivery_log (
    delivery_id TEXT    PRIMARY KEY,
    obs_id      INTEGER NOT NULL,
    version_no  INTEGER NOT NULL,
    payload_loss_k INTEGER NOT NULL,
    payload_state  TEXT NOT NULL,
    payload_complete INTEGER NOT NULL CHECK (payload_complete IN (0, 1)),
    received_at TEXT    NOT NULL,
    disposition TEXT    NOT NULL CHECK (disposition IN ('accepted', 'duplicate', 'conflict', 'stale_version'))
) STRICT;

CREATE TABLE episode (
    episode_id  TEXT    PRIMARY KEY,
    charter_id  TEXT    NOT NULL,
    opened_obs  INTEGER NOT NULL,
    opened_ver  INTEGER NOT NULL,
    opened_at   TEXT    NOT NULL,
    status      TEXT    NOT NULL CHECK (status IN ('open', 'cleared')),
    cleared_at  TEXT
) STRICT;

CREATE TABLE outward_notice (
    notice_id   TEXT    PRIMARY KEY,
    episode_id  TEXT    NOT NULL REFERENCES episode(episode_id),
    kind        TEXT    NOT NULL CHECK (kind IN ('open', 'amend', 'clear', 'reminder')),
    obs_id      INTEGER NOT NULL,
    version_no  INTEGER NOT NULL,
    released_at TEXT    NOT NULL,
    idempotency_key TEXT NOT NULL UNIQUE
) STRICT;

CREATE TABLE appointment (
    person      TEXT    NOT NULL,
    start_min   INTEGER NOT NULL,
    end_min     INTEGER NOT NULL,
    PRIMARY KEY (person, start_min)
) STRICT;

CREATE TABLE acknowledgement (
    ack_id      TEXT    PRIMARY KEY,
    notice_id   TEXT    NOT NULL REFERENCES outward_notice(notice_id),
    person      TEXT    NOT NULL,
    replied_at  INTEGER NOT NULL,
    due_at      INTEGER NOT NULL,
    valid_content INTEGER NOT NULL CHECK (valid_content IN (0, 1)),
    status      TEXT    NOT NULL CHECK (status IN ('accepted_on_time', 'accepted_late', 'rejected_content', 'rejected_authority'))
) STRICT;

CREATE TABLE exception_grant (
    grant_id    TEXT    PRIMARY KEY,
    notice_id   TEXT    NOT NULL REFERENCES outward_notice(notice_id),
    signed_at   INTEGER NOT NULL,
    accepted_at INTEGER NOT NULL,
    eff_start   INTEGER NOT NULL,
    eff_end     INTEGER NOT NULL
) STRICT;

-- query
SELECT
    d.delivery_id,
    d.obs_id,
    d.version_no,
    d.payload_loss_k,
    d.disposition,
    ov.loss_k AS accepted_loss_k,
    ov.state_name AS accepted_state
FROM delivery_log d
LEFT JOIN observation_version ov
  ON ov.obs_id = d.obs_id AND ov.version_no = d.version_no
ORDER BY d.received_at, d.delivery_id;
