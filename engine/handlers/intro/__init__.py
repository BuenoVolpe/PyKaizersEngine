
import pygame as pg
from PIL import Image, ImageSequence
from pathlib import Path
from engine.utils.log import printlog
from engine.configs import configs


class IntroHandler:

    def __init__(
        self,
        surface: pg.Surface,
        gif_path: str,
        sound_path: str | None = None,
        fps: int = 60,
        fade_duration: int = 500,
        background: tuple = (0, 0, 0),
        present=None  # callable that shows `surface` (3D mode); default: pygame.display.flip()
    ):
        self.surface = surface
        self.present = present
        self.fps = fps
        self.fade_duration = fade_duration
        self.background = background

        self.frames = []
        self.frame_ends = []
        self.duration = 0

        self.sound = None
        self.clock = pg.time.Clock()

        self._load_gif(gif_path)

        if sound_path and Path(sound_path).is_file():
            try:
                if not pg.mixer.get_init():
                    pg.mixer.init()

                self.sound = pg.mixer.Sound(sound_path)
                self.sound.set_volume(configs.settings.volume.intro)  # type: ignore

            except (pg.error, OSError) as error:
                printlog.error(f"[IntroHandler] Audio error: {error}")

    #=====================================#
    def _load_gif(self, path: str):

        if not Path(path).is_file():
            printlog.error(f"[IntroHandler] GIF not found: {path}")
            return

        gif = Image.open(path)

        screen_width, screen_height = self.surface.get_size()

        scale = min(
            screen_width / gif.width,
            screen_height / gif.height
        )

        new_size = (
            max(1, int(gif.width * scale)),
            max(1, int(gif.height * scale))
        )

        try:
            for frame in ImageSequence.Iterator(gif):

                frame = frame.convert("RGBA")

                frame.thumbnail(
                    new_size,
                    Image.Resampling.BILINEAR
                )

                frame_surface = pg.image.frombytes(
                    frame.tobytes(),
                    frame.size,
                    "RGBA"
                ).convert_alpha()

                self.frames.append(frame_surface)

                frame_duration = max(
                    int(frame.info.get("duration", 100)),
                    20
                )

                self.duration += frame_duration
                self.frame_ends.append(self.duration)

        finally:
            gif.close()

        if not self.frames:
            printlog.error(
                "[IntroHandler] GIF contains no frames."
            )

    #=====================================#
    def _get_frame(self, elapsed: int):

        for index, frame_end in enumerate(self.frame_ends):
            if elapsed < frame_end:
                return self.frames[index]

        return self.frames[-1]

    #=====================================#
    def _draw(self, elapsed: int, total_duration: int):

        self.surface.fill(self.background)

        if not self.frames:
            return
        frame = self._get_frame(min(elapsed, max(self.duration - 1, 0)))

        rect = frame.get_rect(
            center=self.surface.get_rect().center
        )

        self.surface.blit(frame, rect)

        # Fade
        if self.fade_duration > 0:

            fade_in = min(
                elapsed / self.fade_duration,
                1
            )

            remaining = total_duration - elapsed

            fade_out = min(
                max(remaining / self.fade_duration, 0),
                1
            )

            alpha = int(
                255 * (1 - min(fade_in, fade_out))
            )

            if alpha > 0:
                overlay = pg.Surface(
                    self.surface.get_size()
                )

                overlay.fill((0, 0, 0))
                overlay.set_alpha(alpha)

                self.surface.blit(overlay, (0, 0))

        if self.present is not None:
            self.present()
        pg.display.flip()

    #=====================================#
    def play(
        self,
        skippable: bool = True,
        wait_for_audio: bool = True
    ) -> bool:

        if not self.frames:
            printlog.error("[IntroHandler] Intro skipped: no valid frames loaded.")
            return True
        start_time = pg.time.get_ticks()

        audio_duration = 0

        if self.sound:

            audio_duration = int(
                self.sound.get_length() * 1000
            )

            self.sound.play()

        total_duration = self.duration

        if wait_for_audio and self.sound:
            total_duration = max(
                self.duration,
                audio_duration
            )

        running = True

        while running:

            elapsed = pg.time.get_ticks() - start_time

            for event in pg.event.get():

                if event.type == pg.QUIT:

                    if self.sound:
                        self.sound.stop()

                    return False

                if skippable and event.type in (
                    pg.KEYDOWN,
                    pg.MOUSEBUTTONDOWN
                ):

                    if self.sound:
                        self.sound.stop()

                    return True

            self._draw(elapsed, total_duration)

            if elapsed >= total_duration:
                running = False

            self.clock.tick(self.fps)

        if self.sound:
            self.sound.stop()

        return True
