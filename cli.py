#!/usr/bin/env python3
"""Price a loan by RAROC and find the break-even spread for a target return.

Examples:
    python cli.py --ead 1000000 --pd 0.02 --lgd 0.45 --spread 0.025
    python cli.py --ead 1000000 --pd 0.02 --lgd 0.45 --spread 0.025 \
        --hurdle 0.15 --target 0.15 --json
"""
import argparse
import json

from raroc import Loan, raroc, breakeven_spread, meets_hurdle


def main(argv=None):
    p = argparse.ArgumentParser(description="RAROC loan pricing.")
    p.add_argument("--ead", type=float, required=True, help="exposure at default")
    p.add_argument("--pd", type=float, required=True, help="1-yr default probability")
    p.add_argument("--lgd", type=float, required=True, help="loss given default")
    p.add_argument("--spread", type=float, required=True, help="net spread (annual)")
    p.add_argument("--capital-ratio", type=float, default=0.08)
    p.add_argument("--fees", type=float, default=0.0, help="annual fee income")
    p.add_argument("--opcost", type=float, default=0.0, help="annual operating cost")
    p.add_argument("--rf", type=float, default=0.0, help="risk-free rate on capital")
    p.add_argument("--hurdle", type=float, default=None, help="approval hurdle RAROC")
    p.add_argument("--target", type=float, default=None,
                   help="target RAROC for break-even spread")
    p.add_argument("--json", action="store_true")
    args = p.parse_args(argv)

    loan = Loan(args.ead, args.pd, args.lgd, args.spread, args.capital_ratio,
                args.fees, args.opcost, args.rf)
    rep = raroc(loan)
    if args.hurdle is not None:
        rep["hurdle"] = args.hurdle
        rep["approved"] = meets_hurdle(loan, args.hurdle)
    if args.target is not None:
        rep["breakeven_spread"] = round(breakeven_spread(loan, args.target), 6)

    if args.json:
        print(json.dumps(rep, indent=2))
    else:
        print(f"revenue          : {rep['revenue']:,.2f}")
        print(f"expected loss    : {rep['expected_loss']:,.2f}")
        print(f"economic capital : {rep['economic_capital']:,.2f}")
        print(f"net income       : {rep['net_income']:,.2f}")
        print(f"RAROC            : {rep['raroc'] * 100:.2f}%")
        if "approved" in rep:
            print(f"hurdle {rep['hurdle'] * 100:.2f}%  ->  "
                  f"{'APPROVED' if rep['approved'] else 'DECLINED'}")
        if "breakeven_spread" in rep:
            print(f"break-even spread for {args.target * 100:.1f}% RAROC: "
                  f"{rep['breakeven_spread'] * 100:.3f}%")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
