import logging

# Relative import of the Actor class.
from ..actor import Actor
from ..messages import (
    Message,
    AddPolygonMessage,
    DrawingQueueReferenceMessage,
    PaperLocationMessage,
    KillMessage,
    CanvasIdMessage,
    UpdatePolygonMessage,
)

# Every file has a logger.
logger = logging.getLogger(__name__)


def run(self: Actor[Message]) -> None:
    """Target function for an actor that just tracks a paper on the webcam.

    Args:
        self: the Actor whose target function is 'run'
    """
    logger.info("test_run has been called sucessfully")

    # First message should establish a reference to the drawing queue.
    first_message = self.recieve()
    assert type(first_message) is DrawingQueueReferenceMessage
    drawing_queue = first_message.drawing_queue

    # TODO: use sentinels in future Python?
    paper_highlight_shape_id: int | None = None # Store the id of the highlight shape Tkinter drew (this value is given by Tkinter).
    sent_draw_request = False # Not overly useful, but just tracks if at least one draw message was added to the queue.

    # Handle incoming messages
    while True:
        message = self.recieve()
        logger.debug(f"run has been gotten {message}")
        match message:
            case KillMessage():
                break
            case PaperLocationMessage(paper_location): # Updates from the main loop containing the current location of the paper.
                if paper_highlight_shape_id is None: # (i.e. if the paper has not yet been drawn by Tkinter...)
                    if sent_draw_request == False:
                        # Add a message to the drawing queue to draw a polygon with the paper's dimenssions.
                        drawing_queue.put(
                            AddPolygonMessage(self, paper_location)
                        )
                        sent_draw_request = True
                else: # Handle's updates (i.e. redraws) of the shape.
                    assert sent_draw_request
                    drawing_queue.put(
                        UpdatePolygonMessage(
                            self, paper_highlight_shape_id, paper_location
                        )
                    )
            case CanvasIdMessage(canvas_id): # This message should only be sent once when the shape is first drawn by Tkinter.
                # This is the id Tkinter has assigned to our paper shape
                paper_highlight_shape_id = canvas_id
            case _:
                logger.error(f"Received unexpected message {message}")

    logger.info("run finished")
