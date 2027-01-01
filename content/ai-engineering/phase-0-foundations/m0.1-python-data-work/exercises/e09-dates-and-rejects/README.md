# E09. Dates you can trust, and the rows you could not read

**Scenario.** The market's sales file comes from phone notes, so the `date` column is a mix: `05/03/2026`, ` 17/03/2026 ` with spaces, `2026-03-09` typed by a nephew, `31/02/2026` (there is no 31 February), and empty cells. The owner's rule is firm: a row whose date cannot be read is **never** silently dropped. It goes into a separate table with a reason, so somebody can fix it.

**Task.** In `solution.py` write `split_by_date(df, column="date") -> tuple[pd.DataFrame, pd.DataFrame]`.

- Strip spaces around each value, then read it with the fixed format `"%d/%m/%Y"` only (day, month, four-digit year). Any other format is a bad date, even if it looks like a date to a person.
- `good` holds the rows whose date was read, with that column turned into real dates (`datetime64`). Every other column is unchanged.
- `rejected` holds the other rows, exactly as they came in, plus one new column `reason`: `"missing date"` when the value is empty, only spaces or missing (`None`/`NaN`), and `"bad date: <value>"` otherwise, where `<value>` is the stripped text.
- Both tables keep the **original index labels**, so a rejected row can be found in the raw file.
- Every input row is in exactly one of the two tables. The input DataFrame is not changed.
- A DataFrame without the column raises `KeyError`.

**Why this is a piece of the project.** This is step 1 of the sales cleaner, and the `dates_rejected` count in `report.json` is `len(rejected)`. The test that the report adds up (`rows_in == rows_out + duplicates_removed + dates_rejected`) only passes if no row is lost here.

**What if** you let pandas guess the format? `05/03/2026` can be read as 5 March or as 3 May, and pandas may decide differently from one file to the next. An explicit format turns a silent wrong answer into a visible rejected row.

**What if** the nephew's `2026-03-09` dates are many? Then the owner may decide to accept a second format. That is a decision for `DECISIONS.md`, with a test, not a quiet change to the parser.
