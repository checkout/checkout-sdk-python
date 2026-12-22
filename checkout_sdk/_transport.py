"""Internal helpers shared by the API client and the OAuth token request. Not part of the public API."""
from __future__ import absolute_import

import re

from checkout_sdk.exception import CheckoutArgumentException

# Empty, or a first character that is not whitespace, then no CR or LF; every character within
# Latin-1. The same values requests and http.client accept.
_VALID_HEADER_VALUE = re.compile('(?:[^\\s\\u0100-\\U0010ffff][^\\r\\n\\u0100-\\U0010ffff]*)?')
_INVALID_HEADER_VALUE_MESSAGE = 'Invalid header value'

REQUEST_FAILED_MESSAGE = 'Request failed ({})'


def checked_header_value(value):
    """
    Checks a request header value the SDK builds.

    Args:
        value: the header value, str or bytes (bytes are checked as their Latin-1 text)

    Returns:
        the value as a plain str or bytes copy, so the value sent is the value checked

    Raises:
        CheckoutArgumentException: if the value is not str or bytes, starts with whitespace, or holds
            CR, LF or a character outside Latin-1. The message names no value.
    """
    if isinstance(value, str):
        checked = str.__str__(value)
        text = checked
    elif isinstance(value, bytes):
        checked = bytes(value)
        text = checked.decode('latin-1')
    else:
        checked = text = None
    if text is None or not _VALID_HEADER_VALUE.fullmatch(text):
        raise CheckoutArgumentException(_INVALID_HEADER_VALUE_MESSAGE)
    return checked


def send_request(http_client, error_type, message_format, **kwargs):
    """
    Calls `http_client.request` and reports a ValueError raised while the HTTP layer builds or sends
    the request (for example InvalidHeader, InvalidURL or UnicodeEncodeError, for a header, auth,
    proxy or URL value it does not accept) as the SDK error, with a fixed message that names only
    the error class and with no cause or context. Every other error passes through unchanged.

    Args:
        http_client: the HTTP client
        error_type: the SDK exception type to raise
        message_format: the message, with one {} for the name of the error class
        **kwargs: the arguments of `http_client.request`

    Returns:
        the response of the HTTP client

    Raises:
        error_type: if the HTTP layer raises a ValueError for the request.
    """
    error_class = None
    try:
        return http_client.request(**kwargs)
    except ValueError as err:
        error_class = type(err).__name__
    # Raised outside the except block, so the SDK error carries only the error class name.
    raise error_type(message_format.format(error_class))
