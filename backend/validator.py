def validate(result: dict) -> bool:
    return bool(result and result.get("response"))
