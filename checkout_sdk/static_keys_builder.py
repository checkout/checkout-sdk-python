from __future__ import absolute_import

import re
from abc import ABCMeta

from checkout_sdk.checkout_sdk_builder import CheckoutSdkBuilder
from checkout_sdk.exception import CheckoutArgumentException


def validate_key(regex, key):
    """
    Checks a key against a key format.

    Args:
        regex: the key format; the whole key must match it
        key: the key to check

    Returns:
        the key as a plain str when the whole key matches the format, otherwise None
    """
    if not isinstance(key, str):
        return None
    # A plain str copy, so the text the SDK sends is the text checked here.
    text = str.__str__(key)
    return text if re.fullmatch(regex, text) else None


def validate_secret_key(regex, secret_key=None):
    """
    Checks the secret key against its format.

    Args:
        regex: the secret key format
        secret_key: the secret key to check

    Returns:
        the checked secret key, as a plain str

    Raises:
        CheckoutArgumentException: if the secret key is missing or does not match the format
    """
    checked = validate_key(regex, secret_key)
    if checked is None:
        raise CheckoutArgumentException('invalid secret key')
    return checked


def validate_public_key(regex, public_key=None):
    """
    Checks the public key against its format, when one is given.

    Args:
        regex: the public key format
        public_key: the public key to check; None or an empty str means no public key

    Returns:
        the checked public key, as a plain str, or the given None or empty str

    Raises:
        CheckoutArgumentException: if the public key is given and does not match the format
    """
    if public_key is None:
        return None
    # Only an empty str means no public key; str methods, so a subclass cannot change the answer.
    if isinstance(public_key, str) and str.__len__(public_key) == 0:
        return ''
    checked = validate_key(regex, public_key)
    if checked is None:
        raise CheckoutArgumentException('invalid public key')
    return checked


class StaticKeysBuilder(CheckoutSdkBuilder, metaclass=ABCMeta):
    _public_key: str = None
    _secret_key: str = None

    def __init__(self):
        super().__init__()

    def secret_key(self, secret_key):
        self._secret_key = secret_key
        return self

    def public_key(self, public_key):
        self._public_key = public_key
        return self
