"""Deterministic anomaly rules over Adaptyv Foundry results.

Zero LLM calls in this module. Every rule reads specific fields from a
``ResultSummary`` (``AffinityResult`` or ``ThermostabilityResult``, discriminated
by ``result_type``) and emits a :class:`Finding` carrying the exact evidence it
fired on, so the LLM narration step can only quote these numbers, never invent
its own.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal

Severity = Literal["critical", "warning", "info"]


@dataclass
class Finding:
    sequence_name: str
    assay: Literal["affinity", "thermostability"]
    severity: Severity
    rule: str
    message: str
    evidence: dict[str, Any] = field(default_factory=dict)


def _sequence_name(result: dict[str, Any]) -> str:
    sequence = result.get("sequence") or {}
    return sequence.get("name") or sequence.get("aa_string", "")[:12] or "unknown"


def analyze_affinity_result(result: dict[str, Any]) -> list[Finding]:
    findings: list[Finding] = []
    name = _sequence_name(result)

    binding_strength = result.get("binding_strength")
    if binding_strength in {"weak", "none"}:
        findings.append(
            Finding(
                sequence_name=name,
                assay="affinity",
                severity="critical",
                rule="weak_or_no_binding",
                message=f"{name}: binding_strength is '{binding_strength}'.",
                evidence={"binding_strength": binding_strength},
            )
        )

    binding = result.get("binding")
    if binding == "false":
        findings.append(
            Finding(
                sequence_name=name,
                assay="affinity",
                severity="critical",
                rule="no_binding",
                message=f"{name}: binding call is 'false'.",
                evidence={"binding": binding},
            )
        )

    fit_quality = result.get("fit_quality")
    if fit_quality == "poor":
        findings.append(
            Finding(
                sequence_name=name,
                assay="affinity",
                severity="warning",
                rule="poor_fit_quality",
                message=f"{name}: fit_quality is 'poor'.",
                evidence={"fit_quality": fit_quality},
            )
        )

    kd_app = result.get("kd_app")
    if kd_app and kd_app.get("ci_low") not in (None, 0) and kd_app.get("ci_high") is not None:
        ratio = kd_app["ci_high"] / kd_app["ci_low"]
        if ratio > 10:
            findings.append(
                Finding(
                    sequence_name=name,
                    assay="affinity",
                    severity="warning",
                    rule="wide_kd_confidence_interval",
                    message=f"{name}: kd_app 95% CI spans a {ratio:.1f}x range.",
                    evidence={"kd_app": kd_app, "ci_ratio": ratio},
                )
            )

    kd_log_std = result.get("kd_log_std")
    if kd_log_std is not None and kd_log_std > 1.0:
        findings.append(
            Finding(
                sequence_name=name,
                assay="affinity",
                severity="warning",
                rule="high_kd_variability",
                message=f"{name}: kd_log_std={kd_log_std:.2f} across replicates.",
                evidence={"kd_log_std": kd_log_std},
            )
        )

    for control, verdict in (result.get("performance") or {}).items():
        if verdict == "worse":
            findings.append(
                Finding(
                    sequence_name=name,
                    assay="affinity",
                    severity="warning",
                    rule="worse_than_control",
                    message=f"{name}: performs worse than positive control '{control}'.",
                    evidence={"control": control, "performance": verdict},
                )
            )

    if result.get("expression") == "low":
        findings.append(
            Finding(
                sequence_name=name,
                assay="affinity",
                severity="info",
                rule="low_expression",
                message=f"{name}: expression level is 'low'.",
                evidence={"expression": "low"},
            )
        )

    return findings


def analyze_thermostability_result(
    result: dict[str, Any], *, reference_tm: float | None = None
) -> list[Finding]:
    findings: list[Finding] = []
    name = result.get("sequence_name") or result.get("sequence_id", "unknown")

    tm = result.get("tm")
    if tm is None:
        findings.append(
            Finding(
                sequence_name=name,
                assay="thermostability",
                severity="critical",
                rule="missing_tm",
                message=f"{name}: no Tm could be determined.",
                evidence={"tm": None},
            )
        )
    else:
        floor = reference_tm - 10 if reference_tm is not None else 40.0
        borderline = reference_tm - 5 if reference_tm is not None else 45.0
        if tm < floor:
            findings.append(
                Finding(
                    sequence_name=name,
                    assay="thermostability",
                    severity="critical",
                    rule="low_tm",
                    message=f"{name}: Tm={tm:.1f}C is far below the {floor:.1f}C floor.",
                    evidence={"tm": tm, "floor": floor, "reference_tm": reference_tm},
                )
            )
        elif tm < borderline:
            findings.append(
                Finding(
                    sequence_name=name,
                    assay="thermostability",
                    severity="warning",
                    rule="borderline_tm",
                    message=f"{name}: Tm={tm:.1f}C is below the {borderline:.1f}C borderline threshold.",
                    evidence={"tm": tm, "borderline": borderline, "reference_tm": reference_tm},
                )
            )

    inflection_pts = result.get("inflection_pts_for_ratio") or []
    if len(inflection_pts) > 1:
        findings.append(
            Finding(
                sequence_name=name,
                assay="thermostability",
                severity="info",
                rule="multiple_unfolding_transitions",
                message=f"{name}: {len(inflection_pts)} unfolding transitions detected (possible multi-domain/aggregation).",
                evidence={"inflection_pts_for_ratio": inflection_pts},
            )
        )

    return findings


def flatten_result_summaries(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Flatten the API's result wrappers into a flat list of ``ResultSummary`` objects.

    Each result record returned by ``/experiments/{id}/results`` carries a
    ``summary`` array of per-readout ``ResultSummary`` items (the affinity /
    thermostability objects the rules operate on). This unwraps them.
    """
    summaries: list[dict[str, Any]] = []
    for item in items:
        summaries.extend(item.get("summary", []))
    return summaries


def analyze_results(results: list[dict[str, Any]]) -> list[Finding]:
    """Analyze a batch of ``ResultSummary`` items, discriminated by ``result_type``."""
    thermo_tms = [
        r["tm"]
        for r in results
        if r.get("result_type") == "thermostability" and r.get("tm") is not None
    ]
    reference_tm = sum(thermo_tms) / len(thermo_tms) if thermo_tms else None

    findings: list[Finding] = []
    for result in results:
        if result.get("result_type") == "affinity":
            findings.extend(analyze_affinity_result(result))
        elif result.get("result_type") == "thermostability":
            findings.extend(analyze_thermostability_result(result, reference_tm=reference_tm))
    return findings
