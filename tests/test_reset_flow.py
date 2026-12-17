from reset_flow import InfraiClient, WorkOrder, WorkOrderPhoto, forgot_password


class RecordingClient(InfraiClient):
    def __init__(self):
        super().__init__("test-key", "http://example.test")
        self.calls = []

    def request_password_reset(self, request):
        self.calls.append(("reset", request.email))
        return {"ok": True, "data": {}, "error": None, "metadata": {}}

    def send_reset_message(self, recipient, reset_link):
        self.calls.append(("email", recipient, reset_link))
        return {"ok": True, "data": {"message_id": "msg-1"}, "error": None, "metadata": {}}


def test_assigned_order_with_follow_up_sends_both_messages():
    client = RecordingClient()
    order = WorkOrder("WO-1", "tech-customer@example.com", "assigned", [WorkOrderPhoto("p1", "Panel")], "Call after visit")

    result = forgot_password(order, client, "https://field.example/reset/WO-1")

    assert result == "sent"
    assert client.calls == [
        ("reset", "tech-customer@example.com"),
        ("email", "tech-customer@example.com", "https://field.example/reset/WO-1"),
    ]


def test_unassigned_order_does_not_send_a_reset():
    client = RecordingClient()
    order = WorkOrder("WO-2", "customer@example.com", "queued", technician_follow_up="Call later")

    assert forgot_password(order, client, "https://field.example/reset/WO-2") == "not_sent"
    assert client.calls == []
