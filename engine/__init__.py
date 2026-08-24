"""Chokepoint's headless engine — the world trade network, solved.

This package is the API boundary named in the kickoff (§5). It never imports
Flask: everything here runs from the command line and the test suite, and
Flask (app.py, arriving at M4) stays on the other side.

Public API, in the order a solve happens:

    load(path)            -> World      the curated world dataset, integrity-checked
    solve(world)          -> Solution   min-cost flow per commodity; flows, shortages, duals
    apply(world, scenario)-> World      a shocked copy; the original is never mutated
    diff(before, after)   -> Diff       the structured delta between two Solutions

Every one of those returns structured data, never a drawing. The SVG map is a
consumer of this data, never its owner.

Modules arrive by milestone:
    M1  world.py    schema, loader, integrity checks
    M2  solver.py   scipy/HiGHS min-cost flow, duals -> price proxies
    M3  shock.py    scenario format, apply, structured diff
"""

__all__ = ["load", "solve", "apply", "diff"]
