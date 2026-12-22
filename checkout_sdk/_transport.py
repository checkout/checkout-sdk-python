"""Internal helpers shared by the API client and the OAuth token request. Not part of the public API."""
from __future__ import absolute_import

import re

from checkout_sdk.exception import CheckoutArgumentException

# The values requests and http.client accept: empty, or a first character that is not whitespace,
# then no CR or LF, every character within Latin-1. As in requests, whitespace is Unicode
# whitespace for str values and ASCII whitespace for bytes values.
_VALID_HEADER_TEXT = re.compile('(?:[^\\s\\u0100-\\U0010ffff][^\\r\\n\\u0100-\\U0010ffff]*)?')
_VALID_HEADER_BYTES = re.compile(b'(?:[^\\s][^\\r\\n]*)?')
_INVALID_HEADER_VALUE_MESSAGE = 'Invalid header value'

REQUEST_FAILED_MESSAGE = 'Request failed ({})'
TOKEN_REQUEST_FAILED_MESSAGE = 'OAuth token request failed ({})'


def checked_header_value(value):
    """
    Checks a request header value the SDK builds.

    Args:
        value: the header value, str or bytes

    Returns:
        the value as a plain str or bytes copy, so the value sent is the value checked

    Raises:
        CheckoutArgumentException: `Invalid header value`, if the value is not one requests and
            http.client accept.
    """
    if isinstance(value, str):
        checked = str.__str__(value)
        valid = _VALID_HEADER_TEXT.fullmatch(checked)
    elif isinstance(value, bytes):
        checked = bytes(value)
        valid = _VALID_HEADER_BYTES.fullmatch(checked)
    else:
        checked = valid = None
    if not valid:
        raise CheckoutArgumentException(_INVALID_HEADER_VALUE_MESSAGE)
    return checked


def send_request(http_client, error_type, message_format, **kwargs):
    """
    Calls `http_client.request` and reports a ValueError raised by the HTTP layer for the request
    (for example InvalidHeader, InvalidURL, InvalidSchema or UnicodeEncodeError) as the SDK error,
    with a fixed message. Every other error passes through unchanged.

    Args:
        http_client: the HTTP client
        error_type: the SDK exception type to raise
        message_format: the message, with one {} for the name of the error class
        **kwargs: the arguments of `http_client.request`

    Returns:
        the response of the HTTP client

    Raises:
        error_type: `message_format` with the error class name, if the HTTP layer raises a ValueError.
    """
    try:
        return http_client.request(**kwargs)
    except ValueError as err:
        error_class = type(err).__name__
    # Raised after the except block: the SDK error has no cause or context.
    raise error_type(message_format.format(error_class))
