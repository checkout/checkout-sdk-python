from __future__ import absolute_import

from abc import ABCMeta

from checkout_sdk.api_client import ApiClient
from checkout_sdk.previous.checkout_api import CheckoutApi
from checkout_sdk.checkout_configuration import CheckoutConfiguration
from checkout_sdk.previous.previous_keys_credentials import PreviousKeysSdkCredentials
from checkout_sdk.static_keys_builder import StaticKeysBuilder, validate_secret_key, validate_public_key


class PreviousStaticKeys(StaticKeysBuilder, metaclass=ABCMeta):
    # Groups of ASCII letters, digits and underscore; the whole key must match (validate_key).
    _PUBLIC_KEY_PATTERN = ('^pk_(test_)?([A-Za-z0-9_]{8})-([A-Za-z0-9_]{4})-([A-Za-z0-9_]{4})-'
                           '([A-Za-z0-9_]{4})-([A-Za-z0-9_]{12})$')
    _SECRET_KEY_PATTERN = ('^sk_(test_)?([A-Za-z0-9_]{8})-([A-Za-z0-9_]{4})-([A-Za-z0-9_]{4})-'
                           '([A-Za-z0-9_]{4})-([A-Za-z0-9_]{12})$')

    def secret_key(self, secret_key):
        super().secret_key(secret_key)
        return self

    def public_key(self, public_key):
        super().public_key(public_key)
        return self


class PreviousSdk(PreviousStaticKeys):

    def __init__(self):
        super().__init__()

    # The Previous (ABC) platform predates merchant-specific subdomains, so it is exempt from
    # the mandatory environment_subdomain/use_legacy_domain configuration.
    def _requires_environment_subdomain(self) -> bool:
        return False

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
            credentials=PreviousKeysSdkCredentials(secret_key=secret_key, public_key=public_key),
            environment=self._environment,
            http_client=self._http_client,
            environment_subdomain=environment_subdomain)
        return CheckoutApi(ApiClient(configuration, configuration.environment.base_uri), configuration)
