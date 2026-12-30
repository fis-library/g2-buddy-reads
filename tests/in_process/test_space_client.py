from unittest import mock

import pytest
from space_client.errors import (
    SpaceApiError,
    SpaceConnectionError,
)
from space_client.types.models import EvaluationError, FeatureEvaluationResult

from reads.clients import space_client
from reads.clients.space_client import Evaluation, SpaceClient
from reads.exceptions import SpaceUnavailableException


@pytest.fixture(autouse=True)
def space_settings(settings):
    settings.SPACE_URL = "https://space.test"
    settings.SPACE_API_KEY = "org_test"
    settings.SPACE_SERVICE = "Buks"


@pytest.fixture
def sdk(monkeypatch):
    """Sustituye el cliente del SDK por un mock"""
    fake = mock.Mock()
    monkeypatch.setattr(space_client, "_sdk", lambda: fake)
    return fake


# evaluate

def test_evaluate_without_consume_only_checks(sdk):
    sdk.features.evaluate.return_value = FeatureEvaluationResult(eval=True)

    evaluation = SpaceClient.evaluate("u1", "buddyReads.history")

    sdk.features.evaluate.assert_called_once_with("u1", "buks-buddyReads.history", None, server=False)
    assert evaluation == Evaluation(allowed=True, used={}, limit={}, consumption_id=None)


def test_evaluate_with_consume_prefixes_the_limits(sdk):
    sdk.features.evaluate.return_value = FeatureEvaluationResult(
        eval=True,
        used={"buks-buddyReads.maxActiveCreated": 2},
        limit={"buks-buddyReads.maxActiveCreated": 3},
        consumption_id="c-1",
    )

    evaluation = SpaceClient.evaluate("u1", "buddyReads.createBuddyRead", {"buddyReads.maxActiveCreated": 1})

    sdk.features.evaluate.assert_called_once_with(
        "u1", "buks-buddyReads.createBuddyRead", {"buks-buddyReads.maxActiveCreated": 1}, server=True
    )
    assert evaluation == Evaluation(
        allowed=True,
        used={"buks-buddyReads.maxActiveCreated": 2},
        limit={"buks-buddyReads.maxActiveCreated": 3},
        consumption_id="c-1",
    )


def test_evaluate_reports_a_reached_limit_without_raising(sdk):
    sdk.features.evaluate.return_value = FeatureEvaluationResult(eval=False)

    evaluation = SpaceClient.evaluate("u1", "buddyReads.createBuddyRead", {"buddyReads.maxActiveCreated": 1})

    assert evaluation.allowed is False


@pytest.mark.parametrize("code", ["SERVICE_NOT_FOUND", "SERVICE_DISABLED", "FLAG_NOT_FOUND"])
def test_evaluate_treats_configuration_errors_as_unavailable(sdk, code):
    sdk.features.evaluate.return_value = FeatureEvaluationResult(
        eval=False, error=EvaluationError(code=code, message="")
    )

    with pytest.raises(SpaceUnavailableException):
        SpaceClient.evaluate("u1", "buddyReads.history")


def test_evaluate_survives_the_sdk_failing_on_null_used_and_limit(sdk):
    payload = {"eval": False, "used": None, "limit": None, "error": {"code": "SERVICE_DISABLED", "message": ""}}
    sdk.features.evaluate.side_effect = lambda *args, **kwargs: FeatureEvaluationResult.from_dict(payload)

    with pytest.raises(SpaceUnavailableException):
        SpaceClient.evaluate("u1", "buddyReads.history")


@pytest.mark.parametrize(
    "error",
    [
        SpaceConnectionError("timeout"),
        SpaceApiError(404, "POST", "/features/u1/buks-x", {"error": "Contract with userId u1 not found"}),
    ],
    ids=["no-connection", "no-contract"],
)
def test_evaluate_raises_unavailable_when_space_fails(sdk, error):
    sdk.features.evaluate.side_effect = error

    with pytest.raises(SpaceUnavailableException):
        SpaceClient.evaluate("u1", "buddyReads.history")


@pytest.mark.parametrize("setting", ["SPACE_URL", "SPACE_API_KEY", "SPACE_SERVICE"])
def test_evaluate_raises_unavailable_without_configuration(sdk, settings, setting):
    setattr(settings, setting, "")

    with pytest.raises(SpaceUnavailableException):
        SpaceClient.evaluate("u1", "buddyReads.history")

    sdk.features.evaluate.assert_not_called()


# revert

def test_revert_sends_the_consumption_id(sdk):
    SpaceClient.revert("u1", "buddyReads.createBuddyRead", "c-1")

    sdk.features.revert_consumption.assert_called_once_with("u1", "buks-buddyReads.createBuddyRead", "c-1")


def test_revert_raises_unavailable_when_space_fails(sdk):
    sdk.features.revert_consumption.side_effect = SpaceConnectionError("timeout")

    with pytest.raises(SpaceUnavailableException):
        SpaceClient.revert("u1", "buddyReads.createBuddyRead", "c-1")


# change_usage

def test_change_usage_sends_the_delta_under_the_service(sdk):
    SpaceClient.change_usage("u1", "buddyReads.maxActiveCreated", -1)

    sdk.contracts.update_contract_usage_levels.assert_called_once_with(
        "u1", "buks", {"buddyReads.maxActiveCreated": -1}
    )


def test_change_usage_raises_unavailable_when_space_fails(sdk):
    sdk.contracts.update_contract_usage_levels.side_effect = SpaceConnectionError("timeout")

    with pytest.raises(SpaceUnavailableException):
        SpaceClient.change_usage("u1", "buddyReads.maxActiveCreated", -1)
