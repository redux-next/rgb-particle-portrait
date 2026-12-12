
#!/usr/bin/env python3
"""RGB Particle Portrait — high-detail, recognizable portrait edition."""

from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import numpy as np
import pygame
from PIL import Image, ImageEnhance, ImageOps, ImageFilter

WIDTH, HEIGHT = 1280, 720
FPS = 60


def load_portrait(path: Path, count: int, seed: int = 17):
    """Create detailed particle positions and preserve original image colours."""

    if not path.exists():
        raise FileNotFoundError(
            f"Portrait not found: {path}\n"
            "Put your photo at assets/portrait.jpg or use --image."
        )

    image = Image.open(path).convert("RGB")

    # Gentle enhancement: avoid oversaturating skin and facial colours.
    image = ImageOps.autocontrast(image, cutoff=0.5)
    image = ImageEnhance.Contrast(image).enhance(1.18)
    image = ImageEnhance.Color(image).enhance(1.05)
    image = ImageEnhance.Sharpness(image).enhance(1.30)

    # Prepare a consistent canvas without distorting the source image.
    max_w, max_h = 760, 560
    image.thumbnail((max_w, max_h), Image.Resampling.LANCZOS)

    canvas = Image.new("RGB", (max_w, max_h), (7, 8, 17))

    ox = (max_w - image.width) // 2
    oy = (max_h - image.height) // 2

    canvas.paste(image, (ox, oy))

    # High-resolution sampling improves facial detail.
    sample = canvas.resize((570, 420), Image.Resampling.LANCZOS)

    arr = np.asarray(sample, dtype=np.uint8)
    h, w, _ = arr.shape

    gray_img = sample.convert("L")
    gray = np.asarray(gray_img, dtype=np.float32)

    # Detect important edges and small facial details.
    edges = np.asarray(
        gray_img.filter(ImageFilter.FIND_EDGES)
        .filter(ImageFilter.GaussianBlur(0.65)),
        dtype=np.float32
    )

    local = np.asarray(
        gray_img.filter(ImageFilter.GaussianBlur(3)),
        dtype=np.float32
    )

    contrast = np.abs(gray - local)

    detail = edges * 0.75 + contrast * 0.65
    detail /= detail.max() + 1e-6

    yy, xx = np.mgrid[0:h, 0:w]

    nx = xx / w
    ny = yy / h

    def soft_ellipse(cx, cy, rx, ry):
        distance = np.sqrt(
            ((nx - cx) / rx) ** 2 +
            ((ny - cy) / ry) ** 2
        )
        return np.clip((1.15 - distance) / 0.35, 0, 1)

    # Facial region for the uploaded portrait.
    face = soft_ellipse(0.635, 0.345, 0.315, 0.405)

    # Hair and forehead.
    hair = soft_ellipse(0.565, 0.175, 0.365, 0.245)

    # Braid.
    braid = soft_ellipse(0.405, 0.735, 0.205, 0.265)

    # Hand and lower portrait.
    hand = soft_ellipse(0.545, 0.865, 0.265, 0.16)

    subject = np.maximum.reduce([
        face,
        hair * 0.78,
        braid * 0.62,
        hand * 0.38
    ])

    # Importance map: more particles around the face and fine details.
    weights = (
        0.035
        + face * 2.8
        + hair * 0.95
        + braid * 0.65
        + hand * 0.30
        + detail * (0.25 + face * 2.0 + subject * 0.65)
    )

    weights = np.maximum(weights, 0.02)

    rng = np.random.default_rng(seed)

    flat_weights = weights.ravel().astype(np.float64)
    flat_weights /= flat_weights.sum()

    # 85% detail-aware and 15% uniform sampling.
    # Sampling without replacement prevents excessive overlapping.
    detail_count = int(count * 0.85)
    uniform_count = count - detail_count

    detail_idx = rng.choice(
        len(flat_weights),
        size=detail_count,
        replace=False,
        p=flat_weights
    )

    remaining = np.ones(len(flat_weights), dtype=bool)
    remaining[detail_idx] = False

    available = np.flatnonzero(remaining)

    uniform_idx = rng.choice(
        available,
        size=uniform_count,
        replace=False
    )

    indices = np.concatenate([detail_idx, uniform_idx])
    rng.shuffle(indices)

    rgb = arr.reshape(-1, 3).astype(np.float32)

    colors = rgb[indices]

    x = xx.ravel()[indices].astype(np.float32)
    y = yy.ravel()[indices].astype(np.float32)

    # Keep original image proportions.
    scale = min(1.55, 930 / w, 620 / h)

    target_x = WIDTH / 2 + (x - w / 2) * scale
    target_y = HEIGHT / 2 + (y - h / 2) * scale

    targets = np.column_stack(
        (target_x, target_y)
    ).astype(np.float32)

    # Preserve original RGB colours with very mild enhancement.
    c = colors / 255.0

    luminance = (
        0.2126 * c[:, 0] +
        0.7152 * c[:, 1] +
        0.0722 * c[:, 2]
    )[:, None]

    c = np.clip(
        luminance + (c - luminance) * 1.12,
        0,
        1
    )

    colors = (c * 255).astype(np.uint8)

    return targets, colors


def make_background():
    """Create a dark cinematic gradient."""

    bg = pygame.Surface((WIDTH, HEIGHT))

    top = (7, 10, 24)
    bottom = (25, 9, 37)

    for y in range(HEIGHT):
        t = y / (HEIGHT - 1)

        color = tuple(
            int(top[i] * (1 - t) + bottom[i] * t)
            for i in range(3)
        )

        pygame.draw.line(
            bg,
            color,
            (0, y),
            (WIDTH, y)
        )

    # Subtle ambient glow.
    overlay = pygame.Surface(
        (WIDTH, HEIGHT),
        pygame.SRCALPHA
    )

    for radius, alpha in ((300, 5), (220, 6), (140, 7)):
        glow = pygame.Surface(
            (radius * 2, radius * 2),
            pygame.SRCALPHA
        )

        pygame.draw.circle(
            glow,
            (70, 90, 220, alpha),
            (radius, radius),
            radius
        )

        overlay.blit(
            glow,
            (WIDTH // 2 - radius, HEIGHT // 2 - radius)
        )

    bg.blit(overlay, (0, 0))

    return bg


class ParticlePortrait:

    def __init__(self, targets, colors, seed=22):

        self.targets = targets
        self.colors = colors
        self.count = len(targets)

        self.rng = np.random.default_rng(seed)

        self.positions = self.scatter_positions()
        self.velocities = np.zeros_like(self.positions)

        self.phase = "assemble"
        self.phase_time = 0.0

        # Small particles preserve fine photographic detail.
        self.radius = self.rng.uniform(
            0.75, 1.45, self.count
        ).astype(np.float32)

        self.twinkle = self.rng.uniform(
            0.94, 1.0, self.count
        ).astype(np.float32)

        self.drift = self.rng.normal(
            0, 1, (self.count, 2)
        ).astype(np.float32)

        self.scatter_origin = self.targets.copy()

    def scatter_positions(self):

        angle = self.rng.uniform(
            0, math.tau, self.count
        )

        distance = self.rng.uniform(
            180, 760, self.count
        )

        return np.column_stack((
            WIDTH / 2 + np.cos(angle) * distance,
            HEIGHT / 2 + np.sin(angle) * distance * 0.60
        )).astype(np.float32)

    def update(self, dt):

        self.phase_time += dt

        if self.phase == "assemble":

            delta = self.targets - self.positions

            self.velocities += delta * (8.0 * dt)
            self.velocities *= max(0.0, 1.0 - 4.8 * dt)

            self.positions += self.velocities * dt

            if self.phase_time >= 5.0:

                self.positions = self.targets.copy()
                self.velocities[:] = 0

                self.phase = "hold"
                self.phase_time = 0.0

        elif self.phase == "hold":

            wobble = np.column_stack((
                np.sin(
                    self.phase_time * 1.2 + self.drift[:, 0]
                ) * 0.10,

                np.cos(
                    self.phase_time * 1.1 + self.drift[:, 1]
                ) * 0.10
            )).astype(np.float32)

            self.positions += (
                self.targets + wobble - self.positions
            ) * min(1.0, 7.0 * dt)

            if self.phase_time >= 5.0:

                self.scatter_origin = self.positions.copy()

                self.phase = "dissolve"
                self.phase_time = 0.0

        elif self.phase == "dissolve":

            direction = (
                self.scatter_origin -
                np.array(
                    [WIDTH / 2, HEIGHT / 2],
                    dtype=np.float32
                )
            )

            norm = np.linalg.norm(
                direction,
                axis=1,
                keepdims=True
            ) + 0.001

            direction /= norm

            self.velocities += (
                direction * 430 + self.drift * 95
            ) * dt

            self.velocities *= max(0.0, 1.0 - 0.10 * dt)

            self.positions += self.velocities * dt

            if self.phase_time >= 3.5:

                self.positions = self.scatter_positions()
                self.velocities[:] = 0

                self.phase = "assemble"
                self.phase_time = 0.0

    def draw(self, surface):

        points = self.positions.astype(np.int32)

        if self.phase == "assemble":
            alpha = min(1.0, 0.45 + self.phase_time / 2.5)

        elif self.phase == "dissolve":
            alpha = max(0.0, 1.0 - self.phase_time / 3.5)

        else:
            alpha = 1.0

        for i, (x, y) in enumerate(points):

            if (
                x < -5 or x >= WIDTH + 5
                or y < -5 or y >= HEIGHT + 5
            ):
                continue

            base = self.colors[i].astype(np.float32)

            color = tuple(
                np.clip(
                    base * (0.94 + 0.06 * self.twinkle[i]) * alpha,
                    0,
                    255
                ).astype(int)
            )

            r = max(1, int(self.radius[i]))

            # Minimal glow, crisp particle core.
            pygame.draw.circle(
                surface,
                tuple(int(v * 0.08) for v in color),
                (int(x), int(y)),
                r + 1
            )

            pygame.draw.circle(
                surface,
                color,
                (int(x), int(y)),
                r
            )


def main():

    parser = argparse.ArgumentParser(
        description="High-detail RGB Particle Portrait"
    )

    parser.add_argument(
        "--image",
        default="assets/portrait.jpg",
        help="Path to portrait image"
    )

    parser.add_argument(
        "--particles",
        type=int,
        default=35000,
        help="Number of particles"
    )

    args = parser.parse_args()

    if not 100 <= args.particles <= 50000:
        parser.error(
            "--particles must be between 100 and 50000"
        )

    image_path = Path(args.image).expanduser()

    if not image_path.is_absolute():
        image_path = Path(__file__).resolve().parent / image_path

    try:

        print("Loading portrait...")
        print(f"Particle count: {args.particles:,}")

        targets, colors = load_portrait(
            image_path,
            args.particles
        )

    except Exception as exc:

        print(f"\nError: {exc}")
        sys.exit(1)

    pygame.init()

    pygame.display.set_caption(
        "RGB Particle Portrait — High Detail"
    )

    screen = pygame.display.set_mode(
        (WIDTH, HEIGHT),
        pygame.RESIZABLE
    )

    clock = pygame.time.Clock()

    background = make_background()

    portrait = ParticlePortrait(
        targets,
        colors
    )

    title_font = pygame.font.SysFont("Arial", 17)
    info_font = pygame.font.SysFont("Arial", 13)

    fullscreen = False
    running = True

    print("Portrait ready!")
    print("SPACE = Restart | F = Fullscreen | ESC = Quit")

    while running:

        dt = min(
            clock.tick(FPS) / 1000.0,
            0.035
        )

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:

                if event.key == pygame.K_ESCAPE:
                    running = False

                elif event.key == pygame.K_SPACE:

                    portrait.positions = portrait.scatter_positions()
                    portrait.velocities[:] = 0

                    portrait.phase = "assemble"
                    portrait.phase_time = 0.0

                elif event.key == pygame.K_f:

                    fullscreen = not fullscreen

                    screen = pygame.display.set_mode(
                        (0, 0) if fullscreen else (WIDTH, HEIGHT),
                        pygame.FULLSCREEN if fullscreen else pygame.RESIZABLE
                    )

        portrait.update(dt)

        scene = background.copy()

        portrait.draw(scene)

        title = title_font.render(
            "PARTICLE / PORTRAIT",
            True,
            (185, 195, 230)
        )

        status = info_font.render(
            f"{portrait.count:,} RGB PARTICLES   |   {portrait.phase.upper()}",
            True,
            (125, 140, 185)
        )

        scene.blit(title, (30, 25))
        scene.blit(status, (32, 50))

        sw, sh = screen.get_size()

        screen.blit(
            pygame.transform.smoothscale(scene, (sw, sh)),
            (0, 0)
        )

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
