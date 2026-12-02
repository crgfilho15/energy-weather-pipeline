import json

import pytest
from botocore.exceptions import ClientError

from src import storage


def client_error(code):
    return ClientError({"Error": {"Code": code, "Message": "x"}}, "HeadObject")


class FakeClient:
    def __init__(self, head_error=None):
        self.head_error = head_error
        self.puts = []

    def head_object(self, Bucket, Key):
        if self.head_error:
            raise self.head_error
        return {}

    def put_object(self, **kwargs):
        self.puts.append(kwargs)


def test_object_exists_true_when_head_succeeds():
    assert storage.object_exists(FakeClient(), "b", "k") is True


@pytest.mark.parametrize("code", ["404", "NoSuchKey", "NotFound"])
def test_object_exists_false_when_object_is_missing(code):
    assert storage.object_exists(FakeClient(client_error(code)), "b", "k") is False


def test_object_exists_does_not_hide_permission_errors():
    with pytest.raises(ClientError):
        storage.object_exists(FakeClient(client_error("403")), "b", "k")


def test_put_json_writes_utf8_json_with_content_type():
    client = FakeClient()
    storage.put_json(client, "bucket", "path/report.json", {"nome": "Garcia", "rows": 3})
    call = client.puts[0]
    assert call["Bucket"] == "bucket" and call["Key"] == "path/report.json"
    assert call["ContentType"] == "application/json"
    assert json.loads(call["Body"].decode("utf-8")) == {"nome": "Garcia", "rows": 3}
