I want to build an incident recorder for M3 problem 08, Incident detection & response. It would keep operator awareness, agent attribution and public disclosure separate, with UTC timestamps and evidence for each event. Program: https://m3fellowship.com/.

The existing study reports a median footprint-to-disclosure interval (exposure_days) of 102 days across 14 paired sites from 30. Shared disclosure anchors prevent treating that interval as private detection latency. The control corpora also need better labels: A and B1 share author evidence, while B2 relies on weaker human proxies.

I ran a controlled E1 pilot with 100 Qwen2.5-7B/Mistral-7B probes and 100 scripted clients on a Molab GPU, without paid API calls. None of the three indicators fired in any stratum. All positive sessions scored zero, so lowering the threshold from two to one would still yield no alerts. Precision is undefined; recall is zero. The FPR upper bound is 3% under an independence assumption that repeated tasks do not satisfy.

The diagnosis identifies an output/feature mismatch. Only submitted reports were scored; two reports exhausted the budget. Those two failures cannot explain the absence of indicators across all positives. The current FAIL remains unchanged. E2 has not run because its distinct signature-family inventory is missing.

During the initial build month, I would ship a recorder on consenting sites, an event schema, dated permission records and replay instructions. It would retain complete tool chronology and distinguish controlled probes from unsolicited activity.

With an extension, month two would recruit matched human and other-automation controls. I would measure missingness, false positives and reviewer workload, then calibrate revised features on separate development data before freezing a held-out test.

Month three would connect those observations to owner response and disclosure. I would publish the dataset, uncertainty estimates and a response checklist, with access controls for sensitive records. Additional build months depend on extension.
