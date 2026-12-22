from __future__ import absolute_import

from abc import ABCMeta

from checkout_sdk.checkout_api import CheckoutApi
from checkout_sdk.checkout_configuration import CheckoutConfiguration
from checkout_sdk.default_keys_credentials import DefaultKeysSdkCredentials
from checkout_sdk.oauth_sdk import OAuthSdk
from checkout_sdk.previous.previous_sdk import PreviousSdk
from checkout_sdk.static_keys_builder import StaticKeysBuilder, validate_secret_key, validate_public_key


class StaticKeys(StaticKeysBuilder, metaclass=ABCMeta):
    _PUBLIC_KEY_PATTERN = '^pk_(sbox_)?[a-z2-7]{26}[a-z2-7*#$=]$'
    _SECRET_KEY_PATTERN = '^sk_(sbox_)?[a-z2-7]{26}[a-z2-7*#$=]$'

    def secret_key(self, secret_key):
        super().secret_key(secret_key)
        return self

    def public_key(self, public_key):
        super().public_key(public_key)
        return self


class DefaultSdk(StaticKeys):

    def __init__(self):
        super().__init__()

    @staticmethod
    def previous():
        return PreviousSdk()

    @staticmethod
    def oauth():
        return OAuthSdk()

    def build(self):
        """
        Builds the SDK with the configured keys.

        Returns:
            CheckoutApi: the SDK client.

        Raises:
            CheckoutArgumentException: if the environment settings are invalid, or if the secret key or
                a given public key does not match its format. The message names no key.
        """
        self._validate_environment_settings()
        secret_key = validate_secret_key(self._SECRET_KEY_PATTERN, self._secret_key)
        public_key = validate_public_key(self._PUBLIC_KEY_PATTERN, self._public_key)
        environment_subdomain = self._environment_subdomain
        configuration = CheckoutConfiguration(
            credentials=DefaultKeysSdkCredentials(secret_key=secret_key, public_key=public_key),
            environment=self._environment,
            http_client=self._http_client,
            environment_subdomain=environment_subdomain)
        return CheckoutApi(configuration)
