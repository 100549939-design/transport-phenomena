
import os
import cv2
import numpy as np
import pandas as pd
import tkinter as tk

from tkinter import filedialog, messagebox, simpledialog, ttk
from PIL import Image, ImageTk
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


class BubbleTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("Rising Bubble Tracker")
        self.root.geometry("1250x800")

        self.cap = None
        self.video_path = None
        self.fps = 30
        self.total_frames = 0
        self.frame_index = 0

        self.scale = None
        self.calibration_points = []
        self.diameter_points = []
        self.measurements = []

        self.mode = "track"
        self.last_image = None
        self.results = None

        self.build_interface()

    def build_interface(self):
        toolbar = ttk.Frame(self.root, padding=5)
        toolbar.pack(fill="x")

        ttk.Button(toolbar, text="Open MP4",
                   command=self.open_video).pack(side="left", padx=3)

        ttk.Button(toolbar, text="Previous frame",
                   command=self.previous_frame).pack(side="left", padx=3)

        ttk.Button(toolbar, text="Next frame",
                   command=self.next_frame).pack(side="left", padx=3)

        ttk.Button(toolbar, text="Go to frame",
                   command=self.go_to_frame).pack(side="left", padx=3)

        ttk.Button(toolbar, text="Calibrate",
                   command=self.start_calibration).pack(side="left", padx=3)

        ttk.Button(toolbar, text="Track bubble",
                   command=self.start_tracking).pack(side="left", padx=3)

        ttk.Button(toolbar, text="Measure diameter",
                   command=self.start_diameter).pack(side="left", padx=3)

        ttk.Button(toolbar, text="Calculate",
                   command=self.calculate).pack(side="left", padx=3)

        ttk.Button(toolbar, text="Export results",
                   command=self.export_results).pack(side="left", padx=3)

        self.status = ttk.Label(self.root, text="Open an MP4 video to begin.")
        self.status.pack(fill="x", padx=10, pady=5)

        main = ttk.PanedWindow(self.root, orient="horizontal")
        main.pack(fill="both", expand=True, padx=8, pady=5)

        left = ttk.Frame(main)
        right = ttk.Frame(main)
        main.add(left, weight=3)
        main.add(right, weight=2)

        self.video_label = ttk.Label(left, text="Video will appear here")
        self.video_label.pack(fill="both", expand=True)
        self.video_label.bind("<Button-1>", self.image_click)

        ttk.Label(right, text="Measurements",
                  font=("Arial", 12, "bold")).pack(pady=5)

        columns = ("frame", "time", "x", "y", "position")
        self.table = ttk.Treeview(
            right, columns=columns, show="headings", height=20
        )

        headings = {
            "frame": "Frame",
            "time": "Time (s)",
            "x": "X (px)",
            "y": "Y (px)",
            "position": "Position (cm)"
        }

        for col, heading in headings.items():
            self.table.heading(col, text=heading)
            self.table.column(col, width=95, anchor="center")

        self.table.pack(fill="both", expand=True, padx=5)

        buttons = ttk.Frame(right)
        buttons.pack(fill="x", pady=5)

        ttk.Button(buttons, text="Edit selected",
                   command=self.edit_measurement).pack(side="left", padx=3)

        ttk.Button(buttons, text="Delete selected",
                   command=self.delete_measurement).pack(side="left", padx=3)

        ttk.Button(buttons, text="Clear all",
                   command=self.clear_measurements).pack(side="left", padx=3)

        terminal = ttk.LabelFrame(
            self.root, text="Terminal velocity interval (seconds)", padding=5
        )
        terminal.pack(fill="x", padx=10, pady=5)

        ttk.Label(terminal, text="Start:").pack(side="left")
        self.start_entry = ttk.Entry(terminal, width=10)
        self.start_entry.pack(side="left", padx=5)

        ttk.Label(terminal, text="End:").pack(side="left")
        self.end_entry = ttk.Entry(terminal, width=10)
        self.end_entry.pack(side="left", padx=5)

        self.result_label = ttk.Label(
            self.root, text="Results will appear here.", padding=8
        )
        self.result_label.pack(fill="x")

    def open_video(self):
        path = filedialog.askopenfilename(
            title="Select a video",
            filetypes=[("MP4 videos", "*.mp4"), ("All files", "*.*")]
        )
        if not path:
            return

        if self.cap:
            self.cap.release()

        self.cap = cv2.VideoCapture(path)

        if not self.cap.isOpened():
            messagebox.showerror("Error", "Could not open this video.")
            self.cap = None
            return

        self.video_path = path
        self.fps = self.cap.get(cv2.CAP_PROP_FPS)
        self.total_frames = int(
            self.cap.get(cv2.CAP_PROP_FRAME_COUNT)
        )

        if not self.fps or self.fps <= 0:
            self.fps = 30

        self.frame_index = 0
        self.scale = None
        self.calibration_points = []
        self.diameter_points = []
        self.measurements = []
        self.results = None

        self.refresh_table()
        self.show_frame()

        self.status.config(
            text=f"{os.path.basename(path)} | "
                 f"{self.fps:.2f} fps | {self.total_frames} frames"
        )

    def show_frame(self):
        if not self.cap:
            return

        self.cap.set(cv2.CAP_PROP_POS_FRAMES, self.frame_index)
        success, frame = self.cap.read()

        if not success:
            return

        self.current_frame = frame.copy()

        height, width = frame.shape[:2]
        max_width = 760
        max_height = 590

        factor = min(max_width / width, max_height / height, 1)
        new_width = int(width * factor)
        new_height = int(height * factor)

        display = cv2.resize(frame, (new_width, new_height))
        display = cv2.cvtColor(display, cv2.COLOR_BGR2RGB)

        image = Image.fromarray(display)
        self.last_image = ImageTk.PhotoImage(image)

        self.video_label.config(image=self.last_image, text="")
        self.display_factor = factor

        time_value = self.frame_index / self.fps
        self.status.config(
            text=f"{os.path.basename(self.video_path)} | "
                 f"Frame {self.frame_index}/{self.total_frames - 1} | "
                 f"Time: {time_value:.3f} s | Mode: {self.mode}"
        )

    def previous_frame(self):
        if self.cap:
            self.frame_index = max(0, self.frame_index - 1)
            self.show_frame()

    def next_frame(self):
        if self.cap:
            self.frame_index = min(
                self.total_frames - 1, self.frame_index + 1
            )
            self.show_frame()

    def go_to_frame(self):
        if not self.cap:
            return

        number = simpledialog.askinteger(
            "Go to frame",
            f"Enter frame number (0 to {self.total_frames - 1}):",
            minvalue=0,
            maxvalue=self.total_frames - 1
        )

        if number is not None:
            self.frame_index = number
            self.show_frame()

    def start_calibration(self):
        if not self.cap:
            messagebox.showwarning("Video", "Open a video first.")
            return

        self.mode = "calibration"
        self.calibration_points = []
        self.show_frame()
        messagebox.showinfo(
            "Calibration",
            "Click two points corresponding to a known distance."
        )

    def start_tracking(self):
        if not self.cap:
            messagebox.showwarning("Video", "Open a video first.")
            return

        if self.scale is None:
            messagebox.showwarning(
                "Calibration", "Calibrate the video first."
            )
            return

        self.mode = "track"
        self.show_frame()

    def start_diameter(self):
        if not self.cap:
            messagebox.showwarning("Video", "Open a video first.")
            return

        if self.scale is None:
            messagebox.showwarning(
                "Calibration", "Calibrate the video first."
            )
            return

        self.mode = "diameter"
        self.diameter_points = []
        self.show_frame()
        messagebox.showinfo(
            "Bubble diameter",
            "Click two points across the bubble."
        )

    def image_click(self, event):
        if not self.cap or self.last_image is None:
            return

        x = int(event.x / self.display_factor)
        y = int(event.y / self.display_factor)

        height, width = self.current_frame.shape[:2]
        if x < 0 or y < 0 or x >= width or y >= height:
            return

        if self.mode == "calibration":
            self.calibration_points.append((x, y))

            if len(self.calibration_points) == 2:
                p1, p2 = self.calibration_points
                pixel_distance = np.hypot(
                    p2[0] - p1[0], p2[1] - p1[1]
                )

                known_cm = simpledialog.askfloat(
                    "Known distance",
                    "Enter the real distance in centimetres:",
                    minvalue=0.000001
                )

                if known_cm:
                    self.scale = known_cm / pixel_distance
                    messagebox.showinfo(
                        "Calibration complete",
                        f"Scale = {self.scale:.8f} cm/pixel"
                    )
                    self.mode = "track"
                else:
                    self.calibration_points = []
                self.show_frame()

        elif self.mode == "track":
            time_value = self.frame_index / self.fps

            self.measurements.append({
                "frame": self.frame_index,
                "time": time_value,
                "x_px": x,
                "y_px": y
            })

            self.measurements.sort(key=lambda item: item["time"])
            self.refresh_table()

        elif self.mode == "diameter":
            self.diameter_points.append((x, y))

            if len(self.diameter_points) == 2:
                p1, p2 = self.diameter_points
                diameter_px = np.hypot(
                    p2[0] - p1[0], p2[1] - p1[1]
                )
                diameter_cm = diameter_px * self.scale
                self.radius_cm = diameter_cm / 2

                messagebox.showinfo(
                    "Bubble radius",
                    f"Diameter: {diameter_cm:.6f} cm\n"
                    f"Radius: {self.radius_cm:.6f} cm\n"
                    f"Radius: {self.radius_cm / 100:.8f} m"
                )

                self.mode = "track"
                self.show_frame()

    def refresh_table(self):
        for item in self.table.get_children():
            self.table.delete(item)

        if not self.measurements:
            return

        first_y = self.measurements[0]["y_px"]

        for i, measurement in enumerate(self.measurements):
            position = (
                first_y - measurement["y_px"]
            ) * (self.scale if self.scale else 1)

            self.table.insert(
                "", "end", iid=str(i),
                values=(
                    measurement["frame"],
                    f"{measurement['time']:.4f}",
                    measurement["x_px"],
                    measurement["y_px"],
                    f"{position:.4f}" if self.scale else "Not calibrated"
                )
            )

    def edit_measurement(self):
        selected = self.table.selection()
        if not selected:
            return

        index = int(selected[0])
        measurement = self.measurements[index]

        frame = simpledialog.askinteger(
            "Edit measurement",
            "Frame number:",
            initialvalue=measurement["frame"],
            minvalue=0,
            maxvalue=self.total_frames - 1
        )
        if frame is None:
            return

        x = simpledialog.askinteger(
            "Edit measurement", "X coordinate (pixels):",
            initialvalue=measurement["x_px"], minvalue=0
        )
        if x is None:
            return

        y = simpledialog.askinteger(
            "Edit measurement", "Y coordinate (pixels):",
            initialvalue=measurement["y_px"], minvalue=0
        )
        if y is None:
            return

        self.measurements[index] = {
            "frame": frame,
            "time": frame / self.fps,
            "x_px": x,
            "y_px": y
        }

        self.measurements.sort(key=lambda item: item["time"])
        self.refresh_table()

    def delete_measurement(self):
        selected = self.table.selection()
        if not selected:
            return

        index = int(selected[0])
        del self.measurements[index]
        self.refresh_table()

    def clear_measurements(self):
        if messagebox.askyesno(
            "Clear measurements", "Delete all measurements?"
        ):
            self.measurements = []
            self.results = None
            self.refresh_table()

    def calculate(self):
        if self.scale is None:
            messagebox.showwarning("Calibration", "Calibrate first.")
            return

        if len(self.measurements) < 2:
            messagebox.showwarning(
                "Measurements", "At least two measurements are needed."
            )
            return

        data = pd.DataFrame(self.measurements)
        data = data.sort_values("time").reset_index(drop=True)

        if data["time"].duplicated().any():
            messagebox.showerror(
                "Timing error",
                "There are duplicate timestamps. Use different frames."
            )
            return

        first_y = data.loc[0, "y_px"]
        data["position_cm"] = (
            first_y - data["y_px"]
        ) * self.scale

        dt = data["time"].diff()
        dp = data["position_cm"].diff()

        data["velocity_cm_s"] = dp / dt
        data["smoothed_velocity_cm_s"] = (
            data["velocity_cm_s"].rolling(
                window=3, center=True, min_periods=1
            ).mean()
        )

        data["velocity_m_s"] = data["velocity_cm_s"] / 100
        data["smoothed_velocity_m_s"] = (
            data["smoothed_velocity_cm_s"] / 100
        )

        total_time = data["time"].iloc[-1] - data["time"].iloc[0]
        total_distance = (
            data["position_cm"].iloc[-1]
            - data["position_cm"].iloc[0]
        )

        average_velocity = total_distance / total_time

        valid_velocities = data.dropna(subset=["velocity_cm_s"])
        if valid_velocities.empty:
            messagebox.showerror("Error", "Could not calculate velocity.")
            return

        start_text = self.start_entry.get().strip()
        end_text = self.end_entry.get().strip()

        try:
            start_time = (
                float(start_text) if start_text
                else valid_velocities["time"].min()
            )
            end_time = (
                float(end_text) if end_text
                else valid_velocities["time"].max()
            )
        except ValueError:
            messagebox.showerror(
                "Interval", "Enter valid start and end times."
            )
            return

        interval = valid_velocities[
            (valid_velocities["time"] >= start_time) &
            (valid_velocities["time"] <= end_time)
        ]

        if interval.empty:
            messagebox.showerror(
                "Interval",
                "No measured velocity points fall inside that interval."
            )
            return

        terminal_velocity = interval["velocity_cm_s"].mean()
        standard_deviation = interval["velocity_cm_s"].std(ddof=0)

        self.results = {
            "data": data,
            "average_velocity": average_velocity,
            "terminal_velocity": terminal_velocity,
            "standard_deviation": standard_deviation,
            "start_time": start_time,
            "end_time": end_time
        }

        radius_cm = getattr(self, "radius_cm", None)
        radius_text = (
            f"{radius_cm:.6f} cm ({radius_cm / 100:.8f} m)"
            if radius_cm is not None else "Not measured"
        )

        self.result_label.config(
            text=(
                f"Average velocity: {average_velocity:.4f} cm/s "
                f"({average_velocity / 100:.6f} m/s) | "
                f"Terminal velocity: {terminal_velocity:.4f} cm/s "
                f"({terminal_velocity / 100:.6f} m/s) | "
                f"SD: {standard_deviation:.4f} cm/s | "
                f"Radius: {radius_text}"
            )
        )

        self.show_graphs()

    def create_graphs(self):
        if not self.results:
            return None

        data = self.results["data"]

        figures = []

        fig1 = Figure(figsize=(7, 4), dpi=100)
        ax1 = fig1.add_subplot(111)
        ax1.plot(
            data["time"], data["position_cm"],
            marker="o", label="Bubble position"
        )
        ax1.set_title("Bubble vertical position versus time")
        ax1.set_xlabel("Time (s)")
        ax1.set_ylabel("Vertical position (cm)")
        ax1.grid(True)
        ax1.legend()
        fig1.tight_layout()
        figures.append(fig1)

        fig2 = Figure(figsize=(7, 4), dpi=100)
        ax2 = fig2.add_subplot(111)
        ax2.plot(
            data["time"], data["velocity_cm_s"],
            marker="o", label="Original velocity"
        )
        ax2.plot(
            data["time"], data["smoothed_velocity_cm_s"],
            label="Smoothed velocity"
        )
        ax2.set_title("Bubble velocity versus time")
        ax2.set_xlabel("Time (s)")
        ax2.set_ylabel("Velocity (cm/s)")
        ax2.grid(True)
        ax2.legend()
        fig2.tight_layout()
        figures.append(fig2)

        fig3 = Figure(figsize=(7, 4), dpi=100)
        ax3 = fig3.add_subplot(111)
        ax3.plot(
            data["time"], data["velocity_m_s"],
            marker="o", label="Original velocity"
        )
        ax3.plot(
            data["time"], data["smoothed_velocity_m_s"],
            label="Smoothed velocity"
        )
        ax3.set_title("Bubble velocity versus time")
        ax3.set_xlabel("Time (s)")
        ax3.set_ylabel("Velocity (m/s)")
        ax3.grid(True)
        ax3.legend()
        fig3.tight_layout()
        figures.append(fig3)

        return figures

    def show_graphs(self):
        figures = self.create_graphs()
        if not figures:
            return

        window = tk.Toplevel(self.root)
        window.title("Bubble analysis graphs")
        notebook = ttk.Notebook(window)
        notebook.pack(fill="both", expand=True)

        for i, figure in enumerate(figures):
            tab = ttk.Frame(notebook)
            notebook.add(tab, text=f"Graph {i + 1}")
            canvas = FigureCanvasTkAgg(figure, master=tab)
            canvas.draw()
            canvas.get_tk_widget().pack(fill="both", expand=True)

    def export_results(self):
        if not self.results:
            messagebox.showwarning(
                "Calculate first",
                "Press Calculate before exporting results."
            )
            return

        folder = filedialog.askdirectory(
            title="Select a folder for the exported results"
        )
        if not folder:
            return

        data = self.results["data"]

        output = data.rename(columns={
            "time": "time_s",
            "x_px": "x_pixels",
            "y_px": "y_pixels"
        })

        output.to_csv(
            os.path.join(folder, "bubble_measurements.csv"),
            index=False
        )

        figures = self.create_graphs()
        filenames = [
            "position_time.png",
            "velocity_time_cm_s.png",
            "velocity_time_m_s.png"
        ]

        for figure, filename in zip(figures, filenames):
            figure.savefig(
                os.path.join(folder, filename), dpi=300
            )

        radius_cm = getattr(self, "radius_cm", None)

        summary_path = os.path.join(folder, "summary.txt")
        with open(summary_path, "w", encoding="utf-8") as file:
            file.write("Rising bubble analysis summary\n")
            file.write("--------------------------------\n")
            file.write(f"Video: {self.video_path}\n")
            file.write(f"Calibration scale: {self.scale:.8f} cm/pixel\n")
            file.write(
                f"Trajectory average velocity: "
                f"{self.results['average_velocity']:.6f} cm/s "
                f"({self.results['average_velocity'] / 100:.6f} m/s)\n"
            )
            file.write(
                f"Terminal velocity: "
                f"{self.results['terminal_velocity']:.6f} cm/s "
                f"({self.results['terminal_velocity'] / 100:.6f} m/s)\n"
            )
            file.write(
                f"Terminal velocity standard deviation: "
                f"{self.results['standard_deviation']:.6f} cm/s\n"
            )
            file.write(
                f"Terminal interval: {self.results['start_time']:.3f} "
                f"to {self.results['end_time']:.3f} s\n"
            )

            if radius_cm is not None:
                file.write(
                    f"Bubble radius: {radius_cm:.6f} cm "
                    f"({radius_cm / 100:.8f} m)\n"
                )
            else:
                file.write("Bubble radius: Not measured\n")

            file.write(f"Measurements: {len(data)}\n")
            file.write("Positive velocity denotes upward motion.\n")

        messagebox.showinfo(
            "Export complete",
            f"Results saved successfully in:\n{folder}"
        )

    def close(self):
        if self.cap:
            self.cap.release()
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = BubbleTracker(root)
    root.protocol("WM_DELETE_WINDOW", app.close)
    root.mainloop()
