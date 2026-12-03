"""An optional reviewed mail account; configuration alone grants no permission."""
import re
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator
from saqr.controls.budget import operating_amount
from saqr.contracts.market_feed import zoned_timestamp

MAILBOX_SECRET_REFERENCE=r'^SAQR_MAILBOX_[A-Z0-9_]{1,72}$'


def mail_address(value):
    if not isinstance(value, str) or not re.fullmatch(r'[A-Za-z0-9.!#$%&\x27*+/=?^_`{|}~-]+@[A-Za-z0-9](?:[A-Za-z0-9.-]*[A-Za-z0-9])?\.[A-Za-z]{2,63}', value):
        raise ValueError('Use one exact ASCII email address, without display names or extra recipients')
    return value


class MailboxProfile(BaseModel):
    model_config = ConfigDict(extra='forbid')
    provider: Literal['smtp_imap'] = 'smtp_imap'
    smtp_host: str = Field(min_length=3, max_length=253)
    smtp_port: Literal[465,587]
    smtp_tls: Literal['implicit','starttls']
    imap_host: str = Field(min_length=3, max_length=253)
    imap_port: Literal[993] = 993
    sender: str = Field(max_length=254)
    username: str = Field(min_length=1, max_length=254)
    password_env: str = Field(pattern=MAILBOX_SECRET_REFERENCE)
    inbox_folder: str = Field(min_length=1, max_length=100)
    sent_folder: str = Field(min_length=1, max_length=100)
    send_cost_aed: str | None = Field(default=None, strict=True, max_length=100)
    read_cost_aed: str | None = Field(default=None, strict=True, max_length=100)
    timeout_seconds: int = Field(default=20, strict=True, ge=1, le=20)
    max_message_bytes: int = Field(default=262144, strict=True, ge=1024, le=262144)

    _address = field_validator('sender')(mail_address)

    @field_validator('password_env',mode='before')
    @classmethod
    def mailbox_secret_reference(cls,value):
        if not isinstance(value,str) or not re.fullmatch(MAILBOX_SECRET_REFERENCE,value):
            raise ValueError('Use a mailbox secret reference such as SAQR_MAILBOX_ACCOUNT_PASSWORD, with uppercase letters, digits and underscores')
        return value

    @field_validator('smtp_host','imap_host')
    @classmethod
    def hostname(cls, value):
        if not re.fullmatch(r'[A-Za-z0-9](?:[A-Za-z0-9.-]*[A-Za-z0-9])?', value) or '.' not in value or '..' in value:
            raise ValueError('Use one reviewed DNS hostname without URLs, paths or address literals')
        import ipaddress
        try: ipaddress.ip_address(value)
        except ValueError: return value.lower()
        raise ValueError('Use a reviewed DNS hostname, not an address literal')

    @field_validator('username','inbox_folder','sent_folder')
    @classmethod
    def one_value(cls, value):
        if not value.isascii() or any(ord(c)<32 or ord(c)==127 for c in value) or not value.strip():
            raise ValueError('The reviewed account and folder names need bounded ASCII text without control characters')
        return value

    @field_validator('send_cost_aed','read_cost_aed')
    @classmethod
    def reviewed_cost(cls, value):
        if value is not None: operating_amount(value, common=True)
        return value

    @model_validator(mode='after')
    def tls_port(self):
        if (self.smtp_port==465) != (self.smtp_tls=='implicit'):
            raise ValueError('Use implicit TLS on 465 or STARTTLS on 587')
        return self


class MailboxSettings(BaseModel):
    model_config = ConfigDict(extra='forbid')
    provider: Literal['unconfigured','replay','sandbox','smtp_imap'] = 'sandbox'
    enabled: bool = Field(default=False, strict=True)
    profile: MailboxProfile | None = Field(default=None, exclude_if=lambda value:value is None)
    release_id: str | None = Field(default=None, max_length=100, exclude_if=lambda value:value is None)


class MailboxApproval(BaseModel):
    model_config = ConfigDict(extra='forbid')
    request_key: str = Field(pattern=r'^[A-Za-z0-9_-]{1,100}$')
    expected_binding: str = Field(pattern=r'^[a-f0-9]{64}$')
    expires_at: datetime
    reason: str = Field(min_length=30,max_length=2000)
    terms_and_source_rights_confirmed: Literal[True]

    @field_validator('expires_at',mode='before')
    @classmethod
    def aware(cls,value):return zoned_timestamp(value)

    @field_validator('terms_and_source_rights_confirmed',mode='before')
    @classmethod
    def explicit(cls,value):
        if value is not True:raise ValueError('Explicit review of receiving-service terms and source rights is required')
        return value


class MailboxRelease(MailboxApproval):
    profile: MailboxProfile


class MailboxRunPermission(MailboxApproval):
    expected_plan_digest: str = Field(pattern=r'^[a-f0-9]{64}$')
    max_operations: int = Field(strict=True,ge=1,le=100)
    max_cost_aed: str = Field(strict=True,max_length=100)

    @field_validator('max_cost_aed')
    @classmethod
    def exact(cls,value):
        operating_amount(value,common=True)
        return value


class MailboxConfigurationDraft(BaseModel):
    model_config=ConfigDict(extra='forbid')
    expected_config_id: str = Field(min_length=1,max_length=100)
    release_id: str | None = Field(default=None,min_length=1,max_length=100)
    reason: str = Field(min_length=10,max_length=2000)


class MailboxReconcileInput(BaseModel):
    model_config=ConfigDict(extra='forbid')
    request_key: str = Field(pattern=r'^[A-Za-z0-9_-]{1,100}$')
    expected_version: int = Field(strict=True,ge=1)
    operation_id: str = Field(min_length=1,max_length=100)
    reason: str = Field(min_length=10,max_length=1000)
