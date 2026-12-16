# This program attempts to move the paper map incrementally along +ve x looping
#  back to the left of the screen when touching the og paper position.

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
import copy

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
    moving_block: int | None = None # Store the id of the highlight shape Tkinter drew (this value is given by Tkinter).
    sent_draw_request = False # Not overly useful, but just tracks if at least one draw message was added to the queue.
    max_x_pos = 0 # The maximum position in the x direction the block can be in.
    min_x_pos = 100
    og_paper_loc = 0 # Stores the original paper location the first time the program is recognised.
    curr_block_loc = 0 # Store the location of the currently displayed block.
    move_speed = 10

    # Handle incoming messages
    while True:
        message = self.recieve()
        logger.debug(f"run has been gotten {message}")
        print("test.py:",message)
        match message:
            case KillMessage():
                break
            case PaperLocationMessage(paper_location): # Updates from the main loop containing the current location of the paper.
                if moving_block is None: # (i.e. checks if the paper has not yet been drawn by Tkinter...)
                    curr_block_loc = paper_location
                    # og_paper_points = copy.deepcopy(paper_location.points)
                    # Store the largest x value of the og paper.
                    max_x_pos = paper_location.points[0].x
                    for i in range(1, len(paper_location.points)):
                        max_x_pos = max(max_x_pos, paper_location.points[i].x)
                    if sent_draw_request == False:
                        # Add a message to the drawing queue to draw a polygon with the paper's dimensions.
                        drawing_queue.put(
                            AddPolygonMessage(self, paper_location)
                        )
                        sent_draw_request = True
                else: # Handle's updates (i.e. redraws) of the shape to move it back and forth.
                    assert sent_draw_request
                    print(curr_block_loc.points)
                    # print(og_paper_points)
                    # for i in range(len(curr_block_loc.points)):
                        # curr_block_loc.points[i].x = (curr_block_loc.points[i].x + move_speed) % og_paper_points[i].x
                    boundary_reached = False
                    for new_pos_point in curr_block_loc.points:
                        if boundary_reached:
                            break

                        new_pos_point.x = new_pos_point.x + move_speed

                        if new_pos_point.x > max_x_pos:
                            boundary_reached = True

                    # Render the moving block just off the left side of the screen.
                    if boundary_reached:
                        for new_pos_point in curr_block_loc.points:
                            new_pos_point.x = new_pos_point.x - max_x_pos

                    #     new_pos_point.x = (new_pos_point.x + move_speed) % max_x_pos
                    #     if new_pos_point.x <= move_speed:
                    #         curr_block_loc = og_paper_loc
                    #         break
                    drawing_queue.put(
                        UpdatePolygonMessage(
                            self, moving_block, curr_block_loc
                        )
                    )
            case CanvasIdMessage(canvas_id): # This message should only be sent once when the shape is first drawn by Tkinter.
                # This is the id Tkinter has assigned to our paper shape
                moving_block = canvas_id
            case _:
                logger.error(f"Received unexpected message {message}")

    logger.info("run finished")
