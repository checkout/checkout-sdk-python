import json
from datetime import datetime, timezone

from checkout_sdk.json_serializer import JsonSerializer
from checkout_sdk.common.common import AmountAllocations, Commission, CustomerRetry, Phone
from checkout_sdk.common.enums import Currency
from checkout_sdk.payments.payments import AuthorizationType, BillingDescriptor, PaymentIndividualSender, \
    PaymentPlan, PaymentRecipient, PaymentType, ProcessingSettings, RiskRequest, ShippingDetails, ThreeDsRequest
from checkout_sdk.payments.sessions.sessions import BillingAddress, Instruction, InstructionPurpose, Item, Locale, \
    PaymentMethodsType, PaymentSessionsRequest, SessionBilling, SessionPaymentCustomerRequest, \
    SessionPaymentMethodConfiguration, StoredCardConfiguration, SubmitPaymentSessionRequest


def _serialize(obj):
    return json.loads(json.dumps(obj, cls=JsonSerializer))


class TestSubmitPaymentSessionRequestSerialization:
    """amount_allocations was added to SubmitPaymentSessionsRequest by the 2026-08-21 spec change.

    These tests are the only thing that proves the wire name is amount_allocations and that an
    unset field stays out of the body. The SDK serializes by reflecting over instance attributes,
    so a declared-but-unset attribute can leak as null depending on the serializer's null
    handling; the API rejects an explicit null on this field.

    Values are the field-level examples from shared/swagger-latest.json.
    """

    def test_should_serialize_amount_allocations_with_all_item_fields(self):
        commission = Commission()
        commission.amount = 10
        commission.percentage = 12.5

        allocation = AmountAllocations()
        allocation.id = 'ent_w4jelhppmfiufdnatam37wrfc4'
        allocation.amount = 1
        allocation.reference = 'ORD-123A'
        allocation.commission = commission

        request = SubmitPaymentSessionRequest()
        request.session_data = 'session_data_token'
        request.amount_allocations = [allocation]

        assert _serialize(request) == {
            'session_data': 'session_data_token',
            'amount_allocations': [{
                'id': 'ent_w4jelhppmfiufdnatam37wrfc4',
                'amount': 1,
                'reference': 'ORD-123A',
                'commission': {'amount': 10, 'percentage': 12.5},
            }]
        }

    def test_should_serialize_amount_allocations_with_only_required_item_fields(self):
        # The item's `required` list is [id, amount]; reference and commission must not appear
        # as nulls when they are not set.
        allocation = AmountAllocations()
        allocation.id = 'ent_w4jelhppmfiufdnatam37wrfc4'
        allocation.amount = 1

        request = SubmitPaymentSessionRequest()
        request.amount_allocations = [allocation]

        assert _serialize(request) == {
            'amount_allocations': [{'id': 'ent_w4jelhppmfiufdnatam37wrfc4', 'amount': 1}]
        }

    def test_deprecated_ip_address_still_serializes(self):
        # Deprecated in the API; kept until the next major version with the same wire name.
        request = SubmitPaymentSessionRequest()
        request.session_data = 'session_data_token'
        request.ip_address = '90.197.169.245'

        assert _serialize(request) == {'session_data': 'session_data_token', 'ip_address': '90.197.169.245'}

    def test_should_omit_amount_allocations_when_unset(self):
        # The field is optional with minItems 1: sending `"amount_allocations": null` or an empty
        # array is not the same as omitting it, and the API rejects both.
        request = SubmitPaymentSessionRequest()
        request.session_data = 'session_data_token'

        serialized = _serialize(request)

        assert serialized == {'session_data': 'session_data_token'}
        assert 'amount_allocations' not in serialized


# PaymentInterfacesPaymentMethodEnum values, used by enabled_payment_methods and
# disabled_payment_methods of POST /payment-sessions.
SPEC_PAYMENT_METHODS = [
    'alipay_cn', 'alipay_hk', 'alma', 'applepay', 'bancontact', 'benefit', 'bizum', 'blik', 'card',
    'dana', 'eps', 'gcash', 'googlepay', 'ideal', 'kakaopay', 'klarna', 'knet', 'mbway', 'mobilepay',
    'multibanco', 'octopus', 'p24', 'paynow', 'paypal', 'plaid', 'qpay', 'sepa', 'stcpay',
    'stored_card', 'swish', 'tabby', 'tamara', 'tng', 'truemoney', 'twint', 'vipps', 'wechatpay',
]

# Supported by the API and kept on purpose, although the public specification does not list it.
SDK_ONLY_PAYMENT_METHODS = ['remember_me']


class TestPaymentMethodsType:

    def test_should_match_the_specification_values_plus_sdk_only_values(self):
        assert sorted(member.value for member in PaymentMethodsType) == \
            sorted(SPEC_PAYMENT_METHODS + SDK_ONLY_PAYMENT_METHODS)


class TestPaymentSessionsRequestSerialization:

    def test_should_serialize_new_payment_methods_in_enabled_and_disabled_payment_methods(self):
        request = PaymentSessionsRequest()
        request.enabled_payment_methods = [PaymentMethodsType.BLIK, PaymentMethodsType.SWISH]
        request.disabled_payment_methods = [PaymentMethodsType.OCTOPUS]

        assert _serialize(request) == {
            'enabled_payment_methods': ['blik', 'swish'],
            'disabled_payment_methods': ['octopus'],
        }

    def test_should_serialize_every_payment_method_value(self):
        request = PaymentSessionsRequest()
        request.enabled_payment_methods = list(PaymentMethodsType)
        request.disabled_payment_methods = list(PaymentMethodsType)

        serialized = _serialize(request)

        expected = [member.value for member in PaymentMethodsType]
        assert serialized['enabled_payment_methods'] == expected
        assert serialized['disabled_payment_methods'] == expected

    def test_should_serialize_the_field_examples_of_the_specification(self):
        request = PaymentSessionsRequest()
        request.enabled_payment_methods = [PaymentMethodsType.CARD, PaymentMethodsType.APPLEPAY,
                                           PaymentMethodsType.GOOGLEPAY]
        request.disabled_payment_methods = [PaymentMethodsType.EPS, PaymentMethodsType.IDEAL,
                                            PaymentMethodsType.KNET]

        assert _serialize(request) == {
            'enabled_payment_methods': ['card', 'applepay', 'googlepay'],
            'disabled_payment_methods': ['eps', 'ideal', 'knet'],
        }

    def test_should_serialize_all_properties(self):
        address = BillingAddress()
        address.country = 'GB'
        billing = SessionBilling()
        billing.address = address

        billing_descriptor = BillingDescriptor()
        billing_descriptor.name = 'SUPERHEROES.COM'
        billing_descriptor.city = 'GOTHAM'

        customer = SessionPaymentCustomerRequest()
        customer.email = 'jia.tsang@example.com'

        shipping_phone = Phone()
        shipping_phone.country_code = '+1'
        shipping_phone.number = '415 555 2671'
        shipping = ShippingDetails()
        shipping.phone = shipping_phone

        recipient = PaymentRecipient()
        recipient.account_number = '5555554444'

        processing = ProcessingSettings()
        processing.aft = True

        instruction = Instruction()
        instruction.purpose = InstructionPurpose.DONATIONS

        stored_card = StoredCardConfiguration()
        stored_card.customer_id = 'cus_y3oqhf46pyzuxjbcn2giaqnb44'
        stored_card.instrument_ids = ['src_wmlfc3zyhqzehihu7giusaaawu', 'src_nwd3m4in3hkuddfpjsaevunhdy']
        stored_card.default_instrument_id = 'src_wmlfc3zyhqzehihu7giusaaawu'
        payment_method_configuration = SessionPaymentMethodConfiguration()
        payment_method_configuration.stored_card = stored_card

        item = Item()
        item.name = 'Gold Necklace'
        item.quantity = 1
        item.unit_price = 1000
        item.reference = '858818ac'
        item.commodity_code = 'DEF123'
        item.unit_of_measure = 'metres'
        item.total_amount = 1000
        item.tax_amount = 1000
        item.discount_amount = 1000
        item.url = 'https://example.com/products/gold-necklace'
        item.image_url = 'https://example.com/products/my-item/image'

        allocation = AmountAllocations()
        allocation.id = 'ent_w4jelhppmfiufdnatam37wrfc4'
        allocation.amount = 1000

        risk = RiskRequest()
        risk.enabled = False

        three_ds = ThreeDsRequest()
        three_ds.enabled = True

        sender = PaymentIndividualSender()
        sender.first_name = 'Jia'

        customer_retry = CustomerRetry()
        customer_retry.max_attempts = 2

        payment_plan = PaymentPlan()
        payment_plan.days_between_payments = 28

        request = PaymentSessionsRequest()
        request.amount = 1000
        request.currency = Currency.GBP
        request.billing = billing
        request.success_url = 'https://example.com/payments/success'
        request.failure_url = 'https://example.com/payments/failure'
        request.payment_type = PaymentType.REGULAR
        request.billing_descriptor = billing_descriptor
        request.reference = 'ORD-123A'
        request.description = 'Payment for gold necklace'
        request.customer = customer
        request.shipping = shipping
        request.recipient = recipient
        request.processing = processing
        request.instruction = instruction
        request.processing_channel_id = 'pc_q4dbxom5jbgudnjzjpz7j2z6uq'
        request.payment_method_configuration = payment_method_configuration
        request.items = [item]
        request.amount_allocations = [allocation]
        request.risk = risk
        request.display_name = 'Company Test'
        request.metadata = {'coupon_code': 'NY2018'}
        request.locale = Locale.EN_GB
        request.three_ds = three_ds
        request.sender = sender
        request.capture = True
        request.capture_on = datetime(2024, 1, 1, 9, 15, 30, tzinfo=timezone.utc)
        request.expires_on = datetime(2024, 1, 1, 9, 15, 30, tzinfo=timezone.utc)
        request.enabled_payment_methods = [PaymentMethodsType.BLIK, PaymentMethodsType.SWISH]
        request.disabled_payment_methods = [PaymentMethodsType.OCTOPUS]
        request.customer_retry = customer_retry
        request.ip_address = '90.197.169.245'
        request.authorization_type = AuthorizationType.FINAL
        request.payment_plan = payment_plan

        assert _serialize(request) == {
            'amount': 1000,
            'currency': 'GBP',
            'billing': {'address': {'country': 'GB'}},
            'success_url': 'https://example.com/payments/success',
            'failure_url': 'https://example.com/payments/failure',
            'payment_type': 'Regular',
            'billing_descriptor': {'name': 'SUPERHEROES.COM', 'city': 'GOTHAM'},
            'reference': 'ORD-123A',
            'description': 'Payment for gold necklace',
            'customer': {'email': 'jia.tsang@example.com'},
            'shipping': {'phone': {'country_code': '+1', 'number': '415 555 2671'}},
            'recipient': {'account_number': '5555554444'},
            'processing': {'aft': True},
            'instruction': {'purpose': 'donations'},
            'processing_channel_id': 'pc_q4dbxom5jbgudnjzjpz7j2z6uq',
            'payment_method_configuration': {'stored_card': {
                'customer_id': 'cus_y3oqhf46pyzuxjbcn2giaqnb44',
                'instrument_ids': ['src_wmlfc3zyhqzehihu7giusaaawu', 'src_nwd3m4in3hkuddfpjsaevunhdy'],
                'default_instrument_id': 'src_wmlfc3zyhqzehihu7giusaaawu',
            }},
            'items': [{
                'name': 'Gold Necklace',
                'quantity': 1,
                'unit_price': 1000,
                'reference': '858818ac',
                'commodity_code': 'DEF123',
                'unit_of_measure': 'metres',
                'total_amount': 1000,
                'tax_amount': 1000,
                'discount_amount': 1000,
                'url': 'https://example.com/products/gold-necklace',
                'image_url': 'https://example.com/products/my-item/image',
            }],
            'amount_allocations': [{'id': 'ent_w4jelhppmfiufdnatam37wrfc4', 'amount': 1000}],
            'risk': {'enabled': False},
            'display_name': 'Company Test',
            'metadata': {'coupon_code': 'NY2018'},
            'locale': 'en-GB',
            '3ds': {'enabled': True},
            'sender': {'type': 'individual', 'first_name': 'Jia'},
            'capture': True,
            'capture_on': '2024-01-01T09:15:30+00:00',
            'expires_on': '2024-01-01T09:15:30+00:00',
            'enabled_payment_methods': ['blik', 'swish'],
            'disabled_payment_methods': ['octopus'],
            'customer_retry': {'max_attempts': 2},
            'ip_address': '90.197.169.245',
            'authorization_type': 'Final',
            'payment_plan': {'days_between_payments': 28},
        }

    def test_should_omit_unset_properties(self):
        assert _serialize(PaymentSessionsRequest()) == {}

    def test_deprecated_ip_address_still_serializes(self):
        # Deprecated in the API; kept until the next major version with the same wire name.
        request = PaymentSessionsRequest()
        request.ip_address = '90.197.169.245'

        assert _serialize(request) == {'ip_address': '90.197.169.245'}
