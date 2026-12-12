"""v13_api.json に沿って応答する偽の Misskey サーバー"""

from typing import Any

from aiohttp import web
from aiohttp.test_utils import TestServer
from openapi import SPEC, response_sample, validate_request

from mipac.client import Client


class FakeMisskey:
    """受け取ったリクエストを定義と照合して記録し、定義から作ったレスポンスを返す

    full=False にすると、レスポンスは必須のプロパティだけになり null 許容の値は null になる。
    responses に path を入れると、そのエンドポイントだけ応答を差し替える。
    """

    def __init__(self) -> None:
        self.requests: list[tuple[str, dict[str, Any]]] = []
        self.errors: list[str] = []
        self.responses: dict[str, Any] = {}
        self.full = True
        app = web.Application()
        app.router.add_post("/api/{path:.*}", self._handle)
        self._server = TestServer(app)
        self.client: Client

    async def start(self) -> None:
        await self._server.start_server()
        url = f"http://{self._server.host}:{self._server.port}"
        self.client = Client(url, "secret", log_level=None)

    async def close(self) -> None:
        await self.client.close_session()
        await self._server.close()

    def bodies(self, path: str) -> list[dict[str, Any]]:
        """path に送られた body (認証用の i を除く)"""
        return [{k: v for k, v in b.items() if k != "i"} for p, b in self.requests if p == path]

    async def _handle(self, request: web.Request) -> web.Response:
        path = request.path
        body = await request.json() if request.can_read_body else {}
        self.requests.append((path, body))
        if path.removeprefix("/api") not in SPEC["paths"]:
            self.errors.append(f"{path}: not in v13_api.json")
            return web.json_response({"error": {"code": "NO_SUCH_ENDPOINT"}}, status=404)
        self.errors += validate_request(path, body)
        data = (
            self.responses[path]
            if path in self.responses
            else response_sample(path, full=self.full)
        )
        if data is None:
            return web.Response(status=204)
        return web.json_response(data)


def read_properties(obj: Any, depth: int = 3) -> None:
    """mipac のモデルの全プロパティを読み、入れ子のモデルもたどる"""
    if depth == 0:
        return
    items = obj if isinstance(obj, list) else [obj]
    for item in items:
        if not type(item).__module__.startswith("mipac.models"):
            continue
        for cls in type(item).__mro__:
            for name, attr in vars(cls).items():
                if isinstance(attr, property):
                    read_properties(getattr(item, name), depth - 1)
