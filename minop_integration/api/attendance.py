import frappe
import json

@frappe.whitelist(allow_guest=True)
def say_hello():

    frappe.response["status"] = 1
    return


@frappe.whitelist(allow_guest=True)
def transaction():

    try:

        # read request body
        if frappe.request.data:
            data = json.loads(frappe.request.data)
        else:
            data = frappe.form_dict

        trans = data.get("trans", [])

        trans_status = []

        for row in trans:

            txn_id = row.get("txnId")
            punch_id = row.get("punchId")
            time = row.get("txnDateTime")
            mode = row.get("mode")

            # find employee
            employee = frappe.db.get_value(
                "Employee",
                {"attendance_device_id": punch_id},
                "name"
            )

            if employee:

                exists = frappe.db.exists(
                    "Employee Checkin",
                    {
                        "employee": employee,
                        "time": time
                    }
                )

                if not exists:

                    doc = frappe.get_doc({
                        "doctype": "Employee Checkin",
                        "employee": employee,
                        "time": time,
                        "log_type": mode
                    })

                    doc.insert(ignore_permissions=True)

            # build response for each transaction
            trans_status.append({
                "txnId": txn_id,
                "status": 1
            })

        frappe.response["transStatus"] = trans_status

    except Exception:

        frappe.log_error(
            frappe.get_traceback(),
            "Minop Transaction Error"
        )

        frappe.response["transStatus"] = []

    return
