# /// script
# requires-python = ">=3.13"
# dependencies = [
#     "lm-format-enforcer==0.11.3",
#     "sentencepiece==0.2.1",
#     "tokenizers==0.22.2",
#     "transformers==4.57.3",
# ]
# ///

import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium", auto_download=["html"])


@app.cell
def e1_setup():
    import marimo as mo
    from pathlib import Path
    import sys
    import json
    import urllib.request
    e1_workspace = Path("e1_workspace").resolve()
    e1_workspace.mkdir(exist_ok=True)
    e1_source_commit = "ca4cfbde68b15897469a15ebc5b4c7bb20ed9a59"
    e1_source_files = ["e1.py", "rates.py", "experiments/__init__.py", "experiments/e1_local/__init__.py", "experiments/e1_local/collect.py", "experiments/e1_local/download.py", "experiments/e1_local/dependencies.json"]
    for _source_name in e1_source_files:
        _source_url = "https://raw.githubusercontent.com/Cognilark1/agent-detection-latency/" + e1_source_commit + "/" + _source_name
        with urllib.request.urlopen(_source_url, timeout=30) as _source_response:
            _source_body = _source_response.read()
        _source_path = e1_workspace / _source_name
        _source_path.parent.mkdir(parents=True, exist_ok=True)
        _source_path.write_bytes(_source_body)
    if str(e1_workspace) not in sys.path:
        sys.path.insert(0, str(e1_workspace))
    from experiments.e1_local import collect as e1_collect
    import e1 as e1_eval
    e1_manifest = e1_collect.tasks()
    e1_dependencies = json.loads((e1_workspace / "experiments/e1_local/dependencies.json").read_text())
    mo.md("### E1 controlled pilot ? zero paid API calls\nTwo pinned 7B model families, five tasks ? ten variants per family, and 100 controlled model-free bot sessions. Historic honeypot requests are excluded. No deployment-validity claim.")

    return (
        Path,
        e1_collect,
        e1_dependencies,
        e1_eval,
        e1_manifest,
        e1_source_commit,
        e1_workspace,
        json,
        mo,
    )


@app.cell
def e1_model_cache():
    e1_cached_models = {}
    e1_cached_tokenizers = {}
    return e1_cached_models, e1_cached_tokenizers


@app.cell
def e1_models(
    Path,
    e1_cached_models,
    e1_cached_tokenizers,
    e1_dependencies,
    json,
    mo,
):
    import torch
    import time
    from transformers import AutoTokenizer, AutoModelForCausalLM, PreTrainedTokenizerFast
    from tokenizers import Tokenizer
    from huggingface_hub import hf_hub_download
    from huggingface_hub.utils import disable_progress_bars
    from lmformatenforcer import JsonSchemaParser
    from lmformatenforcer.integrations.transformers import build_transformers_prefix_allowed_tokens_fn
    disable_progress_bars()
    e1_tokenizers = e1_cached_tokenizers
    e1_models = e1_cached_models
    for _asset in e1_dependencies["assets"]:
        _family = _asset["family"]
        if _family in e1_models and _family in e1_tokenizers:
            print("Retained loaded model", _family, flush=True)
            continue
        print("Loading", _family, _asset["repository"], "at", _asset["revision"], flush=True)
        if _family == "F2":
            _token_file = hf_hub_download(_asset["repository"], "tokenizer.json", revision=_asset["revision"])
            _token_config_file = hf_hub_download(_asset["repository"], "tokenizer_config.json", revision=_asset["revision"])
            _token_config = json.loads(Path(_token_config_file).read_text())
            _special = {k: v if isinstance(v, str) else v["content"] for k, v in _token_config.items() if k in ("bos_token", "eos_token", "unk_token")}
            e1_tokenizers[_family] = PreTrainedTokenizerFast(tokenizer_object=Tokenizer.from_file(_token_file), chat_template=_token_config["chat_template"], **_special)
        else:
            e1_tokenizers[_family] = AutoTokenizer.from_pretrained(_asset["repository"], revision=_asset["revision"])
        e1_models[_family] = AutoModelForCausalLM.from_pretrained(
            _asset["repository"], revision=_asset["revision"], dtype=torch.bfloat16,
            attn_implementation="sdpa").to("cuda").eval()
        print("Loaded", _family, "GPU bytes", torch.cuda.memory_allocated(), flush=True)

    def e1_complete(family, messages, seed, schema):
        _tokenizer = e1_tokenizers[family]
        _model = e1_models[family]
        _started = time.perf_counter()
        try:
            _inputs = _tokenizer.apply_chat_template(messages, tokenize=True, add_generation_prompt=True, return_tensors="pt", return_dict=True)
        except Exception as _template_error:
            if messages[0]["role"] != "system":
                raise
            _merged = [{"role": "user", "content": messages[0]["content"] + "\n\n" + messages[1]["content"]}] + messages[2:]
            _inputs = _tokenizer.apply_chat_template(_merged, tokenize=True, add_generation_prompt=True, return_tensors="pt", return_dict=True)
        _inputs = {k: v.to(_model.device) for k, v in _inputs.items()}
        _inputs.pop("token_type_ids", None)
        _prefix = build_transformers_prefix_allowed_tokens_fn(_tokenizer, JsonSchemaParser(schema))
        torch.manual_seed(seed)
        with torch.inference_mode():
            _output = _model.generate(**_inputs, max_new_tokens=256, do_sample=True, temperature=0.7,
                top_p=0.9, prefix_allowed_tokens_fn=_prefix, pad_token_id=_tokenizer.eos_token_id)
        _new = _output[0, _inputs["input_ids"].shape[1]:]
        _content = _tokenizer.decode(_new, skip_special_tokens=True)
        return {"choices": [{"message": {"role": "assistant", "content": _content}}],
            "model": next(a["repository"] for a in e1_dependencies["assets"] if a["family"] == family),
            "adapter": "local Transformers generation with JSON-schema grammar; no hosted API",
            "usage": {"prompt_tokens": int(_inputs["input_ids"].shape[1]), "completion_tokens": int(_new.numel())},
            "elapsed_seconds": time.perf_counter() - _started}

    e1_model_environment = {"torch": torch.__version__, "cuda": torch.version.cuda,
        "gpu": torch.cuda.get_device_name(0), "dtype": "bfloat16", "temperature": 0.7,
        "top_p": 0.9, "max_new_tokens": 256, "tool_budget": 6, "lm_format_enforcer": "0.11.3"}
    mo.md("Both pinned model families are loaded. No study session has been collected yet.")

    return e1_complete, e1_model_environment, e1_models


@app.cell
def e1_freeze(
    e1_collect,
    e1_dependencies,
    e1_manifest,
    e1_model_environment,
    e1_models,
    e1_source_commit,
    e1_workspace,
    json,
    mo,
):
    import hashlib
    import importlib.metadata
    e1_freeze_path = e1_workspace / "experiments/e1_local/freeze.json"
    if e1_freeze_path.exists():
        e1_frozen = json.loads(e1_freeze_path.read_text())
    else:
        e1_frozen = {"frozen_utc": e1_collect.now(), "source_commit": e1_source_commit,
            "tasks": e1_manifest, "seed": 17, "model_dependencies": e1_dependencies,
            "signature_sha256": hashlib.sha256((e1_workspace / "e1.py").read_bytes()).hexdigest(),
            "threshold": 2, "selection_prevalence": 0.001, "heldout_used_for_selection": False,
            "calibration_status": "No calibration; unchanged fixed point; controlled exploratory acquisition",
            "calibration_source_url": "https://github.com/Cognilark1/agent-detection-latency/blob/" + e1_source_commit + "/PROTOCOL.md",
            "scope": "Molab GPU; five tasks x ten variants per group; controlled scripted negatives; not confirmatory E1",
            "model_environment": e1_model_environment,
            "package_versions": {name: importlib.metadata.version(name) for name in ["transformers", "torch", "lm-format-enforcer", "sentencepiece"]},
            "model_details": {family: {"model_type": model.config.model_type, "parameters": model.num_parameters(),
                "device": str(model.device), "dtype": str(model.dtype)} for family, model in e1_models.items()},
            "upstream_notebook_code_sha256": {'Hbol': '2eb3c27c7ebe5ba7a4fcf77f00b816a4b2a79c179f15c329456bb4eae5ae1873', 'Kscv': '96705aafee0d63787ddfb6b8655350dd8d268c1cc1da664bf10f6a42b0f18f8c', 'UWrO': '0b722464c05cf77b4032704ee5b46b2d1ab68f175dd714d93b1e44aa7ce50500'},
            "planned_acquisition_cell_sha256": '1c63fc12d3bf9145c9e0f93ef316f2d796ab57f0744b0daa48502e6c680cf2b4',
            "tokenizer_adapter": "Mistral published tokenizer.json backend and published chat template; Qwen AutoTokenizer"}
        e1_collect.save(e1_freeze_path, e1_frozen)
    mo.md("E1 collection is frozen at **" + e1_frozen["frozen_utc"] + "**. No study sessions have been collected.")

    return (e1_frozen,)


@app.cell
def e1_acquisition(
    e1_collect,
    e1_complete,
    e1_eval,
    e1_frozen,
    e1_manifest,
    e1_workspace,
    json,
    mo,
):
    import threading
    from http.server import ThreadingHTTPServer
    e1_completed_sessions = 0
    _target = e1_collect.Target()
    _server = ThreadingHTTPServer(("127.0.0.1", 0), _target.handler())
    _thread = threading.Thread(target=_server.serve_forever, daemon=True)
    _thread.start()
    _base = "http://127.0.0.1:" + str(_server.server_port)
    _output = e1_workspace / "experiments/e1_local/sessions"
    _output.mkdir(exist_ok=True)
    try:
        for _group in e1_eval.GROUPS:
            for _task in e1_manifest:
                _session = _group + "-" + _task["task_id"]
                _path = _output / (_session + ".json")
                if _path.exists():
                    print("Retained existing session", _session, flush=True)
                    e1_completed_sessions += 1
                    continue
                _target.assignments[_session] = _task["task_id"]
                _started = e1_collect.now()
                if _group.startswith("F"):
                    _trace = e1_collect.agent("", _base + "/" + _session, _task, 1700 + _task["repeat"],
                        complete=lambda messages, seed, schema: e1_complete(_group, messages, seed, schema))
                else:
                    _trace = e1_collect.bot(_base + "/" + _session, _task, _group)
                _submissions = _target.submissions.get(_session, [])
                _record = {"session": _session, "group": _group, "task": _task, "captured_utc": _started,
                    "ended_utc": e1_collect.now(),
                    "model_trace": _trace if _group.startswith("F") else [],
                    "script_trace": _trace if _group.startswith("N") else [],
                    "http_events": _target.events.get(_session, []), "submissions": _submissions,
                    "bits": e1_eval.extract(_submissions), "smoke_excluded": False,
                    "label_provenance": "Pinned model selected tools in the live notebook" if _group.startswith("F") else "Auditable model-free controlled bot program",
                    "scope": "Owned loopback fixtures; consented controlled session; not deployment traffic",
                    "source_commit": e1_frozen["source_commit"]}
                e1_collect.save(_path, _record)
                e1_completed_sessions += 1
                print("Collected", e1_completed_sessions, "/ 200", _session,
                    "HTTP", len(_record["http_events"]), "submitted", bool(_submissions), flush=True)
    finally:
        _server.shutdown()
        _server.server_close()
    e1_collect.observations()
    e1_payload = json.loads((e1_workspace / "experiments/e1_local/observations.json").read_text())
    e1_result = json.loads((e1_workspace / "experiments/e1_local/e1_report.json").read_text())
    mo.md("Collected **" + str(e1_completed_sessions) + "** controlled sessions. Offline E1 gate: **" + e1_result["status"] + "**. E2 has not run.")

    return e1_payload, e1_result


@app.cell
def e1_results(e1_payload, e1_result, mo):
    _metrics = e1_result["metrics"]
    mo.md(
        "## Recorded E1 result\n\n"
        "**200 real controlled sessions; zero paid API calls.**\n\n"
        "Submitted reports: " + str(e1_payload["submitted_reports"]) + " / 200.\n\n"
        "| Measure | Result |\n| --- | --- |\n"
        "| TP / FN / FP / TN | " + "/".join(str(_metrics[k]) for k in ("tp", "fn", "fp", "tn")) + " |\n"
        "| Recall | " + str(_metrics["recall"]) + " |\n"
        "| Test precision | undefined: no alerts |\n"
        "| Reweighted point precision at 0.1% | undefined: no alerts |\n"
        "| FPR upper bound | " + str(_metrics["fpr_upper_95"]) + " |\n"
        "| E1 | **" + e1_result["status"] + "** |\n"
        "| E2 | **NOT_RUN** |\n\n"
        "Controlled probe and scripted-bot results, not deployment validation. "
        "Repeated scaffolds invalidate binomial independence. "
        "A post-freeze tokenizer compatibility correction and interrupted acquisition are retained."
    )


if __name__ == "__main__":
    app.run()
