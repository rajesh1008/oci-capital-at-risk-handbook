# From a receipt cut to a reserve

Use the extracted root. Read 12.1 before looking at the results. Print lab/factors_blank.csv, lab/pairs_blank.csv and lab/water_blank.csv. Work independently. Reserve assessor/factors.csv and assessor/pairs.csv for the checker.

    python3 -m unittest discover -s lab -p test_factors.py -v
    python3 lab/factors.py
    python3 lab/run_notebooks.py

Or open factors.ipynb in lab with a Python kernel. The standalone replay executes trusted Python cells without the notebook frontend. All exercises are invented. No connection to any bank, market or posting service is required. The patch parameter on cut is exclusively for trusted local SQL fixtures. Never pass outside text to it.

## W12 timing

Predict the last three outputs of cut(10) and cut(15). Hold the 24 September 2026 16.00 UTC observation and the stress fixed. Only vary the inclusive arrival cut. In factors.sql, required has a unique series key and units, feed has one message per text key. G is the government spot rate, I the issuer all-in spot rate, X the opening EUR per USD quote. All are point quotes for that single date and source version. Times are integers in minutes from the observation target. Observed refers to the market and received to the authorised inbox. Annual effective rates are unit fractions. Quote is exact rational text. The market data lead owns this teaching input. The scenario owner supplies the fixed alternative rates in factors.py. All fields are required. The exercise supposes authentic records and no supersessions.

The left join retains missing series. The audit distinguishes late and off-instant receipts. The candidate count detects duplicate admissible messages without arbitrarily choosing one. Null accepted means no single admissible value. The direct total uses I, while the decomposition also requires G. An absent X blocks a comparison from the euro base. The adverse endpoint uses fixed instructions and survives. The clock warning is inclusive at EUR 2.5m. The separate grid uses EUR 2.9m. Reproduce a wrong EUR 2,086,380 loss by substituting 39/50 in place of 4/5 on the opening USD 39,396,000. Do not let this substitution through the cut. The implemented gate handles only the supplied units, times and conflicts. A general intake needs authentication, version priority, time zones, source validation, unknown-series reporting and numeric range checks.

## Exact allocation

Predict the pure FX movement on paper. Convert the two dollar prices independently using the reciprocal quotes. Run all eight states and all six orders. Each index is a switch for government, additive margin or currency respectively. Amounts are whole units, positive loss. Rebuild the EUR 2,874,300 decline from two independently supplied direct discount factors of 0.98 and 0.95. Require every route to give that decline. Check the mean against inclusion-exclusion using subset weights, a different allocation algorithm sharing the same state prices. A missing 101 must block the complete attribution. Keep the joint result if its two inputs remain supported. No simulation, random sampling or probability estimate is involved.

Vary the margin while keeping both government rates fixed on Orchard Lane. Use the original first and second receipts of 4 and 104 and reprice directly. The test checks explicit six-decimal reference prices. For Wattle the loss amounts conditional on a deficient recovery are already discounted AUD, with weight 1/10. Profit is opening allowance less closing allowance. Check each signed sum against the market change. For Sandy Point all figures are millions. Vary the discount or premium to make the reserve change sign. No staging algorithm or jurisdiction detection is implemented.

## Blind transfer

Millrace uses USD per GBP, units in millions, quotes per unit, floor for referral at GBP 2m loss inclusive. A missing Red mark is intentional. First give the two actions at 12.06 UTC. Then open the 12.10 row. Repeat with the changed row and explain the source of any decision difference. The checker must insist on both holdings and both observations even if the two totals match. Fail a solution that uses the unverified screen. The reference function takes the approved Red value as input, not an arbitrary text feed.

## Paired worksheet

For Stone Bridge fill in a separate copy for each evidence branch. T1–T3 are successive annual payments. Only the first variable rate is fixed. Values in the final columns are interval gains in AUD millions. The benchmark change is included in the full note change. Subtract it to isolate the residual. Zero is an amount. Blank represents pending work or an inapplicable field, depending on the named row. An unverified designation must leave the split undecided. The three reported changes are external assumptions, not outputs of a curve model.

For Watermill supply cumulative signed changes in AUD millions since inception before releases. Inspect the closing reserve first, then period OCI and profit. Repeat with the last observation alone to test path consistency. The third month is the altered challenge. In a different branch, release(earned,transferred) takes the fraction earned and the fraction reclassified in period one. The second defaults to the first in this deliberately proportional example. Each result is profit, OCI, closing reserve and cash. Compare first-half 0, 1/2 and 1 releases. Require zero ending reserve, total profit five and total OCI negative two, then identify the two false first or second half shortfalls. The accountant owns the income schedule. These are case calculations and cannot infer a release pattern for a new instrument.

For Silk Wharf the inputs are changes in AUD millions. First hold the designated gain fixed and reverse the excluded movement. Then hold the whole gain fixed and change the split. Require the reserve to follow the designated assessment in the no-option branch. For discontinued relationships return closing reserve, profit and OCI. Compare expected, cancelled and unresolved states, then vary recoverability on a separate negative balance. A missing expectation assessment must not be treated as a cancellation. The owner supplies the assessment. No qualification decision is automated.

Exact Fraction arithmetic drives the tests. Floating output is display only. Static comparisons use the stated number of decimal places with nearest even rounding. All changes use the same quantities unless the exercise explicitly changes ownership. No random seed. Runtime versions in evidence/tests.txt and deterministic output in evidence/factors.txt and evidence/notebook.txt. See evidence/review.md for scope. Reference answers are instructional and no person has been assessed.

## Independent arithmetic

Run python3 lab/check_factors.py from the root. The review compares the tested functions with direct endpoint factors and reciprocal quotes, the Red boundary and sterling amount per cent, and cumulative profit above a fixed item magnitude. It exhausts 101 by 101 combinations of percentage points earned and transferred in the interim close under proportional releases. Every pair must tie at year end. Equality of the interim profit with five times the earned fraction should hold exactly on the diagonal only. The 121 derivative paths are an arithmetic grid with no estimate of real probabilities. See evidence/check_factors.txt. This is a second calculation by the author, not external validation.
