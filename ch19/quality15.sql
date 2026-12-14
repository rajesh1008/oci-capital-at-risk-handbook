-- Chapter 19 SQLite register: feed quality panel, four failure classes, and unassessed population reconciliation.
CREATE TABLE expected_lot (
    lot_id          TEXT    PRIMARY KEY,
    book_id         TEXT    NOT NULL,
    par_usd_k       INTEGER NOT NULL CHECK (par_usd_k > 0),
    carrying_usd_k  INTEGER NOT NULL CHECK (carrying_usd_k > 0),
    requires_hedge  INTEGER NOT NULL CHECK (requires_hedge IN (0, 1)),
    liquidity_tier  TEXT    NOT NULL CHECK (liquidity_tier IN ('L1_liquid', 'L2_observable', 'L3_illiquid'))
) STRICT;

CREATE TABLE quote_feed (
    lot_id          TEXT    PRIMARY KEY REFERENCES expected_lot(lot_id),
    quote_min       INTEGER, -- minutes after 12:00 UTC; NULL if absent
    gross_loss_k    INTEGER, -- whole USD thousands; NULL if unpriced
    bid_ask_bp      INTEGER,
    vcc_approved    INTEGER NOT NULL CHECK (vcc_approved IN (0, 1))
) STRICT;

CREATE TABLE tax_register (
    lot_id          TEXT    PRIMARY KEY REFERENCES expected_lot(lot_id),
    tax_status      TEXT    NOT NULL CHECK (tax_status IN ('confirmed', 'zero_confirmed', 'missing')),
    tax_rate_bp     INTEGER -- basis points, e.g. 2500 = 25%; NULL when missing
) STRICT;

CREATE TABLE hedge_link (
    lot_id          TEXT    PRIMARY KEY REFERENCES expected_lot(lot_id),
    swap_id         TEXT,
    link_status     TEXT    NOT NULL CHECK (link_status IN ('active_priced', 'broken_missing_swap', 'unmatched_ratio')),
    hedge_offset_k  INTEGER -- positive reduces loss; NULL when broken
) STRICT;

-- query
SELECT
    e.lot_id,
    e.par_usd_k,
    e.carrying_usd_k,
    e.liquidity_tier,
    e.requires_hedge,
    q.quote_min,
    q.gross_loss_k,
    q.bid_ask_bp,
    q.vcc_approved,
    t.tax_status,
    t.tax_rate_bp,
    h.link_status,
    h.hedge_offset_k
FROM expected_lot e
LEFT JOIN quote_feed q ON q.lot_id = e.lot_id
LEFT JOIN tax_register t ON t.lot_id = e.lot_id
LEFT JOIN hedge_link h ON h.lot_id = e.lot_id
ORDER BY e.lot_id;
