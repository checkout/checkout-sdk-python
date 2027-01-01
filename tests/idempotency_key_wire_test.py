from unittest.mock import MagicMock

import pytest

from checkout_sdk.api_client import ApiClient
from checkout_sdk.issuing.issuing_client import IssuingClient
from checkout_sdk.payments.setups.setups_client import PaymentSetupsClient


# Exercises the REAL ApiClient header path with a recording HTTP client, so no request leaves the machine.
# It asserts what the SDK sends; it says nothing about how the server deduplicates.
OPERATIONS = [
    (PaymentSetupsClient, 'create_payment_setup', ({},), '/payments/setups'),
    (PaymentSetupsClient, 'confirm_payment_setup', ('pse_1', 'card'), '/payments/setups/pse_1/confirm/card'),
    (IssuingClient, 'create_card', ({},), '/issuing/cards'),
    (IssuingClient, 'create_control', ({},), '/issuing/controls'),
]


def _build(mock_sdk_configuration, client_class):
    api_client = ApiClient(configuration=mock_sdk_configuration,
                           base_uri=mock_sdk_configuration.environment.base_uri)
    http_client = MagicMock()
    http_client.request.return_value = MagicMock(status_code=201, text='', headers={})
    api_client._http_client = http_client

    authorization = MagicMock()
    authorization.get_authorization_header.return_value = 'Bearer test'

    client = client_class(api_client=api_client, configuration=mock_sdk_configuration)
    client._sdk_authorization = lambda *args, **kwargs: authorization
    return client, http_client


def _sent(http_client):
    return [call.kwargs for call in http_client.request.call_args_list]


@pytest.mark.parametrize('client_class, method, args, path', OPERATIONS)
class TestIdempotencyKeyReachesTheWire:

    def test_supplied_key_is_sent(self, mock_sdk_configuration, client_class, method, args, path):
        client, http_client = _build(mock_sdk_configuration, client_class)

        getattr(client, method)(*args, idempotency_key='key-1')

        sent = _sent(http_client)[0]
        assert sent['method'] == 'POST'
        assert sent['url'].endswith(path)
        assert sent['headers']['Cko-Idempotency-Key'] == 'key-1'

    def test_existing_call_sends_no_key(self, mock_sdk_configuration, client_class, method, args, path):
        client, http_client = _build(mock_sdk_configuration, client_class)

        getattr(client, method)(*args)

        sent = _sent(http_client)[0]
        assert sent['url'].endswith(path)
        assert 'Cko-Idempotency-Key' not in sent['headers']

    def test_each_call_sends_only_its_own_key(self, mock_sdk_configuration, client_class, method, args, path):
        client, http_client = _build(mock_sdk_configuration, client_class)

        getattr(client, method)(*args, idempotency_key='key-1')
        getattr(client, method)(*args, idempotency_key='key-2')
        getattr(client, method)(*args)

        keys = [sent['headers'].get('Cko-Idempotency-Key') for sent in _sent(http_client)]
        assert keys == ['key-1', 'key-2', None]
        assert len({sent['data'] for sent in _sent(http_client)}) == 1  # a key never changes the body
