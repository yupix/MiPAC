from typing import NotRequired, TypedDict

from mipac.types.user import IPartialUser


class IClip(TypedDict):
    id: str
    created_at: str
    last_clipped_at: str
    user_id: str
    user: IPartialUser
    name: str
    description: str | None
    is_public: bool
    is_favorited: NotRequired[bool]
    favorited_count: int
