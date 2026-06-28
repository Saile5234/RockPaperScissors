import sys
import os

import cv2
from ultralytics import YOLO
import random

keyBeatsValue = {
    "Rock":"Scissors",
    "Paper":"Rock",
    "Scissors":"Paper"
}

from PyQt5.QtWidgets import *
from PyQt5.QtGui import *
from PyQt5.QtCore import QTimer, Qt

# print("loaded successfully")

class MainWindow(QWidget):
    def __init__(self):
        super().__init__()

        #set up the base window values
        self.setWindowTitle("Rock Paper Scissors")
        self.setFixedSize(830,1000)

        #get the score labels
        self.playerScoreLabel = QLabel("Player Score: 0")
        self.playerScoreLabel.setFont(QFont('Arial',15))
        self.playerScoreLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.computerScoreLabel = QLabel("Computer Score: 0")
        self.computerScoreLabel.setFont(QFont('Arial',15))
        self.computerScoreLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        #the horizontal layout that will hold our scores
        scoreLayout = QHBoxLayout()
        scoreLayout.addWidget(self.playerScoreLabel)
        scoreLayout.addWidget(self.computerScoreLabel)

        #the label that will hold our image
        self.imageLabel = QLabel(self)
        self.imageLabel.setScaledContents(True)
        self.imageLabel.setFixedSize(800,640)

        #The status label
        self.label = QLabel("Make a gesture (rock, paper, or scissors), and press the button", self)
        self.label.setFont(QFont('Arial',15))

        #the button that captures the current frame and makes the prediction
        self.button = QPushButton("Capture Image",self)
        self.button.setFont(QFont('Arial',15))
        self.button.setCheckable(True)
        self.button.clicked.connect(self.buttonClicked)
        self.button.setStyleSheet("min-height:100")

        #setting up the layout
        layout = QVBoxLayout()
        layout.addLayout(scoreLayout)
        layout.addWidget(self.imageLabel)
        layout.addWidget(self.label)
        layout.addWidget(self.button)
        self.setLayout(layout)

        #the openCV video capture
        self.cap = cv2.VideoCapture(0)
        # self.cap.set(cv2.CAP_PROP_FRAME_WIDTH,1280)
        # self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT,720)

        #get our model
        self.model = YOLO("model.pt")

        #the player's move; defaults to an empty string
        self.playerChoice = ""

        #the scores for the player and computer
        self.playerScore = 0
        self.computerScore = 0

        #set up the timer that actually captures our frames
        self.timer = QTimer()
        self.timer.timeout.connect(self.updateImage) #update the image frame when the timer runs out
        self.timer.start(30) #30 millisecond delay = 30 fps

    def buttonClicked(self):
        #if we detected a move
        if self.playerChoice != "":
            computerChoice = self.model.names[random.randint(0,len(self.model.names)-1)]
            #print("Computer chose",computerChoice)

            self.label.setText("You chose " + self.playerChoice + "\n" + "Computer chose " + computerChoice)

            if keyBeatsValue[self.playerChoice] == computerChoice:
                print("Player wins!")
                self.label.setText(self.label.text() + "\n" + "You win!")

                #update the score and score label
                self.playerScore += 1
                self.playerScoreLabel.setText("Player Score: " + (str)(self.playerScore))
            elif keyBeatsValue[computerChoice] == self.playerChoice:
                print("Computer wins!")
                self.label.setText(self.label.text() + "\n" + "Computer wins!")

                self.computerScore += 1
                self.computerScoreLabel.setText("Computer Score: " + (str)(self.computerScore))
            else:
                print("Tie!")
                self.label.setText(self.label.text() + "\n" + "Tie!")
        else:
            self.label.setText("No gesture detected, try again.")

    def updateImage(self):
        #reset player choice
        self.playerChoice = ""

        #get the current frame
        ret, frame = self.cap.read()

        result = self.model.predict(frame,verbose=False)
        annotatedFrame = result[0].plot()

        for box in result[0].boxes:
            classID = int(box.cls[0])

            self.playerChoice = self.model.names[classID]
            #print("player choice is",self.playerChoice)

            break

        #get our image in RBG format so we can display it
        rgbImage = cv2.cvtColor(annotatedFrame,cv2.COLOR_BGR2RGB)

        #convert that to a QImage
        height, width, channels = rgbImage.shape #.shape returns the height, width, and channels (3 in the case of RGB)
        bytesPerLine = channels * width
        qImage = QImage(rgbImage.data,width,height,bytesPerLine,QImage.Format_RGB888)

        self.imageLabel.setPixmap(QPixmap.fromImage(qImage))

class OtherWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Application name")
        self.setFixedSize(800,800)

        self.label = QLabel("This is the other page", self)
        self.label.move(150,80)

        self.button = QPushButton("Click to go back",self)
        self.button.setCheckable(True)
        self.button.clicked.connect(self.buttonClicked)
        self.button.move(150,100)

        #self.setCentralWidget(self.button)

    def buttonClicked(self):
        self.hide()
        window.show()


app = QApplication([])

window = MainWindow()
# otherWindow = OtherWindow()

window.show()

sys.exit(app.exec_())

cap.release()

#----------------------------------------------------------------------------------------

# import cv2
# from ultralytics import YOLO
# import random

# keyBeatsValue = {
#     "Rock":"Scissors",
#     "Paper":"Rock",
#     "Scissors":"Paper"
# }

# def main():

#     cap = cv2.VideoCapture(0)
#     cap.set(cv2.CAP_PROP_FRAME_WIDTH,1280)
#     cap.set(cv2.CAP_PROP_FRAME_HEIGHT,720)

#     #get our model
#     model = YOLO("runs/detect/train/weights/best.pt")

#     #print(model.names)

#     while True:
#         ret, frame = cap.read()

#         #result = model(frame)
#         # cv2.imshow("yolov8",frame)

#         result = model.predict(frame,verbose=False)
#         annotatedFrame = result[0].plot()
#         cv2.imshow("yolov8",annotatedFrame)

#         #sleep(1)

#         #when space is pressed
#         if cv2.waitKey(30) == 32:
#             for box in result[0].boxes:
#                 classID = int(box.cls[0])

#                 playerChoice = model.names[classID]
#                 print("Player chose",playerChoice)

#                 computerChoice = model.names[random.randint(0,len(model.names)-1)]
#                 print("Computer chose",computerChoice)

#                 if keyBeatsValue[playerChoice] == computerChoice:
#                     print("Player wins!")
#                 elif keyBeatsValue[computerChoice] == playerChoice:
#                     print("Computer wins!")
#                 else:
#                     print("Tie!")

#                 break

#             break

#     cap.release()



# if __name__ == "__main__":
#     main()