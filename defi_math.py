#!/usr/bin/env python3
"""DeFi liquidity math helpers — pure calculations, no network, no keys.

Implements the classic constant-product AMM (x * y = k) formulas used by
Uniswap v2-style pools:
  * swap output amount (with pool fee)
  * price impact / slippage estimate
  * impermanent loss versus simply holding

Everything here is offline arithmetic on numbers you provide. It never
connects to a chain, never asks for a private key, and cannot move funds.
"""

from __future__ import annotations

import argparse
import math


def swap_out(reserve_in: float, reserve_out: float, amount_in: float,
             fee_bps: int = 30) -> float:
    """Output amount for a constant-product swap.

    fee_bps: pool fee in basis points (30 = 0.30%, the Uniswap v2 default).
    """
    if reserve_in <= 0 or reserve_out <= 0:
        raise ValueError("reserves must be positive")
    if amount_in <= 0:
        raise ValueError("amount_in must be positive")
    if not 0 <= fee_bps < 10_000:
        raise ValueError("fee_bps must be between 0 and 9999")
    amount_in_after_fee = amount_in * (10_000 - fee_bps) / 10_000
    return (reserve_out * amount_in_after_fee) / (reserve_in + amount_in_after_fee)


def price_impact_pct(reserve_in: float, reserve_out: float,
                     amount_in: float, fee_bps: int = 30) -> float:
    """Price impact (%) versus the pool's spot price, fee excluded."""
    spot = reserve_out / reserve_in
    out = swap_out(reserve_in, reserve_out, amount_in, fee_bps=0)
    effective = out / amount_in
    return (1 - effective / spot) * 100


def impermanent_loss_pct(price_ratio: float) -> float:
    """Impermanent loss (%) when the price moves by `price_ratio` (new/old).

    Returns a negative number (a loss versus holding), e.g. a 2x price move
    gives about -5.72%.
    """
    if price_ratio <= 0:
        raise ValueError("price_ratio must be positive")
    return (2 * math.sqrt(price_ratio) / (1 + price_ratio) - 1) * 100


def self_test() -> None:
    # Equal reserves, tiny trade: output is just under the input (fee + impact).
    out = swap_out(1000, 1000, 10)
    assert 9.8 < out < 10, out
    # Bigger trade relative to the pool = more price impact.
    assert price_impact_pct(1000, 1000, 100) > price_impact_pct(1000, 1000, 1)
    # No price change = no impermanent loss; symmetric for up/down moves.
    assert abs(impermanent_loss_pct(1.0)) < 1e-9
    assert abs(impermanent_loss_pct(2.0) - impermanent_loss_pct(0.5)) < 1e-9
    assert abs(impermanent_loss_pct(2.0) - (-5.719)) < 0.01
    print("self-test OK")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true",
                        help="run the built-in sanity checks and exit")
    parser.add_argument("--reserve-in", type=float, default=1000.0)
    parser.add_argument("--reserve-out", type=float, default=1000.0)
    parser.add_argument("--amount-in", type=float, default=10.0)
    parser.add_argument("--fee-bps", type=int, default=30)
    parser.add_argument("--price-ratio", type=float, default=2.0,
                        help="price move (new/old) for impermanent loss")
    args = parser.parse_args()

    if args.self_test:
        self_test()
        return

    out = swap_out(args.reserve_in, args.reserve_out, args.amount_in, args.fee_bps)
    impact = price_impact_pct(args.reserve_in, args.reserve_out, args.amount_in)
    il = impermanent_loss_pct(args.price_ratio)
    print(f"swap output        : {out:.6f}")
    print(f"price impact       : {impact:.4f}% (fee excluded)")
    print(f"impermanent loss   : {il:.4f}% at price ratio {args.price_ratio}x")


if __name__ == "__main__":
    main()
