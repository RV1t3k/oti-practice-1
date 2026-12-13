from math import isclose
from statistics import median

from client import ROOT, Execute, ReadSql, RunScript, Scalar


BRONZE = ("bronze.customer", "bronze.orders", "bronze.lineitem", "bronze.nation")
TABLES = (*BRONZE, "silver.customers", "silver.returned_items", "gold.returned_customers")
CUSTOMERS = "lakehouse.silver.customers"


def FileSizes(table):
    schema, name = table.split(".")
    rows, _ = Execute(
        f'SELECT file_path, file_size_in_bytes FROM lakehouse.{schema}."{name}$files" '
        "WHERE content = 0"
    )
    return dict(rows)


def SizeMB(table):
    return sum(FileSizes(table).values()) / 1_000_000


def CheckResult(rows, reference):
    if len(rows) != 20 or len(reference) != 20:
        raise SystemExit("Q10: ожидается 20 строк")
    for row, expected in zip(sorted(rows), sorted(reference)):
        if (row[:2] != expected[:2] or row[3:] != expected[3:]
                or not isclose(row[2], expected[2], rel_tol=1e-10)):
            raise SystemExit(f"Q10: расхождение для клиента {expected[0]}")


def Measure(codec, query, reference):
    print(f"Bronze: {codec}")
    RunScript("01-bronze.sql", codec=codec)
    size = sum(SizeMB(table) for table in BRONZE)
    rows, _ = Execute(query)
    CheckResult(rows, reference)
    times = [Execute(query)[1] for _ in range(5)]
    return median(times), size


def ChangeSchema():
    files = FileSizes("silver.customers")
    rows = RunScript("04-schema-evolution.sql")
    count, filled = rows[0]
    if filled or files != FileSizes("silver.customers"):
        raise SystemExit("Silver: изменились данные")
    return count


def SnapshotId():
    return Scalar(
        """SELECT snapshot_id FROM lakehouse.silver."customers$refs" WHERE name = 'main'"""
    )


def RestoreCustomer(count):
    snapshot = SnapshotId()
    key = Scalar(f"SELECT min(custkey) FROM {CUSTOMERS}")
    query = f"SELECT count(*) FROM {CUSTOMERS}"
    Execute(f"DELETE FROM {CUSTOMERS} WHERE custkey = {key}")
    try:
        remaining = Scalar(query)
        previous = Scalar(f"{query} FOR VERSION AS OF {snapshot}")
    finally:
        Execute(f"ALTER TABLE {CUSTOMERS} EXECUTE rollback_to_snapshot({snapshot})")

    restored = Scalar(query)
    if (remaining != count - 1 or previous != count or restored != count
            or SnapshotId() != snapshot):
        raise SystemExit("Silver: ошибка восстановления")
    return snapshot, key, count, remaining, restored


def SaveSummary(results, recovery):
    snapshot, key, count, remaining, restored = recovery
    lines = [f"{'Таблица':<26} {'Строк':>9} {'МБ':>11}"]
    for table in TABLES:
        rows = Scalar(f"SELECT count(*) FROM lakehouse.{table}")
        lines.append(f"{table:<26} {rows:>9} {SizeMB(table):>11.4f}")

    lines.append("")
    for codec, (time, size) in results.items():
        lines.append(f"{codec}: Q10 {time} мс, Bronze {size:.4f} МБ")
    lines.extend([
        "Gold: 20 строк совпали с Q10",
        f"Silver: customer_note IS NULL для {count} строк, файлы не изменились",
        f"Снимок {snapshot}, клиент {key}: {count} -> {remaining} -> {restored} строк",
    ])
    folder = ROOT / "evidence"
    folder.mkdir(exist_ok=True)
    (folder / "summary.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


def Main():
    query = ReadSql("q10.sql")
    reference, _ = Execute(query)
    bronze_query = query.replace("tpch.sf1.", "lakehouse.bronze.")
    results = {codec: Measure(codec, bronze_query, reference) for codec in ("GZIP", "ZSTD")}

    print("Silver: схема и снимок")
    RunScript("02-silver.sql")
    recovery = RestoreCustomer(ChangeSchema())

    print("Gold: сверка с Q10")
    RunScript("03-gold.sql")
    rows, _ = Execute("SELECT * FROM lakehouse.gold.returned_customers")
    CheckResult(rows, reference)

    SaveSummary(results, recovery)


if __name__ == "__main__":
    Main()
