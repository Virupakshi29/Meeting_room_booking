import frappe
from frappe.utils import now_datetime

def update_room_status():
    bookings = frappe.get_all(
        "Meeting Room Booking",
        filters={"booking_status": "Occupied"},
        fields=["name", "end_time"]
    )

    for booking in bookings:
        if booking.end_time and now_datetime() >= booking.end_time:
            frappe.db.set_value(
                "Meeting Room Booking",
                booking.name,
                "booking_status",
                "Available"
            )

    frappe.db.commit()
