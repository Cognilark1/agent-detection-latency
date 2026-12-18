# Coverage

Computed by `python -m analysis.verify` from `data/sites.csv`.

Total sites: 30. Datable sites: 14. Paired dates: 14.
Coverage: 46.67%. Footprint coverage: 46.67%.
Requested right-censored count: 16. Missing notice: 2.
Missing start dates are not conventional right censoring. No survival estimate is made.

Manual raw-HTML audit: 6 rows; seeded random sample. Conflicts: 1.

- is.gd: Discovery credit is report authors; directly dated public X disclosure is community. These fields measure different events. Resolution: Retain community public notice and preserve report-author discovery credit in notes. Source: https://collusion.wiki/explorer/sites/
- v.gd: No date range. Notice uses a marked report anchor. Resolution: unknown first footprint retained. Source: https://collusion.wiki/explorer/sites/
- tmcleod.org_apchem: Agent edit count differs from revision count. X public date is verified separately. Resolution: Use agent edit count, not revision total. Source: https://collusion.wiki/explorer/sites/
- ludism.org: Single date, not a range. Earlier same-day HN post also names Ludism. Resolution: Retain earliest located day and mark author anchor as approximate. Source: https://collusion.wiki/explorer/sites/
- dorfwiki: Explorer classifies this as wiki, unlike the supplied CSV. Resolution: Follow source platform classification. Source: https://collusion.wiki/explorer/sites/
- texteditors.org: Source classifies this as wiki. Same-day X disclosure also names it. Resolution: Keep platform from explorer and mark author anchor as approximate. Source: https://collusion.wiki/explorer/sites/

Notice anchors are approximations. Contributor attribution does not establish who noticed first.
The supplied CSV misclassified several wikis and omitted sources. It was not imported.
HF first activity is earlier than the supplied exploit milestone. See data/hf_incident.csv.
