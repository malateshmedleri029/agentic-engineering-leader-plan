import json
import logging
import sys
import time
import uuid
from contextvars import ContextVar
from typing import Any

trace_id: ContextVar[str] = ContextVar("trace_id", default="-")


def new_trace() -> str:
    value = uuid.uuid4().hex[:12]
    trace_id.set(value)
    return value


def log(event: str, **fields: Any) -> None:
    line = {"time": round(time.time(), 3), "event": event, "trace": trace_id.get(), **fields}
    logging.getLogger("claims").info(json.dumps(line))


logging.basicConfig(stream=sys.stdout, level=logging.INFO, format="%(message)s")
