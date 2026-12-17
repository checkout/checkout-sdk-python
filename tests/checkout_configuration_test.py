import os

from unittest.mock import Mock

import pytest

from checkout_sdk.checkout_configuration import CheckoutConfiguration
from checkout_sdk.environment import Environment
from checkout_sdk.exception import CheckoutArgumentException
from checkout_sdk.environment_subdomain import EnvironmentSubdomain
from checkout_sdk.default_keys_credentials import DefaultKeysSdkCredentials
from checkout_sdk.http_client_interface import HttpClientBuilderInterface


def test_should_create_configuration():
    credentials = DefaultKeysSdkCredentials(
        os.environ.get("CHECKOUT_DEFAULT_SECRET_KEY"),
        os.environ.get("CHECKOUT_DEFAULT_PUBLIC_KEY")
    )
    http_client = Mock(spec=HttpClientBuilderInterface)

    configuration = CheckoutConfiguration(
        credentials=credentials,
        environment=Environment.sandbox(),
        http_client=http_client
    )

    assert configuration.credentials == credentials
    assert configuration.environment.base_uri == Environment.sandbox().base_uri
    assert configuration.environment.base_uri == "https://api.sandbox.checkout.com/"
    assert configuration.http_client == http_client
    assert configuration.environment_subdomain is None


def test_environment_sandbox_urls():
    env = Environment.sandbox()
    assert env.base_uri == "https://api.sandbox.checkout.com/"
    assert env.forward_uri == "https://forward.sandbox.checkout.com/"
    assert env.identity_uri == "https://identity-verification.sandbox.checkout.com/"


def test_environment_production_urls():
    env = Environment.production()
    assert env.base_uri == "https://api.checkout.com/"
    assert env.forward_uri == "https://forward.checkout.com/"
    assert env.identity_uri == "https://identity-verification.checkout.com/"


@pytest.mark.parametrize(
    "subdomain, expected_url, expected_authorization_uri",
    [
        ("a", "https://a.api.sandbox.checkout.com/",
         "https://a.access.sandbox.checkout.com/connect/token"),
        ("ab", "https://ab.api.sandbox.checkout.com/",
         "https://ab.access.sandbox.checkout.com/connect/token"),
        ("abc", "https://abc.api.sandbox.checkout.com/",
         "https://abc.access.sandbox.checkout.com/connect/token"),
        ("abc1", "https://abc1.api.sandbox.checkout.com/",
         "https://abc1.access.sandbox.checkout.com/connect/token"),
        ("12345domain", "https://12345domain.api.sandbox.checkout.com/",
         "https://12345domain.access.sandbox.checkout.com/connect/token"),
        ("pl-vkuhvk4v", "https://pl-vkuhvk4v.api.sandbox.checkout.com/",
         "https://vkuhvk4v.access.sandbox.checkout.com/connect/token"),
        ("pl-abc123", "https://pl-abc123.api.sandbox.checkout.com/",
         "https://abc123.access.sandbox.checkout.com/connect/token"),
        ("plabc", "https://plabc.api.sandbox.checkout.com/",
         "https://plabc.access.sandbox.checkout.com/connect/token")
    ]
)
def test_should_create_configuration_with_subdomain(subdomain, expected_url, expected_authorization_uri):
    credentials = DefaultKeysSdkCredentials(
        os.environ.get("CHECKOUT_DEFAULT_SECRET_KEY"),
        os.environ.get("CHECKOUT_DEFAULT_PUBLIC_KEY")
    )
    http_client = Mock(spec=HttpClientBuilderInterface)

    environment_subdomain = EnvironmentSubdomain(Environment.sandbox(), subdomain)

    configuration = CheckoutConfiguration(
        credentials=credentials,
        environment=Environment.sandbox(),
        http_client=http_client,
        environment_subdomain=environment_subdomain
    )

    assert configuration.credentials == credentials
    assert configuration.environment.base_uri == Environment.sandbox().base_uri
    assert configuration.http_client == http_client
    assert configuration.environment_subdomain.base_uri == expected_url
    assert configuration.environment_subdomain.authorization_uri == expected_authorization_uri


@pytest.mark.parametrize(
    "subdomain",
    ["", " ", "   ", " - ", "a b", "ab c1.", "foo-", "-foo", "FooBar", "test-123", "foo-bar", "pl-"]
)
def test_should_fail_with_bad_subdomain(subdomain):
    with pytest.raises(CheckoutArgumentException) as excinfo:
        EnvironmentSubdomain(Environment.sandbox(), subdomain)
    assert "invalid environment subdomain" in str(excinfo.value)


def test_should_fail_with_subdomain_containing_trailing_newline():
    with pytest.raises(CheckoutArgumentException) as excinfo:
        EnvironmentSubdomain(Environment.sandbox(), "abc123\n")
    assert "invalid environment subdomain" in str(excinfo.value)


@pytest.mark.parametrize(
    "subdomain, expected_url, expected_authorization_uri",
    [
        ("1234prod", "https://1234prod.api.checkout.com/",
         "https://1234prod.access.checkout.com/connect/token"),
        ("pl-1234prod", "https://pl-1234prod.api.checkout.com/",
         "https://1234prod.access.checkout.com/connect/token")
    ]
)
def test_should_create_configuration_with_subdomain_for_production(subdomain, expected_url,
                                                                   expected_authorization_uri):
    credentials = DefaultKeysSdkCredentials(
        os.environ.get("CHECKOUT_DEFAULT_SECRET_KEY"),
        os.environ.get("CHECKOUT_DEFAULT_PUBLIC_KEY")
    )
    http_client = Mock(spec=HttpClientBuilderInterface)

    environment_subdomain = EnvironmentSubdomain(Environment.production(), subdomain)

    configuration = CheckoutConfiguration(
        credentials=credentials,
        environment=Environment.production(),
        http_client=http_client,
        environment_subdomain=environment_subdomain
    )

    assert configuration.credentials == credentials
    assert configuration.environment.base_uri == Environment.production().base_uri
    assert configuration.http_client == http_client
    assert configuration.environment_subdomain.base_uri == expected_url
    assert configuration.environment_subdomain.authorization_uri == expected_authorization_uri
