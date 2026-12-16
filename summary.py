"""turn clont's json summary into step outputs and a job summary"""
import json
import os
import sys


def money(amount):
    return f"{float(amount):,.2f}"


def main(path):
    with open(path) as fh:
        s = json.load(fh)

    critical = s.get("events_by_severity", {}).get("critical", 0)
    savings = ", ".join(f"{money(m['amount'])} {m['currency']}" for m in s.get("estimated_savings", []))

    with open(os.environ["GITHUB_OUTPUT"], "a") as out:
        out.write(f"critical={critical}\n")
        out.write(f"savings={savings or '0'}\n")

    lines = [
        "## clont cloud waste check",
        "",
        f"clont {s.get('version')} · accounts: {', '.join(s.get('accounts', [])) or 'none'}",
        "",
        f"**estimated savings:** {savings or 'none found'} / month",
        "",
    ]
    sev = s.get("events_by_severity", {})
    if sev:
        lines.append("events: " + ", ".join(f"{k} {v}" for k, v in sorted(sev.items())))
        lines.append("")

    findings = s.get("findings", [])
    if findings:
        lines += ["| finding | service | count | / month |", "|---|---|---|---|"]
        for f in findings[:20]:
            lines.append(f"| {f['kind']} | {f['service']} | {f['count']} | {money(f['amount'])} {f['currency']} |")
        lines.append("")

    # say it when the role couldn't read, so empty never reads as all clear
    errors = s.get("errors", [])
    if errors:
        lines.append("**collector errors, the numbers above are a floor:**")
        lines += [f"- {e}" for e in errors]
        lines.append("")

    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a") as fh:
            fh.write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main(sys.argv[1])
