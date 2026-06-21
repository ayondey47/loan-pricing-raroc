import pytest

from raroc import (
    Loan, expected_loss, economic_capital, raroc, breakeven_spread, meets_hurdle,
)


def test_expected_loss():
    assert expected_loss(1_000_000, 0.02, 0.45) == pytest.approx(9_000)


def test_economic_capital():
    assert economic_capital(1_000_000, 0.08) == pytest.approx(80_000)


def test_raroc_basic():
    loan = Loan(ead=1_000_000, pd=0.02, lgd=0.45, spread=0.025,
                capital_ratio=0.08)
    rep = raroc(loan)
    # revenue 25,000; EL 9,000; EC 80,000; net 16,000; RAROC 16,000/80,000 = 0.20
    assert rep["revenue"] == pytest.approx(25_000)
    assert rep["expected_loss"] == pytest.approx(9_000)
    assert rep["economic_capital"] == pytest.approx(80_000)
    assert rep["net_income"] == pytest.approx(16_000)
    assert rep["raroc"] == pytest.approx(0.20)


def test_fees_increase_raroc():
    base = Loan(1_000_000, 0.02, 0.45, 0.025)
    withfee = Loan(1_000_000, 0.02, 0.45, 0.025, fee_income=5_000)
    assert raroc(withfee)["raroc"] > raroc(base)["raroc"]


def test_operating_cost_reduces_raroc():
    base = Loan(1_000_000, 0.02, 0.45, 0.025)
    withcost = Loan(1_000_000, 0.02, 0.45, 0.025, operating_cost=4_000)
    assert raroc(withcost)["raroc"] < raroc(base)["raroc"]


def test_capital_benefit_adds_return():
    base = Loan(1_000_000, 0.02, 0.45, 0.025)
    withrf = Loan(1_000_000, 0.02, 0.45, 0.025, risk_free_rate=0.03)
    # capital benefit = 0.03 * 80,000 = 2,400 added to net income
    assert raroc(withrf)["net_income"] == pytest.approx(
        raroc(base)["net_income"] + 2_400)


def test_higher_pd_lowers_raroc():
    low = Loan(1_000_000, 0.01, 0.45, 0.025)
    high = Loan(1_000_000, 0.05, 0.45, 0.025)
    assert raroc(high)["raroc"] < raroc(low)["raroc"]


def test_breakeven_spread_round_trips():
    loan = Loan(1_000_000, 0.02, 0.45, 0.0)
    target = 0.15
    be = breakeven_spread(loan, target)
    priced = Loan(loan.ead, loan.pd, loan.lgd, be, loan.capital_ratio)
    assert raroc(priced)["raroc"] == pytest.approx(target, abs=1e-9)


def test_breakeven_with_fees_and_costs():
    loan = Loan(1_000_000, 0.03, 0.5, 0.0, capital_ratio=0.1,
                fee_income=3_000, operating_cost=2_000, risk_free_rate=0.02)
    target = 0.18
    be = breakeven_spread(loan, target)
    priced = Loan(loan.ead, loan.pd, loan.lgd, be, loan.capital_ratio,
                  loan.fee_income, loan.operating_cost, loan.risk_free_rate)
    assert raroc(priced)["raroc"] == pytest.approx(target, abs=1e-9)


def test_meets_hurdle():
    loan = Loan(1_000_000, 0.02, 0.45, 0.025)  # RAROC 0.20
    assert meets_hurdle(loan, 0.15)
    assert not meets_hurdle(loan, 0.25)


def test_input_validation():
    with pytest.raises(ValueError):
        expected_loss(1000, 1.5, 0.4)
    with pytest.raises(ValueError):
        expected_loss(1000, 0.1, -0.1)
    with pytest.raises(ValueError):
        economic_capital(1000, 0.0)
