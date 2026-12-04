from __future__ import absolute_import

import requests

from checkout_sdk.http_client_interface import HttpClientBuilderInterface

# Seconds to wait for the connection to the API host to be established.
DEFAULT_CONNECT_TIMEOUT = 10
# Seconds to wait between bytes of the response once the request has been sent.
DEFAULT_READ_TIMEOUT = 60


class DefaultTimeoutSession(requests.Session):
    """
    Session created by the SDK when no http_client_builder is provided. requests has no
    session-wide timeout and waits forever by default, so every request made through this
    session is bounded by DEFAULT_CONNECT_TIMEOUT and DEFAULT_READ_TIMEOUT unless the call
    passes its own timeout.
    """

    # Index of timeout in the positional arguments of requests.Session.request after method and url
    # (params, data, headers, cookies, files, auth, timeout).
    _TIMEOUT_POSITION = 6

    def request(self, method, url, *args, **kwargs):
        """
        Sends the request with the default (connect, read) timeout unless the call passes its own.

        Args:
            method: the HTTP method.
            url: the URL of the request.
            *args: the other positional arguments of requests.Session.request.
            **kwargs: the other keyword arguments of requests.Session.request.

        Returns:
            requests.Response: the response.
        """
        if len(args) <= self._TIMEOUT_POSITION:
            kwargs.setdefault('timeout', (DEFAULT_CONNECT_TIMEOUT, DEFAULT_READ_TIMEOUT))
        return super().request(method, url, *args, **kwargs)


class DefaultHttpClientBuilder(HttpClientBuilderInterface):

    def __init__(self):
        self.session = DefaultTimeoutSession()

    def get_client(self):
        return self.session
