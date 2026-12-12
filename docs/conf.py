autoapi_add_toctree_entry = False
autoapi_dirs = ["../src/rheos"]
autoapi_options = [
    "imported-members",
    "inherited-members",
    "members",
    "show-inheritance",
    "show-module-summary",
    "undoc-members",
]
autoapi_root = "reference"
exclude_patterns = ["api", "reference/rheos/index.rst"]
extensions = ["autoapi.extension"]
html_copy_source = False
html_theme = "sphinx_rtd_theme"
project = "rheos"


def setup(sphinx):
    sphinx.connect("autoapi-skip-member", skip)


def skip(app, what, name, obj, skip, options):
    # Document only the rheos.api package hierarchy:
    public = name in ("rheos", "rheos.api") or name.startswith("rheos.api.")
    return True if what in ("module", "package") and not public else skip
