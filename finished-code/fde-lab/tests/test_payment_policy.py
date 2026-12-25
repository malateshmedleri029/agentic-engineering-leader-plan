from pathlib import Path

import cedarpy
import pytest

RULES = Path("policies/payments.cedar").read_text() + Path("policies/investigated.cedar").read_text()


@pytest.mark.parametrize(("given", "allowed"), [
    ({"claim": "C-1", "dollars": 300}, True),
    ({"claim": "C-1", "dollars": 4200}, False),
    ({"claim": "C-1", "dollars": -50}, False),
    ({"claim": "C-9", "dollars": 300}, False),
    ({"claim": "C-1"}, False),
])
def test_the_rules_before_they_go_to_aws(given: dict[str, object], allowed: bool) -> None:
    request = {"principal": 'AgentCore::IamEntity::"agent"', "action": 'AgentCore::Action::"FULL_TOOL_NAME"',
               "resource": 'AgentCore::Gateway::"GATEWAY_ARN"', "context": {"input": given}}
    assert cedarpy.is_authorized(request, RULES, []).allowed is allowed
