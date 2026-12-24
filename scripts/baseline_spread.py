#!/usr/bin/env python3
"""Is this account quiet enough to read a holdout?

Owned by: incremental-lift-design-demand-gen/SKILL.md
That skill's Decision rules are the single home for the thresholds below. This
script implements them; it does not redefine them.

Why a script: the readiness verdict turns on the spread of weekly business
outcomes around their own median, and eyeballing a column of weekly revenue is
exactly how a decorative holdout gets approved. A test that cannot clear normal
weekly noise still produces a result, and someone always quotes it.

Usage:
    python3 baseline_spread.py weekly.csv

Required columns (case-insensitive): week, value
`value` is the business outcome the test will read: revenue, orders or leads.
Never platform-reported conversions.

Exit codes: 0 the baseline supports a readable test, 1 it does not, 2 the file
could not be read. 1 and 2 are kept apart on purpose - a header typo must not
read as a verdict about the account.
"""
import csv
import re
import statistics
import sys


def main(path):
    vals, unreadable, cells = [], 0, []
    with open(path, newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        headers = reader.fieldnames or []
        lowered = {h.strip().lower(): h for h in headers}

        # A missing column and an empty account are different failures and must not
        # produce the same message. An earlier version reported a misnamed header as
        # "only 0 usable weeks", which sent the operator off to collect more history
        # they already had.
        missing = [name for name in ("week", "value") if name not in lowered]
        if missing:
            print(
                "STOP: missing required column(s): %s.\nColumns seen: %s\n"
                "This is an export problem, not a finding about the account."
                % (", ".join(missing), ", ".join(headers) if headers else "(none)"),
                file=sys.stderr,
            )
            return 2

        for row_number, r in enumerate(reader, start=2):
            week = (r.get(lowered["week"]) or "").strip().casefold()
            if week in ("total", "totals", "grand total") or week.startswith(("total:", "total of ")):
                # The export's own sum is not a week; read as one it looks like a
                # huge swing and fails a quiet account.
                print(f"NOTE: totals row left out: row {row_number}", file=sys.stderr)
                continue
            raw = (r.get(lowered["value"]) or "").strip()
            cells.append(raw)
            try:
                # 1.234,56 and 12,50 use a decimal comma; dropping it changes the value.
                if re.search(r"\..*,|,(?!\d{3}(?!\d))[^,]*$", raw):
                    raise ValueError(raw)
                vals.append(float(raw.replace(",", "")))
            except ValueError:
                unreadable += 1
                print(
                    f"STOP: unreadable value in row {row_number}; not silently skipped.",
                    file=sys.stderr,
                )
                return 2

    # 950 next to 1.100 in one column: the dot separates thousands.
    if (any(re.fullmatch(r"[1-9]\d{0,2}(\.\d{3})+", c) for c in cells)
            and any(re.fullmatch(r"[1-9]\d{0,2}", c) for c in cells)):
        print("STOP: 'value' mixes whole numbers with values such as 1.234, so the dot looks "
              "like a thousands separator. Export it without the dot.", file=sys.stderr)
        return 2

    if len(vals) < 4:
        # Four is a floor on this SCRIPT's arithmetic, not the skill's readability
        # threshold: a median of deviations means nothing on three points. The
        # skill's own floor is 8 weeks and lives in its Decision rules.
        print(f"STOP: the 'value' column parsed on only {len(vals)} week(s). "
              "A spread cannot be measured on fewer than 4. (The skill's own floor "
              "for a readable test is 8 weeks; this is just the arithmetic floor.)",
              file=sys.stderr)
        return 2

    med = statistics.median(vals)
    if med == 0:
        print("STOP: median is zero, spread is undefined.", file=sys.stderr)
        return 2

    deviations = [abs(v - med) / med for v in vals]
    spread = max(deviations)
    typical = statistics.median(deviations)

    print(f"Weeks of history .......... {len(vals)}")
    print(f"Median weekly value ....... {med:,.0f}")
    print(f"Typical deviation ......... {typical:.0%}")
    print(f"Worst week deviation ...... {spread:.0%}")

    # Thresholds live in incremental-lift-design-demand-gen/SKILL.md, Decision rules,
    # which states both of them. This file implements them and defines neither.
    # Both are gated because they catch different failures: the median deviation
    # describes a typical week, the maximum catches a series that is calm apart
    # from one extreme week. The median alone passed a history in which a single
    # week sat 300% off, and that is precisely the noise that eats a holdout result.
    if typical <= 0.25 and spread <= 0.60 and len(vals) >= 8:
        verdict, code = (
            "BASELINE PASSES NUMERIC SCREEN - assess calendar, allocation and measurement before a holdout",
            0,
        )
    elif typical <= 0.50 and spread <= 1.00:
        verdict, code = "NEEDS A LONGER WINDOW - run more weeks, or expect an unreadable result", 1
    else:
        verdict, code = "DO NOT RUN YET - the week-to-week swing is larger than any effect you could detect", 1

    print(f"\n{verdict}")
    print("\nA promotion or a seasonal peak inside the window invalidates this")
    print("regardless of the numbers above. Check the calendar before trusting it.")
    return code


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1]))
