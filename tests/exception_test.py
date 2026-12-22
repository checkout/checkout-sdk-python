import traceback

import pytest
import requests
from unittest.mock import MagicMock, Mock
from checkout_sdk.api_client import ApiClient
from checkout_sdk.exception import (
    CheckoutException,
    CheckoutArgumentException,
    CheckoutAuthorizationException,
    CheckoutApiException
)
from checkout_sdk.authorization_type import AuthorizationType
from checkout_sdk.utils import map_to_http_metadata


def test_checkout_exception():
    with pytest.raises(CheckoutException) as exc_info:
        raise CheckoutException("Test message")
    exception = exc_info.value
    assert str(exception) == "Test message"


def test_checkout_argument_exception():
    with pytest.raises(CheckoutArgumentException) as exc_info:
        raise CheckoutArgumentException("Argument error occurred")
    exception = exc_info.value
    assert str(exception) == "Argument error occurred"


def test_checkout_argument_exception_no_message():
    with pytest.raises(CheckoutArgumentException) as exc_info:
        raise CheckoutArgumentException()
    exception = exc_info.value
    assert str(exception) == ""


def test_checkout_authorization_exception():
    with pytest.raises(CheckoutAuthorizationException) as exc_info:
        raise CheckoutAuthorizationException("Authorization error occurred")
    exception = exc_info.value
    assert str(exception) == "Authorization error occurred"


def test_invalid_authorization():
    auth_type = Mock(spec=AuthorizationType)
    auth_type.name = "SECRET_KEY"
    with pytest.raises(CheckoutAuthorizationException) as exc_info:
        CheckoutAuthorizationException.invalid_authorization(auth_type)
    assert "SECRET_KEY authorization type" in str(exc_info.value)


def test_invalid_key():
    key_type = Mock(spec=AuthorizationType)
    key_type.name = "PUBLIC_KEY"
    with pytest.raises(CheckoutAuthorizationException) as exc_info:
        CheckoutAuthorizationException.invalid_key(key_type)
    assert "PUBLIC_KEY is required for this operation" in str(exc_info.value)


@pytest.mark.parametrize("auth_type_name", ["SECRET_KEY", "PUBLIC_KEY", "CUSTOM_KEY"])
def test_invalid_authorization_various_types(auth_type_name):
    auth_type = Mock(spec=AuthorizationType)
    auth_type.name = auth_type_name
    with pytest.raises(CheckoutAuthorizationException) as exc_info:
        CheckoutAuthorizationException.invalid_authorization(auth_type)
    assert f"{auth_type_name} authorization type" in str(exc_info.value)


def test_checkout_api_exception():
    response = Mock()
    response.status_code = 400
    response.text = '{"error_type": "request_invalid", "error_codes": ["invalid_field"], "request_id": "req_123456"}'
    response.json.return_value = {
        "error_type": "request_invalid",
        "error_codes": ["invalid_field"],
        "request_id": "req_123456"
    }
    response.headers = {}

    with pytest.raises(CheckoutApiException) as exc_info:
        raise CheckoutApiException(response)
    exception = exc_info.value
    assert exception.http_metadata.status_code == 400
    assert exception.error_type == "request_invalid"
    assert exception.error_details == ["invalid_field"]
    assert exception.request_id == "req_123456"


def test_checkout_api_exception_without_error_details():
    response = Mock()
    response.status_code = 500
    response.text = '{"message": "Internal Server Error", "request_id": "req_789012"}'
    response.json.return_value = {
        "message": "Internal Server Error",
        "request_id": "req_789012"
    }
    response.headers = {}

    with pytest.raises(CheckoutApiException) as exc_info:
        raise CheckoutApiException(response)
    exception = exc_info.value
    assert exception.http_metadata.status_code == 500
    assert exception.error_type is None
    assert exception.error_details is None
    assert exception.request_id == "req_789012"


def test_checkout_api_exception_empty_response():
    response = Mock()
    response.status_code = 404
    response.text = ''
    response.headers = {'Cko-Request-Id': 'header_req_345678'}

    with pytest.raises(CheckoutApiException) as exc_info:
        raise CheckoutApiException(response)
    exception = exc_info.value
    assert exception.http_metadata.status_code == 404
    assert exception.error_type is None
    assert exception.error_details is None
    assert exception.request_id == "header_req_345678"


def test_checkout_api_exception_non_json_response():
    response = Mock()
    response.status_code = 502
    response.text = 'Bad Gateway'
    response.json.side_effect = ValueError("No JSON object could be decoded")
    response.headers = {'Cko-Request-Id': 'header_req_502502'}

    with pytest.raises(CheckoutApiException) as exc_info:
        raise CheckoutApiException(response)
    exception = exc_info.value
    assert exception.http_metadata.status_code == 502
    assert exception.error_type is None
    assert exception.error_details is None
    assert exception.request_id == "header_req_502502"


def test_checkout_api_exception_request_id_from_header_fallback():
    response = Mock()
    response.status_code = 400
    response.text = '{"error_type": "request_invalid", "error_codes": ["invalid_field"]}'
    response.json.return_value = {
        "error_type": "request_invalid",
        "error_codes": ["invalid_field"]
    }
    response.headers = {'Cko-Request-Id': '0120e756-6d00-453c-a398-ff1643f9a873'}

    with pytest.raises(CheckoutApiException) as exc_info:
        raise CheckoutApiException(response)
    exception = exc_info.value
    assert exception.request_id == "0120e756-6d00-453c-a398-ff1643f9a873"
    assert exception.error_type == "request_invalid"
    assert exception.error_details == ["invalid_field"]


def test_checkout_api_exception_no_request_id_anywhere():
    response = Mock()
    response.status_code = 400
    response.text = '{"error_type": "request_invalid"}'
    response.json.return_value = {"error_type": "request_invalid"}
    response.headers = {}  # Sin Cko-Request-Id

    with pytest.raises(CheckoutApiException) as exc_info:
        raise CheckoutApiException(response)
    exception = exc_info.value
    assert exception.request_id is None
    assert exception.error_type == "request_invalid"


@pytest.mark.parametrize("status_code", [400, 401, 403, 404, 500])
def test_checkout_api_exception_various_status_codes(status_code):
    response = Mock()
    response.status_code = status_code
    response.text = ''
    response.headers = {'Cko-Request-Id': f'req_{status_code}'}

    with pytest.raises(CheckoutApiException) as exc_info:
        raise CheckoutApiException(response)
    exception = exc_info.value
    assert exception.http_metadata.status_code == status_code
    assert exception.request_id == f'req_{status_code}'


def test_map_to_http_metadata():
    response = Mock()
    response.status_code = 200
    response.headers = {'Content-Type': 'application/json'}

    metadata = map_to_http_metadata(response)
    assert metadata.status_code == 200
    assert metadata.headers == {'Content-Type': 'application/json'}


def test_checkout_api_exception_message():
    response = Mock()
    response.status_code = 400
    response.text = '{"error_type": "invalid_request", "error_codes": ["bad_request"], "request_id": "msg_req_400"}'
    response.json.return_value = {
        "error_type": "invalid_request",
        "error_codes": ["bad_request"],
        "request_id": "msg_req_400"
    }
    response.headers = {}

    with pytest.raises(CheckoutApiException) as exc_info:
        raise CheckoutApiException(response)
    exception = exc_info.value
    expected_message = "The API response status code (400) does not indicate success."
    assert str(exception) == expected_message
    assert exception.request_id == "msg_req_400"


def test_checkout_api_exception_no_response_text():
    response = Mock()
    response.status_code = 400
    response.text = None
    response.headers = {'Cko-Request-Id': 'no_text_req_id'}

    with pytest.raises(CheckoutApiException) as exc_info:
        raise CheckoutApiException(response)
    exception = exc_info.value
    assert exception.http_metadata.status_code == 400
    assert exception.error_type is None
    assert exception.error_details is None
    assert exception.request_id == "no_text_req_id"


def test_checkout_api_exception_logs_on_json_parse_error(caplog):
    response = Mock()
    response.status_code = 502
    response.text = 'Bad Gateway'
    response.json.side_effect = ValueError("No JSON object could be decoded")
    response.headers = {'Cko-Request-Id': 'header_req_logging'}

    with caplog.at_level("ERROR"):
        with pytest.raises(CheckoutApiException):
            raise CheckoutApiException(response)

    assert any("Failed to parse response JSON payload" in m for m in caplog.messages)


def _api_client_failing_with(error):
    configuration = MagicMock()
    configuration.http_client.request.side_effect = error
    api_client = ApiClient(configuration=configuration, base_uri='https://api.sandbox.checkout.com/')
    authorization = MagicMock()
    authorization.get_authorization_header.return_value = 'Bearer test'
    return api_client, authorization


@pytest.mark.parametrize('error, expected', [
    (requests.exceptions.ConnectTimeout('Connection to api.checkout.com timed out'),
     'Request timed out'),
    (requests.exceptions.ConnectionError(
        'Max retries exceeded with url: /payments?token=secret-marker-query'),
     'Connection failed'),
    (requests.exceptions.ReadTimeout('Read timed out. (read timeout=30)'),
     'Request timed out'),
])
def test_checkout_exception_uses_a_fixed_message_for_a_transport_error(error, expected):
    # The transport error's own text can include the host or the request URL.
    api_client, authorization = _api_client_failing_with(error)

    with pytest.raises(CheckoutException) as exc_info:
        api_client.get('/payments/pay_123', authorization)

    assert str(exc_info.value) == expected
    assert 'api.checkout.com' not in str(exc_info.value)
    assert 'secret-marker-query' not in str(exc_info.value)
    assert exc_info.value.__cause__ is error


def test_checkout_exception_keeps_strerror_of_an_os_error():
    error = FileNotFoundError(2, 'No such file or directory')
    api_client, authorization = _api_client_failing_with(error)

    with pytest.raises(CheckoutException) as exc_info:
        api_client.get('/payments/pay_123', authorization)

    assert str(exc_info.value) == 'No such file or directory'


def test_checkout_exception_omits_authorization_and_query_markers():
    header_marker = 'secret-marker-auth'
    query_marker = 'secret-marker-query'
    invalid_header = _invalid_authorization_header(header_marker)
    assert header_marker in str(invalid_header)

    api_client, authorization = _api_client_failing_with(invalid_header)
    with pytest.raises(CheckoutException) as exc_info:
        api_client.get('/payments', authorization)

    assert header_marker not in str(exc_info.value)
    assert str(exc_info.value) == 'Request failed (InvalidHeader)'
    assert exc_info.value.__cause__ is None
    assert exc_info.value.__context__ is None
    rendered = ''.join(traceback.format_exception(type(exc_info.value), exc_info.value,
                                                  exc_info.value.__traceback__))
    assert header_marker not in rendered

    def request(url, params=None, **_kwargs):
        raise requests.exceptions.ConnectionError(
            'Max retries exceeded with url: ' + url + '?token=' + params['token'])

    configuration = MagicMock()
    configuration.http_client.request.side_effect = request
    api_client = ApiClient(configuration=configuration, base_uri='https://api.sandbox.checkout.com/')
    authorization = MagicMock()
    authorization.get_authorization_header.return_value = 'Bearer test'

    with pytest.raises(CheckoutException) as exc_info:
        api_client.get('/payments', authorization, params={'token': query_marker})

    assert query_marker not in str(exc_info.value)
    assert str(exc_info.value) == 'Connection failed'


def test_checkout_exception_does_not_copy_a_bare_oserror_message():
    error = OSError('secret-marker-os')
    api_client, authorization = _api_client_failing_with(error)

    with pytest.raises(CheckoutException) as exc_info:
        api_client.get('/payments/pay_123', authorization)

    assert 'secret-marker-os' not in str(exc_info.value)
    assert str(exc_info.value) == 'Request failed (OSError)'
    assert exc_info.value.__cause__ is error


def _invalid_authorization_header(marker):
    try:
        requests.Request(
            'GET',
            'https://api.sandbox.checkout.com/payments',
            headers={'Authorization': 'Bearer ' + marker + '\r\n'},
        ).prepare()
    except requests.exceptions.InvalidHeader as err:
        return err
    raise AssertionError('requests did not reject the Authorization value')
