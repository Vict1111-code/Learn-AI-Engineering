# E08. The join that quietly added rows

**Scenario.** A data engineer at a mobile network in Lusaka joins 5,000 customers with a table of their tariff plans. The result has 5,400 rows. Nothing crashed, the model trained, and 400 customers were counted twice, because some of them had two rows in the plans table. Joins are where many data bugs are born: keys missing on one side, keys repeated on the other, and columns with the same name on both. Before you trust a joined table, you audit the join.

**Task.** Rows are dicts and `key` is the name of the column to join on. Plain Python. Keys, when sorted, are sorted by `str`.

- `join_audit(left, right, key)`: return a dict with
  - `left_rows`, `right_rows`: the number of rows on each side;
  - `matched_keys`: how many distinct keys appear on both sides;
  - `left_only`, `right_only`: sorted lists of the keys that appear on one side only;
  - `duplicate_right_keys`: sorted list of keys that appear more than once on the right;
  - `rows_after_inner`: the number of rows an inner join would give (each left row counts once per matching right row);
  - `rows_after_left`: the same for a left join, where a left row without a match still counts once.
- `safe_left_join(left, right, key, suffixes=("_left", "_right"))`: raise `ValueError` if the right side has a duplicate key, and name the keys in the message. Otherwise return one dict per left row, in order. A column that exists on both sides (other than the key) gets the suffixes; a column on one side only keeps its name. A left row without a match gets `None` in every right column. Do not change the inputs.

**Why this is a piece of the project.** Part C of the Support Ticket Label Audit adds data from other tables, and its checks must stop a broken batch. A left join that can never add rows is one of the checks that is easy to write and saves a week.

**What if** you only check that the join "worked"? 5,400 rows look like a successful join. Compare `rows_after_left` with `left_rows` every time: if they differ, a customer now has several rows, and every count, average and label in the training set is wrong for them.

**What if** the left side has keys that the right side does not? They are not an error by themselves, but `left_only` tells you how many customers will have empty columns. If it jumps from 2% last month to 30% today, the other table is probably late or broken.

*Adapted from the 01 Edu subject [Data wrangling with Pandas, exercise 2](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/09-Artificial-Intelligence/data-wrangling-with-pandas), rewritten for this course.*
