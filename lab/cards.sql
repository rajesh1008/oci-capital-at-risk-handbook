-- One synthetic observation, one scenario, USD cents, UTC minutes after 16:00 on 10 Sep 2026.
CREATE TABLE exposure(book TEXT PRIMARY KEY, loss INTEGER CHECK(loss>=0)) STRICT;
CREATE TABLE expected(book TEXT REFERENCES exposure, slot TEXT, PRIMARY KEY(book,slot)) STRICT;
CREATE TABLE delivery(envelope TEXT PRIMARY KEY, book TEXT, slot TEXT, doc TEXT NOT NULL,
 revision INTEGER NOT NULL, received INTEGER NOT NULL, start_day INTEGER NOT NULL,
 end_day INTEGER NOT NULL CHECK(end_day>start_day), allowance INTEGER NOT NULL CHECK(allowance>=0),
 op TEXT CHECK(op IN ('GT','GE')) NOT NULL, FOREIGN KEY(book,slot) REFERENCES expected) STRICT;
INSERT INTO exposure VALUES('East',1200000),('West',1200000),('North',1200000);
INSERT INTO expected VALUES('East','risk'),('West','risk'),('North','risk');
INSERT INTO delivery VALUES
 ('E40','East','risk','Z0',1,10,1,31,0,'GT'),
 ('W41','West','risk','ZE',1,12,1,31,1200000,'GE'),
 ('W42','West','risk','ZE',1,33,1,31,1200000,'GE');
