from typing import List
from typing import Optional
from uuid import UUID

from .base_model import BaseModel


class GetAddressOrgUnits(BaseModel):
    addresses: "GetAddressOrgUnitsAddresses"


class GetAddressOrgUnitsAddresses(BaseModel):
    objects: List["GetAddressOrgUnitsAddressesObjects"]


class GetAddressOrgUnitsAddressesObjects(BaseModel):
    validities: List["GetAddressOrgUnitsAddressesObjectsValidities"]


class GetAddressOrgUnitsAddressesObjectsValidities(BaseModel):
    org_unit_response: Optional[
        "GetAddressOrgUnitsAddressesObjectsValiditiesOrgUnitResponse"
    ]


class GetAddressOrgUnitsAddressesObjectsValiditiesOrgUnitResponse(BaseModel):
    uuid: UUID


GetAddressOrgUnits.update_forward_refs()
GetAddressOrgUnitsAddresses.update_forward_refs()
GetAddressOrgUnitsAddressesObjects.update_forward_refs()
GetAddressOrgUnitsAddressesObjectsValidities.update_forward_refs()
GetAddressOrgUnitsAddressesObjectsValiditiesOrgUnitResponse.update_forward_refs()
