import re
from urllib.parse import urlparse, urlunparse

from checkout_sdk.environment import Environment
from checkout_sdk.exception import CheckoutArgumentException


class EnvironmentSubdomain:
    """
    Merchant-specific subdomain (MSSD) URLs for an environment.

    The subdomain is prepended to the API host and to the OAuth token host; a Private Link pl-
    prefix applies to the API host only, so the OAuth token host uses the subdomain without it.
    See https://api-reference.checkout.com/#section/Base-URLs
    """

    __PRIVATE_LINK_PREFIX = 'pl-'

    def __init__(self, environment: Environment, subdomain: str):
        """
        Args:
            environment: the environment whose hosts receive the subdomain
            subdomain: the merchant-specific subdomain, optionally with the Private Link pl- prefix

        Raises:
            CheckoutArgumentException: if the subdomain is not a valid merchant-specific subdomain
        """
        # API base URL with the subdomain as given, pl- prefix included,
        # e.g. https://pl-vkuhvk4v.api.checkout.com/
        self.base_uri = self.create_url_with_subdomain(environment.base_uri, subdomain)
        # OAuth token URL with the subdomain without the Private Link pl- prefix, which applies to
        # the API host only, e.g. https://vkuhvk4v.access.checkout.com/connect/token
        self.authorization_uri = self.create_url_with_subdomain(environment.authorization_uri,
                                                                self.__without_private_link_prefix(subdomain))

    @staticmethod
    def __without_private_link_prefix(subdomain: str) -> str:
        prefix = EnvironmentSubdomain.__PRIVATE_LINK_PREFIX
        return subdomain[len(prefix):] if subdomain.startswith(prefix) else subdomain

    @staticmethod
    def create_url_with_subdomain(original_url: str, subdomain: str):
        """
        Applies subdomain transformation to any given URL, prepending the subdomain to the host.

        Args:
            original_url: the original URL to transform
            subdomain: the subdomain to prepend

        Returns:
            the transformed URL with subdomain

        Raises:
            CheckoutArgumentException: if the subdomain is not a valid merchant-specific subdomain
        """
        regex = '(?:' + re.escape(EnvironmentSubdomain.__PRIVATE_LINK_PREFIX) + ')?[a-z0-9]+'
        if subdomain is None or not re.fullmatch(regex, subdomain):
            raise CheckoutArgumentException(
                'invalid environment subdomain - provide your merchant-specific subdomain, '
                'typically your client ID excluding the cli_ prefix (see '
                'https://api-reference.checkout.com/#section/Base-URLs)')

        url_parts = urlparse(original_url)
        if url_parts.port:
            new_host = subdomain + '.' + url_parts.hostname + ':' + str(url_parts.port)
        else:
            new_host = subdomain + '.' + url_parts.hostname

        new_url_parts = (
            url_parts.scheme,
            new_host,
            url_parts.path,
            url_parts.params,
            url_parts.query,
            url_parts.fragment
        )

        return urlunparse(new_url_parts)
