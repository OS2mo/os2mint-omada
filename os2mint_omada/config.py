# SPDX-FileCopyrightText: Magenta ApS <https://magenta.dk>
# SPDX-License-Identifier: MPL-2.0
from pathlib import Path
from typing import Literal

import httpx
from fastramqpi.config import Settings as FastRAMQPISettings
from fastramqpi.ramqp.config import AMQPConnectionSettings
from pydantic import AnyHttpUrl
from pydantic import BaseModel
from pydantic import BaseSettings
from pydantic import SecretStr
from pydantic import parse_obj_as
from pydantic import validator


class OmadaOIDCSettings(BaseModel):
    client_id: str
    client_secret: SecretStr
    token_endpoint: AnyHttpUrl
    scope: str


class OmadaAMQPConnectionSettings(AMQPConnectionSettings):
    exchange = "omada"
    queue_prefix = "omada"


class OmadaSettings(BaseModel):
    # OData view: http://omada.example.org/OData/DataObjects/Identity?viewid=xxxxx
    url: AnyHttpUrl
    oidc: OmadaOIDCSettings | None = None

    amqp: OmadaAMQPConnectionSettings
    interval: int = 600
    persistence_file: Path = Path("/data/omada.json")

    @property
    def base_url(self) -> AnyHttpUrl:
        """Base URL of the Omada instance, derived from the OData view URL.

        Used for the MO to Omada synchronisation (Frederikshavn only), e.g.
        http://omada.example.org for the OData view
        http://omada.example.org/OData/DataObjects/Identity?viewid=xxxxx.
        """
        # The raw path contains both the path and the query
        base_url = httpx.URL(self.url).copy_with(raw_path=b"")
        return parse_obj_as(AnyHttpUrl, str(base_url))

    @validator("persistence_file", always=True)
    def persistence_directory_exists(cls, persistence_file: Path) -> Path:
        if not persistence_file.parent.is_dir():
            raise ValueError("Persistence file's parent directory doesn't exist")
        return persistence_file


class Settings(BaseSettings):
    fastramqpi: FastRAMQPISettings

    omada: OmadaSettings
    customer: Literal["frederikshavn", "silkeborg"]

    # TODO: remove flag once we go into production. The flag is added temporarily
    #       so we can experiment on test while not affecting production.
    enable_mo_to_omada: bool = False

    class Config:
        frozen = True
        env_nested_delimiter = "__"
