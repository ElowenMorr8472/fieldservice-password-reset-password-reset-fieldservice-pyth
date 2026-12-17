from reset_flow import WorkOrder, WorkOrderPhoto, client_from_environment, forgot_password


def main() -> None:
    order = WorkOrder(
        work_order_id="WO-1042",
        customer_email="customer@example.com",
        dispatch_status="assigned",
        photos=[WorkOrderPhoto("photo-7", "Meter panel")],
        technician_follow_up="Confirm replacement part before Friday",
    )
    result = forgot_password(order, client_from_environment(), "https://field.example/reset/WO-1042")
    print({"work_order_id": order.work_order_id, "photos": len(order.photos), "reset": result})


if __name__ == "__main__":
    main()
