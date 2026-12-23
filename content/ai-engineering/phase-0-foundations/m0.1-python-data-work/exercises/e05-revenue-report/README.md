# E05. Revenue per manager

**Scenario.** A wholesaler has a `sales` table (`branch`, `qty`, `price`) and a `branches` table (`branch`, `manager`). The owner wants total revenue per manager, largest first, and wants to know if any sales could not be matched to a manager.

**Task.** Implement `revenue_by_manager(sales, branches)` returning a DataFrame with columns `manager` and `revenue`, sorted by revenue descending, with a default integer index (0, 1, 2...).

- Revenue of a row is `qty * price`.
- Branch names must be matched after stripping whitespace and lowercasing on both sides.
- Sales whose branch has no manager are reported under the manager name `"UNASSIGNED"`, never dropped. The total revenue in the report must equal the total revenue of the input.
- If `branches` has the same branch twice, raise `ValueError` (a join on a duplicated key would inflate totals).

**What if** you used an inner join? Unmatched sales would vanish and the report would be quietly smaller than the till.
