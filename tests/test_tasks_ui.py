import os
from uuid import uuid4

from playwright.sync_api import Page, expect


def test_create_and_filter_completed_task(page: Page, demo_credentials: dict[str, str]):
    page.goto(os.getenv("DEMO_UI_URL", "http://127.0.0.1:5173"))
    page.get_by_label("Username").fill(demo_credentials["username"])
    page.get_by_label("Password").fill(demo_credentials["password"])
    page.get_by_role("button", name="Log in").click()
    expect(page.get_by_role("heading", name="Tasks")).to_be_visible()

    title = f"Browser task {uuid4().hex}"
    page.get_by_label("Task title").fill(title)
    page.get_by_role("button", name="Add task").click()

    task_row = page.get_by_role("listitem").filter(has_text=title)
    expect(task_row).to_be_visible()
    task_row.get_by_role("button", name="Mark complete").click()
    expect(task_row.get_by_text("Completed", exact=True)).to_be_visible()

    filters = page.get_by_role("group", name="Filter tasks")
    filters.get_by_role("button", name="Open", exact=True).click()
    expect(task_row).to_have_count(0)
    filters.get_by_role("button", name="Completed", exact=True).click()
    expect(task_row).to_be_visible()
    expect(task_row.get_by_role("button", name="Reopen")).to_be_visible()
