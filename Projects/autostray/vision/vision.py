import cv2
from ultralytics import YOLO


class PCVision:
    ANIMAL_CLASSES = (15, 16)  # 15: cat, 16: dog

    def __init__(self,camera_source: int | str = 0,min_area: int = 1500,conf: float = 0.45,model_path: str = "yolov8n.pt",headless: bool = False,) -> None:
            self.cap = cv2.VideoCapture(camera_source)
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 320)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)
            self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
            self.min_area = min_area
            self.conf = conf
            self.headless = headless
            self.prev_gray = None
            self.model = YOLO(model_path)

    def is_open(self) -> bool:
        return self.cap.isOpened()

    def _has_motion(self, frame) -> bool:
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray = cv2.GaussianBlur(gray, (21, 21), 0)
        if self.prev_gray is None:
            self.prev_gray = gray
            return False

        delta = cv2.absdiff(self.prev_gray, gray)
        self.prev_gray = gray
        thresh = cv2.threshold(delta, 25, 255, cv2.THRESH_BINARY)[1]
        thresh = cv2.dilate(thresh, None, iterations=2)
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        return any(cv2.contourArea(c) >= self.min_area for c in contours)

    def check_frame(self, status_text: str = "") -> tuple[bool, bool]:
        """Returns (stray_detected, quit_requested)."""
        ok, frame = self.cap.read()
        if not ok:
            return False, True, False
        frame = cv2.resize(frame, (320, 240))

        stray_detected = False
        if self._has_motion(frame):
            results = self.model.predict(
                    frame, classes=list(self.ANIMAL_CLASSES), conf=self.conf, imgsz=320, verbose=False)
            
            for box in results[0].boxes:
                stray_detected = True
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                cls_id = int(box.cls[0])
                label = f"{self.model.names[cls_id]} {float(box.conf[0]):.2f}"
                cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 220, 100), 2)
                cv2.putText(frame, label, (x1, max(20, y1 - 8)),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 220, 100), 2)

        cv2.putText(frame, status_text, (12, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (255, 255, 255), 2)
        cv2.putText(frame, "Keys: [s] manual stray | [q] quit", (12, frame.shape[0] - 14),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
        cv2.imshow("AutoStray PC Simulator", frame)

        key = cv2.waitKey(1) & 0xFF
        if key == ord("q"):
            return False, True
        if key == ord("s"):
            stray_detected = True
        return stray_detected, False, (key == ord("e"))

    def close(self) -> None:
        self.cap.release()
        cv2.destroyAllWindows()