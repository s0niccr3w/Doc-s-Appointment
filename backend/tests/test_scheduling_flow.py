"""End-to-end flow: availability -> request -> matching -> assignment -> notifications."""

from tests.conftest import register_and_login

DATE = "2027-03-10"


def _setup(client):
    patient = register_and_login(client, "Patient", "Pat")
    doctor = register_and_login(client, "Doctor", "Dr Strange")
    admin = register_and_login(client, "Admin", "Ada")
    return patient, doctor, admin


def test_full_flow(client):
    patient, doctor, admin = _setup(client)

    # Doctor publishes two touching slots (allowed) and one overlapping slot (rejected).
    r1 = client.post("/api/doctor/availability", headers=doctor["headers"],
                     json={"availableDate": DATE, "startTime": "10:00", "endTime": "12:00"})
    assert r1.status_code == 201, r1.text
    slot1 = r1.json()
    assert slot1["availableDate"] == "2027-03-10T00:00:00"
    assert slot1["startTime"] == "10:00:00" and slot1["endTime"] == "12:00:00"
    assert r1.headers["location"] == f"/api/doctor/availability/{slot1['id']}"

    r2 = client.post("/api/doctor/availability", headers=doctor["headers"],
                     json={"availableDate": DATE, "startTime": "12:00", "endTime": "14:00"})
    assert r2.status_code == 201
    slot2 = r2.json()

    overlap = client.post("/api/doctor/availability", headers=doctor["headers"],
                          json={"availableDate": DATE, "startTime": "13:00", "endTime": "15:00"})
    assert overlap.status_code == 409
    assert overlap.json()["error"].startswith("This time overlaps")

    assert len(client.get("/api/doctor/availability", headers=doctor["headers"]).json()) == 2
    assert client.get(f"/api/doctor/availability/{slot2['id']}", headers=doctor["headers"]).json()["id"] == slot2["id"]
    missing = client.get("/api/doctor/availability/9999", headers=doctor["headers"])
    assert missing.status_code == 404 and missing.json()["title"] == "Not Found"

    # Patient asks for 11:00-13:00, which spans both slots.
    req = client.post("/api/patient/request", headers=patient["headers"],
                      json={"requestDate": DATE, "startTime": "11:00", "endTime": "13:00", "status": 0})
    assert req.status_code == 201, req.text
    request = req.json()
    assert request["status"] == 0
    assert request["patientId"] == patient["user"]["id"]

    # Admin sees it as pending and finds the doctor thanks to slot merging.
    pending = client.get("/api/admin/pending-requests", headers=admin["headers"]).json()
    assert [p["id"] for p in pending] == [request["id"]]

    found = client.get("/api/admin/available-doctors", headers=admin["headers"],
                       params={"date": request["requestDate"], "startTime": request["startTime"],
                               "endTime": request["endTime"]})
    assert found.status_code == 200, found.text
    doctors = found.json()
    assert doctors == [{"id": slot1["id"], "doctorId": doctor["user"]["id"], "doctorName": "Dr Strange"}]

    bad_time = client.get("/api/admin/available-doctors", headers=admin["headers"],
                          params={"date": DATE, "startTime": "nonsense", "endTime": "13:00"})
    assert bad_time.status_code == 400 and bad_time.json() == {"error": "Invalid time format"}

    # Assign.
    assigned = client.post("/api/admin/assign", headers=admin["headers"],
                           json={"requestId": request["id"], "doctorId": doctors[0]["doctorId"],
                                 "availabilityId": doctors[0]["id"]})
    assert assigned.status_code == 201, assigned.text
    appointment = assigned.json()
    assert appointment["status"] == 2
    assert appointment["appointmentDate"] == "2027-03-10T00:00:00"
    assert (appointment["startTime"], appointment["endTime"]) == ("11:00:00", "13:00:00")

    # Request is now Approved, so it is no longer pending.
    assert client.get("/api/admin/pending-requests", headers=admin["headers"]).json() == []
    assert client.get("/api/patient/my-requests", headers=patient["headers"]).json()[0]["status"] == 1
    assert len(client.get("/api/patient/my-appointments", headers=patient["headers"]).json()) == 1
    assert len(client.get("/api/doctor/my-appointments", headers=doctor["headers"]).json()) == 1
    assert len(client.get("/api/admin/all-appointments", headers=admin["headers"]).json()) == 1

    # The doctor is now busy at that time.
    again = client.get("/api/admin/available-doctors", headers=admin["headers"],
                       params={"date": DATE, "startTime": "11:30:00", "endTime": "12:30:00"})
    assert again.json() == []
    conflict = client.post("/api/admin/assign", headers=admin["headers"],
                           json={"requestId": request["id"], "doctorId": doctor["user"]["id"],
                                 "availabilityId": slot1["id"]})
    assert conflict.status_code == 409
    assert conflict.json()["error"] == "Doctor already has an appointment at this time"

    # Both sides got a notification.
    patient_notes = client.get("/api/notification", headers=patient["headers"]).json()
    doctor_notes = client.get("/api/notification", headers=doctor["headers"]).json()
    assert [n["title"] for n in patient_notes] == ["Appointment Confirmed"]
    assert patient_notes[0]["doctorName"] == "Dr Strange" and patient_notes[0]["patientName"] is None
    assert [n["title"] for n in doctor_notes] == ["New Appointment"]
    assert doctor_notes[0]["patientName"] == "Pat"
    assert patient_notes[0]["appointmentStartTime"] == "11:00:00"
    assert client.get("/api/notification/count", headers=patient["headers"]).json() == 1

    # Slots under an appointment cannot be deleted.
    blocked = client.delete(f"/api/doctor/availability/{slot1['id']}", headers=doctor["headers"])
    assert blocked.status_code == 409
    assert blocked.json()["error"] == "Cannot delete availability slot with existing appointments"

    # Only the owner can dismiss a notification.
    note_id = patient_notes[0]["id"]
    assert client.delete(f"/api/notification/{note_id}", headers=doctor["headers"]).status_code == 401
    assert client.delete(f"/api/notification/{note_id}", headers=patient["headers"]).status_code == 204
    assert client.delete(f"/api/notification/{note_id}", headers=patient["headers"]).status_code == 404
    assert client.get("/api/notification/count", headers=patient["headers"]).json() == 0


def test_delete_free_slot_and_ownership(client):
    _, doctor, _ = _setup(client)
    other = register_and_login(client, "Doctor", "Dr Who Else")

    slot = client.post("/api/doctor/availability", headers=doctor["headers"],
                       json={"availableDate": DATE, "startTime": "09:00", "endTime": "10:00"}).json()

    assert client.delete(f"/api/doctor/availability/{slot['id']}", headers=other["headers"]).status_code == 401
    assert client.delete(f"/api/doctor/availability/{slot['id']}", headers=doctor["headers"]).status_code == 204
    gone = client.delete(f"/api/doctor/availability/{slot['id']}", headers=doctor["headers"])
    assert gone.status_code == 404 and gone.json()["error"] == "Availability slot not found"


def test_doctor_without_covering_slot_is_not_offered(client):
    patient, doctor, admin = _setup(client)
    client.post("/api/doctor/availability", headers=doctor["headers"],
                json={"availableDate": DATE, "startTime": "10:00", "endTime": "11:00"})
    client.post("/api/doctor/availability", headers=doctor["headers"],
                json={"availableDate": DATE, "startTime": "11:30", "endTime": "13:00"})

    # A gap between 11:00 and 11:30 means 10:30-12:00 cannot be covered.
    found = client.get("/api/admin/available-doctors", headers=admin["headers"],
                       params={"date": DATE, "startTime": "10:30", "endTime": "12:00"})
    assert found.json() == []

    found = client.get("/api/admin/available-doctors", headers=admin["headers"],
                       params={"date": DATE, "startTime": "11:30", "endTime": "12:00"})
    assert len(found.json()) == 1


def test_assign_unknown_request_is_not_found(client):
    _, doctor, admin = _setup(client)
    response = client.post("/api/admin/assign", headers=admin["headers"],
                           json={"requestId": 999, "doctorId": doctor["user"]["id"], "availabilityId": 1})
    assert response.status_code == 404
    assert response.json()["error"] == "Appointment request not found"
