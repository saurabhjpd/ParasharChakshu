"""Combine disjoint JUnit suites while rejecting duplicated or missing test cases."""

import json
import sys
from collections import Counter
from xml.etree import ElementTree


def results(paths):
    counts = Counter()
    ids = Counter()
    for path in paths:
        root = ElementTree.parse(path)
        for suite in root.iter("testsuite"):
            for key in ("tests", "failures", "errors", "skipped"):
                counts[key] += int(suite.get(key, "0"))
        for case in root.iter("testcase"):
            ids[(case.get("classname"), case.get("name"))] += 1
    if counts["tests"] != ids.total():
        raise RuntimeError("JUnit totals do not match cases")
    return counts, ids


if __name__ == "__main__":
    counts, ids = results(sys.argv[2:])
    _, baseline = results([sys.argv[1]])
    if baseline != ids:
        raise RuntimeError(
            f"Cases differ from baseline: missing {(baseline - ids).total()}, added {(ids - baseline).total()}"
        )
    counts["passed"] = counts["tests"] - sum(counts[k] for k in ("failures", "errors", "skipped"))
    print(json.dumps(counts, indent=2))
    sys.exit(int(counts["tests"] != counts["passed"]))
