"""Recompute the reported point estimates and replay the exact-value examples."""

import csv
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

import numpy as np

from audit import hierarchy, probability, switch

DATA = Path(__file__).resolve().parents[1] / "data"


def read_csv(name):
    with (DATA / name).open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def check_equal(actual, expected, context):
    if actual != expected:
        raise ValueError(f"{context}: {actual}, expected {expected}")


def check_close(actual, expected, tolerance, context):
    if abs(actual - expected) > tolerance:
        raise ValueError(f"{context}: {actual}, expected approximately {expected}")


def verify_exact_values():
    fair = switch()
    expected = {
        1: {"S": "0.5", "T": "0.75", "F": "0.75", "D1": "0.5", "D2": "0.5"},
        2: {"S": "1", "T": "0.75", "F": "0.75", "D1": "0.75", "D2": "0.75"},
    }
    for budget, values in expected.items():
        for action, value in values.items():
            check_equal(fair.q((), budget, action), Fraction(value), (budget, action))

    for row in read_csv("boundary_profiles.csv"):
        task = switch(row["branch_prior"], row["branch_reliability"], row["selector_reliability"])
        best_alternative = max(task.q((), 2, a) for a in task.legal_regions(()) if a != "S")
        advantage = task.q((), 2, "S") - best_alternative
        check_close(float(advantage), float(row["selector_advantage"]), 0.0000051, row["branch_prior"])

    for row in read_csv("hierarchy_profiles.csv"):
        task = hierarchy(row["root_prior"], row["root_reliability"], row["gate_reliability"])
        for budget in range(1, 4):
            check_equal(task.value((), budget), probability(row[f"v{budget}"]),
                        (row["profile"], budget))

    task = hierarchy("0.5", "1", "1")
    history = ()
    trace = read_csv("recorded_trace.csv")
    roles = ["R", "L00", "L01"]
    for budget, role, row in zip(range(3, 0, -1), roles, trace[:3]):
        loss = (task.value(history, budget) - task.q(history, budget, role)) * 100
        check_equal(loss, Fraction(row["acquisition_loss_pp"]), row["choice"])
        history += ((role, int(row["return"])),)
    final = trace[3]
    check_equal(task.value(history, 0), Fraction(final["terminal_value"]), "trace Bayes value")
    check_equal(task.terminal_loss(history, int(final["answer"])) * 100,
                Fraction(final["terminal_loss_pp"]), "trace terminal loss")


def verify_anchors():
    for row in read_csv("anchor_choices.csv"):
        pairs = int(row["pairs"])
        for budget in (1, 2):
            count = sum(int(row[f"{role}_b{budget}"]) for role in
                        ("selector", "branch", "distractor"))
            check_equal(count, pairs, (row["model"], budget, "role counts"))

        misses_b1 = pairs - int(row["branch_b1"])
        misses_b2 = pairs - int(row["selector_b2"])
        anchor_loss = 25 * (misses_b1 + misses_b2) / (2 * pairs)
        check_close(anchor_loss, float(row["anchor_loss_pp"]), 0.00501, row["model"])


def verify_forms():
    pages_by_group = defaultdict(list)
    for row in read_csv("form_page_outcomes.csv"):
        pages_by_group[(row["model"], row["scoring"])].append(row)
    for group, pages in pages_by_group.items():
        check_equal([int(row["page_index"]) for row in pages], list(range(1, 31)), group)

    draws = np.random.default_rng(20261114119).integers(0, 30, size=(20000, 30))
    for row in read_csv("form_contrasts.csv"):
        group = (row["model"], row["scoring"])
        pages = pages_by_group[group]
        native = np.array([int(page["native_correct"]) for page in pages])
        one = np.array([int(page["one_crop_correct"]) for page in pages])
        two = np.array([int(page["two_crops_correct"]) for page in pages])
        uniform = np.array([int(page["uniform_correct_out_of_6"]) for page in pages]) / 6
        differences = one - uniform if row["contrast"] == "selection" else two - native

        estimate = differences.mean() * 100
        check_close(estimate, float(row["estimate_pp"]), 0.00501, (group, row["contrast"]))
        low, high = np.percentile(differences[draws].mean(axis=1) * 100, [0.625, 99.375])
        for result, column in ((low, "ci98_75_low"), (high, "ci98_75_high")):
            check_close(result, float(row[column]), 0.00501, (group, row["contrast"], column))
        print(f"{group[0]}, {group[1].lower()}, {row['contrast']}: "
              f"{estimate:.2f} pp [{low:.2f}, {high:.2f}] (98.75% interval)")
    print("\nCorrect counts in the deployment table (native, one crop, two crops):")
    for (model, scoring), pages in pages_by_group.items():
        totals = [sum(int(page[column]) for page in pages)
                  for column in ("native_correct", "one_crop_correct", "two_crops_correct")]
        print(f"{model}, {scoring.lower()}: " + ", ".join(map(str, totals)))


if __name__ == "__main__":
    verify_exact_values()
    verify_anchors()
    verify_forms()
    print("\nExact values, trace losses, anchor losses and paired form results verified.")
