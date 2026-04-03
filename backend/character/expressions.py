EMOTION_TO_EXPRESSION = {
    "neutral": {"mouth_form": 0.0, "eye_open": 1.0, "brow_y": 0.0},
    "happy": {"mouth_form": 1.0, "eye_open": 0.7, "brow_y": 0.2},
    "sad": {"mouth_form": -0.5, "eye_open": 0.6, "brow_y": -0.3},
    "angry": {"mouth_form": -0.3, "eye_open": 1.2, "brow_y": -0.5},
    "surprised": {"mouth_form": 0.8, "eye_open": 1.5, "brow_y": 0.5},
    "thinking": {"mouth_form": 0.1, "eye_open": 0.8, "brow_y": 0.3},
    "excited": {"mouth_form": 1.0, "eye_open": 1.3, "brow_y": 0.4},
    "shy": {"mouth_form": 0.3, "eye_open": 0.5, "brow_y": 0.1},
}


class ExpressionMapper:
    def map_emotion(self, emotion: str) -> dict:
        return EMOTION_TO_EXPRESSION.get(emotion, EMOTION_TO_EXPRESSION["neutral"])
