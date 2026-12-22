import json
from inspect import getfile
from pathlib import Path


class RheosDriver:
    """
    Rheos-specific driver behavior.
    """

    @classmethod
    def schema(cls) -> dict:
        """
        Return the driver's local schema as a dictionary.
        """
        schema: dict = json.loads(Path(getfile(cls)).with_suffix(".jsonschema").read_text())
        return schema
