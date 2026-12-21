from pydantic import BaseModel, ConfigDict, Field


class NdrIdentity(BaseModel):
    """Minimal projection of a pilot seed event. Extra fields may contain customer data."""

    model_config = ConfigDict(strict=True, hide_input_in_errors=True, frozen=True)
    ndr_id: str = Field(min_length=1)
    awb: str = Field(min_length=1)
