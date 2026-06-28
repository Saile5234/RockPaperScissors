# Rock Paper Scissors V3

This is a very simple app that lets the user play rock, paper, scissors against a computer. A webcam is required, since the player's moves are read by feeding the webcam frames into a YOLO detection model which identifies their move based on the hand gesture. The computer then makes a move (randomly chosen) and the winner is announced. The program can be run in two ways: locally using cv2/PyQt5 via main.py, or on a Streamlit web app. The lock file and requirements.txt contain the required packages for both of these configurations.   

## Streamlit App
The easiest way to run this project is to access the public Streamlit app, which can be found [here](https://rockpaperscissrsapp.streamlit.app/).

## Installation

To install the project locally, pull the repository from Github. To set it up, uv is the recommended method:

```bash
# Navigate to project directory
cd project-directory

# Create project venv
uv sync

# Run using local GUI
uv run main.py

# Run web app
uv run streamlit run app.py
```