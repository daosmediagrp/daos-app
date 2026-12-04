"""Deprecated shim: the blog feed is now built by build-blog-posts.py
(Shopify GraphQL pull + in-app full-post data). Kept so older runbooks
that call fetch-blog.py still refresh the blog correctly.
"""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "build_blog_posts", Path(__file__).parent / "build-blog-posts.py"
)
_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)

if __name__ == "__main__":
    _mod.main()
