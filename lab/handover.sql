PRAGMA foreign_keys=ON;
CREATE TABLE IF NOT EXISTS revision(
 version TEXT PRIMARY KEY, incident TEXT NOT NULL, signed_minute INTEGER NOT NULL,
 loss_m TEXT NOT NULL, UNIQUE(incident,signed_minute));
CREATE TABLE IF NOT EXISTS acceptance(
 request_id TEXT PRIMARY KEY, version TEXT NOT NULL UNIQUE REFERENCES revision,
 actor TEXT NOT NULL, duty TEXT NOT NULL, accepted_minute INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS referral(
 incident TEXT NOT NULL, action TEXT NOT NULL, due INTEGER NOT NULL,
 discovered INTEGER NOT NULL CHECK(discovered>=due),PRIMARY KEY(incident,action,due));
