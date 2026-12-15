# SPDX-FileCopyrightText: Magenta ApS <https://magenta.dk>
# SPDX-License-Identifier: MPL-2.0
from pydantic import AnyHttpUrl
from pydantic import parse_obj_as

from os2mint_omada.config import OmadaSettings


def test_base_url(omada_settings: OmadaSettings) -> None:
    url = "https://omada.example.org/OData/DataObjects/Identity?viewid=12345"
    settings = omada_settings.copy(update={"url": parse_obj_as(AnyHttpUrl, url)})
    assert settings.base_url == "https://omada.example.org"
