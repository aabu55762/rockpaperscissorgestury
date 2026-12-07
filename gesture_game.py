
import cv2
import mediapipe as mp
import random

# Game settings
TOTAL_ROUNDS = 5
CHOICES = ["Rock", "Paper", "Scissors"]

player_score = 0
computer_score = 0
round_number = 0

round_history = []
player_choice = "Show your hand"
computer_choice = "-"
message = "Show your gesture, then press SPACE"

# MediaPipe setup
mp_hands =mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    model_complexity=0,
    min_detection_confidence=0.6,
    min_tracking_confidence=0.6
)


def detect_gesture(landmarks):
    """Recognize Rock, Paper or Scissors from finger landmarks."""

    # Fingertip and middle-joint landmark indexes
    tips = [8, 12, 16, 20]
    joints = [6, 10, 14, 18]

    # An extended finger has its tip above its PIP joint.
    extended = [
        landmarks.landmark[tip].y
        < landmarks.landmark[joint].y
        for tip, joint in zip(tips, joints)
    ]

    count = sum(extended)

    # All four fingers folded = Rock
    if count == 0:
        return "Rock"

    # All four fingers extended = Paper
    if count == 4:
        return "Paper"

    # Only index and middle fingers extended = Scissors
    if extended == [True, True, False, False]:
        return "Scissors"

    return "Unknown"


def decide_winner(player, computer):
    if player == computer:
        return "Draw"

    winning_moves = {
        "Rock": "Scissors",
        "Paper": "Rock",
        "Scissors": "Paper"
    }

    if winning_moves[player] == computer:
        return "Player Wins"

    return "Computer Wins"


# Open the webcam
camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("ERROR: Camera not found.")
    print("Check camera permissions or try changing camera index 0 to 1.")
    hands.close()
    raise SystemExit

try:
    while camera.isOpened():
        success, frame = camera.read()

        if not success:
            print("Could not read camera frame.")
            break

        # Mirror the webcam image
        frame = cv2.flip(frame, 1)

        # Detect the hand
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = hands.process(rgb_frame)

        detected_gesture = "No hand detected"

        if results.multi_hand_landmarks:
            hand_landmarks = results.multi_hand_landmarks[0]

            mp_draw.draw_landmarks(
                frame,
                hand_landmarks,
                mp_hands.HAND_CONNECTIONS
            )

            detected_gesture = detect_gesture(hand_landmarks)

        # Display game information
        cv2.putText(
            frame, f"Round: {round_number}/{TOTAL_ROUNDS}",
            (20, 35), cv2.FONT_HERSHEY_SIMPLEX,
            0.8, (255, 255, 0), 2
        )

        cv2.putText(
            frame, f"Player: {player_score}",
            (20, 75), cv2.FONT_HERSHEY_SIMPLEX,
            0.7, (0, 255, 0), 2
        )

        cv2.putText(
            frame, f"Computer: {computer_score}",
            (20, 110), cv2.FONT_HERSHEY_SIMPLEX,
            0.7, (0, 100, 255), 2
        )

        cv2.putText(
            frame, f"Detected: {detected_gesture}",
            (20, 155), cv2.FONT_HERSHEY_SIMPLEX,
            0.7, (255, 255, 255), 2
        )

        cv2.putText(
            frame, f"You: {player_choice}",
            (20, 200), cv2.FONT_HERSHEY_SIMPLEX,
            0.65, (0, 255, 0), 2
        )

        cv2.putText(
            frame, f"Computer: {computer_choice}",
            (20, 240), cv2.FONT_HERSHEY_SIMPLEX,
            0.65, (0, 165, 255), 2
        )

        cv2.putText(
            frame, message,
            (20, 290), cv2.FONT_HERSHEY_SIMPLEX,
            0.55, (255, 255, 255), 2
        )

        cv2.putText(
            frame, "SPACE = Play Round | Q = Quit",
            (20, frame.shape[0] - 20),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6, (255, 255, 0), 2
        )

        cv2.imshow("Rock Paper Scissors - Gesture Game", frame)

        key = cv2.waitKey(1) & 0xFF

        # Capture exactly one valid gesture per round
        if key == ord(" ") and round_number < TOTAL_ROUNDS:
            if detected_gesture in CHOICES:
                player_choice = detected_gesture
                computer_choice = random.choice(CHOICES)

                result = decide_winner(
                    player_choice, computer_choice
                )

                if result == "Player Wins":
                    player_score += 1
                elif result == "Computer Wins":
                    computer_score += 1

                round_number += 1

                round_history.append(
                    (round_number, player_choice,
                     computer_choice, result)
                )

                message = f"Round {round_number}: {result}"

                if round_number == TOTAL_ROUNDS:
                    if player_score > computer_score:
                        message = "FINAL RESULT: YOU WIN!"
                    elif computer_score > player_score:
                        message = "FINAL RESULT: COMPUTER WINS!"
                    else:
                        message = "FINAL RESULT: DRAW!"

            else:
                message = "Invalid gesture! Try Rock, Paper or Scissors."

        # Quit using Q
        if key == ord("q"):
            break

finally:
    camera.release()
    hands.close()
    cv2.destroyAllWindows()

# Print final results in the VS Code terminal
print("\n========== FINAL GAME RESULT ==========")

for number, player, computer, result in round_history:
    print(
        f"Round {number}: You = {player}, "
        f"Computer = {computer}, Result = {result}"
    )

print("---------------------------------------")
print("Player score:", player_score)
print("Computer score:", computer_score)

if round_number == TOTAL_ROUNDS:
    if player_score > computer_score:
        print("WINNER: YOU!")
    elif computer_score > player_score:
        print("WINNER: COMPUTER!")
    else:
        print("FINAL RESULT: DRAW!")
else:
    print(f"Game incomplete: {round_number}/{TOTAL_ROUNDS} rounds played.")

print("=======================================")
