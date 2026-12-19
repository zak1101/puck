from dataclasses import dataclass
from enum import Enum
from queue import Queue
from typing import Any, TYPE_CHECKING

from .actor import Actor
from .geometry import Polygon


@dataclass
class Message:
    pass


@dataclass
class KillMessage(Message):
    pass


@dataclass
class DrawingQueueMessage(Message):
    sender: Actor[Message]


@dataclass
class PaperLocationMessage(Message):
    paper_location: Polygon


@dataclass
class AddPolygonMessage(DrawingQueueMessage):
    shape: Polygon
    name: str


@dataclass
class UpdatePolygonMessage(DrawingQueueMessage):
    shape_id: int
    shape: Polygon


@dataclass
class CanvasIdMessage(Message):
    canvas_id: int
    name: str


@dataclass
class DrawingQueueReferenceMessage(Message):
    drawing_queue: Queue[Message]
