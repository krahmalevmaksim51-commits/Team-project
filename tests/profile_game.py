import os
import runpy


os.environ["SDL_VIDEODRIVER"] = "dummy"

import pygame


frames = 0


def scripted_events():
    global frames
    frames += 1
    if frames > 30:
        return [pygame.event.Event(pygame.QUIT)]
    return []


pygame.event.get = scripted_events
runpy.run_path(
    str(os.path.join(os.path.dirname(__file__), "..", "src", "python.py")),
    run_name="__main__",
)
