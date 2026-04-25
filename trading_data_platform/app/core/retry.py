from __future__ import annotations

import time
from functools import wraps

from app.core.logger import log_step


def retry(times: int = 3, delay_seconds: float = 0.5):
    """Tiny retry wrapper for pipeline steps; Airflow/Prefect would handle this in production."""
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            last_error = None
            for attempt in range(1, times + 1):
                try:
                    return fn(*args, **kwargs)
                except Exception as exc:
                    last_error = exc
                    log_step(f"{fn.__name__} failed on attempt {attempt}/{times}: {exc}", level="WARN")
                    if attempt < times:
                        time.sleep(delay_seconds)
            raise last_error
        return wrapper
    return decorator
