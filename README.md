# Form Q Bulk PDF Generation

## Setup

1. Install Python dependencies:

pip install -r requirements.txt


2. Run backend Flask server:

python app.py


3. Open `index.html` in a modern browser (Chrome, Firefox).

## Usage

- Fill form to add employees.
- Click "Generate Official Form Q PDFs" button to generate and download PDFs.

## Notes

- Backend listens on port 5000, ensure no firewalls block it.
- Frontend calls backend at `http://localhost:5000/generate-pdf`.
- Modify URLs or ports in JS if needed for deployment.
