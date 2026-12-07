# FIELD-LESSONS — generalized field lessons

1. Delivery = branch + letter. A pushed branch without a DELIVERED letter does not exist: not reviewed, not merged.
2. Review is non-author or it is nothing. Self-verification never counts as an independent gate.
3. The core is sterile. Real names, brands, prices, personal data — never in live docs; the machine gate catches regressions, not intentions.
4. Memory is indexed and budgeted. One line per memory, ≤40 lines / ≤8 000 characters; an unindexed file is a lost file.
5. Machine gates beat memory. A rule kept only in someone's head fails at 3 a.m.; move it into preflight or a test.
6. Carry long branches as one squash merge. File operations after a merge — git only, no manual copying.
7. Provenance stays out of live docs. Who asked, who delivered, which session — issue journal or memory archive, never the canon text.

---
Version 0.1.0 · 2026-12-07
