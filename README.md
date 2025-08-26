# Handwritten Math Text Converter

A Streamlit web application that converts handwritten mathematical content from PDFs or images into clean, editable text using OpenAI's Vision API.

## Features

- Supports PDF and image uploads (PNG, JPG, JPEG, WebP)
- Converts handwritten mathematical content to digital text
- Handles multi-page PDFs
- Preserves question numbering and formatting
- Provides LaTeX formatting for mathematical formulas
- Allows custom instruction prompts
- Includes download option for extracted text

## Prerequisites

- Python 3.6 or higher
- OpenAI API key

## Installation

1. Clone this repository:
```bash
git clone <repository-url>
cd handwritten-text-converter
```

2. Install required packages:
```bash
pip install -r requirements.txt
```

3. Create a `.env` file in the project root with your credentials:
```env
OPENAI_API_KEY=your_api_key_here
OPENAI_BASE_URL=
```

## Usage

1. Start the Streamlit app:
```bash
streamlit run main.py
```

2. Open the provided local URL in your browser

3. Upload a PDF or image containing handwritten math content

4. (Optional) Modify the instruction prompt

5. Click "Extract Text" to process the document

6. View the results and download as needed

## Dependencies

- streamlit - Web application framework
- openai - OpenAI API client
- python-dotenv - Environment variable management
- pypdfium2 - PDF processing
- Pillow - Image processing

## Notes

- The default model used is "gpt-4o-mini" which supports vision capabilities
- Image processing is done at 220 DPI for optimal results
- PDF files are automatically converted to images before processing
- Add you openai api endpoint in the .env