# E03. Never wait forever
**Scenario.** Your checkout page asks a recommendation service for suggestions. If it takes more than 2 seconds you would rather show the page without suggestions than make the customer wait.

**Task.** Implement `async def with_timeout(fn, seconds, default=None)`: run `await fn()`; if it does not finish within `seconds`, cancel it and return `default`. Errors raised by `fn` itself (other than a timeout) must still propagate.

**What if** you swallowed all exceptions? A bug in the recommender would look like a slow service and nobody would fix it.
