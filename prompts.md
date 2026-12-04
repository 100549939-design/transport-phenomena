# AI Prompts – Rising Bubble Velocity Tracker

## 1. Initial prompt: Development of the Python program

I need a simple Python program to analyse videos of rising bubbles in different liquids for a Transport Phenomena project.

The program must work with MP4 videos and allow the user to measure the position of a rising bubble over time, calculate its velocity and estimate its terminal velocity.

The same program must be usable for all the experimental videos (oil, water and glycerol), without requiring a separate program for each liquid.

### Main requirements

**1. Video loading and navigation**
- Allow the user to open an MP4 video.
- Display the video frame by frame.
- Allow the user to move forwards and backwards through the video.
- Include play and pause functionality.
- Allow the user to move through the video using selectable frame steps.
- Allow the user to go to a specific time or frame.

**2. Distance calibration**

The program must allow the user to calibrate the video using two points selected on the image.

The user will:
- Select two points whose real distance is known.
- Enter the real distance in centimetres.
- Let the program calculate the pixel-to-centimetre conversion factor.

The program should validate the calibration and prevent invalid selections, such as selecting the same point twice.

**3. Bubble tracking**

The user must be able to manually select the centre of the bubble in different video frames.

For each measurement, the program must record:
- Frame number.
- Time in seconds.
- Vertical position in pixels.
- Vertical position in centimetres.

The program must:
- Display visible markers showing the selected bubble centres.
- Prevent duplicate measurements in the same frame.
- Allow the user to edit or delete measurements.
- Allow the user to clear measurements when necessary.

**4. Position and velocity calculations**

Calculate the bubble's vertical position and velocity over time.

Use an upward-positive coordinate convention, so that the bubble's position increases as it moves upwards.

Calculate:
- Position as a function of time.
- Instantaneous velocity using finite differences.
- Average velocity over the measured trajectory.
- Smoothed velocity to help identify the terminal-velocity region.

Provide velocity in both cm/s and m/s.

Keep the raw velocity measurements available so that smoothing does not replace the original data.

**5. Terminal velocity**

Allow the user to select a time interval in which the bubble appears to have reached terminal velocity.

Calculate:
- Mean velocity in the selected interval.
- Standard deviation.
- Number of measurements used.

The program may also suggest a possible terminal-velocity interval based on low velocity variation, but the user must be able to inspect and confirm the interval.

**6. Bubble size**

Allow the user to measure the bubble diameter using two points selected on the video image.

Calculate and display:
- Diameter in pixels.
- Diameter in centimetres.
- Radius in centimetres and metres.

**7. Graphs**

Generate the following graphs:
- Position versus time.
- Velocity versus time in cm/s.
- Velocity versus time in m/s.

The graphs should clearly show the measurements and, where applicable, the selected terminal-velocity interval.

**8. Exporting results**

Allow the user to export the results for each experiment.

The exported files should include:
- A CSV file containing the measurements.
- A position-versus-time graph.
- A velocity-versus-time graph in cm/s.
- A velocity-versus-time graph in m/s.
- A summary text file containing the main calculated results.

**9. Technical requirements**

Use Python and appropriate libraries, including:
- OpenCV for video processing.
- NumPy for numerical calculations.
- Pandas for measurement data.
- Matplotlib for graphs.
- Tkinter for the graphical interface.

The program should be straightforward to use and should not require programming knowledge from the person operating it.

Include appropriate error messages and checks.

As a basic calculation check, a displacement of 4 cm over 2 seconds must produce a velocity of 2 cm/s, equivalent to 0.02 m/s.

---

## 2. AI review: Suggested improvements

After reviewing the initial program requirements and implementation, the following improvements were identified to make the program more reliable and easier to use.

### Video navigation
- Add play and pause controls.
- Allow the user to choose the number of frames to move forwards or backwards.
- Include navigation to a specific time.

### Calibration
- Validate the two selected calibration points.
- Prevent the user from selecting identical points.
- Check that the entered real-world distance is positive and valid.
- Display useful error messages when calibration cannot be completed.

### Bubble tracking
- Display visible markers at the selected bubble centres.
- Prevent duplicate measurements in the same frame.
- Make it easier to edit and delete incorrect measurements.
- Keep the measurements organised by frame and time.

### Coordinate convention
- Clearly define the position reference.
- Use an upward-positive coordinate system.
- Ensure that the calculated velocity is positive when the bubble rises.

### Velocity calculations
- Preserve the original, unsmoothed velocity values.
- Provide smoothed values separately.
- Make the calculations and units clear.
- Avoid allowing smoothing to hide the original experimental measurements.

### Terminal velocity
- Allow manual selection of the terminal-velocity interval.
- Provide an optional automatic suggestion based on low velocity variation.
- Require the user to inspect and confirm the suggested interval.
- Highlight the selected interval on the velocity graphs.
- Display the mean, standard deviation and number of measurements used.

### Scientific checks and exports
- Include basic checks to detect invalid or incomplete measurements.
- Check that the calibration and velocity calculations use consistent units.
- Export the measurements and calculated results.
- Save graphs and a summary file for each experiment.

---

## 3. Follow-up prompt: Implementing the improvements

Improve the existing Rising Bubble Tracker program by implementing the improvements identified in the AI review.

Keep the program as a single application that can be used with all experimental videos, including oil, water and glycerol.

Do not remove the existing main functionality or change the overall purpose of the program.

Implement:
1. Improved video navigation, including play/pause, selectable frame steps and navigation to a specific time.
2. Calibration validation and appropriate error messages.
3. Visible markers for selected bubble centres.
4. Prevention of duplicate measurements in the same frame.
5. The upward-positive coordinate convention.
6. Separate raw and smoothed velocity values.
7. Manual terminal-velocity interval selection and an optional automatic suggestion.
8. Visual highlighting of the selected terminal-velocity interval on the graphs.
9. Scientific sanity checks for calibration and velocity calculations.
10. Complete CSV, graph and summary exports.

Keep the interface simple and suitable for a student laboratory project.

Make sure the program retains the required outputs so that the experimental results can be used in the final report.

---

## 4. Final implementation summary

The improved Rising Bubble Tracker was implemented as a single Python program.

It includes:
- MP4 video loading and navigation.
- Play and pause controls.
- Selectable frame steps and navigation to a specific time.
- Manual distance calibration with validation.
- Manual bubble-centre tracking with visible markers.
- Measurement editing and deletion.
- Position and velocity calculations.
- Raw and smoothed velocity values.
- Manual terminal-velocity interval selection.
- An optional terminal-velocity interval suggestion.
- Graphs with the selected terminal-velocity interval highlighted.
- Bubble diameter and radius measurements.
- Scientific sanity checks.
- CSV, PNG and text-summary exports.

The program was run successfully, and the user confirmed that it runs nicely.

The same application can be used to analyse the experimental videos for oil, water and glycerol.

## 5. Software and libraries

The program was developed in Python using:

- OpenCV
- NumPy
- Pandas
- Matplotlib
- Tkinter

The main program is provided separately as `bubble_tracker.py`, together with its dependency list in `requirements.txt`.