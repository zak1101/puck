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
WALL_COLOUR = "#aaaaaa"
BALL_WIDTH = 24
BALL_SPEED = 4

init_top_wall = Polygon([
    Point(0,0),
    Point(CANVAS_WIDTH, 0),
    Point(CANVAS_WIDTH, WALL_WIDTH),
    Point(0, WALL_WIDTH)],
    WALL_COLOUR, order_points=True)
init_bottom_wall = Polygon([
    Point(0, CANVAS_HEIGHT - WALL_WIDTH),
    Point(1920, CANVAS_HEIGHT - WALL_WIDTH),
    Point(1920, CANVAS_HEIGHT),
    Point(0, CANVAS_HEIGHT)],
    WALL_COLOUR, order_points=True)
init_right_wall = Polygon([
    Point(CANVAS_WIDTH - WALL_WIDTH, 0),
    Point(CANVAS_WIDTH, 0),
    Point(CANVAS_WIDTH, CANVAS_HEIGHT),
    Point(CANVAS_WIDTH - WALL_WIDTH, CANVAS_HEIGHT)],
    WALL_COLOUR, order_points=True)

# (x,y) for the center of the ball.
init_ball_x = randint(0, CANVAS_WIDTH - (BALL_WIDTH + WALL_WIDTH))
init_ball_y = randint(0, CANVAS_HEIGHT - (BALL_WIDTH + WALL_WIDTH))
init_ball = Polygon([
    Point(init_ball_x - BALL_WIDTH/2, init_ball_y - BALL_WIDTH/2),
    Point(init_ball_x + BALL_WIDTH/2, init_ball_y - BALL_WIDTH/2),
    Point(init_ball_x + BALL_WIDTH/2, init_ball_y + BALL_WIDTH/2),
    Point(init_ball_x - BALL_WIDTH/2, init_ball_y + BALL_WIDTH/2),
    ],
    "#00ffff", order_points=True)

initial_assets = {
    "top_wall" : init_top_wall,
    "bottom_wall" : init_bottom_wall,
    "right_wall" : init_right_wall,
    # "padel" : [],
    "ball" : init_ball
}


def run(self: Actor[Message]) -> None:
    """Target function for an actor that plays the pong game.

    Args:
        self: the Actor whose target function is 'run'
    """
    logger.info("pong.py>run() has been called sucessfully")

    assets = {} # A dictionary of objects in the scene with names mapping to respective Tkinter ids.
    sent_draw_request = False # Tracks if at least one draw message was added to the queue.
    curr_ball_obj = initial_assets["ball"]

    # First message should establish a reference to the drawing queue.
    first_message = self.recieve()
    assert type(first_message) is DrawingQueueReferenceMessage
    drawing_queue = first_message.drawing_queue

    # Handle incoming messages
    while True:
        message = self.recieve()
        logger.debug(f"run has been gotten {message}")
        match message:
            case KillMessage():
                break
            case PaperLocationMessage(paper_location): # Updates from the main loop containing the current location of the paper.
                if len(assets) < len(initial_assets): # (i.e. checks if the scene has not yet been drawn by Tkinter...)
                    if not sent_draw_request: # Only send the setup message once.
                        # Add a message to the drawing queue to setup the scene.
                        for key in initial_assets.keys():
                            drawing_queue.put(
                                AddPolygonMessage(self, initial_assets[key], key)
                            )
                        sent_draw_request = True
                else: # Handle's updates (i.e. redraws) of shapes.
                    curr_ball_obj.translate(BALL_SPEED, BALL_SPEED) # Update the ball's position.
                    drawing_queue.put(
                        UpdatePolygonMessage(self, assets["ball"], curr_ball_obj) # Send a message to re-draw the translated ball.
                    )
            case CanvasIdMessage(canvas_id, canvas_name): # This message should only be sent once when a shape is first drawn by Tkinter.
                # Add the newly created object to our 'assets' dictionary.
                print(canvas_name)
                assets[canvas_name] = canvas_id
            case _:
                logger.error(f"Received unexpected message {message}")

    logger.info("run finished")
