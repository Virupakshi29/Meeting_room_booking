import frappe
from frappe.model.document import Document

class MeetingRoomBooking(Document):
    def validate(self):
        # Check if the room is already booked during this time
        if frappe.db.exists("Meeting Room Booking", {
            "room": self.room,
            "date": self.date,
            "name": ["!=", self.name],
            "start_time": ["<", self.end_time],
            "end_time": [">", self.start_time]
        }):
            frappe.throw("This room is already taken at this time!")