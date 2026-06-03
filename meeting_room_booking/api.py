import frappe


@frappe.whitelist(allow_guest=True)
def register_user():
    data = frappe.form_dict

    full_name = data.get("full_name")
    email = data.get("email")
    password = data.get("password")

    if not full_name:
        return "Please enter full name"

    if not email:
        return "Please enter email"

    if not password:
        return "Please enter password"

    if frappe.db.exists("User", email):
        return "User already registered"

    user = frappe.get_doc({
        "doctype": "User",
        "email": email,
        "first_name": full_name,
        "enabled": 1,
        "send_welcome_email": 0,
        "user_type": "Website User"
    })

    user.insert(ignore_permissions=True)
    user.new_password = password
    user.save(ignore_permissions=True)

    try:
        user.add_roles("Meeting User")
    except Exception:
        pass

    frappe.db.commit()

    return "User registered successfully"


@frappe.whitelist(allow_guest=True)
def get_rooms():
    return frappe.get_all(
        "Meeting Room",
        fields=["name"],
        order_by="name asc"
    )


@frappe.whitelist(allow_guest=True)
def create_booking():
    data = frappe.form_dict

    email = data.get("user")

    if not frappe.db.exists("User", email):
        return "Please register first"

    existing = frappe.db.exists(
        "Meeting Room Booking",
        {
            "room": data.get("room"),
            "date": data.get("date"),
            "start_time": data.get("start_time"),
            "end_time": data.get("end_time"),
            "status": ["in", ["Pending", "Approved"]]
        }
    )

    if existing:
        return "This room is already booked for this date and time"

    doc = frappe.get_doc({
        "doctype": "Meeting Room Booking",
        "user": email,
        "room": data.get("room"),
        "date": data.get("date"),
        "start_time": data.get("start_time"),
        "end_time": data.get("end_time"),
        "status": "Pending"
    })

    doc.insert(ignore_permissions=True)
    frappe.db.commit()

    return "Booking request submitted successfully. Status: Pending"
