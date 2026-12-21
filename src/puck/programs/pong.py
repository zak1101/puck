import logging
from random import randint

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
from ..geometry import *

# Every file has a logger.
logger = logging.getLogger(__name__)


# TODO: THIS MUST CHANGE
# THIS MUST BE TAKEN FROM AN ENV VARS FILE SHARED WITH __MAIN__.PY!!!!!!!
# !!!!!
CANVAS_HEIGHT, CANVAS_WIDTH = 1080, 1920
WALL_WIDTH = 30
BALL_WIDTH = 24

init_top_wall = Polygon([Point(0,0), Point(CANVAS_WIDTH, 0), Point(CANVAS_WIDTH, WALL_WIDTH), Point(0, WALL_WIDTH)])
init_bottom_wall = Polygon([Point(0, CANVAS_HEIGHT - WALL_WIDTH), Point(1920, CANVAS_HEIGHT - WALL_WIDTH), Point(1920, CANVAS_HEIGHT), Point(0, CANVAS_HEIGHT)])
init_right_wall = Polygon([Point(CANVAS_WIDTH - WALL_WIDTH, 0), Point(CANVAS_WIDTH, 0), Point(CANVAS_WIDTH, CANVAS_HEIGHT), Point(CANVAS_WIDTH - WALL_WIDTH, CANVAS_HEIGHT)])

# (x,y) for the center of the ball.
init_ball_x = randint(0, CANVAS_WIDTH - (BALL_WIDTH + WALL_WIDTH))
init_ball_y = randint(0, CANVAS_HEIGHT - (BALL_WIDTH + WALL_WIDTH))
init_ball = Polygon([
    Point(init_ball_x - BALL_WIDTH/2, init_ball_y - BALL_WIDTH/2),
    Point(init_ball_x + BALL_WIDTH/2, init_ball_y - BALL_WIDTH/2),
    Point(init_ball_x + BALL_WIDTH/2, init_ball_y + BALL_WIDTH/2),
    Point(init_ball_x - BALL_WIDTH/2, init_ball_y + BALL_WIDTH/2),
    ])

initial_assets = {
    "top_wall" : init_top_wall,
    "bottom_wall" : init_bottom_wall,
    "right_wall" : init_right_wall,
    # "padel" : [],
    "ball" : init_ball
}


def run(self: Actor[Message]) -> None:
    """Target function for an actor that just tracks a paper on the webcam.

    Args:
        self: the Actor whose target function is 'run'
    """
    logger.info("pong.py>run() has been called sucessfully")
    # First message should establish a reference to the drawing queue.
    first_message = self.recieve()
    assert type(first_message) is DrawingQueueReferenceMessage
    drawing_queue = first_message.drawing_queue

    assets = {} # A dictionary of objects in the scene.
    sent_draw_request = False # Not overly useful, but just tracks if at least one draw message was added to the queue.
    # max_x_pos = 0 # The maximum position in the x direction the block can be in.
    # min_x_pos = 100
    # og_paper_loc = 0 # Stores the original paper location the first time the program is recognised.
    # curr_block_loc = 0 # Store the location of the currently displayed block.
    # move_speed = 10

    # Handle incoming messages
    while True:
        message = self.recieve()
        logger.debug(f"run has been gotten {message}")
        match message:
            case KillMessage():
                break
            case PaperLocationMessage(paper_location): # Updates from the main loop containing the current location of the paper.
                if not sent_draw_request: # (i.e. checks if the scene has not yet been drawn by Tkinter...)
                    # Add a message to the drawing queue to setup the scene.
                    for key in initial_assets.keys():
                        drawing_queue.put(
                            AddPolygonMessage(self, initial_assets[key], key)
                        )
                    sent_draw_request = True
                else: # Handle's updates (i.e. redraws) of shapes.
                    pass # currently not updating the scene.
                    # drawing_queue.put(
                    #     UpdatePolygonMessage(
                    #         self, moving_block, curr_block_loc
                    #     )
                    # )
            case CanvasIdMessage(canvas_id, canvas_name): # This message should only be sent once when a shape is first drawn by Tkinter.
                # Add the newly created object to our 'assets' dictionary.
                assets[canvas_name] = canvas_id
            case _:
                logger.error(f"Received unexpected message {message}")

    logger.info("run finished")
