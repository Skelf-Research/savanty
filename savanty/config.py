"""Environment setting parsing shared by the CLI and solver."""

import os


def env_int(name: str, default: int, *, environ: dict[str, str] | None = None) -> int:
    """Return a positive integer environment setting with a useful error on invalid input."""
    value = (os.environ if environ is None else environ).get(name)
    if value is None:
        return default

    unit = " of seconds" if name == "SAVANTY_SOLVE_TIMEOUT" else ""
    try:
        parsed = int(value)
    except (TypeError, ValueError):
        raise ValueError(f"{name} must be a positive whole number{unit}, got {value!r}") from None
    if parsed <= 0:
        raise ValueError(f"{name} must be a positive whole number{unit}, got {value!r}")
    return parsed
