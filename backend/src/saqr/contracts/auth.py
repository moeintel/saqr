"""Small, secret-aware local sign-in request. Never serialize validation inputs."""
import re
import unicodedata
from pydantic import BaseModel, ConfigDict, SecretStr, field_validator


def username_key(value: str) -> str:
    if not isinstance(value,str) or not re.fullmatch(r'[A-Za-z][A-Za-z0-9._-]{2,31}',value):
        raise ValueError('Use a username of 3–32 letters, digits, periods, underscores or hyphens, starting with a letter.')
    return value.lower()


def password_text(value: str) -> str:
    if not isinstance(value,str):raise ValueError('Use a text passphrase.')
    text=unicodedata.normalize('NFC',value)
    try:size=len(text.encode('utf-8'))
    except UnicodeError:raise ValueError('Use valid Unicode text.') from None
    if not 1<=len(text)<=128 or size>1024:raise ValueError('Use a passphrase of at most 128 characters.')
    return text


class LocalLoginInput(BaseModel):
    model_config=ConfigDict(extra='forbid',strict=True)
    username: str
    password: SecretStr

    @field_validator('username')
    @classmethod
    def valid_username(cls,value):
        username_key(value);return value

    @field_validator('password')
    @classmethod
    def valid_password(cls,value):
        password_text(value.get_secret_value());return value
