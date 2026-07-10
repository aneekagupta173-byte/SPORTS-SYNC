class WorkoutSession:
    """Manage the current workout countdown and progression."""

    def __init__(self, activities, voice_manager=None):
        self.activities = activities
        self.voice_manager = voice_manager
        self.current_index = 0
        self.running = False
        self.paused = False
        self.remaining_seconds = self._activity_duration_seconds(self.activities[0]) if activities else 0

    def _activity_duration_seconds(self, activity):
        unit = activity["duration_unit"].lower()
        duration = int(activity["duration"])
        if unit == "seconds":
            return duration
        return duration * 60

    def start(self):
        if not self.activities:
            return
        self.running = True
        self.paused = False

    def pause(self):
        self.running = False
        self.paused = True

    def resume(self):
        if self.paused:
            self.running = True
            self.paused = False

    def skip(self):
        if not self.activities:
            return
        self._advance_to_next()

    def tick(self):
        if not self.running or not self.activities:
            return None
        self.remaining_seconds -= 1
        if self.remaining_seconds <= 0:
            self._advance_to_next()
            return "advanced"
        return "tick"

    def _advance_to_next(self):
        if self.current_index + 1 < len(self.activities):
            self.current_index += 1
            self.remaining_seconds = self._activity_duration_seconds(self.activities[self.current_index])
            self.running = True
            self.paused = False
            if self.voice_manager is not None:
                self._announce_current_activity()
        else:
            self.running = False
            self.paused = False
            self.remaining_seconds = 0
            if self.voice_manager is not None:
                self.voice_manager.speak("Workout complete.")

    def _announce_current_activity(self):
        activity_name = self.activities[self.current_index]["name"]
        if "rest" in activity_name.lower():
            self.voice_manager.speak("Rest.")
        else:
            self.voice_manager.speak(f"{activity_name} starts now.")

    def get_current_activity(self):
        if not self.activities:
            return None
        return self.activities[self.current_index]

    def get_remaining_time(self):
        return self.remaining_seconds

    def is_complete(self):
        return not self.activities or (self.current_index == len(self.activities) - 1 and self.remaining_seconds <= 0)

    def format_time(self, seconds):
        minutes, secs = divmod(max(seconds, 0), 60)
        return f"{minutes:02d}:{secs:02d}"
