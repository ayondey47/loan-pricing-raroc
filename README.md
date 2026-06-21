# loan-pricing-raroc

![tests](https://github.com/ayondey47/loan-pricing-raroc/actions/workflows/tests.yml/badge.svg)

Price a loan by **RAROC** — Risk-Adjusted Return On Capital — and solve for the
**break-even spread** that hits a target return. The framework banks use to
decide whether a loan earns enough to justify the economic capital it consumes.
Pure Python standard library, no dependencies.

## Formula

```
revenue          = spread · EAD + fee_income
expected_loss    = PD · LGD · EAD
economic_capital = capital_ratio · EAD
capital_benefit  = risk_free_rate · economic_capital

RAROC = (revenue − expected_loss − operating_cost + capital_benefit)
        / economic_capital
```

A loan is approved when its RAROC clears the bank's **hurdle rate** (cost of
equity). `breakeven_spread` inverts the formula to return the minimum spread
that achieves a target RAROC.

## Usage

```bash
python cli.py --ead 1000000 --pd 0.02 --lgd 0.45 --spread 0.025 \
    --hurdle 0.15 --target 0.15
```

```python
from raroc import Loan, raroc, breakeven_spread

loan = Loan(ead=1_000_000, pd=0.02, lgd=0.45, spread=0.025, capital_ratio=0.08)
raroc(loan)["raroc"]             # 0.20  (20%)
breakeven_spread(loan, 0.15)     # spread needed for a 15% RAROC
```

Worked example: a $1M loan at a 2.5% spread, 2% PD, 45% LGD, and 8% economic
capital earns $25k revenue, loses $9k expected, and holds $80k of capital —
RAROC = $16k / $80k = **20%**.

## Tests

```bash
python -m pytest -q
```

The break-even spread is verified by round-trip: pricing a loan at the returned
spread reproduces the target RAROC exactly.

## License

MIT © Ayon Dey
