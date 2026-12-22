from __future__ import absolute_import

import json
from abc import ABCMeta
from datetime import datetime, timedelta

from requests import HTTPError, Session, ConnectionError, Timeout

from checkout_sdk.authorization_type import AuthorizationType
from checkout_sdk.environment import Environment
from checkout_sdk._transport import send_request
from checkout_sdk.exception import CheckoutAuthorizationException, CheckoutArgumentException
from checkout_sdk.oauth_access_token import OAuthAccessToken
from checkout_sdk.platform_type import PlatformType
from checkout_sdk.sdk_authorization import SdkAuthorization
from checkout_sdk.sdk_credentials import SdkCredentials


def _client_credential_text(value):
    """
    Converts a client id or secret once to the value the token request sends.

    requests sends bytes as given and any other value as its str() text, encoded as Latin-1 in the
    Basic authorization header.

    Args:
        value: the client id or secret

    Returns:
        bytes as given, otherwise a plain str copy of the text, or None if the text is outside Latin-1
    """
    if isinstance(value, bytes):
        return bytes(value)
    text = str.__str__(value) if isinstance(value, str) else str.__str__(str(value))
    try:
        text.encode('latin-1')
    except UnicodeEncodeError:
        return None
    return text


class OAuthSdkCredentials(SdkCredentials, metaclass=ABCMeta):
    __access_token: OAuthAccessToken = None
    __http_client: Session
    __scopes: list

    def __init__(self,
                 http_client: Session,
                 environment: Environment,
                 client_id: str,
                 client_secret: str,
                 authorization_uri: str,
                 scopes: list):
        """
        Args:
            http_client: the HTTP client for the token request
            environment: the environment whose token URL is used when no authorization URI is given
            client_id: the OAuth client id
            client_secret: the OAuth client secret
            authorization_uri: the token URL, or None for the environment's
            scopes: the OAuth scopes to request

        Raises:
            CheckoutArgumentException: if the client id or secret is empty or its text is outside
                Latin-1, or if neither an environment nor an authorization URI is given. The message
                names no value.
        """
        # Converted once: the text checked is the text the token request sends.
        client_id = _client_credential_text(client_id) if client_id else client_id
        client_secret = _client_credential_text(client_secret) if client_secret else client_secret
        self.validate_arguments(environment, client_id, client_secret, authorization_uri)
        self.__http_client = http_client
        self.__client_id = client_id
        self.__client_secret = client_secret
        self.__authorization_uri = authorization_uri if authorization_uri else environment.authorization_uri
        self.__scopes = scopes

    @staticmethod
    def validate_arguments(environment: Environment, client_id: str, client_secret: str, authorization_uri: str):
        """
        Checks the OAuth configuration.

        Args:
            environment: the environment, or None when an authorization URI is given
            client_id: the OAuth client id
            client_secret: the OAuth client secret
            authorization_uri: the token URL, or None

        Raises:
            CheckoutArgumentException: if the client id or secret is empty or None, or if neither an
                environment nor an authorization URI is given.
        """
        if not client_id or not client_secret:
            raise CheckoutArgumentException(
                "Invalid OAuth 'client_id' or 'client_secret'")
        if not environment and not authorization_uri:
            raise CheckoutArgumentException(
                "Invalid configuration. Please specify an 'environment' or a specific OAuth 'authorization_uri'")

    @staticmethod
    def init(http_client: Session, environment: Environment, client_id, client_secret, authorization_uri, scopes: list):
        credentials = OAuthSdkCredentials(http_client, environment, client_id, client_secret, authorization_uri,
                                          scopes)
        credentials.get_access_token()
        return credentials

    def get_authorization(self, authorization_type: AuthorizationType):
        if authorization_type in (
                AuthorizationType.SECRET_KEY_OR_OAUTH, AuthorizationType.PUBLIC_KEY_OR_OAUTH, AuthorizationType.OAUTH):
            return SdkAuthorization(PlatformType.OAUTH, self.get_access_token().token)

        raise CheckoutAuthorizationException.invalid_authorization(authorization_type=authorization_type)

    def get_access_token(self):
        """
        Returns the cached access token while it is valid, otherwise requests a new one.

        Returns:
            OAuthAccessToken: the access token.

        Raises:
            CheckoutAuthorizationException: if the token endpoint answers with an error status, the connection
                cannot be established, or the request times out while waiting for the response. A response body
                that stops arriving is reported by requests as a connection error, so it raises the "Unable to
                establish connection" message even though the connection was made. When the HTTP layer raises
                a ValueError for the request, the message is `OAuth token request failed (<error class>)` and
                the error has no cause or context.
        """
        if self.__access_token is not None and self.__access_token.is_valid():
            return self.__access_token

        data = {
            'grant_type': 'client_credentials',
            'client_id': self.__client_id,
            'client_secret': self.__client_secret,
            'scope': str.join(' ', self.__scopes)
        }

        try:
            response = send_request(self.__http_client, CheckoutAuthorizationException,
                                    'OAuth token request failed ({})',
                                    method='POST', url=self.__authorization_uri,
                                    data=data, allow_redirects=False,
                                    auth=(self.__client_id, self.__client_secret))
            response.raise_for_status()
        except HTTPError as err:
            try:
                errors = json.loads(err.response.text)
                message = 'OAuth client_credentials authentication failed with error: ({})'.format(errors['error'])
            except (json.JSONDecodeError, KeyError):
                message = 'OAuth client_credentials authentication failed with status: ({})'.format(
                    err.response.status_code)
            raise CheckoutAuthorizationException(message) from err
        except ConnectionError as err:
            # A connect timeout is a ConnectionError too and keeps this message, and so is a read timeout while
            # requests reads the response body (it raises ConnectionError there), even though the connection was made.
            raise CheckoutAuthorizationException(
                'Unable to establish connection to host: ({})'.format(self.__authorization_uri)) from err
        except Timeout as err:
            # A read timeout: a fixed message, like the other token errors.
            raise CheckoutAuthorizationException('OAuth token request timed out') from err

        response_json = response.json()
        self.__access_token = OAuthAccessToken(token=response_json['access_token'],
                                               token_type=response_json['token_type'],
                                               expiration_date=datetime.now() + timedelta(
                                                   seconds=response_json['expires_in']))
        return self.__access_token
