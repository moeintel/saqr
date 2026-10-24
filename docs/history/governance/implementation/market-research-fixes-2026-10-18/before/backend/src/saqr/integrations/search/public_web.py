"""Provider-neutral admission of public source addresses."""
import ipaddress
from urllib.parse import urlsplit, urlunsplit


def public_url(value: str) -> str:
    parts = urlsplit(value)
    host = (parts.hostname or '').lower()
    if parts.scheme not in {'https', 'http'} or not host or parts.username or parts.password:
        raise ValueError('Use a public website address without credentials')
    if host == 'localhost' or host.endswith(('.localhost', '.local', '.internal', '.invalid')) or '.' not in host:
        raise ValueError('Only public source addresses can be investigated')
    try:
        address = ipaddress.ip_address(host)
    except ValueError:
        address = None
    if address is not None and not address.is_global:
        raise ValueError('Private addresses cannot be investigated')
    if parts.port not in {None, 80, 443}:
        raise ValueError('Use a standard public website port')
    return urlunsplit((parts.scheme, parts.netloc.lower(), parts.path or '/', parts.query, ''))
