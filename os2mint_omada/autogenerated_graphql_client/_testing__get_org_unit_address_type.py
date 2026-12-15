from typing import List
from uuid import UUID

from .base_model import BaseModel


class TestingGetOrgUnitAddressType(BaseModel):
    classes: "TestingGetOrgUnitAddressTypeClasses"


class TestingGetOrgUnitAddressTypeClasses(BaseModel):
    objects: List["TestingGetOrgUnitAddressTypeClassesObjects"]


class TestingGetOrgUnitAddressTypeClassesObjects(BaseModel):
    uuid: UUID


TestingGetOrgUnitAddressType.update_forward_refs()
TestingGetOrgUnitAddressTypeClasses.update_forward_refs()
TestingGetOrgUnitAddressTypeClassesObjects.update_forward_refs()
