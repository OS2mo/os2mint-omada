from datetime import datetime
from typing import List
from typing import Literal
from typing import Optional
from typing import Union
from uuid import UUID

from pydantic import Field

from .base_model import BaseModel


class GetOrgUnit(BaseModel):
    org_units: "GetOrgUnitOrgUnits"


class GetOrgUnitOrgUnits(BaseModel):
    objects: List["GetOrgUnitOrgUnitsObjects"]


class GetOrgUnitOrgUnitsObjects(BaseModel):
    uuid: UUID
    validities: List["GetOrgUnitOrgUnitsObjectsValidities"]


class GetOrgUnitOrgUnitsObjectsValidities(BaseModel):
    user_key: str
    name: str
    parent_uuid: Optional[UUID]
    unit_type_response: Optional["GetOrgUnitOrgUnitsObjectsValiditiesUnitTypeResponse"]
    addresses_response: "GetOrgUnitOrgUnitsObjectsValiditiesAddressesResponse"


class GetOrgUnitOrgUnitsObjectsValiditiesUnitTypeResponse(BaseModel):
    validities: List["GetOrgUnitOrgUnitsObjectsValiditiesUnitTypeResponseValidities"]


class GetOrgUnitOrgUnitsObjectsValiditiesUnitTypeResponseValidities(BaseModel):
    name: str


class GetOrgUnitOrgUnitsObjectsValiditiesAddressesResponse(BaseModel):
    objects: List["GetOrgUnitOrgUnitsObjectsValiditiesAddressesResponseObjects"]


class GetOrgUnitOrgUnitsObjectsValiditiesAddressesResponseObjects(BaseModel):
    validities: List[
        "GetOrgUnitOrgUnitsObjectsValiditiesAddressesResponseObjectsValidities"
    ]


class GetOrgUnitOrgUnitsObjectsValiditiesAddressesResponseObjectsValidities(BaseModel):
    resolve: Union[
        "GetOrgUnitOrgUnitsObjectsValiditiesAddressesResponseObjectsValiditiesResolveResolvedAddress",
        "GetOrgUnitOrgUnitsObjectsValiditiesAddressesResponseObjectsValiditiesResolveDARAddress",
    ] = Field(discriminator="typename__")
    validity: (
        "GetOrgUnitOrgUnitsObjectsValiditiesAddressesResponseObjectsValiditiesValidity"
    )


class GetOrgUnitOrgUnitsObjectsValiditiesAddressesResponseObjectsValiditiesResolveResolvedAddress(
    BaseModel
):
    typename__: Literal["DefaultAddress", "MultifieldAddress", "ResolvedAddress"] = (
        Field(alias="__typename")
    )


class GetOrgUnitOrgUnitsObjectsValiditiesAddressesResponseObjectsValiditiesResolveDARAddress(
    BaseModel
):
    typename__: Literal["DARAddress"] = Field(alias="__typename")
    road_name: str
    zip_code: str
    zip_code_name: str
    door: Optional[str]
    floor: Optional[str]
    house_number: str
    supplementary_city: Optional[str]


class GetOrgUnitOrgUnitsObjectsValiditiesAddressesResponseObjectsValiditiesValidity(
    BaseModel
):
    from_: datetime = Field(alias="from")
    to: Optional[datetime]


GetOrgUnit.update_forward_refs()
GetOrgUnitOrgUnits.update_forward_refs()
GetOrgUnitOrgUnitsObjects.update_forward_refs()
GetOrgUnitOrgUnitsObjectsValidities.update_forward_refs()
GetOrgUnitOrgUnitsObjectsValiditiesUnitTypeResponse.update_forward_refs()
GetOrgUnitOrgUnitsObjectsValiditiesUnitTypeResponseValidities.update_forward_refs()
GetOrgUnitOrgUnitsObjectsValiditiesAddressesResponse.update_forward_refs()
GetOrgUnitOrgUnitsObjectsValiditiesAddressesResponseObjects.update_forward_refs()
GetOrgUnitOrgUnitsObjectsValiditiesAddressesResponseObjectsValidities.update_forward_refs()
GetOrgUnitOrgUnitsObjectsValiditiesAddressesResponseObjectsValiditiesResolveResolvedAddress.update_forward_refs()
GetOrgUnitOrgUnitsObjectsValiditiesAddressesResponseObjectsValiditiesResolveDARAddress.update_forward_refs()
GetOrgUnitOrgUnitsObjectsValiditiesAddressesResponseObjectsValiditiesValidity.update_forward_refs()
