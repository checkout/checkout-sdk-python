import base64
import json
import time
import traceback

import pytest
from requests import Response, Session
from requests.adapters import HTTPAdapter
from requests.exceptions import ConnectTimeout, InvalidHeader, InvalidURL, Timeout

from checkout_sdk import default_http_client
from checkout_sdk.default_http_client import DefaultHttpClientBuilder
from checkout_sdk.environment import Environment
from checkout_sdk.exception import CheckoutArgumentException, CheckoutAuthorizationException
from checkout_sdk.oauth_credentials import OAuthSdkCredentials
from tests.checkout_test_utils import unresponsive_server


def token_response(request):
    response = Response()
    response.status_code = 200
    response.request = request
    response.url = request.url
    response._content = json.dumps(
        {'access_token': 'access_token', 'token_type': 'Bearer', 'expires_in': 3600}).encode('utf-8')
    return response


class TestOAuthSdkCredentials:
    """The token request carries the client id and secret, so it must never go out with TLS
    certificate verification turned off. The SDK leaves verification to the http_client the
    caller passed in, and to requests' defaults, instead of overriding it per request.

    Only the transport is stubbed: a real Session merges its settings into the request, so the
    test sees the same verify value the TLS handshake would.
    """

    @pytest.fixture(autouse=True)
    def no_ca_bundle_from_environment(self, monkeypatch):
        # requests reads these when verification is on, which would make the asserted value
        # depend on the machine running the tests.
        monkeypatch.delenv('REQUESTS_CA_BUNDLE', raising=False)
        monkeypatch.delenv('CURL_CA_BUNDLE', raising=False)

    @staticmethod
    def request_token(mocker, http_client: Session):
        send = mocker.patch.object(HTTPAdapter, 'send', autospec=True,
                                   side_effect=lambda adapter, request, **kwargs: token_response(request))
        credentials = OAuthSdkCredentials(http_client, Environment.sandbox(), 'client_id', 'client_secret',
                                          None, ['vault'])
        assert credentials.get_access_token().token == 'access_token'
        return send

    def test_should_verify_the_server_certificate_when_requesting_the_token(self, mocker):
        send = self.request_token(mocker, Session())

        assert send.call_count == 1
        assert send.call_args.kwargs['verify'] is True

    def test_should_use_the_ca_bundle_configured_on_the_http_client(self, mocker):
        http_client = Session()
        http_client.verify = '/path/to/ca-bundle.pem'

        send = self.request_token(mocker, http_client)

        assert send.call_args.kwargs['verify'] == '/path/to/ca-bundle.pem'

    def test_should_raise_a_checkout_authorization_exception_when_the_token_request_times_out(self, monkeypatch):
        # The real default session against a server that never answers, with a short read bound.
        monkeypatch.setattr(default_http_client, 'DEFAULT_READ_TIMEOUT', 0.5)

        with unresponsive_server() as base_uri:
            authorization_uri = base_uri + '/connect/token'
            credentials = OAuthSdkCredentials(DefaultHttpClientBuilder().get_client(), Environment.sandbox(),
                                              'client_id', 'client_secret', authorization_uri, ['vault'])
            started = time.monotonic()
            with pytest.raises(CheckoutAuthorizationException) as excinfo:
                credentials.get_access_token()
            elapsed = time.monotonic() - started

        assert str(excinfo.value) == 'OAuth token request timed out'
        assert 'client_secret' not in str(excinfo.value)
        assert 'Y2xpZW50X2lkOmNsaWVudF9zZWNyZXQ=' not in str(excinfo.value)  # base64 of the basic auth value
        assert isinstance(excinfo.value.__cause__, Timeout)
        assert elapsed < 5

    def test_should_keep_the_connection_message_when_the_token_request_cannot_connect_in_time(self, mocker):
        http_client = Session()
        mocker.patch.object(http_client, 'request', side_effect=ConnectTimeout('connect timed out'))
        credentials = OAuthSdkCredentials(http_client, Environment.sandbox(), 'client_id', 'client_secret',
                                          'https://access.sandbox.checkout.com/connect/token', ['vault'])

        with pytest.raises(CheckoutAuthorizationException) as excinfo:
            credentials.get_access_token()

        assert str(excinfo.value) == \
            'Unable to establish connection to host: (https://access.sandbox.checkout.com/connect/token)'
        assert isinstance(excinfo.value.__cause__, ConnectTimeout)


CLIENT_MARKER = 'marker5k3client'


def _assert_names_no_client_value(error):
    rendered = ''.join(traceback.format_exception(type(error), error, error.__traceback__))
    for text in (str(error), repr(error), repr(error.args), rendered):
        assert CLIENT_MARKER not in text


@pytest.mark.parametrize('character', ['\u202e', '\u20ac', '\u2028', '\ufeff', '\U0001f600'])
@pytest.mark.parametrize('field', ['client_id', 'client_secret'])
def test_should_refuse_client_credentials_outside_latin_1(mocker, field, character):
    http_client = Session()
    request = mocker.patch.object(http_client, 'request')
    values = {'client_id': 'client_id', 'client_secret': 'client_secret'}
    values[field] = CLIENT_MARKER + character

    with pytest.raises(CheckoutArgumentException) as excinfo:
        OAuthSdkCredentials.init(http_client, Environment.sandbox(), values['client_id'], values['client_secret'],
                                 'https://access.sandbox.checkout.com/connect/token', ['vault'])

    assert str(excinfo.value) == "Invalid OAuth 'client_id' or 'client_secret'"
    request.assert_not_called()
    _assert_names_no_client_value(excinfo.value)


@pytest.mark.parametrize('client_secret', ['client_secret\xe9', 'client secret', b'client_secret'])
def test_should_request_the_token_with_latin_1_client_credentials(mocker, client_secret):
    http_client = Session()
    send = mocker.patch.object(HTTPAdapter, 'send', autospec=True,
                               side_effect=lambda adapter, request, **kwargs: token_response(request))

    credentials = OAuthSdkCredentials.init(http_client, Environment.sandbox(), 'client_id', client_secret,
                                           'https://access.sandbox.checkout.com/connect/token', ['vault'])

    assert credentials.get_access_token().token == 'access_token'
    send.assert_called_once()


class _TextOutsideLatin1:
    def __str__(self):
        return CLIENT_MARKER + '\u20ac'


class _HiddenCharacters(str):
    """A str subclass with its own iteration."""

    def __iter__(self):
        return iter('client_secret')


@pytest.mark.parametrize('client_secret', [_TextOutsideLatin1(), _HiddenCharacters(CLIENT_MARKER + '\u20ac')])
def test_should_refuse_a_client_secret_whose_text_is_outside_latin_1(mocker, client_secret):
    http_client = Session()
    request = mocker.patch.object(http_client, 'request')

    with pytest.raises(CheckoutArgumentException) as excinfo:
        OAuthSdkCredentials.init(http_client, Environment.sandbox(), 'client_id', client_secret,
                                 'https://access.sandbox.checkout.com/connect/token', ['vault'])

    assert str(excinfo.value) == "Invalid OAuth 'client_id' or 'client_secret'"
    request.assert_not_called()
    _assert_names_no_client_value(excinfo.value)


def test_should_send_a_client_secret_that_is_not_text_as_its_text(mocker):
    http_client = Session()
    send = mocker.patch.object(HTTPAdapter, 'send', autospec=True,
                               side_effect=lambda adapter, request, **kwargs: token_response(request))

    OAuthSdkCredentials.init(http_client, Environment.sandbox(), 'client_id', 12345,
                             'https://access.sandbox.checkout.com/connect/token', ['vault'])

    prepared = send.call_args.args[1]
    assert prepared.headers['Authorization'] == 'Basic ' + base64.b64encode(b'client_id:12345').decode('ascii')
    assert 'client_secret=12345' in prepared.body


@pytest.mark.parametrize('error, expected', [
    (UnicodeEncodeError('latin-1', CLIENT_MARKER + '\u20ac', 15, 16, 'ordinal not in range(256)'),
     'OAuth token request failed (UnicodeEncodeError)'),
    (InvalidURL('Failed to parse: http://user:' + CLIENT_MARKER + '@proxy'),
     'OAuth token request failed (InvalidURL)'),
    (InvalidHeader('Invalid return character in header value: ' + CLIENT_MARKER),
     'OAuth token request failed (InvalidHeader)'),
])
def test_should_report_a_value_error_of_the_token_request_with_a_fixed_message(mocker, error, expected):
    http_client = Session()
    mocker.patch.object(http_client, 'request', side_effect=error)

    with pytest.raises(CheckoutAuthorizationException) as excinfo:
        OAuthSdkCredentials.init(http_client, Environment.sandbox(), 'client_id', 'client_secret',
                                 'https://access.sandbox.checkout.com/connect/token', ['vault'])

    assert str(excinfo.value) == expected
    assert excinfo.value.__cause__ is None
    assert excinfo.value.__context__ is None
    _assert_names_no_client_value(excinfo.value)
