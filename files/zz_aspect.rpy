# Screen shape setting: Auto, 16:9, 3:2 or 4:3.
# The picture fills the screen height and loses equal strips at the sides.
# Uses the older renderer: the newer one did not start on the handheld.

init -1500 python:
    import os

    def aspect_screen():
        try:
            return float(os.environ["DISPLAY_WIDTH"]) / float(os.environ["DISPLAY_HEIGHT"])
        except (KeyError, ValueError, ZeroDivisionError):
            return 4 / 3.0

    aspect_shapes = {"16:9": 16 / 9.0, "3:2": 3 / 2.0, "4:3": 4 / 3.0}

    if persistent.aspect in aspect_shapes:
        aspect_t = aspect_shapes[persistent.aspect]
    else:
        aspect_t = min(16 / 9.0, max(4 / 3.0, aspect_screen()))

    # Width cropped from each side, in 1280x720 pixels: 0 to 160.
    aspect_m = max(0, int(round((1280 - 720 * aspect_t) / 2.0)))
    aspect_k = 1.0 - aspect_m / 640.0

    def aspect_lerp(wide, narrow):
        return int(round(wide + (narrow - wide) * aspect_m / 160.0))

    aspect_sticker_zoom = 1.0 - 0.3 * aspect_m / 160.0

init python:
    def crop_to_fill(width, height):
        view_height = min(height, width / aspect_t)
        return (int(round(view_height * 16 / 9.0)), int(round(view_height)))

    config.adjust_view_size = crop_to_fill

    # The older renderer crashes when it captures a screen with cropped sides
    # (pause menu, save thumbnails, glitch effects). Capture the whole frame
    # squeezed onto the screen, then restore its proportions.
    class CaptureFix(object):
        def __init__(self, real):
            object.__setattr__(self, "real", real)

        def __getattr__(self, name):
            return getattr(self.real, name)

        def __setattr__(self, name, value):
            setattr(self.real, name, value)

        def screenshot(self, surftree):
            real = self.real
            box = real.physical_box
            if box[0] >= 0:
                return real.screenshot(surftree)

            height = int(round(box[3] * real.drawable_size[1] / float(real.physical_size[1])))
            real.physical_box = (0, box[1], real.physical_size[0], box[3])
            try:
                srf = real.screenshot(surftree)
            finally:
                real.physical_box = box

            return renpy.display.scale.smoothscale(srf, (int(round(height * 16 / 9.0)), height))

    def install_capture_fix():
        draw = renpy.display.draw
        if draw is not None and not isinstance(draw, CaptureFix):
            renpy.display.draw = CaptureFix(draw)

    config.start_interact_callbacks.append(install_capture_fix)

# Menus, moved inside the visible area.
define -1 gui.navigation_xpos = 80 + aspect_m * 130 // 160
define -1 gui.file_slot_cols = 2 if aspect_m else 3
define -1 gui.history_text_width = aspect_lerp(740, 500)

# With nothing cropped, each value below equals the game's original.
style game_menu_outer_frame:
    background (Composite((1280, 720), (max(0, aspect_m - 20), 0), "gui/overlay/game_menu.png") if aspect_m else "gui/overlay/game_menu.png")
style main_menu_frame:
    background (Composite((1280, 720), (max(0, aspect_m - 20), 0), "gui/overlay/main_menu.png") if aspect_m else "menu_nav")
style game_menu_navigation_frame:
    xsize aspect_lerp(280, 380)
style game_menu_content_frame:
    left_margin aspect_lerp(40, 20)
    right_margin aspect_lerp(20, 0)
style game_menu_viewport:
    xsize aspect_lerp(920, 710)
style game_menu_label:
    xpos aspect_lerp(50, 200)
