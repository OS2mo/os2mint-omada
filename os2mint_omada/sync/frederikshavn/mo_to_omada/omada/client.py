# SPDX-FileCopyrightText: Magenta ApS <https://magenta.dk>
# SPDX-License-Identifier: MPL-2.0
from contextlib import asynccontextmanager
from typing import Any
from typing import AsyncIterator

import structlog
from fastramqpi.raclients.auth import AuthenticatedAsyncHTTPXClient
from httpx import AsyncClient
from pydantic import AnyHttpUrl
from pydantic import parse_obj_as

from os2mint_omada.sync.frederikshavn.mo_to_omada.models import OmadaOrgUnit

logger = structlog.stdlib.get_logger()


class OmadaClient:
    ORG_UNIT_PATH = "/OData/DataObjects/OrgUnit"

    def __init__(self, client: AsyncClient) -> None:
        """Client for the Omada OData API.

        Use `create_omada_client` to get an instance with an authenticated
        HTTP client.

        Args:
            client: HTTPX client with the base URL of the Omada instance.
        """
        self.client = client

    async def get_org_units(
        self,
        odata_filter: str | None = None,
    ) -> list[OmadaOrgUnit]:
        """List organisational units (GET /OData/DataObjects/OrgUnit).

        Args:
            odata_filter: Optional OData filter, e.g. "OUID eq 'abc'".

        Returns:
            List of Omada org units.
        """
        params = {}
        if odata_filter is not None:
            params["$filter"] = odata_filter

        logger.info("Getting Omada org units", params=params)

        response = await self.client.get(self.ORG_UNIT_PATH, params=params)
        response.raise_for_status()

        org_units = response.json()["value"]

        logger.debug("Retrieved Omada org units", org_units=org_units)

        return [self._to_omada_org_unit(org_unit) for org_unit in org_units]

    async def create_org_unit(self, org_unit: OmadaOrgUnit) -> OmadaOrgUnit:
        """Create an organisational unit (POST /OData/DataObjects/OrgUnit).

        Args:
            org_unit: The Omada org unit to create. Its id is ignored, as it is
             assigned by Omada.

        Returns:
            The created Omada org unit.
        """
        logger.info("Creating Omada org unit", org_unit=org_unit)

        response = await self.client.post(
            self.ORG_UNIT_PATH,
            json={"UId": str(org_unit.uid), **self._to_omada_attributes(org_unit)},
        )
        response.raise_for_status()

        return self._to_omada_org_unit(response.json())

    async def update_org_unit(self, org_unit: OmadaOrgUnit) -> OmadaOrgUnit:
        """Update an organisational unit (PUT /OData/DataObjects/OrgUnit(id)).

        Args:
            org_unit: The Omada org unit to update. Its id identifies the org unit
             in Omada and must be set.

        Returns:
            The updated Omada org unit.
        """
        if org_unit.id is None:
            raise ValueError("Cannot update an Omada org unit without an id")

        logger.info("Updating Omada org unit", org_unit=org_unit)

        response = await self.client.put(
            self._org_unit_path(org_unit.id),
            json=self._to_omada_attributes(org_unit),
        )
        response.raise_for_status()

        return self._to_omada_org_unit(response.json())

    async def delete_org_unit(self, id: int) -> None:
        """Delete an organisational unit (DELETE /OData/DataObjects/OrgUnit(id)).

        Args:
            id: Omada ID of the org unit (the "id" field, not "uid" or "OUID").
        """
        logger.info("Deleting Omada org unit", id=id)

        response = await self.client.delete(self._org_unit_path(id))
        response.raise_for_status()

    def _org_unit_path(self, id: int) -> str:
        return f"{self.ORG_UNIT_PATH}({id})"

    @staticmethod
    def _to_omada_org_unit(org_unit: dict[str, Any]) -> OmadaOrgUnit:
        """Convert a raw Omada org unit to an OmadaOrgUnit."""
        # Reference attributes are returned as objects, e.g.
        # {"Id": 1000, "UId": "...", "DisplayName": "...", "KeyValue": "..."}
        parent = org_unit.get("PARENTOU")
        ou_type = org_unit.get("OUTYPE")

        return OmadaOrgUnit(
            id=org_unit["Id"],
            uid=org_unit["UId"],
            ouid=org_unit["OUID"],
            name=org_unit["NAME"],
            parent_uid=parent["UId"] if parent else None,
            ou_type_id=ou_type["Id"] if ou_type else None,
            c_departmenttype=org_unit["C_DEPARTMENTTYPE"],
        )

    @staticmethod
    def _to_omada_attributes(org_unit: OmadaOrgUnit) -> dict[str, Any]:
        """Convert an OmadaOrgUnit to the attributes sent to Omada."""
        attributes: dict[str, Any] = {
            "OUID": org_unit.ouid,
            "NAME": org_unit.name,
            "PARENTOU": (
                {"UId": str(org_unit.parent_uid)} if org_unit.parent_uid else None
            ),
            "C_DEPARTMENTTYPE": org_unit.c_departmenttype,
        }

        # TODO: the OU type will be fixed later
        # Leave the OU type unchanged in Omada if it is not set
        if org_unit.ou_type_id is not None:
            attributes["OUTYPE"] = {"Id": org_unit.ou_type_id}

        return attributes


@asynccontextmanager
async def create_omada_client(
    base_url: str,
    token_url: str,
    scope: str,
    client_id: str,
    client_secret: str,
    timeout: float = 60,
) -> AsyncIterator[OmadaClient]:
    """Create an Omada client which authenticates using OpenID Connect.

    The token is fetched with grant_type=client_credentials (and refreshed
    when it expires) automatically and sent in an "Authorization: Bearer"
    header. The underlying HTTP client is closed when the context exits.

    Args:
        base_url: Base URL of the Omada instance, e.g.
         https://demo-dev.omada.cloud.
        token_url: OpenID Connect token endpoint.
        scope: Scope to request the token for, e.g.
         https://demo-dev.omada.cloud/.default.
        client_id: OpenID Connect client ID.
        client_secret: OpenID Connect client secret.
        timeout: HTTP timeout in seconds.

    Yields:
        Authenticated Omada client.
    """
    async with AuthenticatedAsyncHTTPXClient(
        base_url=base_url,
        token_endpoint=parse_obj_as(AnyHttpUrl, token_url),
        scope=scope,
        client_id=client_id,
        client_secret=client_secret,
        timeout=timeout,
    ) as http_client:
        yield OmadaClient(http_client)
