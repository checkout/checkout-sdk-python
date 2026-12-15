from datetime import datetime
from enum import Enum
from typing import List

from checkout_sdk.common.common import AmountAllocations, CustomerRetry
from checkout_sdk.common.enums import Currency
from checkout_sdk.payments.payments import PaymentType, BillingDescriptor, ShippingDetails, \
    PaymentRecipient, ProcessingSettings, RiskRequest, ThreeDsRequest, PaymentSender, PaymentPlan, AuthorizationType, \
    PanPreference
from checkout_sdk.sessions.sessions import SessionsBillingDescriptor  # noqa: F401


class PaymentMethodsType(str, Enum):
    """The payment method options of a payment session.

    Used by PaymentSessionsRequest.enabled_payment_methods and disabled_payment_methods.
    REMEMBER_ME is also supported by the API.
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
    # the card's issuer_country. To view a card's issuer_country, retrieve the card's metadata.
    # [Optional]
    purpose: InstructionPurpose


class AccountHolderType(str, Enum):
    INDIVIDUAL = 'individual'
    CORPORATE = 'corporate'
    GOVERNMENT = 'government'


class BillingAddress:
    """The billing address of a payment session."""
    # The two-letter ISO country code of the address.
    # [Required]
    # max 2 characters
    # min 2 characters
    country: str
    # The first line of the address.
    # [Optional]
    # max 200 characters
    address_line1: str
    # The second line of the address. For SEPA payments, this value has a maximum length of 10
    # characters.
    # [Optional]
    # max 200 characters
    address_line2: str
    # The address city.
    # [Optional]
    # max 50 characters
    city: str
    # The state or province of the address country ISO 3166-2 code (for example: CA for California
    # in the United States).
    # [Optional]
    # max 3 characters
    state: str
    # The address zip or postal code.
    # [Optional]
    # max 50 characters
    zip: str


class BillingPhone:
    """A phone number of a payment session."""
    # The international country calling code.
    # [Optional]
    # max 7 characters
    # min 1 characters
    country_code: str
    # The phone number.
    # [Optional]
    # max 25 characters
    # min 6 characters
    number: str


class SessionBilling:
    """The billing details of a payment session."""
    # The billing address.
    # [Required]
    address: BillingAddress
    # The phone number associated with the billing address.
    # [Optional]
    phone: BillingPhone


class CustomerSummary:
    """Summary of the customer's transaction history."""
    # The date the customer registered.
    # [Optional]
    # Format: date
    registration_date: str
    # The date of the customer's first transaction.
    # [Optional]
    # Format: date
    first_transaction_date: str
    # The date of the customer's last payment.
    # [Optional]
    # Format: date
    last_payment_date: str
    # The total number of orders made by the customer.
    # [Optional]
    total_order_count: int
    # The amount of the customer's last payment.
    # [Optional]
    # Format: float
    last_payment_amount: float
    # Specifies whether the customer is a premium customer.
    # [Optional]
    is_premium_customer: bool
    # Specifies whether the customer is a returning customer.
    # [Optional]
    is_returning_customer: bool
    # The customer's lifetime value. This is the total monetary amount that the customer has
    # ordered, in their local currency, excluding canceled orders, rejected payments, refunded
    # payments and Tamara payments. The lifetime value is an indicator of how valuable the
    # relationship with the customer is to your company.
    # [Optional]
    # Format: float
    lifetime_value: float


class SessionPaymentCustomerRequest:
    """The customer's details of a payment session."""
    # The customer's email address. Required if source.type is tamara.
    # [Optional]
    # Format: email
    # max 255 characters
    email: str
    # The customer's name. Required if source.type is tamara.
    # [Optional]
    # max 255 characters
    name: str
    # The unique identifier for an existing customer.
    # [Optional]
    # pattern ^(cus)_(\w{26})$
    id: str
    # The customer's phone number. Required if source.type is tamara.
    # [Optional]
    phone: BillingPhone
    # The customer's value-added tax (VAT) registration number.
    # [Optional]
    # max 13 characters
    tax_number: str
    # Summary of the customer's transaction history. Used for risk assessment when source.type is
    # Tamara.
    # [Optional]
    summary: CustomerSummary


class AccountHolder:
    """The account holder's details: IndividualAccountHolder, CorporateAccountHolder or GovernmentAccountHolder."""
    # The account holder type.
    # [Required]
    type: AccountHolderType

    def __init__(self, type_p: AccountHolderType):
        self.type = type_p


class IndividualAccountHolder(AccountHolder):
    """An individual account holder."""
    # The account holder's first name. The combination of first_name, middle_name, and last_name
    # should exceed 3 letters in length. This must be a valid legal name. A single character or
    # all non-alphabetic characters return a field validation error.
    # [Required]
    # max 35 characters
    first_name: str
    # The account holder's last name. The combination of first_name, middle_name, and last_name
    # should exceed 3 letters in length. This must be a valid legal name. A single character or
    # all non-alphabetic characters return a field validation error.
    # [Required]
    # max 35 characters
    last_name: str
    # The account holder's middle name. The combination of first_name, middle_name, and last_name
    # should exceed 3 letters in length. This field is required if the issuer_country value
    # returned in the card metadata response is ZA.
    # [Optional]
    # max 35 characters
    middle_name: str
    # Specifies whether to perform an account name inquiry (ANI) check with the scheme. This is
    # only valid for Visa and Mastercard payments.
    # [Optional]
    account_name_inquiry: bool

    def __init__(self):
        super().__init__(AccountHolderType.INDIVIDUAL)


class CorporateAccountHolder(AccountHolder):
    """A corporate account holder."""
    # The account holder's company name. This must be a valid legal name. A single character or
    # all non-alphabetic characters return a field validation error.
    # [Required]
    # max 35 characters
    company_name: str
    # Specifies whether to perform an account name inquiry (ANI) check with the scheme. This is
    # only valid for Visa and Mastercard payments.
    # [Optional]
    account_name_inquiry: bool

    def __init__(self):
        super().__init__(AccountHolderType.CORPORATE)


class GovernmentAccountHolder(AccountHolder):
    """A government account holder."""
    # The account holder's company name. This must be a valid legal name. A single character or
    # all non-alphabetic characters return a field validation error.
    # [Required]
    # max 35 characters
    company_name: str
    # Specifies whether to perform an account name inquiry (ANI) check with the scheme. This is
    # only valid for Visa and Mastercard payments.
    # [Optional]
    account_name_inquiry: bool

    def __init__(self):
        super().__init__(AccountHolderType.GOVERNMENT)


class ApplePayTotalType(str, Enum):
    PENDING = 'pending'
    FINAL = 'final'


class GooglePayTotalPriceStatus(str, Enum):
    ESTIMATED = 'estimated'
    FINAL = 'final'


class ApplePayConfigurationBase:
    """Configuration options specific to Apple Pay payments, as accepted by
    POST /payment-sessions/{id}/submit."""
    # Specifies whether you intend to store the cardholder's payment details. If you set this
    # field to enabled, you must have obtained consent from the cardholder to store their payment
    # details and provide a customer ID or email address in the request. If the request's
    # payment_type is Installment, Recurring or Unscheduled, you do not need to provide this field.
    # Apple Pay accepts disabled and enabled. Defaults to disabled.
    # [Optional]
    store_payment_details: StorePaymentDetails


class ApplePayConfiguration(ApplePayConfigurationBase):
    """Configuration options specific to Apple Pay payments, with the account holder.

    Used by hosted payments and payment links. Payment sessions use FlowApplePayConfiguration.
    """
    # The account holder's details.
    # [Optional]
    account_holder: AccountHolder


class FlowApplePayConfiguration(ApplePayConfiguration):
    """Configuration options specific to Apple Pay payments, as accepted by POST /payment-sessions."""
    # The type of the Apple Pay payment total line item. Defaults to final.
    # [Optional]
    total_type: ApplePayTotalType


class CardConfigurationBase:
    """Configuration options specific to card payments, as accepted by
    POST /payment-sessions/{id}/submit."""
    # Specifies whether you intend to store the cardholder's payment details. If you set this
    # field to enabled or collect_consent, you must have obtained consent from the cardholder to
    # store their payment details and provide customer.id or customer.email in the request. You do
    # not need to provide this field if payment_type is Installment, Recurring or Unscheduled.
    # Defaults to disabled.
    # [Optional]
    store_payment_details: StorePaymentDetails


class CardConfiguration(CardConfigurationBase):
    """Configuration options specific to card payments, with the account holder.

    Used by payment sessions, hosted payments and payment links.
    """
    # The account holder's details.
    # [Optional]
    account_holder: AccountHolder


class GooglePayConfigurationBase:
    """Configuration options specific to Google Pay payments, as accepted by
    POST /payment-sessions/{id}/submit."""
    # Specifies whether you intend to store the cardholder's payment details. If you set this
    # field to enabled, you must have obtained consent from the cardholder to store their payment
    # details and provide a customer ID or email address in the request. If the request's
    # payment_type is Installment, Recurring or Unscheduled, you do not need to provide this field.
    # Google Pay accepts disabled and enabled. Defaults to disabled.
    # [Optional]
    store_payment_details: StorePaymentDetails


class GooglePayConfiguration(GooglePayConfigurationBase):
    """Configuration options specific to Google Pay payments, with the account holder.

    Used by hosted payments and payment links. Payment sessions use FlowGooglePayConfiguration.
    """
    # The account holder's details.
    # [Optional]
    account_holder: AccountHolder


class FlowGooglePayConfiguration(GooglePayConfiguration):
    """Configuration options specific to Google Pay payments, as accepted by POST /payment-sessions."""
    # The status of the Google Pay payment total price. Defaults to final.
    # [Optional]
    total_price_status: GooglePayTotalPriceStatus


class StoredCardConfiguration:
    """Configuration options specific to stored card payments."""
    # The unique identifier for an existing customer. Enables the stored card payment method if the
    # customer has one or more payment instruments stored. This value takes precedence over
    # payment_method_configuration.stored_card.instrument_ids when choosing the stored cards to
    # present to the customer.
    # [Optional]
    # pattern ^(cus)_(\w{26})$
    customer_id: str
    # The unique identifiers for card instruments. Enables stored card payment method if any
    # exists. The first valid payment instrument in the list is shown to the customer as the
    # default option. Alternatively, you can specify a default payment instrument by providing its
    # ID in the payment_method_configuration.stored_card.default_instrument_id field.
    # [Optional]
    # pattern ^(src)_(\w{26})$ (each item)
    # min 1 items, max 10 items
    instrument_ids: List[str]
    # The unique identifier for the payment instrument to present to the customer as the default
    # option.
    # [Optional]
    # pattern ^(src)_(\w{26})$
    default_instrument_id: str


class SessionPaymentMethodConfigurationBase:
    """Configurations for payment method-specific settings, as accepted by
    POST /payment-sessions/{id}/submit."""
    # Configuration options specific to Apple Pay payments.
    # [Optional]
    applepay: ApplePayConfigurationBase
    # Configuration options specific to card payments.
    # [Optional]
    card: CardConfigurationBase
    # Configuration options specific to Google Pay payments.
    # [Optional]
    googlepay: GooglePayConfigurationBase


class LinksPaymentMethodConfiguration(SessionPaymentMethodConfigurationBase):
    """Configurations for payment method-specific settings, with account holders and no stored cards.

    Used by payment links. Hosted payments use SessionPaymentMethodConfiguration, which adds stored cards.
    """
    # Configuration options specific to Apple Pay payments.
    # [Optional]
    applepay: ApplePayConfiguration
    # Configuration options specific to card payments.
    # [Optional]
    card: CardConfiguration
    # Configuration options specific to Google Pay payments.
    # [Optional]
    googlepay: GooglePayConfiguration


class SessionPaymentMethodConfiguration(LinksPaymentMethodConfiguration):
    """Configurations for payment method-specific settings, with account holders and stored cards.

    Used by hosted payments. Payment sessions use FlowPaymentMethodConfiguration; payment links use
    LinksPaymentMethodConfiguration.
    """
    # Configuration options specific to stored card payments.
    # [Optional]
    stored_card: StoredCardConfiguration


class FlowPaymentMethodConfiguration(SessionPaymentMethodConfiguration):
    """Configurations for payment method-specific settings, as accepted by POST /payment-sessions."""
    # Configuration options specific to Apple Pay payments.
    # [Optional]
    applepay: FlowApplePayConfiguration
    # Configuration options specific to Google Pay payments.
    # [Optional]
    googlepay: FlowGooglePayConfiguration


class Item:
    """A line item of a payment session."""
    # The descriptive name of the line item.
    # [Required]
    # max 255 characters
    name: str
    # The number of line items.
    # [Required]
    # min 1
    quantity: int
    # The unit price of the item, in minor currency units.
    # [Required]
    # min 0
    unit_price: int
    # The item reference or product stock keeping unit (SKU).
    # [Optional]
    # max 255 characters
    reference: str
    # A code identifying a commodity for value-added tax (VAT) purposes.
    # [Optional]
    # max 12 characters
    commodity_code: str
    # The unit in which the item is measured, as a Unit of Measure (UoM) code.
    # [Optional]
    # max 12 characters
    unit_of_measure: str
    # The total cost of the line item, in minor currency units. The value should include any tax
    # and discounts applied using the formula: value = (quantity x unit_price) - discount_amount.
    # [Optional]
    # min 0
    total_amount: int
    # The total amount of sales tax or value-added tax (VAT) on the total purchase amount. Tax
    # should be included in the total purchase amount.
    # [Optional]
    # min 0
    tax_amount: int
    # The discount applied to each invoice line item.
    # [Optional]
    # min 0
    discount_amount: int
    # Link to the line item's product page.
    # [Optional]
    # max 1024 characters
    url: str
    # Link to the line item's product image.
    # [Optional]
    # max 1024 characters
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
    # max 3 characters
    # min 3 characters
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
    # Configurations for payment method-specific settings.
    # [Optional]
    payment_method_configuration: FlowPaymentMethodConfiguration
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
    # The 3D Secure configuration for the payment session. Sent as 3ds.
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
    """The request to create and submit a payment session (POST /payment-sessions/complete)."""
    # A unique token representing the additional customer data captured by Flow, as received from
    # the handleSubmit callback. Do not log or store this value.
    # [Required]
    session_data: str
    # The payment amount. Provide a value of 0 to perform a card verification. The amount must be
    # provided in the minor currency unit.
    # [Required]
    # min 0
    amount: int
    # The three-letter ISO currency code.
    # [Required]
    # max 3 characters
    # min 3 characters
    currency: Currency
    # Must be specified for card-not-present (CNP) payments. For example, a recurring mail order or
    # telephone order (MOTO) payment. Defaults to Regular.
    # [Optional]
    payment_type: PaymentType
    # The authorization type. Defaults to Final.
    # [Optional]
    authorization_type: AuthorizationType
    # The billing details.
    # [Required]
    billing: SessionBilling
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
    # Configurations for payment method-specific settings.
    # [Optional]
    # Deprecated: not part of the POST /payment-sessions/complete request in the API specification.
    # Set it on PaymentSessionsRequest or SubmitPaymentSessionRequest instead. Retained for
    # backwards compatibility and still sent when set. Will be removed in the next major version.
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
    # The 3D Secure configuration for the payment session. Sent as 3ds.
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
    # The information to process a recurring payment request. To be used when the payment_type is
    # Recurring.
    # [Optional]
    payment_plan: PaymentPlan


class PaymentInterfacesProcessingBase:
    """Use the processing object to influence or override the data sent during card processing."""
    # Specifies the preferred type of Primary Account Number (PAN) for the payment: dpan uses the
    # Checkout.com Network Token, fpan uses the full card number. This only works when source.type
    # is cards, instruments or tokens.
    # [Optional]
    pan_preference: PanPreference
    # Indicates whether to provision a network token for the payment. Defaults to true.
    # [Optional]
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
    # max 3 characters
    # min 3 characters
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
    # The 3D Secure configuration for the payment session. Sent as 3ds.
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
    # Configurations for payment method-specific settings.
    # [Optional]
    payment_method_configuration: SessionPaymentMethodConfigurationBase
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
