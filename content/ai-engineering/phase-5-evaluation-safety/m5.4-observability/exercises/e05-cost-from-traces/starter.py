def span_cost(span, prices):
    """US dollars for one model span; 0.0 for any other span."""
    raise NotImplementedError


def trace_costs(spans, prices):
    """A dict from trace id to its total cost, rounded to 6 places."""
    raise NotImplementedError


def cost_by(spans, prices, key):
    """Per value of the root span's attribute `key`: requests, total and per_request."""
    raise NotImplementedError


def top_traces(spans, prices, n=3):
    """The n most expensive traces as (trace_id, cost)."""
    raise NotImplementedError
