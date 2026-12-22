import http.client
import logging
import traceback
from unittest.mock import MagicMock

import pytest
import requests

from checkout_sdk.api_client import ApiClient
from checkout_sdk.exception import CheckoutArgumentException, CheckoutException
from checkout_sdk.platform_type import PlatformType
from checkout_sdk.sdk_authorization import SdkAuthorization

MARKER = 'marker7q2hvalue'
# Port 9 on the loopback address: nothing leaves the machine even if a request were sent.
BASE_URI = 'https://127.0.0.1:9/'

# One character per case; each is placed after the marker, and the leading cases before it.
REFUSED = {
    'line feed': MARKER + '\n',
    'carriage return': MARKER + '\r',
    'crlf': MARKER + '\r\n',
    'line feed then space': MARKER + '\n more',
    'line separator': MARKER + '\u2028',
    'paragraph separator': MARKER + '\u2029',
    'right-to-left override': MARKER + '\u202e',
    'zero width space': MARKER + '\u200b',
    'byte order mark': MARKER + '\ufeff',
    'full-width letter': MARKER + '\uff41',
    'euro sign': MARKER + '\u20ac',
    'leading space': ' ' + MARKER,
    'leading tab': '\t' + MARKER,
    'leading no-break space': '\xa0' + MARKER,
    'bytes with line feed': (MARKER + '\n').encode('ascii'),
    'bytes with leading space': (' ' + MARKER).encode('ascii'),
}

# Sent unchanged, as before.
ACCEPTED = {
    'plain': MARKER,
    'inner tab': MARKER + '\tmore',
    'inner and trailing space': MARKER + ' more ',
    'latin-1 letter': MARKER + '\xe9',
    'no-break space': MARKER + '\xa0more',
    'nul': MARKER + '\x00',
    'vertical tab': MARKER + '\x0bmore',
    'escape': MARKER + '\x1b',
    'del': MARKER + '\x7f',
    'nel': MARKER + '\x85more',
    'c1 control': MARKER + '\x9b',
    'bytes': MARKER.encode('ascii'),
    'bytes with leading no-break space': b'\xa0' + MARKER.encode('ascii'),
    'bytes with leading nel': b'\x85' + MARKER.encode('ascii'),
    'bytes with leading file separator': b'\x1c' + MARKER.encode('ascii'),
    'one character': 'a',
}


class _Headers:
    """Custom headers object, as the clients pass them."""

    def __init__(self, **values):
        for name, value in values.items():
            setattr(self, name, value)


def _request_with(location, value, http_client, base_uri=BASE_URI):
    """Sends a request whose header at the given location holds the value."""
    api_client = ApiClient(configuration=MagicMock(http_client=http_client), base_uri=base_uri)
    authorization = SdkAuthorization(PlatformType.DEFAULT, 'sk_sbox_m73dzbpy7cf3gfd46xr4yj5xo4e')
    if location == 'static key':
        authorization = SdkAuthorization(PlatformType.DEFAULT, value)
    elif location == 'previous key':
        authorization = SdkAuthorization(PlatformType.PREVIOUS, value)
    elif location == 'oauth token':
        authorization = SdkAuthorization(PlatformType.OAUTH, value)
    elif location == 'session secret':
        authorization = SdkAuthorization(PlatformType.CUSTOM, value)
    if location == 'idempotency key':
        return api_client.post('payments', authorization, request={'amount': 1}, idempotency_key=value)
    if location == 'custom header':
        return api_client.post('payments', authorization, request={'amount': 1}, headers=_Headers(signature=value))
    return api_client.get('payments/pay_123', authorization)


LOCATIONS = ['static key', 'previous key', 'oauth token', 'session secret', 'idempotency key', 'custom header']
# The SDK builds these headers as text after `Bearer `, so leading and bytes cases do not apply to them.
BEARER = {'static key', 'oauth token'}


def _applies(location, case, value):
    if location in BEARER and (case.startswith('leading') or isinstance(value, bytes)):
        return False
    return not (location == 'custom header' and isinstance(value, bytes))


def _refused_cases():
    for location in LOCATIONS:
        for case, value in REFUSED.items():
            if _applies(location, case, value):
                yield pytest.param(location, value, id=location + '-' + case)


def _exceptions_in_chain(error):
    seen = []
    while error is not None and error not in seen:
        seen.append(error)
        error = error.__cause__ or error.__context__
    return seen


def _assert_names_no_value(error, caplog):
    for exception in _exceptions_in_chain(error):
        for text in (str(exception), repr(exception), repr(exception.args)):
            assert MARKER not in text
    rendered = ''.join(traceback.format_exception(type(error), error, error.__traceback__))
    assert MARKER not in rendered
    assert MARKER not in caplog.text


def _recording_http_client():
    response = MagicMock()
    response.text = ''
    response.status_code = 200
    response.headers = {}
    http_client = MagicMock()
    http_client.request.return_value = response
    return http_client


@pytest.mark.parametrize('location, value', _refused_cases())
def test_should_refuse_a_header_value_before_any_request(location, value, caplog):
    http_client = _recording_http_client()
    with caplog.at_level(logging.DEBUG):
        with pytest.raises(CheckoutArgumentException) as excinfo:
            _request_with(location, value, http_client)

    assert str(excinfo.value) == 'Invalid header value'
    assert excinfo.value.__cause__ is None
    assert excinfo.value.__context__ is None
    http_client.request.assert_not_called()
    _assert_names_no_value(excinfo.value, caplog)


@pytest.mark.parametrize('case', REFUSED)
def test_should_refuse_a_header_value_with_the_real_http_client(case, caplog):
    # A real Session behind the client: the refusal is the same whatever requests version is installed.
    with caplog.at_level(logging.DEBUG):
        with pytest.raises(CheckoutException) as excinfo:
            _request_with('idempotency key', REFUSED[case], requests.Session())

    assert str(excinfo.value) == 'Invalid header value'
    _assert_names_no_value(excinfo.value, caplog)


@pytest.mark.parametrize('location', LOCATIONS)
@pytest.mark.parametrize('case', ACCEPTED)
def test_should_send_a_valid_header_value_unchanged(location, case):
    value = ACCEPTED[case]
    if not _applies(location, case, value):
        pytest.skip('the SDK builds this header as text')
    http_client = _recording_http_client()

    _request_with(location, value, http_client)

    headers = http_client.request.call_args.kwargs['headers']
    expected = {
        'static key': ('Authorization', 'Bearer ' + str(value)),
        'oauth token': ('Authorization', 'Bearer ' + str(value)),
        'previous key': ('Authorization', value),
        'session secret': ('Authorization', value),
        'idempotency key': ('Cko-Idempotency-Key', value),
        'custom header': ('Signature', value),
    }[location]
    assert headers[expected[0]] == expected[1]


def _http_layer_accepts(value):
    """Whether requests prepares the header and http.client puts it, as the installed versions do."""
    try:
        requests.Request('GET', 'http://127.0.0.1:9/', headers={'X-Value': value}).prepare()
        http.client.HTTPConnection('127.0.0.1', 9).putrequest('GET', '/')
        connection = http.client.HTTPConnection('127.0.0.1', 9)
        connection.putrequest('GET', '/')
        connection.putheader('X-Value', value)
    except ValueError:
        return False
    return True


@pytest.mark.parametrize('case', ACCEPTED)
def test_should_accept_a_header_value_the_http_layer_accepts(case):
    assert _http_layer_accepts(ACCEPTED[case])


@pytest.mark.parametrize('case', REFUSED)
def test_should_refuse_a_header_value_the_http_layer_refuses(case):
    assert not _http_layer_accepts(REFUSED[case])


def test_should_keep_the_sdk_headers_when_every_value_is_valid():
    http_client = _recording_http_client()

    _request_with('idempotency key', 'idem-123', http_client)

    headers = http_client.request.call_args.kwargs['headers']
    assert headers['Authorization'] == 'Bearer sk_sbox_m73dzbpy7cf3gfd46xr4yj5xo4e'
    assert headers['Accept'] == 'application/json'
    assert headers['Content-Type'] == 'application/json'
    assert headers['User-Agent'].startswith('checkout-sdk-python/')
    assert headers['Cko-Idempotency-Key'] == 'idem-123'


@pytest.mark.parametrize('value', [12345, ['a'], object()])
@pytest.mark.parametrize('location', ['previous key', 'session secret', 'idempotency key'])
def test_should_refuse_a_header_value_that_is_not_text(location, value):
    http_client = _recording_http_client()
    with pytest.raises(CheckoutArgumentException) as excinfo:
        _request_with(location, value, http_client)

    assert str(excinfo.value) == 'Invalid header value'
    http_client.request.assert_not_called()


@pytest.mark.parametrize('error, expected', [
    (ValueError("Invalid header value b'" + MARKER + "\\r\\n'"), 'Request failed (ValueError)'),
    (UnicodeEncodeError('latin-1', MARKER + '\u20ac', 15, 16, 'ordinal not in range(256)'),
     'Request failed (UnicodeEncodeError)'),
    (requests.exceptions.InvalidHeader('Invalid return character in header value: ' + repr(MARKER + '\n')),
     'Request failed (InvalidHeader)'),
    (requests.exceptions.InvalidURL('Failed to parse: http://' + MARKER),
     'Request failed (InvalidURL)'),
])
def test_should_report_a_value_error_of_the_http_client_with_a_fixed_message(error, expected, caplog):
    http_client = _recording_http_client()
    http_client.request.side_effect = error

    with caplog.at_level(logging.DEBUG):
        with pytest.raises(CheckoutException) as excinfo:
            _request_with('idempotency key', 'idem-123', http_client)

    assert str(excinfo.value) == expected
    assert excinfo.value.__cause__ is None
    assert excinfo.value.__context__ is None
    _assert_names_no_value(excinfo.value, caplog)


@pytest.mark.parametrize('configure', [
    pytest.param(lambda session: setattr(session, 'auth', ('user', MARKER + '\u20ac')), id='session auth'),
    pytest.param(lambda session: session.headers.update({'X-Proxy-Token': MARKER + '\u20ac'}), id='session header'),
])
def test_should_report_a_value_the_real_http_client_does_not_accept_with_a_fixed_message(configure, caplog):
    session = requests.Session()
    session.trust_env = False
    configure(session)

    with caplog.at_level(logging.DEBUG):
        with pytest.raises(CheckoutException) as excinfo:
            # Plain HTTP on the loopback address: the request is built before any connection is opened.
            _request_with('idempotency key', 'idem-123', session, base_uri='http://127.0.0.1:9/')

    assert str(excinfo.value) == 'Request failed (UnicodeEncodeError)'
    assert excinfo.value.__cause__ is None
    assert excinfo.value.__context__ is None
    _assert_names_no_value(excinfo.value, caplog)
