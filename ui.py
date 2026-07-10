import tkinter as tk
from tkinter import messagebox, ttk

from database import (
    add_activity,
    create_workout,
    get_history,
    get_workout_activities,
    initialize_database,
    list_workouts,
    save_history,
)
from timer import WorkoutSession
from voice import VoiceManager


class SportSyncApp(tk.Tk):
    """Main Tkinter application for the SportSync training timer."""

    def __init__(self):
        super().__init__()
        self.title("SportSync")
        self.geometry("900x650")
        self.minsize(860, 620)
        self.configure(bg="#0f172a")
        self.theme = "dark"
        self.voice_enabled = True
        self.voice_manager = VoiceManager(enabled=True)
        self.selected_workout_id = None
        self.selected_workout_name = ""
        self.temp_activities = []
        self.session = None
        self.timer_job = None
        initialize_database()
        self._build_styles()
        self._build_header()
        self._build_body()
        self.show_home()

    def _build_styles(self):
        self.style = ttk.Style(self)
        self.style.theme_use("clam")
        self.style.configure("TLabel", background="#0f172a", foreground="#f8fafc")
        self.style.configure("TButton", padding=10)
        self.style.configure("Accent.TButton", padding=12)
        self.style.map("Accent.TButton", background=[("active", "#38bdf8")])

    def _build_header(self):
        self.header = tk.Frame(self, bg="#111827", height=70)
        self.header.pack(fill="x")
        self.header.pack_propagate(False)
        self.title_label = tk.Label(
            self.header,
            text="SportSync",
            font=("Segoe UI", 22, "bold"),
            bg="#111827",
            fg="#f8fafc",
        )
        self.title_label.pack(side="left", padx=24, pady=16)

    def _build_body(self):
        self.body = tk.Frame(self, bg="#0f172a")
        self.body.pack(fill="both", expand=True, padx=24, pady=24)

    def show_home(self):
        self._clear_body()
        title = tk.Label(
            self.body,
            text="Train with focus",
            font=("Segoe UI", 24, "bold"),
            bg="#0f172a",
            fg="#f8fafc",
        )
        title.pack(pady=(20, 12))
        subtitle = tk.Label(
            self.body,
            text="Create, run, and review your workouts in one simple place.",
            font=("Segoe UI", 12),
            bg="#0f172a",
            fg="#94a3b8",
        )
        subtitle.pack(pady=(0, 24))

        buttons = [
            ("Start Workout", self.show_start_workout),
            ("Create Workout", self.show_create_workout),
            ("Workout History", self.show_history),
            ("Settings", self.show_settings),
        ]
        for text, command in buttons:
            button = tk.Button(
                self.body,
                text=text,
                width=24,
                height=2,
                font=("Segoe UI", 13, "bold"),
                bg="#2563eb" if text == "Start Workout" else "#1f2937",
                fg="white",
                relief="flat",
                bd=0,
                command=command,
            )
            button.pack(pady=10)

    def show_create_workout(self):
        self._clear_body()
        back_button = tk.Button(
            self.body,
            text="← Back",
            font=("Segoe UI", 10),
            bg="#111827",
            fg="#f8fafc",
            relief="flat",
            command=self.show_home,
        )
        back_button.pack(anchor="w", pady=(0, 12))

        tk.Label(
            self.body,
            text="Create Workout",
            font=("Segoe UI", 20, "bold"),
            bg="#0f172a",
            fg="#f8fafc",
        ).pack(anchor="w", pady=(0, 12))

        workout_name_frame = tk.Frame(self.body, bg="#0f172a")
        workout_name_frame.pack(fill="x", pady=(0, 10))
        tk.Label(workout_name_frame, text="Workout Name", bg="#0f172a", fg="#f8fafc").pack(anchor="w")
        self.workout_name_entry = tk.Entry(workout_name_frame, width=40, font=("Segoe UI", 12))
        self.workout_name_entry.pack(fill="x", pady=(4, 0))

        activity_frame = tk.Frame(self.body, bg="#0f172a")
        activity_frame.pack(fill="x", pady=(10, 12))
        tk.Label(activity_frame, text="Activity", bg="#0f172a", fg="#f8fafc").grid(row=0, column=0, sticky="w", padx=(0, 12))
        tk.Label(activity_frame, text="Duration", bg="#0f172a", fg="#f8fafc").grid(row=0, column=1, sticky="w", padx=(0, 12))
        tk.Label(activity_frame, text="Unit", bg="#0f172a", fg="#f8fafc").grid(row=0, column=2, sticky="w")
        self.activity_name_entry = tk.Entry(activity_frame, width=24, font=("Segoe UI", 11))
        self.activity_name_entry.grid(row=1, column=0, padx=(0, 8), pady=4)
        self.duration_entry = tk.Entry(activity_frame, width=10, font=("Segoe UI", 11))
        self.duration_entry.grid(row=1, column=1, padx=(0, 8), pady=4)
        self.unit_var = tk.StringVar(value="minutes")
        self.unit_menu = ttk.Combobox(activity_frame, textvariable=self.unit_var, values=["minutes", "seconds"], width=12)
        self.unit_menu.grid(row=1, column=2, pady=4)

        add_button = tk.Button(
            self.body,
            text="Add Activity",
            font=("Segoe UI", 11, "bold"),
            bg="#2563eb",
            fg="white",
            relief="flat",
            bd=0,
            command=self._add_activity,
        )
        add_button.pack(anchor="w", pady=(0, 12))

        self.activities_listbox = tk.Listbox(self.body, height=8, font=("Segoe UI", 11))
        self.activities_listbox.pack(fill="x", pady=(0, 8))

        controls = tk.Frame(self.body, bg="#0f172a")
        controls.pack(fill="x")
        tk.Button(
            controls,
            text="Delete Activity",
            bg="#ef4444",
            fg="white",
            relief="flat",
            bd=0,
            command=self._delete_activity,
        ).pack(side="left", padx=(0, 10))
        tk.Button(
            controls,
            text="Save Workout",
            bg="#22c55e",
            fg="white",
            relief="flat",
            bd=0,
            command=self._save_workout,
        ).pack(side="left")

        self.temp_activities = []

    def _add_activity(self):
        activity_name = self.activity_name_entry.get().strip()
        duration = self.duration_entry.get().strip()
        unit = self.unit_var.get()
        if not activity_name or not duration.isdigit():
            messagebox.showwarning("Missing info", "Please enter a valid activity name and duration.")
            return
        self.temp_activities.append({"name": activity_name, "duration": int(duration), "duration_unit": unit})
        self.activities_listbox.insert(tk.END, f"{activity_name} — {duration} {unit}")
        self.activity_name_entry.delete(0, tk.END)
        self.duration_entry.delete(0, tk.END)
        self.unit_var.set("minutes")

    def _delete_activity(self):
        selected = self.activities_listbox.curselection()
        if not selected:
            return
        index = selected[0]
        self.activities_listbox.delete(index)
        del self.temp_activities[index]

    def _save_workout(self):
        workout_name = self.workout_name_entry.get().strip()
        if not workout_name:
            messagebox.showwarning("Missing name", "Please name your workout.")
            return
        if not self.temp_activities:
            messagebox.showwarning("No activities", "Add at least one activity before saving.")
            return
        workout_id = create_workout(workout_name)
        for activity in self.temp_activities:
            add_activity(workout_id, activity["name"], activity["duration"], activity["duration_unit"])
        messagebox.showinfo("Success", f"Workout '{workout_name}' saved.")
        self.workout_name_entry.delete(0, tk.END)
        self.temp_activities = []
        self.activities_listbox.delete(0, tk.END)
        self.show_create_workout()

    def show_start_workout(self):
        self._clear_body()
        back_button = tk.Button(
            self.body,
            text="← Back",
            font=("Segoe UI", 10),
            bg="#111827",
            fg="#f8fafc",
            relief="flat",
            command=self.show_home,
        )
        back_button.pack(anchor="w", pady=(0, 12))

        tk.Label(
            self.body,
            text="Start Workout",
            font=("Segoe UI", 20, "bold"),
            bg="#0f172a",
            fg="#f8fafc",
        ).pack(anchor="w", pady=(0, 8))

        self.workout_listbox = tk.Listbox(self.body, height=8, font=("Segoe UI", 11))
        self.workout_listbox.pack(fill="x", pady=(8, 8))
        self._populate_workouts()

        self.selected_label = tk.Label(self.body, text="Choose a workout to begin.", bg="#0f172a", fg="#94a3b8", font=("Segoe UI", 12))
        self.selected_label.pack(anchor="w", pady=(8, 6))

        controls = tk.Frame(self.body, bg="#0f172a")
        controls.pack(fill="x", pady=(8, 6))
        tk.Button(
            controls,
            text="Load Workout",
            bg="#2563eb",
            fg="white",
            relief="flat",
            bd=0,
            command=self._load_selected_workout,
        ).pack(side="left", padx=(0, 10))

        self.current_activity_var = tk.StringVar(value="No workout loaded")
        tk.Label(self.body, textvariable=self.current_activity_var, bg="#0f172a", fg="#f8fafc", font=("Segoe UI", 16, "bold")).pack(anchor="w", pady=(12, 4))

        self.status_var = tk.StringVar(value="")
        tk.Label(self.body, textvariable=self.status_var, bg="#0f172a", fg="#38bdf8", font=("Segoe UI", 11)).pack(anchor="w", pady=(0, 6))

        self.timer_var = tk.StringVar(value="00:00")
        tk.Label(self.body, textvariable=self.timer_var, bg="#0f172a", fg="#38bdf8", font=("Segoe UI", 42, "bold")).pack(anchor="w", pady=(0, 14))

        buttons = tk.Frame(self.body, bg="#0f172a")
        buttons.pack(fill="x")
        tk.Button(buttons, text="Start", bg="#22c55e", fg="white", relief="flat", bd=0, width=12, command=self._start_session).pack(side="left", padx=(0, 10))
        tk.Button(buttons, text="Pause", bg="#f59e0b", fg="white", relief="flat", bd=0, width=12, command=self._pause_session).pack(side="left", padx=(0, 10))
        tk.Button(buttons, text="Resume", bg="#8b5cf6", fg="white", relief="flat", bd=0, width=12, command=self._resume_session).pack(side="left", padx=(0, 10))
        tk.Button(buttons, text="Skip", bg="#ef4444", fg="white", relief="flat", bd=0, width=12, command=self._skip_session).pack(side="left")

    def _populate_workouts(self):
        self.workout_listbox.delete(0, tk.END)
        workouts = list_workouts()
        for workout in workouts:
            self.workout_listbox.insert(tk.END, workout["name"])

    def _load_selected_workout(self):
        selection = self.workout_listbox.curselection()
        if not selection:
            messagebox.showwarning("Select workout", "Choose a workout from the list first.")
            return
        workout_name = self.workout_listbox.get(selection[0])
        workouts = list_workouts()
        selected = next((item for item in workouts if item["name"] == workout_name), None)
        if selected is None:
            return
        self.selected_workout_id = selected["id"]
        self.selected_workout_name = selected["name"]
        activities = [
            {"name": row["name"], "duration": row["duration"], "duration_unit": row["duration_unit"]}
            for row in get_workout_activities(self.selected_workout_id)
        ]
        if not activities:
            messagebox.showwarning("Empty workout", "That workout has no activities yet.")
            return
        self.session = WorkoutSession(activities, voice_manager=self.voice_manager)
        self.selected_label.config(text=f"Loaded: {self.selected_workout_name}")
        self._update_timer_display()
        self._announce_current_activity()

    def _start_session(self):
        if self.session is None:
            messagebox.showwarning("No workout", "Load a workout first.")
            return
        if self.session.is_complete():
            self.session = WorkoutSession(self.session.activities, voice_manager=self.voice_manager)
        self.session.start()
        self._tick_loop()

    def _pause_session(self):
        if self.session is not None:
            self.session.pause()
            if self.timer_job is not None:
                self.after_cancel(self.timer_job)
                self.timer_job = None

    def _resume_session(self):
        if self.session is not None:
            self.session.resume()
            self._tick_loop()

    def _skip_session(self):
        if self.session is not None:
            self.session.skip()
            self._update_timer_display()
            if self.session.running:
                self._tick_loop()

    def _tick_loop(self):
        if self.session is None or not self.session.running:
            return
        self.session.tick()
        self._update_timer_display()
        if self.session.is_complete():
            self._finish_session()
            return
        self.timer_job = self.after(1000, self._tick_loop)

    def _update_timer_display(self):
        if self.session is None:
            self.timer_var.set("00:00")
            self.current_activity_var.set("No workout loaded")
            return
        activity = self.session.get_current_activity()
        if activity is None:
            self.current_activity_var.set("Workout complete")
            self.timer_var.set("00:00")
            return
        self.current_activity_var.set(activity["name"])
        self.timer_var.set(self.session.format_time(self.session.get_remaining_time()))

    def _announce_current_activity(self):
        if self.session is not None:
            activity = self.session.get_current_activity()
            if activity is not None:
                name = activity["name"]
                if "rest" in name.lower():
                    message = "Rest."
                else:
                    message = f"{name} starts now."
                self.status_var.set(f"Speaking: {message}")
                self.voice_manager.speak(message)

    def _finish_session(self):
        self.session.running = False
        self.session.paused = False
        self.timer_var.set("00:00")
        self.current_activity_var.set("Workout complete")
        duration_minutes = 0
        if self.selected_workout_name:
            duration_minutes = 0
        save_history(self.selected_workout_name or "Workout", duration_minutes, True)
        messagebox.showinfo("Workout complete", "Great job! Your workout has been recorded.")

    def show_history(self):
        self._clear_body()
        back_button = tk.Button(
            self.body,
            text="← Back",
            font=("Segoe UI", 10),
            bg="#111827",
            fg="#f8fafc",
            relief="flat",
            command=self.show_home,
        )
        back_button.pack(anchor="w", pady=(0, 12))

        tk.Label(
            self.body,
            text="Workout History",
            font=("Segoe UI", 20, "bold"),
            bg="#0f172a",
            fg="#f8fafc",
        ).pack(anchor="w", pady=(0, 12))

        history_list = tk.Listbox(self.body, height=12, font=("Segoe UI", 11))
        history_list.pack(fill="both", expand=True)
        for entry in get_history():
            status = "Completed" if entry["completed"] else "Not Completed"
            history_list.insert(
                tk.END,
                f"{entry['workout_name']} | {entry['date']} | {entry['duration_minutes']} min | {status}",
            )

    def show_settings(self):
        self._clear_body()
        back_button = tk.Button(
            self.body,
            text="← Back",
            font=("Segoe UI", 10),
            bg="#111827",
            fg="#f8fafc",
            relief="flat",
            command=self.show_home,
        )
        back_button.pack(anchor="w", pady=(0, 12))

        tk.Label(
            self.body,
            text="Settings",
            font=("Segoe UI", 20, "bold"),
            bg="#0f172a",
            fg="#f8fafc",
        ).pack(anchor="w", pady=(0, 12))

        voice_frame = tk.Frame(self.body, bg="#0f172a")
        voice_frame.pack(anchor="w", pady=(8, 10))
        self.voice_var = tk.BooleanVar(value=self.voice_enabled)
        tk.Checkbutton(
            voice_frame,
            text="Voice announcements",
            variable=self.voice_var,
            bg="#0f172a",
            fg="#f8fafc",
            selectcolor="#111827",
            command=self._toggle_voice,
        ).pack(anchor="w")

        theme_frame = tk.Frame(self.body, bg="#0f172a")
        theme_frame.pack(anchor="w")
        tk.Label(theme_frame, text="Theme", bg="#0f172a", fg="#f8fafc", font=("Segoe UI", 12, "bold")).pack(anchor="w")
        tk.Button(theme_frame, text="Dark Mode", bg="#1f2937", fg="white", relief="flat", bd=0, command=lambda: self._apply_theme("dark")).pack(anchor="w", pady=(8, 6))
        tk.Button(theme_frame, text="Light Mode", bg="#f8fafc", fg="#111827", relief="flat", bd=0, command=lambda: self._apply_theme("light")).pack(anchor="w")

    def _toggle_voice(self):
        self.voice_enabled = self.voice_var.get()
        self.voice_manager.set_enabled(self.voice_enabled)

    def _apply_theme(self, theme):
        self.theme = theme
        if theme == "dark":
            self.configure(bg="#0f172a")
            self.body.configure(bg="#0f172a")
            self.header.configure(bg="#111827")
            self.title_label.configure(bg="#111827", fg="#f8fafc")
        else:
            self.configure(bg="#f8fafc")
            self.body.configure(bg="#f8fafc")
            self.header.configure(bg="#e2e8f0")
            self.title_label.configure(bg="#e2e8f0", fg="#111827")

    def _clear_body(self):
        for widget in self.body.winfo_children():
            widget.destroy()

    def on_close(self):
        self.voice_manager.shutdown()
        self.destroy()


def run():
    app = SportSyncApp()
    app.protocol("WM_DELETE_WINDOW", app.on_close)
    app.mainloop()
