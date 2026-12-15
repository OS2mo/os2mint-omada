# SPDX-FileCopyrightText: Magenta ApS <https://magenta.dk>
# SPDX-License-Identifier: MPL-2.0
from uuid import UUID

from pydantic import BaseModel


class MOOrgUnit(BaseModel):
    user_key: str
    name: str
    parent: UUID | None
    org_unit_type: str


class OmadaRef(BaseModel):
    UId: UUID


class OmadaOrgUnit(BaseModel):
    # Omada's ID of the org unit. None until the org unit is created in Omada.
    Id: int | None = None
    UId: UUID
    OUID: str
    NAME: str
    PARENTOU: OmadaRef | None
    # This value is fixed per customer
    OUTYPE: OmadaRef = OmadaRef(UId=UUID("1c3f12ec-862f-45b0-ab4b-23562708c430"))
    C_DEPARTMENTTYPE: str
