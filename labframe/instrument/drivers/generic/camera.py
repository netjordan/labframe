"""Generic OpenCV camera base driver."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from ...base import Camera

try:
    import cv2
except ImportError:  # pragma: no cover - optional dependency
    cv2 = None


class OpenCVCamera(Camera):
    """Generic camera backed by OpenCV VideoCapture."""

    def __init__(self, name: str, resource: str, metadata: dict[str, Any] | None = None):
        super().__init__(name=name, resource=resource, metadata=metadata or {})
        self._capture: Any | None = None

    def connect(self) -> None:
        if cv2 is None:
            raise RuntimeError("opencv-python is required for camera support")
        self._capture = cv2.VideoCapture(int(self.resource))
        self.connected = True

    def disconnect(self) -> None:
        if self._capture is not None:
            self._capture.release()
        self._capture = None
        self.connected = False

    def identify(self) -> str:
        return f"OpenCV camera {self.resource}"

    def reset(self) -> None:
        return None

    def capture_frame(self) -> Any:
        if self._capture is None:
            raise RuntimeError("Camera is not connected")
        ok, frame = self._capture.read()
        if not ok:
            raise RuntimeError("Failed to capture camera frame")
        return frame

    def save_image(self, path: str) -> None:
        frame = self.capture_frame()
        assert cv2 is not None
        cv2.imwrite(str(Path(path)), frame)
