# A desk handover in three rounds

Use a copy of shift_blank.csv for each round. Times are UTC. All dates in September 2026 for Birch and Alder. East Ferry has a separate exercise clock. All price quotes are clean per hundred. Fill the sheet before looking at assessor/shift.csv in the parent project.

## First round

Work in lab with Python 3.12 or a compatible version. Run python3 handover.py and compare the loss under each capacity rule with the closing reserve and cash. Use book/02-07.md through book/02-10.md for the synthetic inputs. The shared pool includes the current claim. Set priority just above .18 and explain the refusal. The combined statement excludes the parent and the capital ratio is deliberately absent.

Use the four cards in Section 3.6. Try all 24 orders on paper or with a spreadsheet. In schedule results read card, effective start, finish and minutes late. Compare your feasibility count with feasible(38) and feasible(39). Try a separate qualified alternate for D on a paper copy. Ask which evidence establishes that the alternate can sign.

## Second round

Read handover.sql for the three independent record types. Execute python3 -m unittest -v test_handover. In a disposable copy of current.sql remove the acceptance timestamp condition. The receipt test should fail on the view at minute 57. Restore it and try removing the version match instead. Why would an earlier receipt contaminate a later result? Version keys identify one signed document, request keys identify a retry, and each referral has an incident, action and due time. Use the V1 fixture only. These simplified tables allow one accepted duty per version. The scenario assumes trustworthy inputs and a single clock. There is no remote sending, authentication service or production database.

## Third round

Run python3 relief.py. Read arrivals.csv as three transmission events for one preselected issue, service and quotation convention, with an already verified signature flag. The documented admission test covers the observation day, the flag and the time known. Inject a conflicting second observation for the same day on a copy. You need an explicit supersession decision. Keep times in whole minutes after 08:00 on Thursday 17 September. The fallback schedule assumes the gap process is committed once the safe start is missed, with updated wording on any recovery. The treasurer interruption in timetable applies to review alone. No stochastic service assumption is made.

For Soundings set signed_at to 51 with meeting 45. Verify that the regional decision survives. For East Ferry use minutes after 14:00. Supply validated signatures in chronological order and only substantive acceptance messages as receipt candidates. The duties function assumes every version crosses, the incident continues, there is no replacement deferral and no completed chair notification has been supplied. Its tuple gives the first due minute, latest version, response deadline and timely acceptance flag. It cannot prove actual dispatch to the chair. Compare the exercise with O and P at the back of the book.

The notebook handover.ipynb covers all three rounds. From the project root run python3 lab/run_notebooks.py to replay the trusted code cells locally. Each notebook has its own namespace within the same process. This runner executes Python code and should only be used for notebooks you trust.
