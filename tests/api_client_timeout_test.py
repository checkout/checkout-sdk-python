import time

import pytest
from requests.exceptions import Timeout

from checkout_sdk import default_http_client
from checkout_sdk.api_client import ApiClient
from checkout_sdk.checkout_configuration import CheckoutConfiguration
from checkout_sdk.default_http_client import DefaultHttpClientBuilder
from checkout_sdk.environment import Environment
from checkout_sdk.exception import CheckoutException
from checkout_sdk.platform_type import PlatformType
from checkout_sdk.sdk_authorization import SdkAuthorization
from tests.checkout_test_utils import unresponsive_server


def test_should_raise_a_checkout_exception_when_the_api_does_not_answer_in_time(monkeypatch):
    # The real default session against a server that never answers, with a short read bound.
    monkeypatch.setattr(default_http_client, 'DEFAULT_READ_TIMEOUT', 0.5)
    configuration = CheckoutConfiguration(None, Environment.sandbox(), DefaultHttpClientBuilder().get_client())

    with unresponsive_server() as base_uri:
        api_client = ApiClient(configuration, base_uri + '/')
        started = time.monotonic()
        with pytest.raises(CheckoutException) as excinfo:
            api_client.get('payments/pay_123', SdkAuthorization(PlatformType.DEFAULT, 'sk_test'))
        elapsed = time.monotonic() - started

    assert type(excinfo.value) is CheckoutException
    assert isinstance(excinfo.value.__cause__, Timeout)
    assert elapsed < 5
