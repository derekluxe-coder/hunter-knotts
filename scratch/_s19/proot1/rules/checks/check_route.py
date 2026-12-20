#!/usr/bin/env python3
"""Check for rule R10b: no research job may be claimed without a stated route.

A job is claimable only if it carries:
  route.record_id          - the exact record to be opened
  route.why_determinate    - why that record can answer the question
OR, if the route is a hypothesis, it must say so and carry:
  route.hypothesis = true
  route.confirm_if / route.kill_if

Usage: python check_route.py <jobs.json>
Exit 0 = all jobs claimable. Exit 1 = at least one refused (printed).
"""
import json, sys

def job_claimable(job):
    r = job.get("route")
    if not isinstance(r, dict):
        return False, "no route object"
    if not r.get("record_id"):
        return False, "route missing record_id"
    if not r.get("why_determinate"):
        return False, "route missing why_determinate"
    if r.get("hypothesis"):
        if not r.get("confirm_if") or not r.get("kill_if"):
            return False, "hypothesis route missing confirm_if/kill_if"
    return True, ""

def main(path):
    jobs = json.load(open(path, encoding="utf-8"))
    failures = 0
    for job in jobs:
        ok, why = job_claimable(job)
        if ok:
            print("OK      %s  route: %s" % (job["id"], job["route"]["record_id"]))
        else:
            failures += 1
            print("REFUSED %s  (%s) - job bounces to queue, nothing opened" % (job["id"], why))
    if failures:
        print("RESULT: %d job(s) refused under R10b (never guess where to look)" % failures)
        return 1
    print("RESULT: all jobs claimable")
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
