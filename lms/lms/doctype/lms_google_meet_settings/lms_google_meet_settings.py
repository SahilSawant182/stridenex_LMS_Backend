import frappe
from frappe.model.document import Document


class LMSGoogleMeetSettings(Document):
	pass


def get_permission_query_conditions(user=None):
	if not user:
		user = frappe.session.user
	if not user or user == "Guest":
		return "1=0"
	roles = set(frappe.get_roles(user))
	if roles.intersection({"Administrator", "System Manager", "Moderator"}):
		return None
	return f"`tabLMS Google Meet Settings`.`member` = {frappe.db.escape(user)}"


def has_permission(doc, ptype="read", user=None):
	if not user:
		user = frappe.session.user
	if not user or user == "Guest":
		return False
	roles = set(frappe.get_roles(user))
	if roles.intersection({"Administrator", "System Manager", "Moderator"}):
		return True
	return getattr(doc, "member", None) == user
