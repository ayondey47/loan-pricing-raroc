"""Risk-Adjusted Return On Capital (RAROC) for loan pricing.

RAROC measures a loan's return against the economic capital it consumes:

    revenue          = spread * EAD + fee_income
    expected_loss    = PD * LGD * EAD
    economic_capital = capital_ratio * EAD
    capital_benefit  = risk_free_rate * economic_capital   (return on held capital)

    RAROC = (revenue - expected_loss - operating_cost + capital_benefit)
            / economic_capital

A loan is approved when its RAROC clears the bank's hurdle rate (cost of
equity). The break-even spread inverts the formula to find the minimum spread
that achieves a target RAROC. Pure standard library.
"""
from __future__ import annotations

from dataclasses import dataclass


def expected_loss(ead: float, pd: float, lgd: float) -> float:
    """Annual expected loss = PD * LGD * EAD."""
    if ead < 0:
        raise ValueError("EAD must be non-negative")
    if not 0 <= pd <= 1:
        raise ValueError("PD must be in [0, 1]")
    if not 0 <= lgd <= 1:
        raise ValueError("LGD must be in [0, 1]")
    return pd * lgd * ead


def economic_capital(ead: float, capital_ratio: float) -> float:
    if capital_ratio <= 0:
        raise ValueError("capital_ratio must be positive")
    return capital_ratio * ead


@dataclass(frozen=True)
class Loan:
    ead: float                 # exposure at default (loan amount)
    pd: float                  # 1-year probability of default
    lgd: float                 # loss given default
    spread: float              # net interest spread over funding (annual)
    capital_ratio: float = 0.08  # economic capital as a fraction of EAD
    fee_income: float = 0.0    # annual fee income (dollars)
    operating_cost: float = 0.0  # annual operating cost (dollars)
    risk_free_rate: float = 0.0  # return earned on held economic capital


def raroc(loan: Loan) -> dict:
    el = expected_loss(loan.ead, loan.pd, loan.lgd)
    ec = economic_capital(loan.ead, loan.capital_ratio)
    revenue = loan.spread * loan.ead + loan.fee_income
    capital_benefit = loan.risk_free_rate * ec
    net = revenue - el - loan.operating_cost + capital_benefit
    return {
        "revenue": round(revenue, 6),
        "expected_loss": round(el, 6),
        "operating_cost": round(loan.operating_cost, 6),
        "capital_benefit": round(capital_benefit, 6),
        "economic_capital": round(ec, 6),
        "net_income": round(net, 6),
        "raroc": round(net / ec, 8) if ec else float("inf"),
    }


def breakeven_spread(loan: Loan, target_raroc: float) -> float:
    """Minimum spread (over funding) to achieve ``target_raroc``.

    Solves RAROC == target for the spread, holding every other input fixed:

        spread = (target * EC + EL + opcost - fee_income - capital_benefit) / EAD
    """
    if loan.ead <= 0:
        raise ValueError("EAD must be positive")
    el = expected_loss(loan.ead, loan.pd, loan.lgd)
    ec = economic_capital(loan.ead, loan.capital_ratio)
    capital_benefit = loan.risk_free_rate * ec
    numer = (target_raroc * ec + el + loan.operating_cost
             - loan.fee_income - capital_benefit)
    return numer / loan.ead


def meets_hurdle(loan: Loan, hurdle: float) -> bool:
    return raroc(loan)["raroc"] >= hurdle
