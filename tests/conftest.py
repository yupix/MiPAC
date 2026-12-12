import pytest
from fake_misskey import FakeMisskey


@pytest.fixture
async def misskey():
    """偽の Misskey サーバー。送ったリクエストが v13_api.json に合わなければ失敗にする"""
    server = FakeMisskey()
    await server.start()
    yield server
    await server.close()
    assert not server.errors, "\n".join(server.errors)
