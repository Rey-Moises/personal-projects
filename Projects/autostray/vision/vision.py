import cv2

class PCVision:
    def __init__(self, camera_index: int = 0, min_area: int = 4000) -> None:
        self.cap = cv2.VideoCapture(camera_index)
        self.min_area = min_area
        self.prev_gray = None

    def is_open(self) -> bool:
        return self.cap.isOpened()

    def check_frame(self, status_text: str = "") -> tuple[bool, bool]:
        """Returns (stray_detected, quit_requested)."""
        ok, frame = self.cap.read()
        if not ok:
            return False, True

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray = cv2.GaussianBlur(gray, (21, 21), 0)

        detected = False
        if self.prev_gray is not None:
            delta = cv2.absdiff(self.prev_gray, gray)
            thresh = cv2.threshold(delta, 25, 255, cv2.THRESH_BINARY)[1]
            thresh = cv2.dilate(thresh, None, iterations=2)
            contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            for c in contours:
                if cv2.contourArea(c) >= self.min_area:
                    detected = True
                    x, y, w, h = cv2.boundingRect(c)
                    cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 220, 100), 2)

        self.prev_gray = gray
        cv2.putText(frame, status_text, (12, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (255, 255, 255), 2)
        cv2.putText(frame, "Keys: [s] trigger stray | [e] eat/drink | [q] quit", (12, frame.shape[0] - 14),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
        cv2.imshow("AutoStray PC Simulator", frame)

        key = cv2.waitKey(1) & 0xFF
        if key == ord("q"):
            return False, True
        if key == ord("s"):
            detected = True
        return detected, False

    def close(self) -> None:
        self.cap.release()
        cv2.destroyAllWindows()