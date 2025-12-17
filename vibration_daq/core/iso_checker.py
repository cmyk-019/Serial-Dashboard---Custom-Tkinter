class ISOChecker:
    def __init__(self, thresholds=None):
        self.thresholds = thresholds or {
            "A": 0.10,
            "B": 0.20,
            "C": 0.35
        }

    def evaluate(self, rms):
        if rms <= self.thresholds["A"]:
            return "A", "Normal", "#2ecc71"
        elif rms <= self.thresholds["B"]:
            return "B", "Warning", "#f1c40f"
        elif rms <= self.thresholds["C"]:
            return "C", "Alert", "#e67e22"
        else:
            return "D", "Danger", "#e74c3c"
