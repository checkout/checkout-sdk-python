import traceback
from unittest.mock import MagicMock

import pytest

from checkout_sdk.checkout_sdk import CheckoutSdk
from checkout_sdk.environment import Environment
from checkout_sdk.exception import CheckoutArgumentException
from checkout_sdk.http_client_interface import HttpClientBuilderInterface

DEFAULT_SECRET_KEY = 'sk_sbox_m73dzbpy7cf3gfd46xr4yj5xo4e'
DEFAULT_PUBLIC_KEY = 'pk_sbox_xg66bnn6tpspd6pt3psc7otrqa='
PREVIOUS_SECRET_KEY = 'sk_test_fde517a8-3f01-41ef-b4bd-4282384b0a64'
PREVIOUS_PUBLIC_KEY = 'pk_test_fe70ff27-7c32-4ce1-ae90-5691a188ee7b'

# One character per case, added at the end of a valid key; a few also at the start and in the middle.
CHARACTERS = {
    'line feed': '\n',
    'carriage return': '\r',
    'crlf': '\r\n',
    'tab': '\t',
    'space': ' ',
    'nul': '\x00',
    'vertical tab': '\x0b',
    'form feed': '\x0c',
    'del': '\x7f',
    'nel': '\x85',
    'no-break space': '\xa0',
    'line separator': '\u2028',
    'paragraph separator': '\u2029',
    'right-to-left override': '\u202e',
    'zero width space': '\u200b',
    'byte order mark': '\ufeff',
    'full-width letter': '\uff41',
    'latin letter': '\xe9',
}


class _RecordingHttpClientBuilder(HttpClientBuilderInterface):

    def __init__(self):
        response = MagicMock()
        response.text = ''
        response.status_code = 200
        response.headers = {}
        self.client = MagicMock()
        self.client.request.return_value = response

    def get_client(self):
        return self.client


def _default_builder(secret_key=DEFAULT_SECRET_KEY, public_key=None, http_client_builder=None):
    builder = CheckoutSdk.builder() \
        .secret_key(secret_key) \
        .environment(Environment.sandbox()) \
        .environment_subdomain('abc123')
    if public_key is not None:
        builder.public_key(public_key)
    if http_client_builder is not None:
        builder.http_client_builder(http_client_builder)
    return builder


def _previous_builder(secret_key=PREVIOUS_SECRET_KEY, public_key=None, http_client_builder=None):
    builder = CheckoutSdk.builder().previous() \
        .secret_key(secret_key) \
        .environment(Environment.sandbox())
    if public_key is not None:
        builder.public_key(public_key)
    if http_client_builder is not None:
        builder.http_client_builder(http_client_builder)
    return builder


KEY_KINDS = {
    'default secret': (lambda key: _default_builder(secret_key=key), DEFAULT_SECRET_KEY, 'invalid secret key'),
    'default public': (lambda key: _default_builder(public_key=key), DEFAULT_PUBLIC_KEY, 'invalid public key'),
    'previous secret': (lambda key: _previous_builder(secret_key=key), PREVIOUS_SECRET_KEY, 'invalid secret key'),
    'previous public': (lambda key: _previous_builder(public_key=key), PREVIOUS_PUBLIC_KEY, 'invalid public key'),
}


def _assert_names_no_key(error, key):
    rendered = ''.join(traceback.format_exception(type(error), error, error.__traceback__))
    for text in (str(error), repr(error), repr(error.args), rendered):
        assert key not in text


def _variants(key, character):
    middle = len(key) // 2
    return {
        'end': key + character,
        'start': character + key,
        'middle': key[:middle] + character + key[middle:],
    }


@pytest.mark.parametrize('kind', KEY_KINDS)
def test_should_accept_a_key_in_the_documented_format(kind):
    builder, key, _ = KEY_KINDS[kind]
    assert builder(key).build() is not None


POSITIONS = [(character, 'end') for character in CHARACTERS] + [
    (character, position) for character in ('line feed', 'right-to-left override', 'latin letter')
    for position in ('start', 'middle')]


@pytest.mark.parametrize('character, position', POSITIONS)
@pytest.mark.parametrize('kind', KEY_KINDS)
def test_should_refuse_a_key_outside_the_documented_format(kind, character, position):
    builder, key, message = KEY_KINDS[kind]
    with pytest.raises(CheckoutArgumentException) as excinfo:
        builder(_variants(key, CHARACTERS[character])[position]).build()
    assert str(excinfo.value) == message
    _assert_names_no_key(excinfo.value, key)


@pytest.mark.parametrize('replacement', ['\xe9', '\u0661', '\uff41', '\u00b2'])
@pytest.mark.parametrize('kind', ['previous secret', 'previous public'])
def test_should_refuse_a_previous_key_with_a_letter_or_digit_outside_ascii(kind, replacement):
    builder, key, message = KEY_KINDS[kind]
    # Same length as the valid key: one ASCII character of a group replaced.
    with pytest.raises(CheckoutArgumentException) as excinfo:
        builder(key[:9] + replacement + key[10:]).build()
    assert str(excinfo.value) == message


@pytest.mark.parametrize('kind', ['previous secret', 'previous public'])
def test_should_accept_a_previous_key_with_ascii_letters_digits_and_underscore(kind):
    builder, key, _ = KEY_KINDS[kind]
    assert builder(key[:len('sk_test_')] + 'AB_cd019-AZaz-0_9Z-zz_0-ABCDEF_12345').build() is not None


@pytest.mark.parametrize('value', [12345, b'sk_sbox_m73dzbpy7cf3gfd46xr4yj5xo4e', ['sk'], object()])
@pytest.mark.parametrize('kind', KEY_KINDS)
def test_should_refuse_a_key_that_is_not_text(kind, value):
    builder, _, message = KEY_KINDS[kind]
    with pytest.raises(CheckoutArgumentException) as excinfo:
        builder(value).build()
    assert str(excinfo.value) == message


class _LooksEmpty(str):
    """A str subclass that reports no length and equality with the empty str."""

    def __len__(self):
        return 0

    def __bool__(self):
        return False

    def __eq__(self, other):
        return other == '' or str.__eq__(self, other)

    def __hash__(self):
        return str.__hash__(self)


@pytest.mark.parametrize('value', [0, False, [], b'', _LooksEmpty('pk_NOT_A_KEY')])
@pytest.mark.parametrize('kind', ['default public', 'previous public'])
def test_should_refuse_a_public_key_that_is_not_empty_text(kind, value):
    builder, _, message = KEY_KINDS[kind]
    with pytest.raises(CheckoutArgumentException) as excinfo:
        builder(value).build()
    assert str(excinfo.value) == message


@pytest.mark.parametrize('kind', ['default public', 'previous public'])
@pytest.mark.parametrize('value', [None, ''])
def test_should_build_without_a_public_key_when_none_is_given(kind, value):
    builder, _, _ = KEY_KINDS[kind]
    assert builder(value).build() is not None


class _ChangingKey(str):
    """A str subclass that overrides its text operations."""

    def __str__(self):
        return 'changed'

    def __add__(self, other):
        return 'changed'

    def __radd__(self, other):
        return 'changed'

    def encode(self, *args, **kwargs):
        return b'changed'

    def strip(self, *args):
        return 'changed'


@pytest.mark.parametrize('platform', ['default', 'previous'])
def test_should_send_the_key_text_that_was_checked(platform):
    http_client_builder = _RecordingHttpClientBuilder()
    if platform == 'default':
        key, expected = DEFAULT_SECRET_KEY, 'Bearer ' + DEFAULT_SECRET_KEY
        api = _default_builder(secret_key=_ChangingKey(key), http_client_builder=http_client_builder).build()
    else:
        key, expected = PREVIOUS_SECRET_KEY, PREVIOUS_SECRET_KEY
        api = _previous_builder(secret_key=_ChangingKey(key), http_client_builder=http_client_builder).build()

    api.payments.get_payment_details('pay_123')

    authorization = http_client_builder.client.request.call_args.kwargs['headers']['Authorization']
    assert authorization == expected
    assert type(authorization) is str
