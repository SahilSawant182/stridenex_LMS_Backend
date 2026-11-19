// Copyright (c) 2026, Frappe and contributors
// For license information, please see license.txt

frappe.ui.form.on("LMS Instructor Payout Sheet", {
	refresh(frm) {
		if (frm.doc.docstatus === 0 && !frm.is_new()) {
			frm.add_custom_button(__("Refresh Payout Summary"), function() {
				frappe.call({
					method: "fetch_instructor_rows",
					doc: frm.doc,
					freeze: true,
					freeze_message: __("Calculating instructor payouts..."),
					callback: function(r) {
						if (!r.exc) {
							frm.reload_doc();
							frappe.show_alert({
								message: __("Instructor payout rows refreshed."),
								indicator: "green"
							});
						}
					}
				});
			});
		}
	},
});
