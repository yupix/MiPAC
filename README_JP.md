# MiPAC

<a href="https://discord.gg/CcT997U"><img src="https://img.shields.io/discord/530299114387406860?style=flat-square&color=5865f2&logo=discord&logoColor=ffffff&label=discord" alt="Discord server invite" /></a>
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
<a href="https://www.codacy.com/gh/yupix/MiPAC/dashboard?utm_source=github.com&amp;utm_medium=referral&amp;utm_content=yupix/MiPAC&amp;utm_campaign=Badge_Grade"><img src="https://app.codacy.com/project/badge/Grade/c9bf85f195f94ab58bc72ad018a2be9f"/></a>
<a href="https://app.fossa.com/projects/git%2Bgithub.com%2Fyupix%2FMiPAC?
ref=badge_shield" alt="FOSSA Status">
<a><img src="https://img.shields.io/pypi/dm/MiPAC?label=PyPI"></a>
<img src="https://app.fossa.com/api/projects/
git%2Bgithub.com%2Fyupix%2FMiPAC.svg?type=shield"/></a>

![Alt](https://repobeats.axiom.co/api/embed/b7734178610a63a16de4b789aa9b43d22686e390.svg "Repobeats analytics image")

## 概要

MiPA の Core となるライブラリです。

MiPAC は [Misskey](https://github.com/misskey-dev/misskey) の非同期 API ラッパーです。
最新の Misskey の API に追従しています。

## サポート状況

サポート状況は [こちら](./compiler/datas/support_status.md) からご覧いただけます。MiPAC が現在対象としている Misskey のバージョンもここに記載しています。もし使いたいエンドポイントがサポートされていない場合は Issue を作成することで優先的にサポートを行える可能性があります。

## 使い方

Python 3.12 以降が必要です。

```
pip install mipac
```

```python
import asyncio

from mipac.client import Client


async def main():
    async with Client("https://misskey.example", "your token here") as client:
        note = await client.api.note.action.create(text="Hello World")
        print(note.user.username, note.text)


if __name__ == "__main__":
    asyncio.run(main())
```

### 注意事項

### 一部サーバー(インスタンス)のバージョンによっては正常に動作しない可能性があります

MiPAC は [サポート状況](./compiler/datas/support_status.md) に記載した Misskey のバージョンの API に追従しています。それより古いバージョンのサーバーやフォークでは正常に動作しない可能性があります。動作しないエンドポイントを見つけた場合は、使用しているサーバーのバージョンとエンドポイント名を Issue に送信してください。

### モデルを自分でインスタンス化することは想定されていません

MiPAC のモデルでは多くの場合、キーワード引数に `client`を受け取り、それを用いて`api` プロパティを生成します。しかし、サポート途中の機能なのではそこが省かれ、リリース後にモデルのインスタンス化に必要な引数として `client` が追加されることがあります。また、他にもモデルの更新のために引数が変更される可能性があります。そのため、引数の変更に関することを CHANGELOG 等で通知することはありません。

## LICENSE

MiPAC is provided with [MIT LICENSE](./LICENSE).

[![FOSSA Status](https://app.fossa.com/api/projects/git%2Bgithub.com%2Fyupix%2FMiPAC.svg?type=large)](https://app.fossa.com/projects/git%2Bgithub.com%2Fyupix%2FMiPAC?ref=badge_large)

<p align="center">
    <a href="https://mipac.akarinext.org/ja/">Documentation</a>
    *
    <a href="https://discord.gg/CcT997U">Discord Server</a>
</p>
