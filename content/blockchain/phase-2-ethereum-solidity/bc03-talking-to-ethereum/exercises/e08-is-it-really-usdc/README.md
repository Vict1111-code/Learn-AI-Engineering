# E08. Is it really USDC?

**Scenario.** Anybody can write a token contract in an afternoon, call it "USDC", give it 6 decimals, and emit `Transfer` events that look exactly like Circle's. Wallets and explorers then show "25 USDC received". Scammers use this every day: they "pay" a shop with a worthless copy, or they send **zero** real USDC from an address that looks like a customer's, so that the shop's history shows a line that the staff may copy later (*address poisoning*, which you met in module 1). Ama's watcher must accept only the real thing, and tell her about the rest.

**Task.** The only proof of "real USDC" is the **contract address**, as published by Circle: on Ethereum mainnet (chain ID 1) `0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48`, and on the Sepolia test network (chain ID 11155111) `0x1c7D4B196Cb0C7B01d743Fbc6116a902379C7238`. Write two functions.

1. `official_usdc(chain_id)` returns the address in small letters, and raises a `ValueError` for any other network. *Never guess.*
2. `sort_logs(logs, chain_id, shop)` looks at `Transfer` logs (each with `address`, `topics` and `data`, as in exercise 3) and returns a dictionary with three lists, in the order of the logs:
   - `"paid"`: amounts (whole units) of real USDC sent **to** `shop`, above zero,
   - `"fake"`: addresses of the contracts of transfers to `shop` that are not real USDC, each one once,
   - `"dust"`: senders of real USDC transfers of **zero** to or from `shop`. These are warnings for a person, never payments.

   Logs that are not `Transfer` (another first topic), and transfers that have nothing to do with `shop`, are ignored.

**Hints.** Compare addresses in small letters, always. The receiver is the last 40 hex characters of the third topic. Keep "fake" free of duplicates while keeping the order: check `if c not in fake`.

**What if** the watcher checked the token's `symbol()` instead of its address? A copy answers `"USDC"` just as well. Names are free; addresses are not.

**What if** you trusted a list of "official" addresses from a random website? A changed character there sends the shop to a copy. Take the address from the issuer's own documentation, write it into your code once, and test it.

**This is a piece of the project.** The watcher asks the node only for logs of the official address, and checks the address again on every log it gets.
