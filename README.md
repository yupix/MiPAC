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

## Overview

[日本語の README もあります](./README_JP.md)

This library is the Core of MiPA.

MiPAC is an asynchronous API wrapper for [Misskey](https://github.com/misskey-dev/misskey).
It follows the API of the latest Misskey release.

## Support Status

Support status can be found [here](./compiler/datas/support_status.md), which also shows the Misskey version MiPAC currently targets. If the endpoint you want to use is not supported, you may create an Issue to get priority support.

## Usage

MiPAC requires Python 3.12 or later.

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

### Notes

### Some server (instance) versions may not work properly

MiPAC follows the API of the Misskey version listed in the [support status](./compiler/datas/support_status.md). Servers running older versions or forks may not work properly. If you find an endpoint that does not work, please send an Issue with the version of the server you are using and the name of the endpoint.

### It is not expected that you will instantiate the model yourself

MiPAC models often take `client` as a keyword argument and use it to generate the `api` property. However, since it is a feature in the middle of support, that part may be omitted, and `client` may be added as a necessary argument to instantiate the model after release. Also, other arguments may be changed to update the model. Therefore, we will not notify you about changes in arguments via CHANGELOG or other means.

## LICENSE

MiPAC is provided with [MIT LICENSE](./LICENSE).

[![FOSSA Status](https://app.fossa.com/api/projects/git%2Bgithub.com%2Fyupix%2FMiPAC.svg?type=large)](https://app.fossa.com/projects/git%2Bgithub.com%2Fyupix%2FMiPAC?ref=badge_large)

<p align="center">
    <a href="https://mipac.akarinext.org/">Documentation</a>
    *
    <a href="https://discord.gg/CcT997U">Discord Server</a>
</p>
