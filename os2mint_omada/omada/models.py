# SPDX-FileCopyrightText: Magenta ApS <https://magenta.dk>
# SPDX-License-Identifier: MPL-2.0
from __future__ import annotations

from datetime import date
from datetime import datetime
from datetime import time
from datetime import timedelta
from typing import Any
from uuid import UUID

from pydantic import BaseModel
from pydantic import Extra
from pydantic import Field
from pydantic import validator

from os2mint_omada.sync.models import Validity

RawOmadaUser = dict[str, Any]


class OmadaUser(BaseModel):
    """General Omada user model with base fields."""

    id: int = Field(alias="Id")
    uid: UUID = Field(alias="UId")

    valid_from: date = Field(alias="VALIDFROM")
    valid_to: date | None = Field(alias="VALIDTO", default=None)

    @validator("*", pre=True)
    def empty_string_is_none(cls, value: Any) -> Any:
        """Omada often returns empty strings for non-existent attributes."""
        if value == "":
            return None
        return value

    @validator("valid_from", "valid_to", pre=True)
    def timestamp_to_date(cls, value: Any) -> Any:
        """Only use the date part of Omada's timestamps"""
        if isinstance(value, str):
            return datetime.fromisoformat(value).date()
        return value

    @validator("valid_to")
    def fix_pseudo_infinity(cls, value: date | None) -> date | None:
        """Convert Omada's pseudo-infinity to "actual"/MO infinity (None)."""
        if value is None or value.year == 9999:
            return None
        return value

    class Config:
        # Allow fields to be populated by both alias and model attribute name
        allow_population_by_field_name = True
        # Preserve extra attributes, allowing the object to be converted to
        # a customer-specific subclasses later.
        extra = Extra.allow

    @property
    def validity(self) -> Validity:
        """
        Return MO-compatible Validity object.

        Only the date part of the Omada timestamps are relevant. We have to add a day to
        the Omadas end date due to the way datetimes are stored in MO.

        Omada's VALIDTO is handled like this (example for a person whose last day of
        work is Sep 30th 2024):

        Omada's VALIDTO: 2024-09-30T02:00:00Z (only the date, 2024-09-30, is used)
        Sent to MO via GraphQL: 2024-10-01T00:00:00
        Persisted in MO's DB: 2024-10-01 00:00:00+02
        Read back from MO via GraphQL: 2024-10-01T00:00:00+02:00
        """
        end = self.valid_to + timedelta(days=1) if self.valid_to else None
        return Validity(
            start=datetime.combine(self.valid_from, time.min),
            end=datetime.combine(end, time.min) if end else None,
        )
