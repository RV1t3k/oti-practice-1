import json
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[1]
TRINO_URL = "http://trino:8080/v1/statement"


def ReadJson(url, data=None, headers=None):
    request = Request(url, data=data, headers=headers or {})
    try:
        with urlopen(request, timeout=120) as response:
            return json.loads(response.read() or b"{}")
    except HTTPError as error:
        detail = error.read().decode("utf-8", errors="replace").strip()
        raise SystemExit(f"{request.host} HTTP {error.code}: {detail[:300]}") from None
    except URLError as error:
        raise SystemExit(f"{request.host}: {error.reason}") from None


def Execute(sql):
    headers = {"X-Trino-User": "student", "Content-Type": "text/plain"}
    page = ReadJson(TRINO_URL, sql.strip().rstrip(";").encode(), headers)
    rows = []
    while True:
        if "error" in page:
            raise SystemExit(f"Trino {page['id']}: {page['error']['message']}")
        rows.extend(page.get("data") or [])
        if "nextUri" not in page:
            return rows, page["stats"]["elapsedTimeMillis"]
        page = ReadJson(page["nextUri"], headers=headers)


def Scalar(sql):
    rows, _ = Execute(sql)
    return rows[0][0]


def ReadSql(name):
    return (ROOT / "sql" / name).read_text(encoding="utf-8").strip()


def RunScript(name, **parameters):
    rows = []
    for sql in ReadSql(name).format(**parameters).split(";"):
        if sql.strip():
            rows, _ = Execute(sql)
    return rows
