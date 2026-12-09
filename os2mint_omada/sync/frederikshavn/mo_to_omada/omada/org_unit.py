# SPDX-FileCopyrightText: Magenta ApS <https://magenta.dk>
# SPDX-License-Identifier: MPL-2.0
from uuid import UUID

from more_itertools import only

from os2mint_omada.sync.frederikshavn.mo_to_omada.models import MOOrgUnit
from os2mint_omada.sync.frederikshavn.mo_to_omada.models import OmadaOrgUnit
from os2mint_omada.sync.frederikshavn.mo_to_omada.omada.client import OmadaClient

# TODO: Just refactoring for now. This function will be removed shortly
def _omada_org_unit(
    mo_org_unit: MOOrgUnit, uid: UUID, id: int | None = None
) -> OmadaOrgUnit:
    """Omada org unit according to MO."""
    # TODO: OUTYPE is not synchronised, as there is no known mapping from MO org
    # unit types to Omada OU types yet.
    return OmadaOrgUnit(
        id=id,
        uid=uid,
        ouid=mo_org_unit.user_key,
        name=mo_org_unit.name,
        parent_uid=mo_org_unit.parent,
        c_departmenttype=mo_org_unit.org_unit_type,
    )


async def get_org_unit(omada_client: OmadaClient, uid: UUID) -> OmadaOrgUnit | None:
    """
    Get an Omada org unit by its UId.

    Args:
        omada_client: the Omada client
        uid: UId of the Omada org unit

    Returns:
        The Omada org unit if it exists or None otherwise.
    """
    # GUIDs are unquoted in OData v4 filters
    org_units = await omada_client.get_org_units(odata_filter=f"UId eq {uid}")

    # UIds are unique, so this raises if Omada returns more than one
    return only(org_units)


async def create_org_unit(
    omada_client: OmadaClient, uuid: UUID, mo_org_unit: MOOrgUnit
) -> None:
    """
    Create an Omada org unit according to the MO org unit.

    Args:
        omada_client: the Omada client
        uuid: UUID of the MO org unit, used as UId of the Omada org unit
        mo_org_unit: the MO org unit
    """
    await omada_client.create_org_unit(_omada_org_unit(mo_org_unit, uid=uuid))


async def update_org_unit(
    omada_client: OmadaClient, mo_org_unit: MOOrgUnit, omada_org_unit: OmadaOrgUnit
) -> None:
    """
    Update the Omada org unit attributes according to the MO org unit.

    Args:
        omada_client: the Omada client
        mo_org_unit: the MO org unit
        omada_org_unit: the Omada org unit to update
    """
    await omada_client.update_org_unit(
        _omada_org_unit(mo_org_unit, uid=omada_org_unit.uid, id=omada_org_unit.id)
    )


async def delete_org_unit(
    omada_client: OmadaClient, omada_org_unit: OmadaOrgUnit
) -> None:
    """
    Delete the Omada org unit.

    Args:
        omada_client: the Omada client
        omada_org_unit: the Omada org unit to delete
    """
    # Org units read from Omada always have an id
    assert omada_org_unit.id is not None
    await omada_client.delete_org_unit(omada_org_unit.id)
