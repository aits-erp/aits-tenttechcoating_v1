import frappe
import json


@frappe.whitelist(allow_guest=True)
def say_hello():
    # device heartbeat
    return {"status": 1}


@frappe.whitelist(allow_guest=True)
def transaction():

    try:

        # handle json or form-data
        if frappe.request.data:
            data = json.loads(frappe.request.data)
        else:
            data = frappe.form_dict

        trans = data.get("trans", [])

        result = []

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

                # prevent duplicate entry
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

            result.append({
                "txnId": txn_id,
                "status": 1
            })

        return {
            "transStatus": result
        }

    except Exception:

        frappe.log_error(
            frappe.get_traceback(),
            "Minop Attendance Error"
        )

        return {
            "status": 0
        }