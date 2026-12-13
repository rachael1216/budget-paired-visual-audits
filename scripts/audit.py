"""Exact acquisition and terminal values for independent binary regions."""

from fractions import Fraction
from functools import lru_cache


def probability(value):
    """Read a decimal as an exact rational probability."""
    result = Fraction(str(value))
    if not 0 <= result <= 1:
        raise ValueError(f"Probability outside [0, 1]: {value}")
    return result


class BinaryAudit:
    """A fixed finite-horizon task with one symmetric noisy read per region."""

    def __init__(self, priors, reliabilities, answer_probability):
        if priors.keys() != reliabilities.keys():
            raise ValueError("Priors and read reliabilities must name the same regions")
        self.priors = {region: probability(p) for region, p in priors.items()}
        self.reliabilities = {region: probability(r) for region, r in reliabilities.items()}
        self.answer_probability = answer_probability

    def _posterior(self, history):
        posterior = self.priors.copy()
        for region, returned_bit in history:
            prior = posterior[region]
            reliability = self.reliabilities[region]
            likelihood_one = reliability if returned_bit == 1 else 1 - reliability
            joint_one = prior * likelihood_one
            evidence = joint_one + (1 - prior) * (1 - likelihood_one)
            posterior[region] = joint_one / evidence
        return posterior

    def legal_regions(self, history):
        observed = {region for region, _ in history}
        return tuple(region for region in self.priors if region not in observed)

    def q(self, history, budget, action):
        if budget < 1 or action not in self.legal_regions(history):
            raise ValueError("An acquisition requires an unread region and a positive budget")
        p = self._posterior(history)[action]
        reliability = self.reliabilities[action]
        p_return_one = p * reliability + (1 - p) * (1 - reliability)
        probabilities = ((0, 1 - p_return_one), (1, p_return_one))
        return sum(
            weight * self.value(history + ((action, bit),), budget - 1)
            for bit, weight in probabilities
            if weight
        )

    @lru_cache(maxsize=16384)
    def value(self, history, budget):
        if budget == 0:
            p = self.answer_probability(self._posterior(history))
            return max(p, 1 - p)
        return max(self.q(history, budget, region) for region in self.legal_regions(history))

    def terminal_loss(self, history, answer):
        p = self.answer_probability(self._posterior(history))
        return max(p, 1 - p) - (p if answer == 1 else 1 - p)


def switch(branch_prior="0.5", branch_reliability="1", selector_reliability="1"):
    def answer_probability(p):
        return p["S"] * p["T"] + (1 - p["S"]) * p["F"]

    priors = dict(S="0.5", T=branch_prior, F=branch_prior, D1="0.5", D2="0.5")
    reliability = dict(S=selector_reliability, T=branch_reliability,
                       F=branch_reliability, D1=branch_reliability, D2=branch_reliability)
    return BinaryAudit(priors, reliability, answer_probability)


def hierarchy(root_prior, root_reliability, gate_reliability):
    def answer_probability(p):
        group_zero = (1 - p["G0"]) * p["L00"] + p["G0"] * p["L01"]
        group_one = (1 - p["G1"]) * p["L10"] + p["G1"] * p["L11"]
        return (1 - p["R"]) * group_zero + p["R"] * group_one

    priors = {region: "0.5" for region in ("R", "G0", "G1", "L00", "L01", "L10", "L11", "D")}
    priors["R"] = root_prior
    reliability = dict.fromkeys(priors, "1")
    reliability.update(R=root_reliability, G0=gate_reliability, G1=gate_reliability)
    return BinaryAudit(priors, reliability, answer_probability)
