import json


def json_format(diff: list[dict]) -> str:
    # serializes the internal representation as is: nodes keep their types
    # and raw values, so any program can consume the result. Values that
    # json does not know (e.g. yaml dates) render via str(), like in the
    # other formatters; nan/inf floats raise instead of producing invalid
    # JSON tokens.
    return json.dumps(diff, indent=4, default=str, allow_nan=False)
