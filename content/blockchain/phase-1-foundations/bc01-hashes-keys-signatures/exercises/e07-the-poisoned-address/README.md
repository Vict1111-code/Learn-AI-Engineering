# E07. The poisoned address

**Scenario.** Every Friday, Ngozi pays her supplier. She opens her wallet, takes the address from last week's payment, and sends. This Friday, there is one more line in her history: a payment of 0.00, to an address that begins and ends like the supplier's. A thief has put it there and is waiting for her to copy the wrong line. This trick is called **address poisoning**, and a single theft of this kind at the beginning of 2026 was worth 24 million dollars.

**Task.** Ethereum addresses can carry a small check in their capital letters (EIP-55). Write three functions:

1. `with_check(address)` returns the address with the right capital letters. Take the 40 hex characters in small letters, without `0x`. Calculate `keccak256` of this **text** (as ASCII bytes). Then look at each character of the address and the hex digit of the hash at the same place: if the digit is **8 or more**, the character becomes a capital letter. Digits stay as they are. Put `0x` in front.
2. `judge(address)` returns one of four answers:
   - `"not an address"`: it is not `0x` and then exactly 40 hex characters,
   - `"no check"`: all letters are small, or all are capital, so nobody can say if there is a typing mistake,
   - `"typing mistake"`: the capital letters are mixed, and wrong,
   - `"fits"`: they are mixed, and right.
3. `poisoned(contacts, history)`: `contacts` is a dictionary from names to addresses, and `history` is a list of addresses. Return a list of tuples `(address, name)`, in the order of the history, for every address whose first four and last four characters after `0x` are the same as a contact's, but which is a different address.

`keccak256` is finished for you. It is at the end of the file.

**Hints.** `keccak256(text.encode()).hex()` gives 64 hex digits. You need only the first 40, and `zip` stops by itself. `int(digit, 16) >= 8` is the question. Compare addresses in small letters.

**What if** the poisoned address has perfect capital letters? It does. The thief can calculate them as well as you. *The check finds tired fingers, and not bad people.* This is why the third function exists, and why the best protection is a saved contact list.

**This is a piece of the project,** and of module 3, where your payment checker must not fall for this. In both, you compare the whole value, never the ends.
