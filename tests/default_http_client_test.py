import json

from requests import Response, Session
from requests.adapters import HTTPAdapter

from checkout_sdk.checkout_sdk import CheckoutSdk
from checkout_sdk.default_http_client import DefaultHttpClientBuilder, DefaultTimeoutSession, \
    DEFAULT_CONNECT_TIMEOUT, DEFAULT_READ_TIMEOUT
from checkout_sdk.http_client_interface import HttpClientBuilderInterface


def ok_response(request):
    response = Response()
    response.status_code = 200
    response.request = request
    response.url = request.url
    response.headers['Content-Type'] = 'application/json'
    response._content = json.dumps({'id': 'pay_123'}).encode('utf-8')
    return response


def stub_transport(mocker):
    # Only the transport is stubbed: the session merges its settings into the request, so the
    # test sees the timeout the socket would get.
    return mocker.patch.object(HTTPAdapter, 'send', autospec=True,
                               side_effect=lambda adapter, request, **kwargs: ok_response(request))


class CustomHttpClientBuilder(HttpClientBuilderInterface):

    def __init__(self):
        self.session = Session()

    def get_client(self) -> Session:
        return self.session


def sdk_builder():
    return CheckoutSdk.builder() \
        .secret_key('sk_sbox_m73dzbpy7cf3gfd46xr4yj5xo4e') \
        .environment_subdomain('123domain')


def test_default_timeouts_are_10_seconds_to_connect_and_60_seconds_to_read():
    assert DEFAULT_CONNECT_TIMEOUT == 10
    assert DEFAULT_READ_TIMEOUT == 60


def test_should_apply_the_default_timeouts_to_every_request_of_the_default_session(mocker):
    send = stub_transport(mocker)
    session = DefaultHttpClientBuilder().get_client()

    session.request(method='POST', url='https://api.sandbox.checkout.com/payments')
    session.get('https://api.sandbox.checkout.com/payments/pay_123')

    assert isinstance(session, DefaultTimeoutSession)
    assert [call.kwargs['timeout'] for call in send.call_args_list] == [
        (DEFAULT_CONNECT_TIMEOUT, DEFAULT_READ_TIMEOUT), (DEFAULT_CONNECT_TIMEOUT, DEFAULT_READ_TIMEOUT)]


def test_should_keep_a_timeout_passed_to_the_request_of_the_default_session(mocker):
    send = stub_transport(mocker)

    DefaultHttpClientBuilder().get_client().request(method='GET', url='https://api.sandbox.checkout.com/',
                                                    timeout=5)

    assert send.call_args.kwargs['timeout'] == 5


def test_should_keep_a_timeout_passed_by_position_to_the_request_of_the_default_session(mocker):
    send = stub_transport(mocker)

    DefaultTimeoutSession().request('GET', 'https://example.com/', None, None, None, None, None, None, 7)

    assert send.call_args.kwargs['timeout'] == 7


def test_should_send_sdk_requests_with_the_default_timeouts_when_no_http_client_builder_is_set(mocker):
    send = stub_transport(mocker)

    sdk_builder().build().payments.get_payment_details('pay_123')

    assert send.call_count == 1
    assert send.call_args.kwargs['timeout'] == (DEFAULT_CONNECT_TIMEOUT, DEFAULT_READ_TIMEOUT)


def test_should_leave_the_session_of_a_custom_http_client_builder_untouched(mocker):
    send = stub_transport(mocker)
    http_client_builder = CustomHttpClientBuilder()

    sdk = sdk_builder().http_client_builder(http_client_builder).build()
    sdk.payments.get_payment_details('pay_123')

    assert type(http_client_builder.session) is Session
    assert send.call_count == 1
    assert send.call_args.kwargs['timeout'] is None
