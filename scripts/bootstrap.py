import json

from client import ReadJson


BASE_URL = "http://lakekeeper:8181/management/v1"
PROJECT_ID = "00000000-0000-0000-0000-000000000000"
WAREHOUSE = "practice1"


def Post(path, data):
    headers = {"Content-Type": "application/json"}
    ReadJson(BASE_URL + path, json.dumps(data).encode(), headers)


def Main():
    if not ReadJson(BASE_URL + "/info")["bootstrapped"]:
        Post("/bootstrap", {"accept-terms-of-use": True})

    warehouses = ReadJson(f"{BASE_URL}/warehouse?project-id={PROJECT_ID}")["warehouses"]
    if any(item["name"] == WAREHOUSE for item in warehouses):
        return

    Post("/warehouse", {
        "warehouse-name": WAREHOUSE,
        "project-id": PROJECT_ID,
        "storage-profile": {
            "type": "s3",
            "bucket": "warehouse",
            "region": "us-east-1",
            "endpoint": "http://minio:9000",
            "path-style-access": True,
            "flavor": "s3-compat",
            "sts-enabled": False,
            "remote-signing-enabled": False,
        },
        "storage-credential": {
            "type": "s3",
            "credential-type": "access-key",
            "aws-access-key-id": "minioadmin",
            "aws-secret-access-key": "local_demo_only",
        },
    })


if __name__ == "__main__":
    Main()
