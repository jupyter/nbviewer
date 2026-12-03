import requests

from .base import NBViewerTestCase


class TestNBViewer(NBViewerTestCase):

    def test_get_index(self):
        r = requests.get(self.url())
        r.raise_for_status()

    def test_static_files(self):
        r = requests.get(self.url("/static/img/nav_logo.svg"))
        r.raise_for_status()
        r = requests.get(self.url("/static/build/styles.css"))
        r.raise_for_status()

    def test_github_redirect_preserves_notebook_filename(self):
        filename = "notes/Survey%2BResults%2520%23%3F.ipynb"
        target = f"/github/example/notebooks/blob/main/{filename}"
        for prefix in (
            "url/github.com/example/notebooks/blob/main",
            "urls/raw.githubusercontent.com/example/notebooks/main",
        ):
            with self.subTest(prefix=prefix):
                response = requests.get(
                    self.url(prefix, filename), allow_redirects=False
                )
                self.assertEqual(response.status_code, 302)
                self.assertEqual(response.headers["Location"], target)
