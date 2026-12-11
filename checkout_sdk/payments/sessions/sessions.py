from datetime import datetime
from enum import Enum
from typing import List

from checkout_sdk.common.common import AmountAllocations, CustomerRetry
from checkout_sdk.common.enums import Currency
from checkout_sdk.payments.payments import PaymentType, BillingDescriptor, ShippingDetails, \
    PaymentRecipient, ProcessingSettings, RiskRequest, ThreeDsRequest, PaymentSender, PaymentPlan, AuthorizationType
from checkout_sdk.sessions.sessions import SessionsBillingDescriptor  # noqa: F401


class PaymentMethodsType(str, Enum):
    """The payment method options of a payment session.

    Used by PaymentSessionsRequest.enabled_payment_methods and disabled_payment_methods.
    REMEMBER_ME is supported by the API but not listed in the public specification.
    """
    ALIPAY_CN = 'alipay_cn'
    ALIPAY_HK = 'alipay_hk'
    ALMA = 'alma'
    APPLEPAY = 'applepay'
    BANCONTACT = 'bancontact'
    BENEFIT = 'benefit'
    BIZUM = 'bizum'
    BLIK = 'blik'
    CARD = 'card'
    DANA = 'dana'
    EPS = 'eps'
    GCASH = 'gcash'
    GOOGLEPAY = 'googlepay'
    IDEAL = 'ideal'
    KAKAOPAY = 'kakaopay'
    KLARNA = 'klarna'
    KNET = 'knet'
    MBWAY = 'mbway'
    MOBILEPAY = 'mobilepay'
    MULTIBANCO = 'multibanco'
    OCTOPUS = 'octopus'
    P24 = 'p24'
    PAYNOW = 'paynow'
    PAYPAL = 'paypal'
    PLAID = 'plaid'
    QPAY = 'qpay'
    REMEMBER_ME = 'remember_me'
    SEPA = 'sepa'
    STCPAY = 'stcpay'
    STORED_CARD = 'stored_card'
    SWISH = 'swish'
    TABBY = 'tabby'
    TAMARA = 'tamara'
    TNG = 'tng'
    TRUEMONEY = 'truemoney'
    TWINT = 'twint'
    VIPPS = 'vipps'
    WECHATPAY = 'wechatpay'


class Locale(str, Enum):
    AR = 'ar'
    DA_DK = 'da-DK'
    DE_DE = 'de-DE'
    EL = 'el'
    EN_GB = 'en-GB'
    ES_ES = 'es-ES'
    FI_FI = 'fi-FI'
    FIL_PH = 'fil-PH'
    FR_FR = 'fr-FR'
    HI_IN = 'hi-IN'
    ID_ID = 'id-ID'
    IT_IT = 'it-IT'
    JA_JP = 'ja-JP'
    KO_KR = 'ko-KR'
    MS_MY = 'ms-MY'
    NB_NO = 'nb-NO'
    NL_NL = 'nl-NL'
    PT_PT = 'pt-PT'
    SV_SE = 'sv-SE'
    TH_TH = 'th-TH'
    VI_VN = 'vi-VN'
    ZH_CN = 'zh-CN'
    ZH_HK = 'zh-HK'
    ZH_TW = 'zh-TW'


class StorePaymentDetails(str, Enum):
    DISABLED = 'disabled'
    ENABLED = 'enabled'
    COLLECT_CONSENT = 'collect_consent'


class InstructionPurpose(str, Enum):
    DONATIONS = 'donations'
    EDUCATION = 'education'
    EMERGENCY_NEED = 'emergency_need'
    EXPATRIATION = 'expatriation'
    FAMILY_SUPPORT = 'family_support'
    FINANCIAL_SERVICES = 'financial_services'
    GIFTS = 'gifts'
    INCOME = 'income'
    INSURANCE = 'insurance'
    INVESTMENT = 'investment'
    IT_SERVICES = 'it_services'
    LEISURE = 'leisure'
    LOAN_PAYMENT = 'loan_payment'
    MEDICAL_TREATMENT = 'medical_treatment'
    OTHER = 'other'
    PENSION = 'pension'
    ROYALTIES = 'royalties'
    SAVINGS = 'savings'
    TRAVEL_AND_TOURISM = 'travel_and_tourism'


class Instruction:
    """Details about the payment instruction of a payment session. Payment sessions use purpose only.

    Payouts, unreferenced refunds, regular payments, hosted payments and payment links use
    payments.PaymentInstruction instead.
    """
    # The purpose of the payment. This field might be required for AFT transactions depending on
    # the card's issuer_country.
    # [Optional]
    # Enum: "family_support" "expatriation" "travel_and_tourism" "education" "medical_treatment"
    # "emergency_need" "leisure" "savings" "gifts" "donations" "financial_services" "it_services"
    # "investment" "insurance" "loan_payment" "pension" "royalties" "other" "income"
    purpose: InstructionPurpose


class AccountHolderType(str, Enum):
    INDIVIDUAL = 'individual'
    CORPORATE = 'corporate'
    GOVERNMENT = 'government'


class BillingAddress:
    country: str
    address_line1: str
    address_line2: str
    city: str
    state: str
    zip: str


class BillingPhone:
    country_code: str
    number: str


class SessionBilling:
    address: BillingAddress
    phone: BillingPhone


class CustomerSummary:
    registration_date: str
    first_transaction_date: str
    last_payment_date: str
    total_order_count: int
    last_payment_amount: float
    is_premium_customer: bool
    is_returning_customer: bool
    lifetime_value: float


class SessionPaymentCustomerRequest:
    email: str
    name: str
    id: str
    phone: BillingPhone
    tax_number: str
    summary: CustomerSummary


class AccountHolder:
    type: AccountHolderType

    def __init__(self, type_p: AccountHolderType):
        self.type = type_p


class IndividualAccountHolder(AccountHolder):
    first_name: str
    last_name: str
    middle_name: str
    account_name_inquiry: bool

    def __init__(self):
        super().__init__(AccountHolderType.INDIVIDUAL)


class CorporateAccountHolder(AccountHolder):
    company_name: str
    account_name_inquiry: bool

    def __init__(self):
        super().__init__(AccountHolderType.CORPORATE)


class ApplePayConfiguration:
    store_payment_details: StorePaymentDetails
    account_holder: AccountHolder


class CardConfiguration:
    store_payment_details: StorePaymentDetails
    account_holder: AccountHolder


class GooglePayConfiguration:
    store_payment_details: StorePaymentDetails
    account_holder: AccountHolder


class StoredCardConfiguration:
    customer_id: str
    instrument_ids: list  # list of strings
    default_instrument_id: str


class SessionPaymentMethodConfiguration:
    applepay: ApplePayConfiguration
    card: CardConfiguration
    googlepay: GooglePayConfiguration
    stored_card: StoredCardConfiguration


class Item:
    name: str
    quantity: int
    unit_price: int
    reference: str
    commodity_code: str
    unit_of_measure: str
    total_amount: int
    tax_amount: int
    discount_amount: int
    url: str
    image_url: str


class PaymentSessionsRequest:
    """The request to create a payment session for Flow (POST /payment-sessions)."""
    # The payment amount. Provide a value of 0 to perform a card verification. The amount must be
    # provided in the minor currency unit.
    # [Required]
    # min 0
    amount: int
    # The three-letter ISO currency code.
    # [Required]
    # min 3 characters
    # max 3 characters
    currency: Currency
    # The billing details.
    # [Required]
    billing: SessionBilling
    # Overrides the default success redirect URL configured on your account, for payment methods
    # that require a redirect.
    # [Required]
    # Format: uri
    # max 1024 characters
    success_url: str
    # Overrides the default failure redirect URL configured on your account, for payment methods
    # that require a redirect.
    # [Required]
    # Format: uri
    # max 1024 characters
    failure_url: str
    # Must be specified for card-not-present (CNP) payments. For example, a recurring mail order or
    # telephone order (MOTO) payment. Defaults to Regular.
    # [Optional]
    payment_type: PaymentType
    # A description of the purchase, which is displayed on the customer's statement.
    # [Optional]
    billing_descriptor: BillingDescriptor
    # A reference you can use to identify the payment. For example, an order number. For Amex
    # payments, this must be at most 30 characters. For Benefit payments, the reference must be a
    # unique alphanumeric value. For iDEAL payments, the reference is required and must be an
    # alphanumeric value with a 35 character limit.
    # [Optional]
    # max 50 characters
    reference: str
    # A description for the payment.
    # [Optional]
    # max 100 characters
    description: str
    # The customer's details. Required if source.type is tamara.
    # [Optional]
    customer: SessionPaymentCustomerRequest
    # The shipping details.
    # [Optional]
    shipping: ShippingDetails
    # Information about the recipient of the payment's funds. Applies to Account Funding
    # Transactions, and VISA or Mastercard domestic UK transactions processed by financial
    # institutions.
    # [Optional]
    recipient: PaymentRecipient
    # Use the processing object to influence or override the data sent during card processing.
    # [Optional]
    processing: ProcessingSettings
    # Details about the payment instruction.
    # [Optional]
    instruction: Instruction
    # The processing channel to use for the payment.
    # [Optional]
    # pattern ^(pc)_(\w{26})$
    processing_channel_id: str
    # Configurations for payment method specific settings.
    # [Optional]
    payment_method_configuration: SessionPaymentMethodConfiguration
    # The line items in the order.
    # [Optional]
    # min 1 items, max 1000 items
    items: List[Item]
    # The sub-entities that the payment is being processed on behalf of.
    # [Optional]
    # min 1 items, max 50 items
    amount_allocations: List[AmountAllocations]
    # Configures the risk assessment performed during payment processing.
    # [Optional]
    risk: RiskRequest
    # The merchant's display name.
    # [Optional]
    # max 255 characters
    display_name: str
    # Allows you to store additional information about a transaction with custom fields and up to
    # five user-defined fields, which can be used for reporting purposes. You can supply fields of
    # type string, number, and boolean within the metadata object. Arrays and objects are not
    # supported. You can provide up to 18 metadata fields per API call, but the value of each field
    # must not exceed 255 characters in length. You can also reference metadata properties in your
    # custom rules for Fraud Detection.
    # [Optional]
    # max 18 properties
    metadata: dict
    # Creates a translated version of the page in the specified language. Defaults to en-GB.
    # [Optional]
    locale: Locale
    # Sent as 3ds.
    # [Optional]
    three_ds: ThreeDsRequest
    # The sender of the payment.
    # [Optional]
    sender: PaymentSender
    # Specifies whether to capture the payment, if applicable. Defaults to true.
    # [Optional]
    capture: bool
    # A timestamp specifying when to capture the payment, as an ISO 8601 code. If a value is
    # provided, capture is automatically set to true.
    # [Optional]
    # Format: date-time
    capture_on: datetime
    # A timestamp specifying when the PaymentSession should expire, as an ISO 8601 code. If no value
    # is provided, expiry is set to 24 hours after the PaymentSession is created. You cannot set the
    # session expiry to more than 60 days after the PaymentSession is created.
    # [Optional]
    # Format: date-time
    expires_on: datetime
    # Specifies which payment method options to present to the customer. The values in this field
    # override any equivalent values in disabled_payment_methods.
    # [Optional]
    enabled_payment_methods: List[PaymentMethodsType]
    # Specifies which payment method options to not present to the customer. If you specify the
    # same payment method in this field and in enabled_payment_methods, the
    # disabled_payment_methods value will be overridden. Any payment method options not explicitly
    # specified in this field will be presented to the customer by default.
    # [Optional]
    disabled_payment_methods: List[PaymentMethodsType]
    # Configuration for asynchronous retries.
    # [Optional]
    customer_retry: CustomerRetry
    # The customer's IP address. Only IPv4 and IPv6 addresses are accepted.
    # [Optional]
    # Format: ipv4
    # max 45 characters
    # Deprecated: deprecated in the API. Retained for backwards compatibility. Will be removed in
    # the next major version. There is no replacement.
    ip_address: str
    # The authorization type. Defaults to Final.
    # [Optional]
    authorization_type: AuthorizationType
    # The information to process a recurring payment request. To be used when the payment_type is
    # Recurring.
    # [Optional]
    payment_plan: PaymentPlan


class PaymentSessionWithPaymentRequest:
    session_data: str
    amount: int
    currency: Currency
    billing: SessionBilling
    success_url: str
    failure_url: str
    payment_type: PaymentType
    billing_descriptor: BillingDescriptor
    reference: str
    description: str
    customer: SessionPaymentCustomerRequest
    shipping: ShippingDetails
    recipient: PaymentRecipient
    processing: ProcessingSettings
    instruction: Instruction
    processing_channel_id: str
    payment_method_configuration: SessionPaymentMethodConfiguration
    items: list  # Item
    amount_allocations: list  # AmountAllocations
    risk: RiskRequest
    display_name: str
    metadata: dict
    locale: str
    three_ds: ThreeDsRequest
    sender: PaymentSender
    capture: bool
    capture_on: datetime


class PaymentInterfacesProcessingBase:
    pan_preference: str
    provision_network_token: bool


class SubmitPaymentSessionRequest:
    """The request to submit a payment session (POST /payment-sessions/{id}/submit)."""
    # A unique token representing the additional customer data captured by Flow, as received from
    # the handleSubmit callback. Do not log or store this value.
    # [Required]
    session_data: str
    # The payment amount. Provide a value of 0 to perform a card verification. The amount must be
    # provided in the minor currency unit.
    # [Optional]
    # min 0
    amount: int
    # The three-letter ISO currency code.
    # [Optional]
    # min 3 characters
    # max 3 characters
    currency: Currency
    # A reference you can use to identify the payment. For example, an order number. For Amex
    # payments, this must be at most 30 characters. For Benefit payments, the reference must be a
    # unique alphanumeric value. For iDEAL payments, the reference is required and must be an
    # alphanumeric value with a 35 character limit.
    # [Optional]
    # max 50 characters
    reference: str
    # The line items in the order.
    # [Optional]
    # min 1 items, max 1000 items
    items: List[Item]
    # The sub-entities that the payment is being processed on behalf of.
    # [Optional]
    # min 1 items, max 50 items
    amount_allocations: List[AmountAllocations]
    # Sent as 3ds.
    # [Optional]
    three_ds: ThreeDsRequest
    # The customer's IP address. Only IPv4 and IPv6 addresses are accepted.
    # [Optional]
    # Format: ipv4
    # max 45 characters
    # Deprecated: deprecated in the API. Retained for backwards compatibility. Will be removed in
    # the next major version. There is no replacement.
    ip_address: str
    # Must be specified for card-not-present (CNP) payments. For example, a recurring mail order or
    # telephone order (MOTO) payment. Defaults to Regular.
    # [Optional]
    payment_type: PaymentType
    # The billing details.
    # [Optional]
    billing: SessionBilling
    # A description of the purchase, which is displayed on the customer's statement.
    # [Optional]
    billing_descriptor: BillingDescriptor
    # Specifies whether to capture the payment, if applicable. Defaults to true.
    # [Optional]
    capture: bool
    # A timestamp specifying when to capture the payment, as an ISO 8601 code. If a value is
    # provided, capture is automatically set to true.
    # [Optional]
    # Format: date-time
    capture_on: datetime
    # The customer's details.
    # [Optional]
    customer: SessionPaymentCustomerRequest
    # Overrides the default failure redirect URL configured on your account, for payment methods
    # that require a redirect.
    # [Optional]
    # Format: uri
    # max 1024 characters
    failure_url: str
    # Details about the payment instruction.
    # [Optional]
    instruction: Instruction
    # Allows you to store additional information about a transaction with custom fields and up to
    # five user-defined fields, which can be used for reporting purposes. You can supply fields of
    # type string, number, and boolean within the metadata object. Arrays and objects are not
    # supported. You can provide up to 18 metadata fields per API call, but the value of each field
    # must not exceed 255 characters in length. You can also reference metadata properties in your
    # custom rules for Fraud Detection.
    # [Optional]
    # max 18 properties
    metadata: dict
    # Configurations for payment method specific settings.
    # [Optional]
    payment_method_configuration: SessionPaymentMethodConfiguration
    # The processing channel to use for the payment.
    # [Optional]
    # pattern ^(pc)_(\w{26})$
    processing_channel_id: str
    # Information about the recipient of the payment's funds. Applies to Account Funding
    # Transactions, and VISA or Mastercard domestic UK transactions processed by financial
    # institutions.
    # [Optional]
    recipient: PaymentRecipient
    # The sender of the payment.
    # [Optional]
    sender: PaymentSender
    # The shipping details.
    # [Optional]
    shipping: ShippingDetails
    # Overrides the default success redirect URL configured on your account, for payment methods
    # that require a redirect.
    # [Optional]
    # Format: uri
    # max 1024 characters
    success_url: str
    # Use the processing object to influence or override the data sent during card processing.
    # [Optional]
    processing: PaymentInterfacesProcessingBase
