"""テスト用に v13_api.json (Misskey の OpenAPI 定義) を扱うヘルパー"""

import json
from pathlib import Path
from typing import Any

SPEC: dict[str, Any] = json.loads(
    (Path(__file__).parent.parent / "compiler/datas/v13_api.json").read_text(encoding="utf-8")
)
SCHEMAS: dict[str, Any] = SPEC["components"]["schemas"]
DATETIME = "2024-01-01T00:00:00.000Z"


def _resolve(schema: dict[str, Any]) -> tuple[dict[str, Any], str | None]:
    ref = schema.get("$ref")
    if ref is None:
        return schema, None
    name = ref.rsplit("/", 1)[1]
    return SCHEMAS[name], name


def _types(schema: dict[str, Any]) -> list[str]:
    t = schema.get("type", [])
    return t if isinstance(t, list) else [t]


def _is_nullable(schema: dict[str, Any]) -> bool:
    if "null" in _types(schema) or schema.get("nullable"):
        return True
    return any(_is_nullable(s) for s in schema.get("oneOf", []) + schema.get("anyOf", []))


def sample(schema: dict[str, Any], *, full: bool = True, _refs: tuple[str, ...] = ()) -> Any:
    """スキーマから値を作る

    full=True なら任意のプロパティも埋める。
    False なら必須のプロパティだけを持ち、null 許容の値は null にする。
    自己参照 (Note.reply など) は 2 回目の出現で null にする。
    """
    schema, name = _resolve(schema)
    if name is not None:
        if _refs.count(name) >= 1 and _is_nullable(schema):
            return None
        _refs = (*_refs, name)
    if not full and _is_nullable(schema):
        return None
    if "allOf" in schema:
        merged: dict[str, Any] = {}
        for s in schema["allOf"]:
            value = sample(s, full=full, _refs=_refs)
            if isinstance(value, dict):
                merged.update(value)
        return merged
    for key in ("oneOf", "anyOf"):
        if key in schema:
            options = [s for s in schema[key] if _types(s) != ["null"]]
            # 自己参照の選択肢は null で打ち切る
            for s in options:
                _, ref_name = _resolve(s)
                if ref_name in _refs and _is_nullable(schema):
                    return None
            return sample(options[0], full=full, _refs=_refs) if options else None
    if "enum" in schema:
        return next(v for v in schema["enum"] if v is not None)
    types = [t for t in _types(schema) if t != "null"]
    t = types[0] if types else "object"
    if t == "object":
        props = schema.get("properties", {})
        required = schema.get("required", [])
        obj = {
            k: sample(v, full=full, _refs=_refs) for k, v in props.items() if full or k in required
        }
        if not props and "additionalProperties" in schema and full:
            additional = schema["additionalProperties"]
            if isinstance(additional, dict):
                obj["key"] = sample(additional, full=full, _refs=_refs)
        return obj
    if t == "array":
        return [sample(schema.get("items", {}), full=full, _refs=_refs)]
    if t == "string":
        if schema.get("format") == "date-time":
            return DATETIME
        return schema.get("example", "x")
    if t in ("integer", "number"):
        return 1
    if t == "boolean":
        return False
    raise ValueError(f"unknown type: {schema}")


def _operation(path: str) -> dict[str, Any]:
    return SPEC["paths"][path.removeprefix("/api")]["post"]


def response_sample(path: str, *, full: bool = True) -> Any:
    """エンドポイントの 200 レスポンスを作る。204 のエンドポイントは None"""
    responses = _operation(path)["responses"]
    if "200" not in responses:
        return None
    return sample(responses["200"]["content"]["application/json"]["schema"], full=full)


def _properties(schema: dict[str, Any]) -> set[str] | None:
    """合成 (allOf/anyOf/oneOf) をたどって定義されたキーを集める。任意のキーを許すなら None"""
    schema, _ = _resolve(schema)
    if schema.get("additionalProperties") is True:
        return None
    keys = set(schema.get("properties", {}))
    for key in ("allOf", "anyOf", "oneOf"):
        for s in schema.get(key, []):
            sub = _properties(s)
            if sub is None:
                return None
            keys |= sub
    return keys


def validate(
    schema: dict[str, Any], value: Any, where: str = "body", *, strict: bool = True
) -> list[str]:
    """値がスキーマに合わない箇所を返す (型・enum・必須・未定義のキーだけを見る簡易版)

    strict=False では未定義のキーを見ない (合成の一部だけでは全体のキーが分からないため)。
    """
    schema, _ = _resolve(schema)
    errors: list[str] = []
    if strict and isinstance(value, dict):
        keys = _properties(schema)
        if keys:
            errors += [f"{where}: unknown key {k!r}" for k in value if k not in keys]
    for key in ("oneOf", "anyOf"):
        if key in schema:
            if not any(not validate(s, value, where, strict=False) for s in schema[key]):
                errors.append(f"{where}: {value!r} matches no {key} option")
    for s in schema.get("allOf", []):
        errors += validate(s, value, where, strict=False)
    if "enum" in schema and value not in schema["enum"]:
        errors.append(f"{where}: {value!r} not in {schema['enum']}")
    types = _types(schema)
    if not types:
        return errors
    checks = {
        "null": value is None,
        "string": isinstance(value, str),
        "boolean": isinstance(value, bool),
        "integer": isinstance(value, int) and not isinstance(value, bool),
        "number": isinstance(value, (int, float)) and not isinstance(value, bool),
        "array": isinstance(value, list),
        "object": isinstance(value, dict),
    }
    if not any(checks[t] for t in types):
        return [*errors, f"{where}: {value!r} is not {types}"]
    if isinstance(value, dict) and "object" in types:
        props = schema.get("properties", {})
        for k in schema.get("required", []):
            if k not in value:
                errors.append(f"{where}: missing required {k!r}")
        for k, v in value.items():
            if k in props:
                errors += validate(props[k], v, f"{where}.{k}")
    if isinstance(value, list) and "array" in types:
        for i, v in enumerate(value):
            errors += validate(schema.get("items", {}), v, f"{where}[{i}]")
    return errors


def validate_request(path: str, body: dict[str, Any]) -> list[str]:
    """リクエストの body を検証する。認証用の i は定義に無いので除く"""
    op = _operation(path)
    body = {k: v for k, v in body.items() if k != "i"}
    if "requestBody" not in op:
        return [f"{path}: takes no body but got {body}"] if body else []
    schema = op["requestBody"]["content"]["application/json"]["schema"]
    return validate(schema, body)
