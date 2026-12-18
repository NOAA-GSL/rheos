from datetime import datetime
from pathlib import Path

from uwtools.api.config import YAMLConfig
from uwtools.api.driver import Driver
from uwtools.api.mpas_init import MPASInit as _MPASInit

from rheos.util import driver_schema


class MPASInit(_MPASInit):
    """
    The mpas-init driver.

    See :ref:`mpas-init-driver-configuration` for supported configuration options.
    """

    def __init__(
        self,
        cycle: datetime,
        config: dict | str | YAMLConfig | Path | None = None,
        key_path: list | None = None,
        batch: bool = False,
    ) -> None:
        """
        The mpas-init driver.

        :param cycle: The cycle, in ISO8601 format (e.g. yyyy-mm-ddThh).
        :param config: Path to config file (read stdin if missing or None).
        :param key_path: Keys of keys to driver config block.
        :param batch: Run component via the batch system?
        """
        Driver.__init__(self, cycle=cycle, config=config, key_path=key_path, batch=batch)
        self._cycle = cycle

    @classmethod
    def schema(cls) -> str:  # type: ignore[override]
        """
        Return the driver's schema.
        """
        return driver_schema(__file__)
