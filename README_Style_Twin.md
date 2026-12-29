# ✨ Your Style Twin

**An AI-powered personal styling studio for exploring facial geometry, personal color palettes, and style recommendations from your photo.**

Your Style Twin is a full-stack project built around a photo-driven styling workflow. It combines a React interface with a Python/FastAPI backend to support image analysis and personalized styling insights.

> **Disclaimer:** Results are estimates intended for style exploration—not professional, medical, or scientifically validated judgments. Lighting, camera settings, pose, makeup, and image quality can affect the output.

## 🌷 Overview

Your Style Twin aims to help users explore styling choices through:

- **Photo-based analysis** — begin with an uploaded face photo.
- **Face shape exploration** — examine facial proportions and face-shape profiles.
- **Facial geometry tools** — explore landmark-based measurements, ratios, and angles.
- **Personal color analysis** — estimate visible undertone, depth, contrast, chroma, and seasonal palette.
- **Color palette visualization** — display suggested colors as visual swatches.
- **Celebrity reference matching** — compare against reference profiles when profile data is available.
- **Styling suggestions** — explore hair, makeup, accessories, and outfit ideas.
- **Visual results** — present analysis through image previews, diagrams, and explanations.

Feature availability and accuracy depend on the current implementation and the quality of the input data.

## 🧰 Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React 18 |
| Frontend tooling | Vite 5 |
| Icons | Lucide React |
| Backend | Python, FastAPI |
| Image analysis | Python-based image/facial-landmark processing (implementation-dependent) |
| Reference data | Excel / tabular profiles |

## 🏗️ Architecture

```mermaid
flowchart TD
    A[User uploads photo] --> B[React + Vite frontend]
    B --> C[FastAPI backend]
    C --> D[Image validation and preprocessing]
    D --> E[Facial landmark and image analysis]
    E --> F[Geometry and color calculations]
    F --> G[Styling recommendations and reference matching]
    G --> H[Structured analysis response]
    H --> I[Visual results in frontend]
```

## 🚀 Getting Started

### Prerequisites

- Node.js (LTS recommended)
- npm
- Python 3.10+ (or the version required by the backend dependencies)
- Git

### 1. Clone the repository

```bash
git clone https://github.com/Shamithabsc/Style_twin.git
cd Style_twin
```

### 2. Start the frontend

```bash
npm install
npm run dev
```

Open the local URL printed by Vite (typically `http://localhost:5173`).

Build and preview:

```bash
npm run build
npm run preview
```

### 3. Start the backend

From the backend directory, create and activate a virtual environment and install the project's backend dependencies.

**Windows PowerShell example:**

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Start the server using the actual entry point configured in the repository. For example, if the app instance is `app` in `main.py`:

```powershell
uvicorn main:app --reload --port 8000
```

FastAPI interactive API documentation is typically available at `http://localhost:8000/docs`.

> Adjust the backend folder, requirements-file location, and Uvicorn module path if they differ in your project.

## 📸 Photo Guidelines

- Use a clear, front-facing photo.
- Keep the face unobstructed where possible.
- Prefer even, natural lighting.
- Avoid strong filters and color casts.
- Keep the camera approximately at eye level.
- Use a neutral expression for facial landmark analysis.

Color analysis from a single image is sensitive to lighting and camera white balance. Treat the suggested palette as a starting point for experimentation.

## 🧮 Explainable Analysis

Where supported, the app can provide calculations based on facial landmarks or sampled image regions. Examples include:

- **Face proportions:** ratios between facial widths and vertical distances.
- **Facial symmetry:** differences between paired landmarks across a facial midline.
- **Eye-corner angle:** angle derived from inner and outer eye-corner coordinates.
- **Color characteristics:** estimates derived from sampled skin-region colors and color-space values.

Analysis explanations should include the measured inputs, formula, interpretation, and limitations. Geometry metrics are descriptive measurements—not universal beauty standards or scores.

## 🗂️ Project Structure

The project uses a React/Vite frontend and a FastAPI backend. Folder names may change as development continues.

```text
Style_twin/
├── src/                 # React application source
├── public/              # Static frontend assets
├── backend/             # FastAPI and image-analysis services
├── package.json         # Frontend dependencies and scripts
├── vite.config.js       # Vite configuration
└── README.md
```

## 🧪 Development Commands

| Command | Description |
|---|---|
| `npm run dev` | Start the Vite development server |
| `npm run build` | Build the frontend for production |
| `npm run preview` | Preview the production build |

Run backend tests using the testing setup available in the backend directory.

## 🔐 Privacy & Responsible Use

- Face photos are sensitive personal data.
- Avoid storing uploaded images unless necessary and clearly disclosed.
- Do not send photos to external services without informing the user.
- Validate uploaded file types and sizes.
- Show clear errors when an image cannot be analyzed.
- Do not present outputs as medical, psychological, or identity assessments.
- Clearly label synthetic/demo reference attributes; do not represent them as verified facts.

## 🛣️ Roadmap

- [ ] Improve photo upload and image-quality feedback
- [ ] Refine facial landmark visualization
- [ ] Expand explainable face-geometry calculations
- [ ] Improve photo-based color palette estimation
- [ ] Add richer reference imagery and image fallbacks
- [ ] Improve recommendation quality and explanations
- [ ] Add tests for image processing and API responses
- [ ] Polish responsive design and accessibility

## 👩‍💻 Author

**Shamitha Reddy N.**

- GitHub: [@Shamithabsc](https://github.com/Shamithabsc)
- LinkedIn: [Shamitha Reddy N.](https://linkedin.com/in/shamithareddyn)

---

<p align="center">
  Made with care for style exploration and explainable AI.
</p>
