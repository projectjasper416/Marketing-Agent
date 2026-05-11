import pytest

from db import postgres


class FakeConnection:
    def __init__(self):
        self.calls = []

    async def execute(self, query, *args):
        self.calls.append((query, args))
        return "SELECT 1"


@pytest.mark.asyncio
async def test_set_tenant_id_uses_transaction_local_setting():
    connection = FakeConnection()

    await postgres.set_tenant_id(connection, "tenant-123")

    assert connection.calls == [
        ("SELECT set_config('app.tenant_id', $1, true)", ("tenant-123",))
    ]


def test_get_pool_raises_before_startup():
    postgres._pool = None
    with pytest.raises(RuntimeError, match="Database pool has not been initialized"):
        postgres.get_pool()
