from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class PinData(BaseModel):
    pin_number: str | None = None
    pin_name: str | None = None
    terminal_type: str | None = None
    direction: str | None = None
    abs_rating_min: str | None = None
    abs_rating_max: str | None = None
    supply_voltage_min: str | None = None
    supply_voltage_typ: str | None = None
    supply_voltage_max: str | None = None
    signal_voltage_min: str | None = None
    signal_voltage_typ: str | None = None
    signal_voltage_max: str | None = None
    termination_type: str | None = None
    connected_filter_type: str | None = None
    termination_end_pin_name: str | None = None


class ExtractionResult(BaseModel):
    component_name: str | None = None
    pins: list[PinData] = []


class JobResponse(BaseModel):
    id: UUID
    filename: str
    status: str
    result_data: ExtractionResult | None = None
    error: str | None = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class JobListItem(BaseModel):
    id: UUID
    filename: str
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
