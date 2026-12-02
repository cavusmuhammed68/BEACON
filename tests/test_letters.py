"""Letter builder: validation, wording and the Word download."""
import io
import re
import unittest
import zipfile

from beacon import create_app
from beacon.services.letters import clean_letter_form, letter_blocks, letter_text


def csrf_from(html: str) -> str:
    return re.search(r'name="csrf" value="([^"]+)"', html).group(1)


class LetterTests(unittest.TestCase):
    def test_required_fields(self):
        _, errors = clean_letter_form({})
        self.assertEqual(set(errors), {"organisation", "contact_name", "contact_role"})

    def test_bad_email_is_reported(self):
        _, errors = clean_letter_form({"organisation": "A", "contact_name": "B", "contact_role": "C", "email": "nope"})
        self.assertIn("email", errors)

    def test_contributions_appear(self):
        data, _ = clean_letter_form({"organisation": "Grid Co", "contact_name": "Ann", "contact_role": "CTO",
                                     "advisory": "on", "staff_days": "15", "inkind_value": "30,000"})
        text = letter_text(letter_blocks(data))
        self.assertIn("advisory board", text)
        self.assertIn("about 15 days", text)
        self.assertIn("£30,000", text)

    def test_word_download(self):
        app = create_app("test")
        client = app.test_client()
        token = csrf_from(client.get("/work-with-us/").get_data(as_text=True))
        response = client.post("/partners/letter", data={
            "csrf": token, "organisation": "Grid Co", "contact_name": "Ann", "contact_role": "CTO", "action": "docx"})
        self.assertEqual(response.status_code, 200)
        with zipfile.ZipFile(io.BytesIO(response.data)) as docx:
            self.assertIn("word/document.xml", docx.namelist())

    def test_interest_is_stored(self):
        app = create_app("test")
        client = app.test_client()
        store = app.extensions["interest_store"]
        before = store.count()
        token = csrf_from(client.get("/work-with-us/").get_data(as_text=True))
        response = client.post("/partners/interest", data={
            "csrf": token, "name": "Ann", "organisation": "Grid Co", "email": "ann@grid.co.uk", "interests": "Advisory board"})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(store.count(), before + 1)


if __name__ == "__main__":
    unittest.main()
