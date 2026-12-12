# SAP SD · Order migration reconciliation

Compare two synthetic order-to-cash extracts at the sales document and item level. The Python loader preserves leading zeros and converts USD and EUR amounts to integer cents. [SQLite](reconcile.sql) joins both directions to detect records dropped or introduced during migration.

## Run

Use Python 3.11+ with the standard library. No SAP connection is needed.

```sh
python reconcile.py
python -m unittest -v
python reconcile.py --source source.csv --target target.csv > reconciliation.csv
```

The six distinct keys yield two matches, a nine-cent difference, a currency change, a missing item and an extra item. The CSV can be imported into Power BI. Set order and item columns to text. Compare amounts only when the two currencies agree.

Use `--strict` to exit with status 1 on mismatches. Malformed amounts, duplicate keys and unsupported currencies produce status 2. Input columns must match [source.csv](source.csv) in order.
