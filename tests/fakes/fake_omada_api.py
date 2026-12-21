# SPDX-FileCopyrightText: Magenta ApS <https://magenta.dk>
# SPDX-License-Identifier: MPL-2.0
import json
import re

from fastapi import FastAPI
from fastapi import HTTPException
from fastapi import Request


def create_app(
    values: list | None = None, org_units: dict[int, dict] | None = None
) -> FastAPI:
    """This fake Omada API is used for both manual and integration tests.

    Args:
        values: The users in the Omada view.
        org_units: The org units in Omada, by Id. The dict is modified in place
         when org units are created, updated and deleted, so tests can seed and
         inspect it.
    """
    # During integration testing, 'values' is passed by each test to mock a certain
    # view of users. Otherwise, when running through uvicorn in docker compose, it
    # will be None, so we read the mounted json file instead.
    if values is None:
        with open("/odata.json") as f:
            omada_json: dict = json.load(f)
        values = omada_json["value"]
    if org_units is None:
        org_units = {}

    app = FastAPI()

    @app.post("/token")
    async def token() -> dict:
        """OpenID Connect token endpoint."""
        return {"access_token": "token", "token_type": "Bearer", "expires_in": 3600}

    @app.get("/")
    async def get(request: Request) -> dict:
        """Incredibly basic Omada OData implementation.

        All our queries to the Omada API are either filter-less, or contain exactly one
        filter of the format `<field> eq '<value>'` or `Id eq <value>`.
        """
        omada_filter = request.query_params.get("$filter")
        if not omada_filter:
            return {"value": values}
        match = re.match(r"(.+) eq (?:(\d+)|'(.+)')", omada_filter)
        assert match is not None
        key, int_value, str_value = match.groups()
        value: int | str
        if int_value is not None:
            value = int(int_value)
        elif str_value is not None:
            value = str_value
        else:
            raise ValueError(f"Unknown filter: {omada_filter}")
        return {"value": [v for v in values if v[key] == value]}

    @app.get("/OData/DataObjects/OrgUnit")
    async def get_org_units(request: Request) -> dict:
        """Get the org units, optionally filtered on UId."""
        result = list(org_units.values())
        omada_filter = request.query_params.get("$filter")
        if omada_filter is not None:
            # The only filter we use, e.g. "UId eq <uuid>"
            key, operator, value = omada_filter.split(" ")
            assert (key, operator) == ("UId", "eq")
            result = [o for o in result if o["UId"] == value]
        return {"value": result}

    @app.post("/OData/DataObjects/OrgUnit")
    async def create_org_unit(request: Request) -> dict:
        """Store the org unit and return it with an Id assigned."""
        org_unit_id = max(org_units, default=1000) + 1
        org_unit = {"Id": org_unit_id, **await request.json()}
        org_units[org_unit_id] = org_unit
        return org_unit

    @app.put("/OData/DataObjects/OrgUnit({org_unit_id:int})")
    async def update_org_unit(org_unit_id: int, request: Request) -> dict:
        """Update the stored org unit and return it."""
        org_unit = org_units.get(org_unit_id)
        if org_unit is None:
            raise HTTPException(status_code=404)
        org_unit.update(await request.json())
        return org_unit

    @app.delete("/OData/DataObjects/OrgUnit({org_unit_id:int})")
    async def delete_org_unit(org_unit_id: int) -> None:
        """Delete the stored org unit."""
        if org_units.pop(org_unit_id, None) is None:
            raise HTTPException(status_code=404)

    return app
