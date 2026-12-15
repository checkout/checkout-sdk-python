import json
from datetime import datetime, timezone
from typing import get_type_hints

from checkout_sdk.json_serializer import JsonSerializer
from checkout_sdk.common.common import AmountAllocations, Commission, CustomerRetry, Phone
from checkout_sdk.common.enums import Currency
from checkout_sdk.payments.payments import AuthorizationType, BillingDescriptor, PanPreference, \
    PaymentIndividualSender, PaymentPlan, PaymentRecipient, PaymentType, ProcessingSettings, RiskRequest, \
    ShippingDetails, ThreeDsRequest
from checkout_sdk.payments.sessions.sessions import ApplePayConfiguration, ApplePayConfigurationBase, \
    ApplePayTotalType, BillingAddress, BillingPhone, CardConfiguration, CardConfigurationBase, \
    CorporateAccountHolder, CustomerSummary, FlowApplePayConfiguration, FlowGooglePayConfiguration, \
    FlowPaymentMethodConfiguration, GooglePayConfiguration, GooglePayConfigurationBase, GooglePayTotalPriceStatus, \
    GovernmentAccountHolder, LinksPaymentMethodConfiguration, \
    IndividualAccountHolder, Instruction, InstructionPurpose, Item, Locale, PaymentInterfacesProcessingBase, \
    PaymentMethodsType, PaymentSessionsRequest, PaymentSessionWithPaymentRequest, SessionBilling, \
    SessionPaymentCustomerRequest, SessionPaymentMethodConfiguration, SessionPaymentMethodConfigurationBase, \
    StorePaymentDetails, StoredCardConfiguration, SubmitPaymentSessionRequest


def _serialize(obj):
    return json.loads(json.dumps(obj, cls=JsonSerializer))


class TestSubmitPaymentSessionRequestSerialization:
    """amount_allocations was added to SubmitPaymentSessionsRequest by the 2026-08-21 spec change.

    These tests are the only thing that proves the wire name is amount_allocations and that an
    unset field stays out of the body. The SDK serializes by reflecting over instance attributes,
    so a declared-but-unset attribute can leak as null depending on the serializer's null
    handling; the API rejects an explicit null on this field.

    Values are the field-level examples from the API specification.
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

# Supported by the API and kept on purpose.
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
        address.address_line1 = '123 High St.'
        address.address_line2 = 'Flat 456'
        address.city = 'London'
        address.state = 'LND'
        address.zip = 'SW1A 1AA'
        billing_phone = BillingPhone()
        billing_phone.country_code = '+44'
        billing_phone.number = '207 946 0000'
        billing = SessionBilling()
        billing.address = address
        billing.phone = billing_phone

        billing_descriptor = BillingDescriptor()
        billing_descriptor.name = 'SUPERHEROES.COM'
        billing_descriptor.city = 'GOTHAM'

        summary = CustomerSummary()
        summary.registration_date = '2023-07-19'
        summary.first_transaction_date = '2023-07-20'
        summary.last_payment_date = '2024-01-01'
        summary.total_order_count = 6
        summary.last_payment_amount = 55.99
        summary.is_premium_customer = True
        summary.is_returning_customer = True
        summary.lifetime_value = 530.75
        customer_phone = BillingPhone()
        customer_phone.country_code = '+1'
        customer_phone.number = '415 555 2671'
        customer = SessionPaymentCustomerRequest()
        customer.email = 'jia.tsang@example.com'
        customer.name = 'Jia Tsang'
        customer.id = 'cus_y3oqhf46pyzuxjbcn2giaqnb44'
        customer.phone = customer_phone
        customer.tax_number = '1234567'
        customer.summary = summary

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
        payment_method_configuration = FlowPaymentMethodConfiguration()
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
            'billing': {
                'address': {'country': 'GB', 'address_line1': '123 High St.', 'address_line2': 'Flat 456',
                            'city': 'London', 'state': 'LND', 'zip': 'SW1A 1AA'},
                'phone': {'country_code': '+44', 'number': '207 946 0000'},
            },
            'success_url': 'https://example.com/payments/success',
            'failure_url': 'https://example.com/payments/failure',
            'payment_type': 'Regular',
            'billing_descriptor': {'name': 'SUPERHEROES.COM', 'city': 'GOTHAM'},
            'reference': 'ORD-123A',
            'description': 'Payment for gold necklace',
            'customer': {
                'email': 'jia.tsang@example.com',
                'name': 'Jia Tsang',
                'id': 'cus_y3oqhf46pyzuxjbcn2giaqnb44',
                'phone': {'country_code': '+1', 'number': '415 555 2671'},
                'tax_number': '1234567',
                'summary': {
                    'registration_date': '2023-07-19',
                    'first_transaction_date': '2023-07-20',
                    'last_payment_date': '2024-01-01',
                    'total_order_count': 6,
                    'last_payment_amount': 55.99,
                    'is_premium_customer': True,
                    'is_returning_customer': True,
                    'lifetime_value': 530.75,
                },
            },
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


def _item():
    item = Item()
    item.name = 'Gold Necklace'
    item.quantity = 1
    item.unit_price = 1000
    return item


def _allocation():
    allocation = AmountAllocations()
    allocation.id = 'ent_w4jelhppmfiufdnatam37wrfc4'
    allocation.amount = 1000
    return allocation


def _billing():
    address = BillingAddress()
    address.country = 'GB'
    billing = SessionBilling()
    billing.address = address
    return billing


def _billing_descriptor():
    billing_descriptor = BillingDescriptor()
    billing_descriptor.name = 'SUPERHEROES.COM'
    billing_descriptor.city = 'GOTHAM'
    return billing_descriptor


class TestSessionPaymentMethodConfigurationSerialization:

    def test_should_serialize_every_create_configuration_property(self):
        individual = IndividualAccountHolder()
        individual.first_name = 'Jia'
        individual.last_name = 'Tsang'
        individual.middle_name = 'Mei'
        individual.account_name_inquiry = True

        corporate = CorporateAccountHolder()
        corporate.company_name = 'Superheroes Ltd'
        corporate.account_name_inquiry = False

        government = GovernmentAccountHolder()
        government.company_name = 'Gotham City Council'
        government.account_name_inquiry = True

        applepay = FlowApplePayConfiguration()
        applepay.store_payment_details = StorePaymentDetails.ENABLED
        applepay.account_holder = individual
        applepay.total_type = ApplePayTotalType.PENDING

        card = CardConfiguration()
        card.store_payment_details = StorePaymentDetails.COLLECT_CONSENT
        card.account_holder = corporate

        googlepay = FlowGooglePayConfiguration()
        googlepay.store_payment_details = StorePaymentDetails.DISABLED
        googlepay.account_holder = government
        googlepay.total_price_status = GooglePayTotalPriceStatus.ESTIMATED

        configuration = FlowPaymentMethodConfiguration()
        configuration.applepay = applepay
        configuration.card = card
        configuration.googlepay = googlepay

        assert _serialize(configuration) == {
            'applepay': {
                'store_payment_details': 'enabled',
                'account_holder': {'type': 'individual', 'first_name': 'Jia', 'last_name': 'Tsang',
                                   'middle_name': 'Mei', 'account_name_inquiry': True},
                'total_type': 'pending',
            },
            'card': {
                'store_payment_details': 'collect_consent',
                'account_holder': {'type': 'corporate', 'company_name': 'Superheroes Ltd',
                                   'account_name_inquiry': False},
            },
            'googlepay': {
                'store_payment_details': 'disabled',
                'account_holder': {'type': 'government', 'company_name': 'Gotham City Council',
                                   'account_name_inquiry': True},
                'total_price_status': 'estimated',
            },
        }

    @staticmethod
    def _shared_configurations(configuration):
        holder = IndividualAccountHolder()
        holder.first_name = 'Toby'
        holder.last_name = 'Arden'
        applepay = ApplePayConfiguration()
        applepay.store_payment_details = StorePaymentDetails.ENABLED
        applepay.account_holder = holder
        card = CardConfiguration()
        card.store_payment_details = StorePaymentDetails.COLLECT_CONSENT
        card.account_holder = holder
        googlepay = GooglePayConfiguration()
        googlepay.store_payment_details = StorePaymentDetails.DISABLED
        googlepay.account_holder = holder
        configuration.applepay = applepay
        configuration.card = card
        configuration.googlepay = googlepay
        return configuration

    _HOLDER = {'type': 'individual', 'first_name': 'Toby', 'last_name': 'Arden'}

    def test_should_serialize_the_hosted_payments_configuration(self):
        # Hosted payments accept account_holder and store_payment_details, and stored_card.
        stored_card = StoredCardConfiguration()
        stored_card.customer_id = 'cus_y3oqhf46pyzuxjbcn2giaqnb44'
        stored_card.instrument_ids = ['src_wmlfc3zyhqzehihu7giusaaawu']
        stored_card.default_instrument_id = 'src_wmlfc3zyhqzehihu7giusaaawu'
        configuration = self._shared_configurations(SessionPaymentMethodConfiguration())
        configuration.stored_card = stored_card

        assert _serialize(configuration) == {
            'applepay': {'store_payment_details': 'enabled', 'account_holder': self._HOLDER},
            'card': {'store_payment_details': 'collect_consent', 'account_holder': self._HOLDER},
            'googlepay': {'store_payment_details': 'disabled', 'account_holder': self._HOLDER},
            'stored_card': {
                'customer_id': 'cus_y3oqhf46pyzuxjbcn2giaqnb44',
                'instrument_ids': ['src_wmlfc3zyhqzehihu7giusaaawu'],
                'default_instrument_id': 'src_wmlfc3zyhqzehihu7giusaaawu',
            },
        }

    def test_should_serialize_the_payment_links_configuration(self):
        # Payment links accept account_holder and store_payment_details only.
        configuration = self._shared_configurations(LinksPaymentMethodConfiguration())

        assert _serialize(configuration) == {
            'applepay': {'store_payment_details': 'enabled', 'account_holder': self._HOLDER},
            'card': {'store_payment_details': 'collect_consent', 'account_holder': self._HOLDER},
            'googlepay': {'store_payment_details': 'disabled', 'account_holder': self._HOLDER},
        }

    def test_should_keep_flow_only_fields_off_the_shared_configurations(self):
        assert set(get_type_hints(LinksPaymentMethodConfiguration)) == {'applepay', 'card', 'googlepay'}
        assert set(get_type_hints(SessionPaymentMethodConfiguration)) == \
            {'applepay', 'card', 'googlepay', 'stored_card'}
        assert set(get_type_hints(ApplePayConfiguration)) == {'store_payment_details', 'account_holder'}
        assert set(get_type_hints(CardConfiguration)) == {'store_payment_details', 'account_holder'}
        assert set(get_type_hints(GooglePayConfiguration)) == {'store_payment_details', 'account_holder'}
        assert set(get_type_hints(FlowApplePayConfiguration)) == \
            {'store_payment_details', 'account_holder', 'total_type'}
        assert set(get_type_hints(FlowGooglePayConfiguration)) == \
            {'store_payment_details', 'account_holder', 'total_price_status'}

    def test_should_keep_every_configuration_accepted_where_it_was(self):
        # Existing callers pass these classes to create, submit, hosted payments and payment links.
        assert issubclass(FlowPaymentMethodConfiguration, SessionPaymentMethodConfiguration)
        assert issubclass(SessionPaymentMethodConfiguration, LinksPaymentMethodConfiguration)
        assert issubclass(FlowApplePayConfiguration, ApplePayConfiguration)
        assert issubclass(FlowGooglePayConfiguration, GooglePayConfiguration)
        assert issubclass(SessionPaymentMethodConfiguration, SessionPaymentMethodConfigurationBase)
        assert issubclass(ApplePayConfiguration, ApplePayConfigurationBase)
        assert issubclass(CardConfiguration, CardConfigurationBase)
        assert issubclass(GooglePayConfiguration, GooglePayConfigurationBase)


class TestPaymentSessionWithPaymentRequestSerialization:

    def test_should_serialize_all_properties(self):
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

        risk = RiskRequest()
        risk.enabled = False

        three_ds = ThreeDsRequest()
        three_ds.enabled = True

        sender = PaymentIndividualSender()
        sender.first_name = 'Jia'

        payment_plan = PaymentPlan()
        payment_plan.days_between_payments = 28

        request = PaymentSessionWithPaymentRequest()
        request.session_data = 'session_data_token'
        request.amount = 1000
        request.currency = Currency.GBP
        request.payment_type = PaymentType.REGULAR
        request.authorization_type = AuthorizationType.ESTIMATED
        request.billing = _billing()
        request.billing_descriptor = _billing_descriptor()
        request.reference = 'ORD-123A'
        request.description = 'Payment for gold necklace'
        request.customer = customer
        request.shipping = shipping
        request.recipient = recipient
        request.processing = processing
        request.instruction = instruction
        request.processing_channel_id = 'pc_q4dbxom5jbgudnjzjpz7j2z6uq'
        request.items = [_item()]
        request.amount_allocations = [_allocation()]
        request.risk = risk
        request.display_name = 'Company Test'
        request.success_url = 'https://example.com/payments/success'
        request.failure_url = 'https://example.com/payments/failure'
        request.metadata = {'coupon_code': 'NY2018'}
        request.locale = Locale.EN_GB
        request.three_ds = three_ds
        request.sender = sender
        request.capture = True
        request.capture_on = datetime(2024, 1, 1, 9, 15, 30, tzinfo=timezone.utc)
        request.payment_plan = payment_plan

        assert _serialize(request) == {
            'session_data': 'session_data_token',
            'amount': 1000,
            'currency': 'GBP',
            'payment_type': 'Regular',
            'authorization_type': 'Estimated',
            'billing': {'address': {'country': 'GB'}},
            'billing_descriptor': {'name': 'SUPERHEROES.COM', 'city': 'GOTHAM'},
            'reference': 'ORD-123A',
            'description': 'Payment for gold necklace',
            'customer': {'email': 'jia.tsang@example.com'},
            'shipping': {'phone': {'country_code': '+1', 'number': '415 555 2671'}},
            'recipient': {'account_number': '5555554444'},
            'processing': {'aft': True},
            'instruction': {'purpose': 'donations'},
            'processing_channel_id': 'pc_q4dbxom5jbgudnjzjpz7j2z6uq',
            'items': [{'name': 'Gold Necklace', 'quantity': 1, 'unit_price': 1000}],
            'amount_allocations': [{'id': 'ent_w4jelhppmfiufdnatam37wrfc4', 'amount': 1000}],
            'risk': {'enabled': False},
            'display_name': 'Company Test',
            'success_url': 'https://example.com/payments/success',
            'failure_url': 'https://example.com/payments/failure',
            'metadata': {'coupon_code': 'NY2018'},
            'locale': 'en-GB',
            '3ds': {'enabled': True},
            'sender': {'type': 'individual', 'first_name': 'Jia'},
            'capture': True,
            'capture_on': '2024-01-01T09:15:30+00:00',
            'payment_plan': {'days_between_payments': 28},
        }

    def test_should_omit_unset_properties(self):
        assert _serialize(PaymentSessionWithPaymentRequest()) == {}

    def test_deprecated_payment_method_configuration_still_serializes(self):
        # Not part of this request in the API; kept on the wire until the next major version.
        stored_card = StoredCardConfiguration()
        stored_card.customer_id = 'cus_y3oqhf46pyzuxjbcn2giaqnb44'
        configuration = SessionPaymentMethodConfiguration()
        configuration.stored_card = stored_card

        request = PaymentSessionWithPaymentRequest()
        request.session_data = 'session_data_token'
        request.payment_method_configuration = configuration

        assert _serialize(request) == {
            'session_data': 'session_data_token',
            'payment_method_configuration': {'stored_card': {'customer_id': 'cus_y3oqhf46pyzuxjbcn2giaqnb44'}},
        }


class TestSubmitPaymentSessionRequestAllProperties:

    def test_should_serialize_all_properties(self):
        applepay = ApplePayConfigurationBase()
        applepay.store_payment_details = StorePaymentDetails.ENABLED
        card = CardConfigurationBase()
        card.store_payment_details = StorePaymentDetails.COLLECT_CONSENT
        googlepay = GooglePayConfigurationBase()
        googlepay.store_payment_details = StorePaymentDetails.DISABLED
        configuration = SessionPaymentMethodConfigurationBase()
        configuration.applepay = applepay
        configuration.card = card
        configuration.googlepay = googlepay

        processing = PaymentInterfacesProcessingBase()
        processing.pan_preference = PanPreference.DPAN
        processing.provision_network_token = False

        three_ds = ThreeDsRequest()
        three_ds.enabled = True

        customer = SessionPaymentCustomerRequest()
        customer.email = 'jia.tsang@example.com'

        instruction = Instruction()
        instruction.purpose = InstructionPurpose.DONATIONS

        recipient = PaymentRecipient()
        recipient.account_number = '5555554444'

        sender = PaymentIndividualSender()
        sender.first_name = 'Jia'

        shipping_phone = Phone()
        shipping_phone.country_code = '+1'
        shipping_phone.number = '415 555 2671'
        shipping = ShippingDetails()
        shipping.phone = shipping_phone

        request = SubmitPaymentSessionRequest()
        request.session_data = 'session_data_token'
        request.amount = 0
        request.currency = Currency.GBP
        request.reference = 'ORD-123A'
        request.items = [_item()]
        request.amount_allocations = [_allocation()]
        request.three_ds = three_ds
        request.ip_address = '90.197.169.245'
        request.payment_type = PaymentType.REGULAR
        request.billing = _billing()
        request.billing_descriptor = _billing_descriptor()
        request.capture = False
        request.capture_on = datetime(2024, 1, 1, 9, 15, 30, tzinfo=timezone.utc)
        request.customer = customer
        request.failure_url = 'https://example.com/payments/failure'
        request.instruction = instruction
        request.metadata = {'coupon_code': 'NY2018'}
        request.payment_method_configuration = configuration
        request.processing_channel_id = 'pc_q4dbxom5jbgudnjzjpz7j2z6uq'
        request.recipient = recipient
        request.sender = sender
        request.shipping = shipping
        request.success_url = 'https://example.com/payments/success'
        request.processing = processing

        assert _serialize(request) == {
            'session_data': 'session_data_token',
            'amount': 0,
            'currency': 'GBP',
            'reference': 'ORD-123A',
            'items': [{'name': 'Gold Necklace', 'quantity': 1, 'unit_price': 1000}],
            'amount_allocations': [{'id': 'ent_w4jelhppmfiufdnatam37wrfc4', 'amount': 1000}],
            '3ds': {'enabled': True},
            'ip_address': '90.197.169.245',
            'payment_type': 'Regular',
            'billing': {'address': {'country': 'GB'}},
            'billing_descriptor': {'name': 'SUPERHEROES.COM', 'city': 'GOTHAM'},
            'capture': False,
            'capture_on': '2024-01-01T09:15:30+00:00',
            'customer': {'email': 'jia.tsang@example.com'},
            'failure_url': 'https://example.com/payments/failure',
            'instruction': {'purpose': 'donations'},
            'metadata': {'coupon_code': 'NY2018'},
            'payment_method_configuration': {
                'applepay': {'store_payment_details': 'enabled'},
                'card': {'store_payment_details': 'collect_consent'},
                'googlepay': {'store_payment_details': 'disabled'},
            },
            'processing_channel_id': 'pc_q4dbxom5jbgudnjzjpz7j2z6uq',
            'recipient': {'account_number': '5555554444'},
            'sender': {'type': 'individual', 'first_name': 'Jia'},
            'shipping': {'phone': {'country_code': '+1', 'number': '415 555 2671'}},
            'success_url': 'https://example.com/payments/success',
            'processing': {'pan_preference': 'dpan', 'provision_network_token': False},
        }
