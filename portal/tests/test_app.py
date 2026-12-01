"""Tests CI runs on every pull request. Story #1 and #2 add their own tests here."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import app as portal  # noqa: E402


def client():
    portal.app.config["TESTING"] = True
    return portal.app.test_client()


def login(c, user):
    return c.post("/login", data={"username": user, "password": portal.PASSWORD}, follow_redirects=True)


def test_healthz_is_ok():
    r = client().get("/healthz")
    assert r.status_code == 200
    assert r.get_json()["status"] == "ok"


def test_home_requires_login():
    r = client().get("/")
    assert r.status_code == 302 and "/login" in r.headers["Location"]


def test_wrong_password_is_rejected():
    r = client().post("/login", data={"username": "ana", "password": "nope"})
    assert b"Wrong user or password" in r.data


def test_rbac_analyst_sees_masked_email():
    c = client()
    page = login(c, "ana").data.decode()
    assert "m***@example.com" in page and "mary.smith@example.com" not in page


def test_abac_eu_analyst_sees_only_eu_rows():
    c = client()
    page = login(c, "eva").data.decode()
    assert "Aoife Murphy" in page and "Mary Smith" not in page


def test_only_owner_and_steward_read_audit():
    c = client()
    login(c, "ana")
    assert c.get("/audit").status_code == 403
    c2 = client()
    login(c2, "sam")
    assert c2.get("/audit").status_code == 200
