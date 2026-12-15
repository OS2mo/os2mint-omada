# SPDX-FileCopyrightText: Magenta ApS <https://magenta.dk>
# SPDX-License-Identifier: MPL-2.0
import structlog
from fastapi.encoders import jsonable_encoder
from httpx import AsyncClient
from pydantic import parse_obj_as

from os2mint_omada.sync.frederikshavn.mo_to_omada.models import OmadaOrgUnit

logger = structlog.stdlib.get_logger()


class OmadaClient:
    ORG_UNIT_PATH = "/OData/DataObjects/OrgUnit"

    def __init__(self, client: AsyncClient) -> None:
        """Client for the Omada OData API.

        Args:
            client: Authenticated HTTPX client with the base URL of the Omada
             instance.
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

        return parse_obj_as(list[OmadaOrgUnit], org_units)

    async def create_org_unit(self, org_unit: OmadaOrgUnit) -> OmadaOrgUnit:
        """Create an organisational unit (POST /OData/DataObjects/OrgUnit).

        Args:
            org_unit: The Omada org unit to create. Its Id is ignored, as it is
             assigned by Omada.

        Returns:
            The created Omada org unit.
        """
        logger.info("Creating Omada org unit", org_unit=org_unit)

        response = await self.client.post(
            self.ORG_UNIT_PATH,
            json=jsonable_encoder(org_unit, exclude={"Id"}),
        )
        response.raise_for_status()

        return parse_obj_as(OmadaOrgUnit, response.json())

    async def update_org_unit(self, org_unit: OmadaOrgUnit) -> OmadaOrgUnit:
        """Update an organisational unit (PUT /OData/DataObjects/OrgUnit(id)).

        Args:
            org_unit: The Omada org unit to update. Its Id identifies the org unit
             in Omada and must be set.

        Returns:
            The updated Omada org unit.
        """
        if org_unit.Id is None:
            raise ValueError("Cannot update an Omada org unit without an id")

        logger.info("Updating Omada org unit", org_unit=org_unit)

        response = await self.client.put(
            self._org_unit_path(org_unit.Id),
            json=jsonable_encoder(org_unit, exclude={"Id", "UId"}),
        )
        response.raise_for_status()

        return parse_obj_as(OmadaOrgUnit, response.json())

    async def delete_org_unit(self, id: int) -> None:
        """Delete an organisational unit (DELETE /OData/DataObjects/OrgUnit(id)).

        Args:
            id: Omada ID of the org unit (the "Id" field, not "UId" or "OUID").
        """
        logger.info("Deleting Omada org unit", id=id)

        response = await self.client.delete(self._org_unit_path(id))
        response.raise_for_status()

    def _org_unit_path(self, id: int) -> str:
        return f"{self.ORG_UNIT_PATH}({id})"
