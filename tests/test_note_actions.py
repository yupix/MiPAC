import inspect

import pytest
from fake_misskey import FakeMisskey, read_properties

from mipac.actions.note import ClientNoteActions, NoteActions
from mipac.models.poll import MiPoll

# 必須引数に渡す値
ARGS = {
    "note_id": "n1",
    "clip_id": "c1",
    "renote_id": "n1",
    "reply_id": "n1",
    "list_id": "l1",
    "query": "q",
    "tag": "t",
}


def public_methods(cls: type) -> list[str]:
    return [n for n, _ in inspect.getmembers(cls, inspect.isfunction) if not n.startswith("_")]


async def call(method, **extra):
    params = inspect.signature(method).parameters
    kwargs = {
        k: v for k, v in ARGS.items() if k in params and params[k].default is params[k].empty
    }
    kwargs.update(extra)
    if inspect.isasyncgenfunction(method):
        return await anext(method(**kwargs))
    return await method(**kwargs)


# 非推奨のメソッドやプロパティも意図して呼ぶため
@pytest.mark.filterwarnings("ignore:Call to deprecated:DeprecationWarning")
@pytest.mark.parametrize("full", [True, False], ids=["full", "required_only"])
@pytest.mark.parametrize("name", public_methods(NoteActions))
async def test_note_actions_match_api(misskey: FakeMisskey, name: str, full: bool):
    misskey.full = full
    method = getattr(misskey.client.api.note.action, name)
    extra = {"text": "hello"} if name in ("create", "send", "reply") else {}
    read_properties(await call(method, **extra))
    assert misskey.requests, f"{name} sent no request"


# 非推奨のメソッドやプロパティも意図して呼ぶため
@pytest.mark.filterwarnings("ignore:Call to deprecated:DeprecationWarning")
@pytest.mark.parametrize("name", public_methods(ClientNoteActions))
async def test_client_note_actions_match_api(misskey: FakeMisskey, name: str):
    method = getattr(misskey.client.api._create_client_note_manager("n1").action, name)
    extra = {"text": "hello"} if name == "reply" else {}
    read_properties(await call(method, **extra))
    assert misskey.requests, f"{name} sent no request"


async def test_create_sends_only_given_fields(misskey: FakeMisskey):
    await misskey.client.api.note.action.create(text="hello")
    assert misskey.bodies("/api/notes/create") == [{"text": "hello"}]


async def test_create_with_options(misskey: FakeMisskey):
    await misskey.client.api.note.action.create(
        text="hello",
        visibility="specified",
        visible_user_ids=["u1"],
        cw="cw",
        local_only=True,
        file_ids=["f1"],
        poll=MiPoll({"choices": ["a", "b"]}),
    )
    assert misskey.bodies("/api/notes/create") == [
        {
            "text": "hello",
            "visibility": "specified",
            "visibleUserIds": ["u1"],
            "cw": "cw",
            "localOnly": True,
            "fileIds": ["f1"],
            "poll": {"choices": ["a", "b"]},
        }
    ]


async def test_reply_sets_reply_id(misskey: FakeMisskey):
    await misskey.client.api.note.action.reply(reply_id="n1", text="hi")
    assert misskey.bodies("/api/notes/create") == [{"text": "hi", "replyId": "n1"}]


async def test_deprecated_method_warns(misskey: FakeMisskey):
    with pytest.deprecated_call():
        await misskey.client.api.note.action.send(text="hello")
