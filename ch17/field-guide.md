# Records and control flow

All fixtures are synthetic, internal teaching data. All monetary amounts except oracle dollars are USD millions. SQLite TEXT is used for decimal inputs to avoid a round trip through floating point. Keys, types and joins are in schema.sql and get.sql. UTC text timestamps have minute resolution with a trailing Z. Valid dates include the first and exclude the end. Known-at is the first admissible receipt. The static instrument file and immutable source IDs stand in for a version history at C001.

|Table and grain|Key / source owner|Fields and missing meanings|
|---|---|---|
|instrument, one contract|security / issuer terms, custody|issuer, currency, annual coupon in basis points, calendar, maturity. Static metadata.|
|holding, one lot at a close|snapshot / custody|legal_owner, book_id, lot, security, principal face_m, cost per 100, as_of, known_at. Missing position stops the comparison.|
|price, one quotation|source / market data|security, kind close or scenario, observed_at, known_at, decimal quote, clean USD/100. Wrong instant is unavailable.|
|variant, one mandate|id / risk policy|snapshot, jurisdiction, scenario_id, shock_horizon, offset_mode, denominator plus valid dates and known_at. V1 is a single long domestic holding.|
|mapping, one accounting authority|map_id / controller|lot, legal_owner, recognition_basis, validity and receipt. Only full OCI implemented.|
|tax, one recognised fraction|tax_basis / tax controller|variant_id, benefit fraction from zero to one plus dates and receipt. Null is unknown.|
|policy, one rule version|limit_version / limit committee|variant_id, limit_m, inclusive and approved flags 0 or 1, validity and receipt. Absent or unapproved limits stay unassessed.|
|waiver, one temporary instruction|ref / risk officer|variant_id, effective, exception_expiry and receipt. Empty means no matched exception. Any match requires manual review.|
|draft, one computed run|variant with day and cutoff / analyst|signed_move, eligible_loss after tax, headroom in USD m, utilisation in percent or unavailable, evidence, status, reason, owner and release. No ratio claim.|
|incident and receipt|day plus variant, event / operator|Immutable draft JSON for the one current snapshot in memory. Each event links to one incident. No persisted personal data.|

## Transition checks

1. Analyst requests key, business date and cutoff. Registry query returns one joined packet or a scope or ambiguity hold. Resolve competing documents before a new run.
2. Custody and market data evidence must agree with the one supported unit and time basis. Hold and request replacement on failure. No prior-close substitution.
3. Calculator produces signed change from two clean quotes and face. Negative or invalid inputs fail. Retry on the same packet yields the same result.
4. Controller mapping and tax fraction produce the eligible adverse size. Preserve signed change on a mapping hold. Request a verified effective record.
5. Signed limit plus comparator produce headroom and state. Missing rule retains the measured loss. Zero allowance leaves utilisation undefined.
6. Draft stays internal. Operator can store the synthetic breach. A duplicate event leaves counts intact. A different payload stops replacement and requires review. Control desk triages holds to the owner above. Risk officer signature, treasury acknowledgement, durable recovery and publication remain manual or outside this demonstration.

The spreadsheet exercise in worksheet.csv contains an intentionally incorrect reference. Cell I3 reads D3, which points to E2 in the preceding row. Copy the file and redirect I3 to E3 to repair the starting value. Confirm 150% and 120% with the Python probes. Spreadsheet import settings differ. Formulas were checked through equivalent Python calculations, not a commercial spreadsheet engine.
