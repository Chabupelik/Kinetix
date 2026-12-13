from __future__ import annotations

from pydantic import BaseModel

from app.schemas.graphical import GraphicalRequest
from app.schemas.queueing import QueueingRequest
from app.schemas.simplex import SimplexRequest
from app.schemas.transportation import TransportationRequest


class NamedPresetTransportation(BaseModel):
    """Transportation problem preset metadata and payload."""

    id: str
    title: str
    subtitle: str
    description: str
    payload: TransportationRequest


class NamedPresetSimplex(BaseModel):
    """Simplex LP problem preset metadata and payload."""

    id: str
    title: str
    subtitle: str
    description: str
    payload: SimplexRequest


class NamedPresetGraphical(BaseModel):
    """2D graphical LP preset metadata and payload."""

    id: str
    title: str
    subtitle: str
    description: str
    payload: GraphicalRequest


class NamedPresetQueueing(BaseModel):
    """Queueing theory preset metadata and payload."""

    id: str
    title: str
    subtitle: str
    description: str
    payload: QueueingRequest


class PresetsBundle(BaseModel):
    """All textbook presets grouped by solver method."""

    transportation: list[NamedPresetTransportation]
    simplex: list[NamedPresetSimplex]
    graphical: list[NamedPresetGraphical]
    queueing: list[NamedPresetQueueing]
