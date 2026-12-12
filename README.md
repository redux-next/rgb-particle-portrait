# RGB Particle Portrait Generator

<p align="center">
  <strong>Transform photographs into cinematic, colorful particle animations.</strong>
</p>

<p align="center">
  A Python-based particle portrait generator that reconstructs photographs using thousands of individually animated RGB particles.
</p>

---

## Overview

**RGB Particle Portrait Generator** is a Python application that transforms an ordinary photograph into a particle-based visual animation.

It samples colors and details from an input image, converts them into thousands of individual particles, and animates those particles as they assemble into a recognizable portrait, remain in position, and dissolve back into the background.

The project focuses on preserving the original photograph's facial details, colors, proportions, and contours while creating a cinematic particle effect.

### Key Features

- **High-density particle rendering:** Supports configurable particle counts, with 25,000 particles by default.
- **Face-focused sampling:** Uses weighted sampling to allocate more particles to facial regions and important visual details.
- **RGB color preservation:** Retains the original photograph's colors with subtle enhancement.
- **Detail-aware image processing:** Uses edge detection and local contrast to help preserve facial features and contours.
- **Cinematic background:** Dark gradient background with subtle ambient lighting.
- **Particle assembly:** Thousands of particles move from scattered positions to their target locations.
- **Portrait hold:** The reconstructed image remains visible with subtle particle movement.
- **Particle dissolution:** Particles disperse outward before the next animation cycle.
- **Fullscreen mode:** View the animation in fullscreen.
- **Custom image support:** Load your own photographs through a command-line argument.
- **Adjustable particle count:** Configure the density of the particle portrait.

---

## Preview

The animation follows three main stages:

| Stage | Description |
|---|---|
| Assemble | Particles travel from scattered positions and reconstruct the photograph. |
| Hold | Particles remain arranged as a recognizable portrait. |
| Dissolve | Particles move outward, gradually dispersing the image. |

The visual output uses individually positioned RGB particles against a dark cinematic gradient.

---

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.13 | Core programming language |
| Pygame | Real-time animation and particle rendering |
| NumPy | Particle coordinates, color arrays, and numerical calculations |
| Pillow (PIL) | Image loading, resizing, enhancement, and edge detection |

### Dependencies

- Python 3.13 recommended
- NumPy
- Pillow
- Pygame

No OpenCV installation is required.

---

## Project Structure

```text
particle_portrait/
│
├── assets/
│   └── portrait.jpg
│
├── output/
│   └── .gitkeep
│
├── main.py
├── requirements.txt
├── README.md
└── .gitignore
```

### File Descriptions

| File / Directory | Description |
|---|---|
| `main.py` | Main application, image processing, particle generation, and animation. |
| `assets/` | Stores input portrait photographs. |
| `assets/portrait.jpg` | Default input photograph. |
| `output/` | Reserved for future rendered outputs. |
| `requirements.txt` | Python dependency list. |
| `README.md` | Project documentation. |
| `.gitignore` | Files and directories excluded from Git. |

---

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/particle-portrait.git
```

Navigate into the project:

```bash
cd particle-portrait
```

Replace `YOUR_USERNAME` with your GitHub username and update the repository URL if needed.

### 2. Install Python

Python 3.13 is recommended.

Verify your installation:

```bash
python3.13 --version
```

### 3. Create a Virtual Environment

```bash
python3.13 -m venv .venv
```

Activate it:

**macOS / Linux**

```bash
source .venv/bin/activate
```

**Windows PowerShell**

```powershell
.venv\Scripts\Activate.ps1
```

### 4. Install Dependencies

Upgrade pip:

```bash
python -m pip install --upgrade pip
```

Install the project dependencies:

```bash
python -m pip install -r requirements.txt
```

The `requirements.txt` file should contain:

```text
numpy>=2.0
Pillow>=10.0
pygame>=2.5
```

### 5. Add Your Portrait

Place your photograph inside the `assets` directory.

The default filename is:

```text
assets/portrait.jpg
```

Supported image formats depend on the Pillow installation and include JPEG, PNG, and WebP.

For example, if your photograph is named `portrait.webp`, you can use the custom image argument instead of renaming it.

---

## Running the Application

Start the particle portrait generator:

```bash
python main.py
```

The application will:

1. Load the input photograph.
2. Enhance its contrast, color, and sharpness.
3. Calculate image details and edge information.
4. Generate particle positions and RGB colors.
5. Open the Pygame animation window.
6. Begin the assembly, hold, and dissolve animation.

### Use a Custom Image

```bash
python main.py --image "/path/to/your/photo.jpg"
```

Example:

```bash
python main.py --image "assets/my_photo.webp"
```

### Change the Particle Count

The default particle count is 25,000.

Use 10,000 particles:

```bash
python main.py --particles 10000
```

Use 35,000 particles:

```bash
python main.py --particles 35000
```

Use 50,000 particles:

```bash
python main.py --particles 50000
```

The supported particle count range is 100–50,000.

### Combine Custom Image and Particle Count

```bash
python main.py --image "assets/my_photo.jpg" --particles 35000
```

---

## Keyboard Controls

| Key | Action |
|---|---|
| `SPACE` | Restart the particle assembly animation. |
| `F` | Toggle fullscreen mode. |
| `ESC` | Exit the application. |

---

## How It Works

The application uses a sequence of image-processing and animation operations to reconstruct the photograph.

### 1. Image Loading and Enhancement

The input photograph is loaded using Pillow.

The application applies:

- Automatic contrast enhancement.
- Mild color enhancement.
- Image sharpening.
- Aspect-ratio-preserving resizing.

The processed image is placed onto a fixed-size canvas.

### 2. Image Detail Detection

The photograph is converted into grayscale for detail analysis.

The application calculates:

- Edge information using `ImageFilter.FIND_EDGES`.
- Local contrast using Gaussian blur.
- A combined detail map.

This information helps identify important visual boundaries and facial details.

### 3. Face-Focused Weighted Sampling

The application creates soft elliptical weighting regions for:

- Face
- Hair
- Braid
- Hand

These regions are combined with the image detail map to calculate particle sampling weights.

More particles are allocated to important subject regions, especially the face.

The current implementation uses:

- 85% weighted detail-aware sampling.
- 15% uniform sampling.

Sampling is performed without replacement to reduce duplicate particle positions.

**Note:** The face-focused regions are manually configured for the current portrait composition. This is not an automatic face-recognition system.

### 4. RGB Color Extraction

Each particle receives its color from the corresponding pixel in the processed photograph.

A mild saturation adjustment is applied while preserving the source image's overall color identity.

### 5. Particle Position Generation

Each sampled image coordinate is converted into a target position on the Pygame display.

The image's aspect ratio is preserved so the photograph does not become stretched or distorted.

### 6. Particle Animation

The application maintains particle positions, velocities, colors, and animation states.

The animation has three phases:

**Assembly**

Particles begin at scattered positions and move toward their assigned image coordinates.

**Hold**

The particles remain arranged as the photograph, with very subtle movement.

**Dissolve**

Particles move outward from their reconstructed positions before the next assembly cycle begins.

---

## Configuration

The primary configuration values are defined near the beginning of `main.py`.

```python
WIDTH, HEIGHT = 1280, 720
FPS = 60
```

| Setting | Default | Description |
|---|---:|---|
| Width | 1280 | Rendering width. |
| Height | 720 | Rendering height. |
| FPS | 60 | Target frame rate. |
| Particle count | 25,000 | Default number of particles. |
| Assembly duration | 5 seconds | Time taken to form the portrait. |
| Hold duration | 5 seconds | Time the portrait remains visible. |
| Dissolve duration | 3.5 seconds | Time taken for particles to disperse. |

Animation durations are currently defined inside the `ParticlePortrait.update()` method.

To change them, adjust the relevant phase-time conditions in that method.

---

## Performance Recommendations

Particle rendering performance depends on the computer's CPU, display resolution, and particle count.

Suggested starting configurations:

| Particle Count | Suggested Use |
|---:|---|
| 5,000 | Lightweight testing |
| 10,000 | Basic particle portrait |
| 25,000 | Recommended default |
| 35,000 | Higher-density portrait |
| 50,000 | Maximum supported density |

Start with 25,000 particles and adjust according to performance.

A higher particle count does not automatically guarantee a more recognizable face. Particle placement, image resolution, and facial contrast are also important.

### macOS Performance

The project can run on Apple Silicon Macs using compatible Python and Pygame packages.

For a MacBook Air or another system with limited resources, start with:

```bash
python main.py --particles 15000
```

Increase the count if the animation runs smoothly.

---

## Troubleshooting

### Error: Portrait Not Found

Example:

```text
Portrait not found: assets/portrait.jpg
```

**Solution:**

Make sure the photograph exists inside the `assets` directory.

Alternatively:

```bash
python main.py --image "/full/path/to/portrait.webp"
```

### Error: No Module Named NumPy

Install the dependencies:

```bash
python -m pip install -r requirements.txt
```

### Error: No Module Named Pygame

Install Pygame:

```bash
python -m pip install pygame
```

If installation fails, check your Python version and use a compatible Python 3.13 environment.

### The Face Is Not Recognizable

Try the following:

1. Use a high-resolution photograph.
2. Prefer photographs with a clearly visible face.
3. Avoid heavily blurred or extremely dark images.
4. Increase the particle count.
5. Adjust the face-focused sampling regions in `load_portrait()`.
6. Reduce particle size if individual dots merge visually.

For example:

```bash
python main.py --particles 35000
```

### Animation Is Slow

Reduce the particle count:

```bash
python main.py --particles 10000
```

Also close unnecessary applications and avoid running at excessive display resolutions.

---

## Current Limitations

The current implementation is a real-time Pygame particle animation.

The following capabilities are not currently implemented:

- Automatic facial recognition or face landmark detection.
- Automatic subject segmentation.
- MP4 or GIF export.
- Audio synchronization.
- Interactive particle controls using the mouse.
- A graphical settings interface.
- Saving custom particle configurations.

The `output/` directory is reserved for potential future export functionality.

---

## Future Improvements

Potential development directions include:

- Automatic face detection and landmark-based particle allocation.
- More accurate foreground and background separation.
- Adaptive particle density based on image complexity.
- Improved particle physics and smoother transitions.
- GPU-accelerated rendering.
- MP4 video rendering and export.
- GIF export.
- Music-reactive particle animations.
- Multiple particle styles and color themes.
- Interactive controls for particle size, speed, and density.
- Customizable animation durations.
- A graphical user interface.

---

## Contributing

Contributions, suggestions, and improvements are welcome.

To contribute:

1. Fork the repository.
2. Create a feature branch.
3. Implement your changes.
4. Test the application.
5. Submit a pull request.

Example:

```bash
git checkout -b feature/your-feature
```

---

## License

This project is currently distributed without an explicit license.

Add a `LICENSE` file before granting others permission to reuse, modify, or distribute the source code.

---

## Acknowledgements

Built using the Python ecosystem:

- [Python](https://www.python.org/)
- [Pygame](https://www.pygame.org/)
- [NumPy](https://numpy.org/)
- [Pillow](https://python-pillow.org/)

---

<p align="center">
  <strong>RGB Particle Portrait Generator</strong>
  <br>
  Turning photographs into particles, one pixel at a time.
</p>