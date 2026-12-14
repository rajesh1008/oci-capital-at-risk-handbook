# Chapter 10: Risk-Factor Shocks, Pairwise Interactions, and Annex Governance

Companion runnable code, SQL schemas, fixtures, and automated verification tests for **Chapter 10** of *The OCI Capital at Risk and Limit Monitoring Handbook* (Book 02, AI Practitioner Playbooks) by Rajesh Ranjan Mahapatra.

## Files in this chapter
- `factors.py`
- `annex.py`
- `factors.ipynb`
- `test_factors.py`
- `test_annex.py`
- `factors.sql`
- `factors-guide.md`
- `factors_blank.csv`
- `check_factors.py`

## Quick Verification
From the repository root:
```bash
python3 run_all_tests.py
```
Or run this chapter's tests directly via the canonical `lab/` package:
```bash
python3 -m unittest lab.test_factors
python3 -m unittest lab.test_annex
```
