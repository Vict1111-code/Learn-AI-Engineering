import asyncio

import pytest
from solution import IdempotentHandler


class Bank:
    def __init__(self, fail_times=0):
        self.charges = []
        self.fail_times = fail_times

    async def process(self, body):
        await asyncio.sleep(0.01)                      # the slow part
        if self.fail_times:
            self.fail_times -= 1
            raise ConnectionError("switch timeout")
        self.charges.append(body)
        return {"id": f"tx{len(self.charges)}", "amount": body["amount"]}


PAY = {"to": "ada", "amount": 5000}


def test_a_retry_after_success_is_not_charged_again():
    async def go():
        bank = Bank()
        h = IdempotentHandler(bank.process)
        a = await h.handle("k1", PAY)
        b = await h.handle("k1", dict(PAY))
        return bank, a, b
    bank, a, b = asyncio.run(go())
    assert a == b == {"id": "tx1", "amount": 5000}
    assert len(bank.charges) == 1


def test_a_retry_while_the_first_is_running():
    async def go():
        bank = Bank()
        h = IdempotentHandler(bank.process)
        results = await asyncio.gather(h.handle("k1", PAY), h.handle("k1", PAY), h.handle("k1", PAY))
        return bank, results
    bank, results = asyncio.run(go())
    assert len(bank.charges) == 1
    assert results[0] == results[1] == results[2]


def test_different_keys_and_no_key_are_separate_payments():
    async def go():
        bank = Bank()
        h = IdempotentHandler(bank.process)
        await asyncio.gather(h.handle("k1", PAY), h.handle("k2", PAY))
        await h.handle(None, PAY)
        await h.handle(None, PAY)
        return bank
    assert len(asyncio.run(go()).charges) == 4


def test_a_key_reused_for_another_request():
    async def go():
        h = IdempotentHandler(Bank().process)
        await h.handle("k1", PAY)
        await h.handle("k1", {"to": "ada", "amount": 50000})
    with pytest.raises(ValueError):
        asyncio.run(go())


def test_a_failure_reaches_every_waiter_and_is_forgotten():
    async def go():
        bank = Bank(fail_times=1)
        h = IdempotentHandler(bank.process)
        first = await asyncio.gather(h.handle("k1", PAY), h.handle("k1", PAY), return_exceptions=True)
        again = await h.handle("k1", PAY)
        return bank, first, again
    bank, first, again = asyncio.run(go())
    assert all(isinstance(r, ConnectionError) for r in first)
    assert again == {"id": "tx1", "amount": 5000}
    assert len(bank.charges) == 1
