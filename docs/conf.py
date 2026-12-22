# ruff: noqa: ANN001, ARG001, INP001

autoapi_add_toctree_entry = False
autoapi_dirs = ["../src/rheos"]
autoapi_member_order = "alphabetical"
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
extensions = ["autoapi.extension", "sphinx-jsonschema"]
html_copy_source = False
html_css_files = ["custom.css"]
html_static_path = ["static"]
html_theme = "sphinx_rtd_theme"
project = "rheos"


def setup(sphinx) -> None:
    sphinx.connect("autoapi-skip-member", skip)


def skip(app, what, name, obj, skip: bool, options) -> bool:
    # Exclude selected driver members from the generated API reference:
    if name in {
        *(
            f"rheos.api.drivers.Data.{x}"
            for x in [
                "config_full",
                "create_user_updated_config",
                "namelist_schema",
                "schema_file",
                "taskname",
            ]
        ),
        *(
            f"rheos.api.drivers.MPAS.{x}"
            for x in [
                "config_full",
                "create_user_updated_config",
                "namelist_schema",
                "schema_file",
                "taskname",
            ]
        ),
        *(
            f"rheos.api.drivers.MPASInit.{x}"
            for x in [
                "config_full",
                "create_user_updated_config",
                "namelist_schema",
                "schema_file",
                "taskname",
            ]
        ),
        *(
            f"rheos.api.drivers.Ungrib.{x}"
            for x in [
                "PREFIX",
                "config_full",
                "create_user_updated_config",
                "namelist_schema",
                "schema_file",
                "taskname",
            ]
        ),
    }:
        return True
    # Document only the rheos.api package hierarchy:
    public = name in ("rheos", "rheos.api") or name.startswith("rheos.api.")
    return True if what in ("module", "package") and not public else skip
