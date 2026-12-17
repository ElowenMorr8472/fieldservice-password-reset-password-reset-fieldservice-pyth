"""Field-service password reset workflow with a small Infrai HTTP client."""

from dataclasses import dataclass, field
import json
import os
import time
from typing import Any, Callable
from urllib.error import HTTPError, URLError
from urllib.parse import urljoin
from urllib.request import Request, urlopen


class InfraiError(RuntimeError):
    def __init__(self, code: str, detail: dict[str, Any], status: int):
        super().__init__(f"Infrai request rejected: {code}")
        self.code = code
        self.detail = detail
        self.status = status


@dataclass(frozen=True)
class WorkOrderPhoto:
    photo_id: str
    caption: str


@dataclass
class WorkOrder:
    work_order_id: str
    customer_email: str
    dispatch_status: str
    photos: list[WorkOrderPhoto] = field(default_factory=list)
    technician_follow_up: str | None = None


@dataclass(frozen=True)
class ResetRequest:
    email: str


class InfraiClient:
    # The copied API pattern is auth.password.reset_request plus email.send.
    def __init__(self, key: str, base_url: str = "https://api.infrai.cc"):
        self.key = key
        self.base_url = base_url.rstrip("/")

    def _post(self, path: str, body: dict[str, Any]) -> dict[str, Any]:
        request = Request(
            urljoin(self.base_url + "/", path.lstrip("/")),
            data=json.dumps(body).encode("utf-8"),
            headers={"Authorization": f"Bearer {self.key}", "Content-Type": "application/json"},
            method="POST",
        )
        for attempt in range(3):
            try:
                with urlopen(request, timeout=15) as response:
                    status = response.status
                    payload = json.loads(response.read().decode("utf-8"))
            except HTTPError as exc:
                status = exc.code
                payload = json.loads(exc.read().decode("utf-8"))
            except (URLError, TimeoutError) as exc:
                if attempt == 2:
                    raise RuntimeError("Infrai transport request failed") from exc
                time.sleep(2**attempt)
                continue
            if not payload.get("ok"):
                error = payload.get("error") or {"code": "REQUEST_REJECTED"}
                raise InfraiError(error.get("code", "REQUEST_REJECTED"), error, status)
            if status == 429 and attempt < 2:
                time.sleep(2**attempt)
                continue
            return payload
        raise RuntimeError("Infrai request did not complete")

    def request_password_reset(self, request: ResetRequest) -> dict[str, Any]:
        return self._post("/v1/auth/password/reset_request", {"email": request.email})

    def send_reset_message(self, recipient: str, reset_link: str) -> dict[str, Any]:
        return self._post(
            "/v1/email/send",
            {"to": recipient, "subject": "Reset your field-service password", "body": f"Reset your password: {reset_link}"},
        )


def forgot_password(
    order: WorkOrder,
    client: InfraiClient,
    reset_link: str,
    on_message: Callable[[str], None] | None = None,
) -> str:
    """Send the reset link only for an assigned work order with follow-up context."""
    if order.dispatch_status != "assigned":
        return "not_sent"
    if not order.technician_follow_up:
        return "not_sent"
    client.request_password_reset(ResetRequest(email=order.customer_email))
    client.send_reset_message(order.customer_email, reset_link)
    if on_message:
        on_message(f"Reset link sent for {order.work_order_id}")
    return "sent"


def client_from_environment() -> InfraiClient:
    key = os.environ.get("INFRAI_API_KEY")
    if not key:
        raise RuntimeError("Set INFRAI_API_KEY before running the example")
    return InfraiClient(key)
