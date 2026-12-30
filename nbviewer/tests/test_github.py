import json
from unittest import IsolatedAsyncioTestCase
from unittest.mock import AsyncMock
from unittest.mock import Mock

from nbviewer.providers.github.handlers import GitHubTreeHandler


class TestGitHubTreeLinks(IsolatedAsyncioTestCase):
    async def test_ref_is_one_path_segment(self):
        handler = Mock(github_url="https://github.com/", binder_base_url=None)
        handler.request.uri = "/github/u/r/tree/feature%2Fx/docs/"
        contents = [
            {
                "html_url": "https://github.com/u/r/tree/feature/x/docs/sub",
                "type": "dir",
                "name": "sub",
                "path": "docs/sub",
            },
            {"type": "file", "name": "a b.ipynb", "path": "docs/a b.ipynb"},
        ]
        handler._internal_get = AsyncMock(return_value=json.dumps(contents))
        handler.refs = AsyncMock(
            return_value=([{"name": "feature/x"}, {"name": "main"}], [{"name": "v/1"}])
        )
        handler.breadcrumbs.return_value = []
        handler.cache_and_finish = AsyncMock()

        # Bypass the page cache and inspect the links passed to the template.
        await GitHubTreeHandler.get.__wrapped__(handler, "u", "r", "feature/x", "docs/")

        handler._internal_get.assert_awaited_once_with("u", "r", "feature/x", "docs")
        page = handler.render_treelist_template.call_args.kwargs
        base = "/github/u/r/tree/feature%2Fx"
        self.assertEqual(page["branches"][0]["url"], base + "/docs")
        self.assertEqual(page["branches"][1]["url"], "/github/u/r/tree/main/docs")
        self.assertEqual(page["tags"][0]["url"], "/github/u/r/tree/v%2F1/docs")
        self.assertEqual(page["breadcrumbs"][0]["url"], base)
        self.assertEqual(page["entries"][0]["url"], base + "/docs/sub")
        self.assertEqual(
            page["entries"][1]["url"], "/github/u/r/blob/feature%2Fx/docs/a%20b.ipynb"
        )
