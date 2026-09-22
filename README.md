# Language Detection Prototype

A lightweight Streamlit application that detects the language of any given text input. Built with simplicity and accuracy in mind, it uses the `langdetect` library to identify over 50 languages and returns both the language name and its ISO code.

## Overview

This project provides a minimal, no-friction interface for language detection. Paste or type any text, click a button, and get an instant result. The application is designed to be:

- Fast and lightweight
- Simple to run and deploy
- Free of external APIs and dependencies beyond two libraries
- Easy to extend or embed into larger projects

## Features

- Detects the language of user-provided text
- Displays the language name and its ISO 639-1 code
- Handles empty input and detection failures gracefully
- Clean, distraction-free interface
- No external API calls or network dependency

## Tech Stack

- Python 3.8+
- Streamlit (web interface)
- langdetect (language detection engine)

## Project Structure

language-detection-prototype/
├── app.py              # Main Streamlit application
├── requirements.txt    # Python dependencies
├── .gitignore          # Ignored files and folders
└── README.md           # Project documentation

## Installation

Clone the repository:

    git clone https://github.com/Abdelrahman-0-20/language-detection-prototype.git
    cd language-detection-prototype

Create and activate a virtual environment:

    python -m venv venv
    source venv/bin/activate        # On Windows: venv\Scripts\activate

Install dependencies:

    pip install -r requirements.txt

## Usage

Run the application:

    streamlit run app.py

Then open the URL shown in your terminal (usually http://localhost:8501). Enter text in the input box and click "Detect Language" to see the result.

## Example

Input:

    Bonjour, comment allez-vous aujourd'hui ?

Output:

    Detected Language: French (fr)

## How It Works

The application sends the input text to the `langdetect` library, which uses a probabilistic model based on n-gram frequency profiles to identify the most likely language. The result is a short ISO code, which is then mapped to a human-readable language name using the built-in `LANGUAGES` dictionary.

## Limitations

- Short or ambiguous text may produce inaccurate results.
- Mixed-language inputs return only the dominant language.
- Detection accuracy depends on the length and quality of the input.

## Contributing

Contributions are welcome. To contribute:

1. Fork the repository.
2. Create a new branch: `git checkout -b feature/your-feature`
3. Commit your changes: `git commit -m "Add your feature"`
4. Push to the branch: `git push origin feature/your-feature`
5. Open a Pull Request.

## License

This project is open source and available under the MIT License.

## Author

Abdelrahman
GitHub: https://github.com/Abdelrahman-0-20
