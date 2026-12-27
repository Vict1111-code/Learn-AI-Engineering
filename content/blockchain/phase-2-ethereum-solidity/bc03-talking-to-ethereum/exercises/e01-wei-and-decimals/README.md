# E01. Wei, gwei and decimals

**Scenario.** Ama sells clothes online in Accra and accepts USDC and Ether. Her first payment page showed "0.30000000000000004 ETH" to one customer and "25000000" USDC to another. Neither of them paid. Ethereum never stores "0.3" or "25". It stores whole numbers of the smallest unit, and every token chooses how many decimals a person should see. Ether has 18 (its smallest unit is called **wei**), USDC has 6, and a **gwei** is 10⁹ wei, the unit people use for gas prices.

**Task.** Write three functions. Never use `float`.

1. `to_units(text, decimals)` turns an amount that a person typed, such as `"25"`, `"0.3"` or `"1,250.50"`, into whole units: `"25"` with 6 decimals is `25000000`. Commas between thousands are allowed and ignored. Raise a `ValueError` for anything that is not a plain positive number, and for more digits after the point than the token has: `"0.0000001"` cannot be paid in USDC.
2. `show(units, decimals)` does the opposite, for a screen: `25500000` with 6 decimals is `"25.5"`, `25000000` is `"25"`, and `1` with 18 decimals is `"0.000000000000000001"`. No trailing zeros, no trailing point.
3. `gwei(wei)` shows a gas price in gwei, with at most 9 decimals: `30_000_000_000` wei is `"30"`, and `1_500_000_000` is `"1.5"`.

**Hints.** `divmod(units, 10**decimals)` gives the whole part and the rest. `str(rest).zfill(decimals)` keeps the leading zeros of the rest, which is the part that people forget. For `to_units`, split at the point: the whole part and the fraction are digits only, and the fraction is padded with zeros on the right.

**What if** your page used `float`? `0.1 + 0.2` is `0.30000000000000004`. With 18 decimals, a float cannot even hold most amounts exactly: `float(10**18 + 1)` is `10**18`. *In a payment system, a lost wei is not much; a wrong digit in the 6th place is a lost dollar per payment.*

**What if** you assumed 18 decimals for every token? Then a payment of 25 USDC looks like 0.000000000025, and every order stays "unpaid". The project asks the token itself how many decimals it has.

**This is a piece of the project.** The payment watcher turns each order's amount into units with `to_units`, and shows sums with `show`.
