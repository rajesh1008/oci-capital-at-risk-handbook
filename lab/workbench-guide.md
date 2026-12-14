# Birch and the price service

Use Python 3 from the project root. This experiment is local, deterministic and free of customer data. Try desk9_blank.csv before opening assessor/desk9.csv. Keep the Part 2 reassessment, source code, answer pages and recorded evidence separate from the candidate until the assessor releases them. No blind trial is claimed.

    python3 lab/workbench.py
    python3 -m unittest discover -s lab -p test_workbench.py -v
    python3 lab/run_notebooks.py

The first command runs the reference cases including answers. The second tests the method and deliberately broken records. The third executes all trusted teaching notebook code cells. To explore interactively open workbench.ipynb with lab as the working directory. Use fractions such as F(1,10) for the exact path. Passing a floating-point input to Fraction preserves its binary representation. The continuous and interpolated examples intentionally use floating-point functions.

## Predict a crossing with incomplete evidence

Use Birch on 16 September 2026, H18 and Q18, USD and whole dollars in the computation. In birch, cap is capacity common to the close and instantaneous stress, blocks counts hundreds of dollars, quote is the endpoint per hundred and limit is in dollars. The price and owner are fixed for the B6 exercise. Read G O S F R in that order, only R signed as remaining room. Test the exact cap, one dollar either side of 90,000, and zero. Hold quantity, quote and tax fraction constant. The hypothesis is that the maximum allowed capacity produces the smallest further loss and every admissible capacity triggers the original watch. The loop compares a difference of two deficits with an independently written piecewise function for each integer from zero through 600,000. Require equality and endpoints 4,890,000 and 5,400,000. The continuous proof is in 10.7. A different capacity at each date invalidates the common-input result. See figures/capacity9.csv for 61 plotted samples.

For the broken assignment in evidence/workbench.txt, first find F, O and R. Each SQL row gives the output key, total distinct events after identity checking, and matches to the target producer and source. Require one of each count and no extra keys. Coverage alone cannot validate the amounts. H18Q18 is a teaching reference to one fixed observation. The database stores payload amounts as text to preserve exact fractions without numeric conversion. During development direct binding of a Fraction failed. No SQL arithmetic uses that field. Change one event’s amount while keeping its identifier, then change only its identifier. The former must fail before the query and the latter is a second claim. The exercise does not implement durable messaging.

## Examination record contract

quay.csv and quay_retest.csv are single-row teaching packets. Key is entity and date under signed exercise N. Times are UTC on the stated date. Observation 16.00, original receipt by 16.20. Read the text for the controlled perturbation. own_USDm and client_USDm are mutually exclusive holdings of the same instrument from custody. base and stress are clean USD per hundred under a market data certificate. tax is the controller’s recognised fraction on the eligible price movement. limit_A and limit_B are USD millions, blank means no approved comparison. The two text notification references are distinct receipts for the same A decision. The policy role owns the threshold. All fields except the B limit are required in the intact fixture. In the changed packet the code emulates withholding evidence using the withdrawn flag. It is a teaching selector, not a general ingestion validator. The times in quay are integer HHMM values for the stipulated day only. The changed record cannot inform the original cut. Require own gross reconstruction to agree with the difference of signed stocks and refuse to infer capital.

## Valuation experiments

Cedar. One USD claim due after two annual periods. Hold cash 121 and change only rate or convention. Grow each annual price back to payment for 401 rates spaced five basis points from minus five through plus fifteen per cent, each at one, two and five years. Require exact equality in 1,203 cases. Use absolute tolerance 1e-11 dollars for the small continuous conversion. A missing quote and a non-positive term must fail. Do not extrapolate the tolerance to another quantity or product.

Elm. Each tuple in pv identifies a component, positive time index and cash in dollars. The caller preselects one currency, observation and curve. Time indices are years for Elm and quarters for Ash. Keys are unique by component. A missing factor or repeated identifier stops the case. Reverse the rows and compare exact sums. The positive flat-yield fit is found by 70 bisections in the lesson’s bracket. Require residual below 1e-19 dollars. Compare first cash to the factor price, then remove it. For package_move use a signed payable and distinct annual effective changes. The matched parallel residual should shrink about a hundredfold on reducing a small step tenfold. Opposite shocks invalidate the quiet reading.

Ash. Price both schedules in dollars per hundred at the same instant. Verify the 400,000-block movement from contributions. At the later cut use cash plus due equal to three and require the reference wealth multiplied by 0.99 to equal the original full price. Reject double counting. This exercise supplies payment status and factors, without a settlement engine.

Cedar finite differences. Hold the 200 bp shock and vary the central step from one to 100 bp. Record slopes per unit of decimal rate, linear and corrected prices and exact value. For ratios of shock to step of minus 200, minus one, zero, one and 200, check against the independent three-weight formula. Compare decisions at 3,540,000 and 3,538,000 USD for one million claims. See figures/cedar9.csv. The graph restricts the axis to the tight neighbourhood of the exact and corrected outcomes and prints the linear loss separately. No production speed or accuracy guarantee follows.

Interior payment. Two positive factors and a weight in [0,1]. Test an asymmetric weight and require the power identity in 11.8. Use the four states of the two shocked factors to calculate the residual and compare with the product of separate square-root changes to eleven decimal places. Do not treat a promised but missing point as an ordinary interpolation. Scope is a single positive USD receipt and no calibrated live service.

Run history and platform versions are in evidence/tests.txt, evidence/workbench.txt and evidence/notebook.txt. All methods are author implementations. Personnel, approvals and filing histories in the exercises are fictional.

## Dates and beneficial rights

Fell uses a complete sequence of dated open/closed flags from the unadjusted date to the first open day. In F1 Monday is open. In F2 it is shut. Predict an unchanged accrual of 183/184 dollars per hundred, an additional day to payment and lower present value under the supplied declining factors. Omit the Monday flag and require a hold. This is a coupon contribution, not a full market price. No real calendar or third-party integration is assumed.

Wick takes a whole number of retained interest units, from zero through 400,000. The principal right remains forty million dollars throughout. Test both neighbours of the inclusive boundary using fractions of dollars. Check the result against original promised cash less interest transferred. Neither proof authenticates title. In an owner review ask for independent registry and transaction evidence.

The synthetic b6_catalogue.csv records expected local producers and the M7 scope enquiry. Its five required rows describe output assignments within B6, not five threshold decisions. The common source tag does not by itself certify the separate tax evidence. Blank cells on M7 remain unanswered. The independently typed SQL targets in workbench.assignments cover only required rows. For a validation exercise compare them with this CSV, then insert M7 as a stray delivery. Keep the empty real owner request from evidence separate.
