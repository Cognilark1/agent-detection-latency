# Staged measurement contract: public excerpt

Copyright (c) 2026 Rovnag Nadirov. This excerpt is licensed under CC BY 4.0: https://creativecommons.org/licenses/by/4.0/. Attribute the author and this specification when reusing it.

This openly licensed excerpt records the measurement rules from the separately maintained runtime specification at source version `681c302`. It publishes no private controller, policy or official compatibility suite. The incident evidence retains its existing MIT rights.

## 1. Named events and clocks

Control decides what may run; measurement decides what we know ran. The receipt is where they meet. The incident corpus tests the measurement half against sourced field artifacts; runtime archives test controlled execution. Neither establishes deployment performance.

An interval must name its start event, end event, observer and clock. S0 decision/declared intent, S1 execution, S2 trace creation, S3 transport, S4 aggregation, S5 machine detection, S6 notification, S7 triage, S8 isolation and S9 public disclosure are event roles. They are not a mandatory chronological order or an OpenTelemetry standard taxonomy.

The incident cohort measures an S2 artifact-date proxy to S9 public disclosure. This is a footprint-to-disclosure interval. Neither a publication anchor nor a footprint date supplies the private detection endpoint. Legacy signature rule IDs S1/S2/etc. belong to a separate namespace.

## 4. Measurement checks and the negative calibration example

`d_anchor_inference` requires observed start/end event timestamps, provenance and joined clocks when a record is interpreted as a measured runtime or detection interval. `d_mean_only` requires p95 and p99 when a record is interpreted as a tail-complete runtime summary. A median-only summary also lacks those tails; the detector name does not turn a median into a mean.

The other rules reject engine TTFT inferred without declared engine queue/request evidence (`d_synth_ttft`), latency presented without attempt/error accounting (`d_silent_failure`) and averaging ratios instead of pooling counters (`d_ratio_average`). Valid client endpoint timing keeps its own name and does not become engine TTFT.

The study's 102-day footprint-to-disclosure median is a negative calibration example for private detection timing. It includes shared publication anchors and has no site-local detection clock. The strict event-clock detector rejects that interpretation; presenting the median alone as a tail-complete runtime report also fails. This does not invalidate the documented interval or its corpus integrity checks.

[Actual detector outputs and input record](data/spec_negative_v5.json) retain the separately executed implementation's field-level rejections. This negative-example framing was added after the original study. It is not evidence that the original study was designed to fail this later specification. Independent confirmation, field performance and causation remain unvalidated.
