CREATE TABLE register(
 version TEXT PRIMARY KEY, holding TEXT NOT NULL CHECK(holding='Dune'),
 recognised TEXT NOT NULL, decided TEXT NOT NULL, received INTEGER NOT NULL,
 checked INTEGER NOT NULL CHECK(checked>=received AND checked<1440),
 choice TEXT NOT NULL CHECK(choice IN ('YES','NO')),
 covered INTEGER NOT NULL CHECK(covered>0),
 CHECK(received>=0)
) STRICT;
