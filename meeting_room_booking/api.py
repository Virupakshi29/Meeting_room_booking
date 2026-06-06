import frappe
from frappe.auth import LoginManager


@frappe.whitelist(allow_guest=True)
def register_user(full_name=None, email=None, password=None):
    if not full_name or not email or not password:
        return "Please fill all fields"

    if frappe.db.exists("User", email):
        return "User already registered"

    user = frappe.get_doc({
        "doctype": "User",
        "email": email,
        "first_name": full_name,
        "enabled": 1,
        "user_type": "Website User",
        "send_welcome_email": 0
    })

    user.insert(ignore_permissions=True)
    user.new_password = password
    user.save(ignore_permissions=True)

    try:
        user.add_roles("Meeting User")
    except Exception:
        pass

    frappe.db.commit()
    return "Registered successfully"


@frappe.whitelist(allow_guest=True)
def login_user(email=None, password=None):
    if not email or not password:
        return {"message": "Enter email and password"}

    try:
        login_manager = LoginManager()
        login_manager.authenticate(email, password)
        login_manager.post_login()

        roles = frappe.get_roles(email)

        if "Meeting Room Admin" in roles or "System Manager" in roles:
            role = "Admin"
        else:
            role = "User"

        return {
            "message": "Login successful",
            "user": email,
            "role": role
        }

    except Exception:
        return {"message": "Invalid email or password"}


@frappe.whitelist(allow_guest=True)
def get_dashboard_data(user=None, role=None):
    rooms = frappe.get_all("Meeting Room", fields=["name"])

    all_bookings = frappe.get_all(
        "Meeting Room Booking",
        fields=["name", "user", "room", "date", "start_time", "end_time", "status"],
        order_by="creation desc"
    )

    booked_rooms = list(set([
        b.room for b in all_bookings
        if b.status in ["Pending", "Approved"]
    ]))

    available_rooms = [
        r.name for r in rooms
        if r.name not in booked_rooms
    ]

    if role == "Admin":
        bookings = all_bookings
    else:
        bookings = [b for b in all_bookings if b.user == user]

    return {
        "total_rooms": len(rooms),
        "total_bookings": len(all_bookings),
        "available_rooms": available_rooms,
        "booked_rooms": booked_rooms,
        "bookings": bookings
    }


@frappe.whitelist(allow_guest=True)
def create_booking(user=None, room=None, date=None, start_time=None, end_time=None):
    if not user or not room or not date or not start_time or not end_time:
        return "Please fill all booking fields"

    existing = frappe.db.exists(
        "Meeting Room Booking",
        {
            "room": room,
            "date": date,
            "start_time": start_time,
            "end_time": end_time,
            "status": ["in", ["Pending", "Approved"]]
        }
    )

    if existing:
        return "This room is already booked"

    doc = frappe.get_doc({
        "doctype": "Meeting Room Booking",
        "user": user,
        "room": room,
        "date": date,
        "start_time": start_time,
        "end_time": end_time,
        "status": "Pending"
    })

    doc.insert(ignore_permissions=True)
    frappe.db.commit()

    return "Booking submitted successfully. Status: Pending"


@frappe.whitelist(allow_guest=True)
def cancel_booking(user=None, booking_id=None):
    doc = frappe.get_doc("Meeting Room Booking", booking_id)

    if doc.user != user:
        return "You can cancel only your own booking"

    if doc.status != "Pending":
        return "Only pending bookings can be cancelled"

    doc.status = "Cancelled"
    doc.save(ignore_permissions=True)
    frappe.db.commit()

    return "Booking cancelled successfully"


@frappe.whitelist(allow_guest=True)
def admin_update_status(user=None, booking_id=None, status=None):
    roles = frappe.get_roles(user)

    if "Meeting Room Admin" not in roles and "System Manager" not in roles:
        return "Only admin can approve or reject"

    if status not in ["Approved", "Rejected"]:
        return "Invalid status"

    doc = frappe.get_doc("Meeting Room Booking", booking_id)
    doc.status = status
    doc.save(ignore_permissions=True)
    frappe.db.commit()

    return "Booking " + status
