# E07. Final or not?

**Scenario.** Since September 2022 (*the Merge*), Ethereum chooses blocks by **proof of stake**: every 12 seconds there is a *slot*, and one validator may propose a block. 32 slots make an *epoch* (6.4 minutes). Validators vote, and when two thirds of all staked Ether agree on an epoch's checkpoint, and then on the next one, the older one becomes **finalized**: undoing it would destroy at least a third of all staked Ether, many billions of dollars. So a node offers three block tags: `latest` (the newest block, which may still change), `safe` (very unlikely to change), and `finalized` (changed only by a catastrophe). Ama wants her shop to say *ship*, *wait* or *gone*, and roughly how long *wait* is.

**Task.** `chain` is a dictionary: `{"latest": 26401200, "safe": 26401168, "finalized": 26401136, "hashes": {26400300: "0xab…", …}}`, where `hashes` holds the hash that the node's own chain has at a block number. Write three functions.

1. `status(number, block_hash, chain)` for a payment seen in block `number` with `block_hash`. Return `"gone"` if the chain does not have this hash at this number (also when it has no hash there at all), else `"final"` if `number <= finalized`, `"safe"` if `number <= safe`, `"latest"` if `number <= latest`, and `"ahead"` if the node is behind the block (it heard about a block that it does not have yet).
2. `seconds_to_final(number, chain)`: 0 if final. Otherwise the finalized block moves forward one epoch (32 blocks) at a time, every 384 seconds. Return `384 ×` the number of epoch steps until `finalized >= number`.
3. `take_back(credited, chain)`: `credited` is a list of `(order, number, block_hash)` that the shop treated as paid. Return the sorted list of orders whose block is now `"gone"`.

**Hints.** `-(-a // b)` divides and rounds up, without floats. Compare hashes in small letters.

**What if** the shop ships on `latest`? Most of the time, nothing happens. But blocks at the tip can be replaced (a validator misses a slot, two proposals race), and a payment in a replaced block may never come back. *Shipping on `latest` is betting the goods on the next minute.*

**What if** the finalized block stops moving? This happened on Ethereum's main network in May 2023, twice: for about 25 minutes on the 11th and about an hour on the 12th, when a bug in some clients kept them from processing votes. Blocks still came, but nothing became final. A shop that ships only on `finalized` simply waited; a shop that treated "no finality" as an error would have stopped. Your runbook says what to do.

**This is a piece of the project.** The watcher's `ship` and `wait` are `final` and `safe`/`latest`, and a payment whose block is `gone` counts as nothing.
