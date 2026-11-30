from dataclasses import dataclass
from typing import Any

from cactus_test_definitions.errors import TestProcedureDefinitionError
from cactus_test_definitions.parameters import (
    ParameterSchema,
    ParameterType,
    validate_parameters,
)
from cactus_test_definitions.variable_expressions import (
    parse_variable_expression_body,
    try_extract_variable_expression,
)


@dataclass
class Action:
    type: str
    parameters: dict[str, Any]

    def __post_init__(self) -> None:
        """Some parameter values might contain variable expressions (eg: a string "$now") that needs to be replaced
        with an parsed Expression object instead."""
        for k, v in self.parameters.items():
            if isinstance(v, list):
                for list_idx in range(len(v)):
                    variable_expr = try_extract_variable_expression(v[list_idx])
                    if variable_expr:
                        v[list_idx] = parse_variable_expression_body(variable_expr, k)

            else:
                variable_expr = try_extract_variable_expression(v)
                if variable_expr:
                    self.parameters[k] = parse_variable_expression_body(variable_expr, k)


# The parameter schema for each action, keyed by the action name
ACTION_PARAMETER_SCHEMA: dict[str, dict[str, ParameterSchema]] = {
    "enable-steps": {"steps": ParameterSchema(True, ParameterType.ListString)},
    "remove-steps": {"steps": ParameterSchema(True, ParameterType.ListString)},
    "finish-test": {
        "fail_message": ParameterSchema(False, ParameterType.String),  # If set - this test is a failed finish
    },
    "set-default-der-control": {
        "derp_id": ParameterSchema(False, ParameterType.Integer),
        "opModImpLimW": ParameterSchema(False, ParameterType.Float),
        "opModExpLimW": ParameterSchema(False, ParameterType.Float),
        "opModGenLimW": ParameterSchema(False, ParameterType.Float),
        "opModLoadLimW": ParameterSchema(False, ParameterType.Float),
        "opModStorageTargetW": ParameterSchema(False, ParameterType.Float),
        "setGradW": ParameterSchema(False, ParameterType.Integer),  # Hundredths of a percent / second
        "cancelled": ParameterSchema(False, ParameterType.Boolean),
    },
    "create-der-control": {
        "start": ParameterSchema(True, ParameterType.DateTime),
        "duration_seconds": ParameterSchema(True, ParameterType.Integer),
        "pow_10_multipliers": ParameterSchema(False, ParameterType.Integer),
        "der_program_tag": ParameterSchema(False, ParameterType.String),  # Parent DERProgram to nest under
        "primacy": ParameterSchema(False, ParameterType.Integer),
        "fsa_id": ParameterSchema(False, ParameterType.Integer),
        "randomizeStart_seconds": ParameterSchema(False, ParameterType.Integer),
        "ramp_time_seconds": ParameterSchema(False, ParameterType.Float),
        "opModEnergize": ParameterSchema(False, ParameterType.Boolean),
        "opModConnect": ParameterSchema(False, ParameterType.Boolean),
        "opModImpLimW": ParameterSchema(False, ParameterType.Float),
        "opModExpLimW": ParameterSchema(False, ParameterType.Float),
        "opModGenLimW": ParameterSchema(False, ParameterType.Float),
        "opModLoadLimW": ParameterSchema(False, ParameterType.Float),
        "opModFixedW": ParameterSchema(False, ParameterType.Float),
        "opModStorageTargetW": ParameterSchema(False, ParameterType.Float),
        "tag": ParameterSchema(False, ParameterType.String),
        "end_device_indexes": ParameterSchema(
            False, ParameterType.ListInteger
        ),  # If set - have this control be "shared" across these specified EndDevice's
    },
    "create-der-program": {
        "primacy": ParameterSchema(True, ParameterType.Integer),
        "fsa_id": ParameterSchema(False, ParameterType.Integer),
        "end_device_indexes": ParameterSchema(
            False, ParameterType.ListInteger
        ),  # If set - have this DERProgram be "shared" across these specified EndDevice's
        "tag": ParameterSchema(False, ParameterType.String),
    },
    "cancel-active-der-controls": {},
    "set-comms-rate": {
        "dcap_poll_seconds": ParameterSchema(False, ParameterType.Integer),
        "edev_post_seconds": ParameterSchema(False, ParameterType.Integer),
        "edev_list_poll_seconds": ParameterSchema(False, ParameterType.Integer),
        "fsa_list_poll_seconds": ParameterSchema(False, ParameterType.Integer),
        "derp_list_poll_seconds": ParameterSchema(False, ParameterType.Integer),
        "der_list_poll_seconds": ParameterSchema(False, ParameterType.Integer),
        "mup_list_poll_seconds": ParameterSchema(False, ParameterType.Integer),
        "mup_post_seconds": ParameterSchema(False, ParameterType.Integer),
        "tp_list_poll_seconds": ParameterSchema(False, ParameterType.Integer),  # TariffProfileList poll rate
        "tti_list_poll_seconds": ParameterSchema(False, ParameterType.Integer),  # TimeTariffIntervalList poll rate
    },
    "communications-status": {"enabled": ParameterSchema(True, ParameterType.Boolean)},
    "edev-registration-links": {"enabled": ParameterSchema(True, ParameterType.Boolean)},
    "register-end-device": {
        "nmi": ParameterSchema(False, ParameterType.String),
        "registration_pin": ParameterSchema(False, ParameterType.Integer),
        "aggregator_lfdi": ParameterSchema(False, ParameterType.HexBinary),
        "aggregator_sfdi": ParameterSchema(False, ParameterType.Integer),
    },
    "create-tariff-profile": {
        "primacy": ParameterSchema(True, ParameterType.Integer),
        "fsa_id": ParameterSchema(False, ParameterType.Integer),
        "price_pow_10_multiplier": ParameterSchema(False, ParameterType.Integer),
        "tag": ParameterSchema(False, ParameterType.String),
    },
    "create-rate-component": {
        "tariff_profile_tag": ParameterSchema(False, ParameterType.String),  # Parent TariffProfile to nest under
        "role_flags": ParameterSchema(False, ParameterType.Integer),
        "commodity": ParameterSchema(False, ParameterType.Integer),
        "data_qualifier": ParameterSchema(False, ParameterType.Integer),
        "flow_direction": ParameterSchema(False, ParameterType.Integer),
        "kind": ParameterSchema(False, ParameterType.Integer),
        "phase": ParameterSchema(False, ParameterType.Integer),
        "power_of_ten_multiplier": ParameterSchema(False, ParameterType.Integer),
        "uom": ParameterSchema(False, ParameterType.Integer),
        "tag": ParameterSchema(False, ParameterType.String),
    },
    "create-time-tariff-interval": {
        "start": ParameterSchema(True, ParameterType.DateTime),
        "duration_seconds": ParameterSchema(True, ParameterType.Integer),
        "rate_component_tag": ParameterSchema(False, ParameterType.String),  # Parent RateComponent to nest under
        "price_pow10_encoded_block0": ParameterSchema(True, ParameterType.Integer),  # pow10 encoded price
        "price_pow10_encoded_block1": ParameterSchema(False, ParameterType.Integer),  # pow10 encoded price
        "price_start_pow10_block1": ParameterSchema(False, ParameterType.Integer),  # startValue for block1
        "tag": ParameterSchema(False, ParameterType.String),
    },
    "cancel-time-tariff-intervals": {
        "tag": ParameterSchema(False, ParameterType.String),  # If set - ONLY cancel the TTI with the specified tag
    },
    "delete-rate-component": {
        "tag": ParameterSchema(True, ParameterType.String),
    },
    "remove-function-set-assignment": {
        "fsa_id": ParameterSchema(True, ParameterType.Integer),
    },  # Removes / Hides a FunctionSetAssignment
    "create-wellknown-route": {
        "version": ParameterSchema(True, ParameterType.String),
        "dcap_paths": ParameterSchema(True, ParameterType.ListString),
    },  # Adds an entry to the .well-known/csipaus file
    "add-proxy-route": {
        "route": ParameterSchema(True, ParameterType.String),
        "proxy_to": ParameterSchema(True, ParameterType.String),
    },  # Future client requests to route (eg /dcap) will instead be proxied to the specified path (/my/other/dcap)
    "force-response-status": {
        "endpoint": ParameterSchema(True, ParameterType.String),
        "status": ParameterSchema(True, ParameterType.Integer),
        "retry_after_seconds": ParameterSchema(False, ParameterType.Integer),  # Sets the Retry-After response header
        "duration_seconds": ParameterSchema(
            False, ParameterType.Integer
        ),  # Apply for this long (default: unlimited). Re-running for the same endpoint replaces the override, so
        # duration_seconds: 0 is the way to clear it early (any status, even 200, is otherwise still forced)
    },  # Intercepts matching requests before they reach the normal handler and returns the given status instead.
    # Auto expires after duration_seconds (measured from when this action runs), after which matching requests are
    # served normally again - independent of whatever value (if any) was sent in the Retry-After header.
    "rewrite-xml-namespaces": {
        "sep2": ParameterSchema(False, ParameterType.String),  # Prefix for sep2. If unset - stays the default namespace
        "csipaus": ParameterSchema(False, ParameterType.String),  # Prefix for CSIP-Aus. If unset - stays "csipaus"
    },  # Future proxied sep+xml responses are re-serialised with these prefixes (declared on the root element).
    # Namespace URIs are unchanged.
    "override-link-href": {
        "link": ParameterSchema(True, ParameterType.String),  # Link element name eg: ConnectionPointLink
        "href": ParameterSchema(True, ParameterType.String),
    },  # Future proxied sep+xml responses will have the href of every matching link element replaced with href.
    # Combine with add-proxy-route so the new href still reaches the original resource.
}
VALID_ACTION_NAMES: set[str] = set(ACTION_PARAMETER_SCHEMA.keys())


def validate_action_parameters(procedure_name: str, step: str, action: Action) -> None:
    """Validates the action parameters for the parent TestProcedure based on the  ACTION_PARAMETER_SCHEMA

    raises TestProcedureDefinitionError on failure"""
    location = f"{procedure_name}.{step} Action: {action.type}"  # Descriptive location of this action being validated

    parameter_schema = ACTION_PARAMETER_SCHEMA.get(action.type, None)
    if parameter_schema is None:
        raise TestProcedureDefinitionError(f"{location} not a valid action name. {VALID_ACTION_NAMES}")

    validate_parameters(location, action.parameters, parameter_schema)
