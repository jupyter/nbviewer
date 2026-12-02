# encoding: utf-8
import os
from unittest import IsolatedAsyncioTestCase
from unittest import TestCase
from unittest.mock import AsyncMock
from unittest.mock import MagicMock

from ....utils import transform_ipynb_uri
from ..handlers import GitHubBlobHandler
from ..handlers import uri_rewrites

uri_rewrite_list = uri_rewrites()


class TestRewrite(TestCase):
    def assert_rewrite(self, uri, rewrite):
        new = transform_ipynb_uri(uri, uri_rewrite_list)
        self.assertEqual(new, rewrite)

    def assert_rewrite_ghe(self, uri, rewrite):
        os.environ["GITHUB_API_URL"] = "https://example.com/api/v3/"
        uri_rewrite_ghe_list = uri_rewrites()
        os.environ.pop("GITHUB_API_URL", None)
        new = transform_ipynb_uri(uri, uri_rewrite_ghe_list)
        self.assertEqual(new, rewrite)

    def test_githubusercontent(self):
        uri = "https://raw.githubusercontent.com/user/reopname/deadbeef/a mřížka.ipynb"
        rewrite = "/github/user/reopname/blob/deadbeef/a mřížka.ipynb"
        self.assert_rewrite(uri, rewrite)

    def test_blob(self):
        uri = "https://github.com/user/reopname/blob/deadbeef/a mřížka.ipynb"
        rewrite = "/github/user/reopname/blob/deadbeef/a mřížka.ipynb"
        self.assert_rewrite(uri, rewrite)

    def test_raw_uri(self):
        uri = "https://github.com/user/reopname/raw/deadbeef/a mřížka.ipynb"
        rewrite = "/github/user/reopname/blob/deadbeef/a mřížka.ipynb"
        self.assert_rewrite(uri, rewrite)

    def test_raw_subdomain(self):
        uri = "https://raw.github.com/user/reopname/deadbeef/a mřížka.ipynb"
        rewrite = "/github/user/reopname/blob/deadbeef/a mřížka.ipynb"
        self.assert_rewrite(uri, rewrite)

    def test_tree(self):
        uri = "https://github.com/user/reopname/tree/deadbeef/a mřížka.ipynb"
        rewrite = "/github/user/reopname/tree/deadbeef/a mřížka.ipynb"
        self.assert_rewrite(uri, rewrite)

    def test_userrepo(self):
        uri = "username/reponame"
        rewrite = "/github/username/reponame/tree/master/"
        self.assert_rewrite(uri, rewrite)

    def test_user(self):
        uri = "username"
        rewrite = "/github/username/"
        self.assert_rewrite(uri, rewrite)

    def test_ghe_blob(self):
        uri = "https://example.com/user/reopname/blob/deadbeef/a mřížka.ipynb"
        rewrite = "/github/user/reopname/blob/deadbeef/a mřížka.ipynb"
        self.assert_rewrite_ghe(uri, rewrite)

    def test_ghe_raw_uri(self):
        uri = "https://example.com/user/reopname/raw/deadbeef/a mřížka.ipynb"
        rewrite = "/github/user/reopname/blob/deadbeef/a mřížka.ipynb"
        self.assert_rewrite_ghe(uri, rewrite)

    def test_ghe_tree(self):
        uri = "https://example.com/user/reopname/tree/deadbeef/a mřížka.ipynb"
        rewrite = "/github/user/reopname/tree/deadbeef/a mřížka.ipynb"
        self.assert_rewrite_ghe(uri, rewrite)


class TestGitHubBlobPath(IsolatedAsyncioTestCase):
    async def test_preserves_decoded_path(self):
        handler = MagicMock(spec=GitHubBlobHandler)
        handler.github_url = "https://github.com/"
        client = handler.github_client
        client.get_tree = AsyncMock()
        client.extract_tree_entry.return_value = {"type": "blob"}
        path = "notes/A+B%20C.ipynb"

        await GitHubBlobHandler.get_notebook_data(handler, "user", "repo", "main", path)

        client.get_tree.assert_awaited_once_with("user", "repo", path=path, ref="main")
        client.extract_tree_entry.assert_called_once_with(
            path=path, tree_response=client.get_tree.return_value
        )
