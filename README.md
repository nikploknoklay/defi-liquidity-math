# defi-liquidity-math

Small, dependency-free Python helpers for the math behind constant-product
AMM liquidity pools (the `x * y = k` model used by Uniswap v2-style DEXes).

Everything runs offline on numbers you type in: no network calls, no wallet,
no private keys, and nothing that can move funds. It is a learning and
estimation tool, not financial advice.

## What it calculates

- **Swap output** — how much you receive for a given input, pool fee included.
- **Price impact** — how much worse than the spot price a trade gets as its
  size grows relative to the pool.
- **Impermanent loss** — how much a liquidity position underperforms simply
  holding, for a given price move.

## Usage

Requires Python 3.9+ (standard library only).

```bash
# Sanity checks
python3 defi_math.py --self-test

# Example: pool reserves 1000 / 1000, swap 10 in, 0.30% fee,
# impermanent loss if the price doubles
python3 defi_math.py --reserve-in 1000 --reserve-out 1000 \
    --amount-in 10 --fee-bps 30 --price-ratio 2
```

Example output:

```text
swap output        : 9.871580
price impact       : 0.9901% (fee excluded)
impermanent loss   : -5.7191% at price ratio 2.0x
```

## Formulas

- Swap output: `out = reserve_out * in_after_fee / (reserve_in + in_after_fee)`,
  where `in_after_fee = amount_in * (1 - fee)`.
- Impermanent loss: `2 * sqrt(r) / (1 + r) - 1`, where `r` is the price
  ratio (new price / old price). A 2x move costs about 5.72% versus holding;
  the loss is symmetric for a halving.

## Safety

This code never connects to a blockchain and never asks for keys or seed
phrases. Real pool outcomes also depend on fees earned, gas, MEV, and token
risks — always verify numbers against the actual pool before acting.

## License

MIT
