# SPDX-FileCopyrightText: Magenta ApS <https://magenta.dk>
# SPDX-License-Identifier: MPL-2.0
from uuid import UUID

from pydantic import BaseModel
from pydantic import PositiveInt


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
    # TODO: this field will be fixed later
    ou_type_id: PositiveInt | None = None
    c_departmenttype: str
