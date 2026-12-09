# SPDX-FileCopyrightText: Magenta ApS <https://magenta.dk>
# SPDX-License-Identifier: MPL-2.0
from uuid import UUID

from pydantic import BaseModel


class MOOrgUnit(BaseModel):
    user_key: str
    name: str
    parent: UUID | None
    org_unit_type: str


class OmadaOrgUnit(BaseModel):
    # Omada's ID of the org unit. None until the org unit is created in Omada.
    id: int | None = None
    uid: UUID
    ouid: str
    name: str
    parent_uid: UUID | None
    # This value is fixed per customer
    ou_type_uid: UUID = UUID("1c3f12ec-862f-45b0-ab4b-23562708c430")
    c_departmenttype: str
