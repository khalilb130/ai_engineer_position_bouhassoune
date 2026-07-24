from __future__ import annotations

from datetime import datetime, timezone

from .analysis import Finding

_SEVERITY_ORDER = {"critical": 0, "warning": 1, "info": 2}
_SEVERITY_LABEL = {"critical": "CRITICAL", "warning": "WARNING", "info": "INFO"}


def render_report(
    findings: list[Finding],
    *,
    title: str = "Experiment Review",
    narrative: str | None = None,
) -> str:
    ordered = sorted(findings, key=lambda f: (_SEVERITY_ORDER[f.severity], f.sequence_name))

    lines = [f"# {title}", "", f"_Generated {datetime.now(timezone.utc).isoformat()}_", ""]

    counts = {sev: sum(1 for f in findings if f.severity == sev) for sev in _SEVERITY_ORDER}
    lines.append(
        f"**Summary:** {counts['critical']} critical, {counts['warning']} warning, {counts['info']} info"
        f" across {len({f.sequence_name for f in findings})} flagged sequence(s)."
    )
    lines.append("")

    if narrative:
        lines += ["## Narrative", "", narrative, ""]

    lines.append("## Findings")
    lines.append("")
    if not ordered:
        lines.append("No anomalies flagged.")
    else:
        for f in ordered:
            lines.append(f"- **{_SEVERITY_LABEL[f.severity]}** [{f.assay}] {f.message} (`rule={f.rule}`)")
            if f.evidence:
                lines.append(f"  - Evidence: `{f.evidence}`")

    return "\n".join(lines) + "\n"
