# SPDX-License-Identifier: MIT
"""Exact minimum set cover, least CPU.

Method: bitmask instances; dominated subsets removed; a greedy cover gives
an upper bound and a fractional-packing dual (coordinate ascent from
1/average-set-size weights) gives a lower bound.  Between the bounds a
decision search tries covers of a fixed size: reduced-cost fixing drops
subsets whose dual weight is too small to sit in a cover of that size,
branching picks the uncovered element with the fewest remaining options,
and two greedy packing bounds plus a size bound prune the tree.  Failed
uncovered masks are memoised across sizes.
"""
import math
import os
import sys


def solve_one(universe, masks):
    full = (1 << universe) - 1
    union = 0
    for mask in masks:
        union |= mask
    if union != full:
        return -1
    # Dedupe, drop empty subsets, largest first; then drop any subset that
    # is contained in a larger kept subset (it can never help).
    masks = sorted({m for m in masks if m}, key=int.bit_count, reverse=True)
    kept = []
    for mask in masks:
        for bigger in kept:
            if mask & bigger == mask:
                break
        else:
            kept.append(mask)
    masks = kept
    max_size = masks[0].bit_count()

    # co[e]: every element sharing a subset with e (packing bound).
    # by_element[e]: indices of subsets covering e.  members[s]: its elements.
    co = [0] * universe
    by_element = [[] for _ in range(universe)]
    members = []
    for index, mask in enumerate(masks):
        elements = []
        rest = mask
        while rest:
            low = rest & -rest
            element = low.bit_length() - 1
            elements.append(element)
            co[element] |= mask
            by_element[element].append(index)
            rest ^= low
        members.append(elements)
    frequency = [len(options) for options in by_element]
    sizes = [len(elements) for elements in members]

    # Greedy cover: upper bound.
    uncovered = full
    upper = 0
    while uncovered:
        best = 0
        best_gain = -1
        for mask in masks:
            gain = (mask & uncovered).bit_count()
            if gain > best_gain:
                best_gain = gain
                best = mask
        uncovered &= ~best
        upper += 1
    lower = -(-universe // max_size)
    if lower >= upper:
        return upper

    # Fractional packing dual: weights w[e] >= 0 with every subset's weight
    # sum at most 1, so any cover needs at least ceil(sum w) subsets.
    # Start from 1/(average size of subsets covering e), scale to feasible,
    # then raise each weight in turn until one of its subsets is tight.
    weight = [0.0] * universe
    for element in range(universe):
        if frequency[element]:
            weight[element] = frequency[element] / sum(
                sizes[s] for s in by_element[element])
    slack = [1.0 - sum(weight[e] for e in elements) for elements in members]
    worst = max(1.0 - room for room in slack)
    if worst > 1.0:
        factor = 1.0 / worst
        weight = [w * factor for w in weight]
        slack = [1.0 - sum(weight[e] for e in elements) for elements in members]
    for element in sorted(range(universe), key=lambda e: frequency[e]):
        options = by_element[element]
        if not options:
            continue
        raise_by = min(slack[s] for s in options)
        if raise_by > 1e-12:
            weight[element] += raise_by
            for s in options:
                slack[s] -= raise_by
    total_weight = sum(weight)
    subset_weight = [1.0 - room for room in slack]
    lower = max(lower, math.ceil(total_weight - 1e-9))
    if lower >= upper:
        return upper

    # Decision search for each size from the lower bound up.  A subset in a
    # cover of `limit` subsets must carry dual weight at least
    # total_weight - limit + 1 (the other limit-1 subsets carry at most
    # limit-1 between them), which removes many subsets before branching.
    failed = {}
    co_tuple = tuple(co)
    for limit in range(lower, upper):
        threshold = total_weight - limit + 1.0 - 1e-9
        options_of = []
        feasible = True
        for element in range(universe):
            usable = [s for s in by_element[element]
                      if subset_weight[s] >= threshold]
            usable.sort(key=lambda s: -subset_weight[s])
            if not usable:
                feasible = False
            options_of.append(tuple(masks[s] for s in usable))
        if not feasible:
            continue
        # Branch element: the uncovered element with fewest usable subsets
        # (ties: largest co-occurrence mask).  Scanning this static order
        # for the first uncovered element finds it.
        branch_order = tuple(sorted(
            range(universe),
            key=lambda e: (len(options_of[e]), -co[e].bit_count())))
        options_tuple = tuple(options_of)

        def search(uncovered, remaining, co=co_tuple, order=branch_order,
                   options=options_tuple, failed=failed, cap_size=max_size):
            if not uncovered:
                return True
            if remaining == 0:
                failed[uncovered] = 0
                return False
            if failed.get(uncovered, -1) >= remaining:
                return False
            if uncovered.bit_count() > remaining * cap_size:
                failed[uncovered] = remaining
                return False
            # Packing bound, lowest element first: elements no two of which
            # share a subset each need a distinct subset.
            rest = uncovered
            packed = 0
            while rest:
                low = rest & -rest
                packed += 1
                if packed > remaining:
                    failed[uncovered] = remaining
                    return False
                rest &= ~co[low.bit_length() - 1]
            # Same bound, highest element first.
            rest = uncovered
            packed = 0
            while rest:
                packed += 1
                if packed > remaining:
                    failed[uncovered] = remaining
                    return False
                rest &= ~co[rest.bit_length() - 1]
            branch = 0
            for element in order:
                if uncovered >> element & 1:
                    branch = element
                    break
            child_cap = (remaining - 1) * cap_size
            for mask in options[branch]:
                child = uncovered & ~mask
                if child.bit_count() <= child_cap:
                    if search(child, remaining - 1):
                        return True
            failed[uncovered] = remaining
            return False

        if search(full, limit):
            return limit
    return upper


def solve_batch(data):
    numbers = list(map(int, data.split()))
    if not numbers:
        return ""
    answers = []
    pos = 1
    for _ in range(numbers[0]):
        universe = numbers[pos]
        count = numbers[pos + 1]
        pos += 2
        masks = []
        for _ in range(count):
            size = numbers[pos]
            pos += 1
            mask = 0
            for _ in range(size):
                mask |= 1 << numbers[pos]
                pos += 1
            masks.append(mask)
        answers.append(str(solve_one(universe, masks)))
    return "\n".join(answers) + "\n"


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = []
    try:
        names = [name for name in os.listdir(input_dir)
                 if name.endswith(".in")]
    except OSError:
        names = []
    if names:
        os.makedirs(output_dir, exist_ok=True)
        for name in names:
            with open(os.path.join(input_dir, name), "rb") as handle:
                result = solve_batch(handle.read())
            target = os.path.join(output_dir, name[:-3] + ".out")
            with open(target, "w") as handle:
                handle.write(result)
            os.chmod(target, 0o644)
    else:
        sys.stdout.write(solve_batch(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
