"""
Tank GUI Calculator
Author: Zachary Thacker
AI assistance: ChatGPT (GPT-5.6 Thinking)

This program places the previously created Tank class into a Tkinter GUI.
The Tank represents an upright right circular cylinder.

Inputs:
    - Height in feet
    - Radius in feet

Outputs:
    - Volume in cubic feet
    - Volume in gallons
    - Water weight in pounds
    - Top surface area
    - Outside curved surface area
    - Total paint area (top + outside; bottom excluded)

Run normally:
    python tank_gui.py

Run with demonstration values:
    python tank_gui.py --demo
"""

# math supplies pi for the cylinder formulas.
import math

# sys lets the program check for the optional --demo command-line argument.
import sys

# tkinter creates the window, labels, entry boxes, and buttons.
import tkinter as tk

# messagebox displays input errors, while ttk provides modern-looking widgets.
from tkinter import messagebox, ttk


class Tank:
    """Represent an upright cylindrical water tank."""

    # These constants are used to convert the calculated volume into gallons
    # and then estimate the weight of the water inside the tank.
    GALLONS_PER_CUBIC_FOOT = 7.48052
    POUNDS_PER_GALLON_WATER = 8.34

    def __init__(self, height: float, radius: float) -> None:
        """
        Initialize a Tank.

        Args:
            height: Tank height in feet.
            radius: Tank radius in feet.

        Raises:
            ValueError: If height or radius is not greater than zero.
        """
        # A real tank cannot have a zero or negative height or radius.
        # Stop object creation immediately when either value is invalid.
        if height <= 0 or radius <= 0:
            raise ValueError("Height and radius must be greater than zero.")

        # Store the measurements as private attributes so they are controlled
        # by the Tank class instead of being changed directly elsewhere.
        self.__height = height
        self.__radius = radius

    def get_height(self) -> float:
        """Return the tank height in feet."""
        return self.__height

    def get_radius(self) -> float:
        """Return the tank radius in feet."""
        return self.__radius

    def volume_cubic_feet(self) -> float:
        """Return the cylindrical tank volume in cubic feet."""

        # Cylinder formula: volume = pi times radius squared times height.
        return math.pi * self.__radius ** 2 * self.__height

    def volume_gallons(self) -> float:
        """Return the tank capacity in U.S. gallons."""

        # First calculate cubic feet, then convert that amount into gallons.
        return self.volume_cubic_feet() * self.GALLONS_PER_CUBIC_FOOT

    def water_weight_pounds(self) -> float:
        """Return the approximate weight of a full tank of water."""

        # Multiply the number of gallons by the weight of one gallon of water.
        return self.volume_gallons() * self.POUNDS_PER_GALLON_WATER

    def top_surface_area(self) -> float:
        """Return the circular top area in square feet."""

        # Circle formula: area = pi times radius squared.
        return math.pi * self.__radius ** 2

    def outside_surface_area(self) -> float:
        """Return the curved outside wall area in square feet."""

        # Curved cylinder wall formula: area = 2 times pi times radius times height.
        return 2 * math.pi * self.__radius * self.__height

    def total_paint_area(self) -> float:
        """
        Return the area to paint in square feet.

        The assignment's paint area includes the top and curved outside wall.
        The bottom is not included.
        """
        # Add the circular top and the curved outside wall.
        # The bottom is intentionally not included.
        return self.top_surface_area() + self.outside_surface_area()


class TankCalculatorGUI:
    """Create and manage the Tkinter interface for Tank calculations."""

    # These values control the initial size and color theme of the program.
    WINDOW_WIDTH = 760
    WINDOW_HEIGHT = 660
    BACKGROUND = "#E8F1F5"
    PANEL = "#FFFFFF"
    ACCENT = "#176B87"
    ACCENT_DARK = "#0F4C5C"
    TEXT = "#17324D"

    def __init__(self, root: tk.Tk) -> None:
        """Configure the window, variables, styles, and widgets."""
        # Save the main Tkinter window and configure its title, size,
        # minimum dimensions, and background color.
        self.root = root
        self.root.title("Tank Calculator GUI")
        self.root.geometry(f"{self.WINDOW_WIDTH}x{self.WINDOW_HEIGHT}")
        self.root.minsize(700, 610)
        self.root.configure(bg=self.BACKGROUND)

        # StringVar objects connect the entry boxes to Python variables.
        # When the user types, these variables receive the entered text.
        self.height_var = tk.StringVar()
        self.radius_var = tk.StringVar()

        # Each result receives its own StringVar. Changing one of these
        # variables automatically updates the matching label on the screen.
        self.output_vars = {
            "volume_ft3": tk.StringVar(value="--"),
            "gallons": tk.StringVar(value="--"),
            "weight": tk.StringVar(value="--"),
            "top_area": tk.StringVar(value="--"),
            "outside_area": tk.StringVar(value="--"),
            "paint_area": tk.StringVar(value="--"),
        }

        # Set the visual theme first, then create and place the widgets.
        self._configure_styles()
        self._build_interface()

    def _configure_styles(self) -> None:
        """Define a consistent color and font theme."""
        # Create a ttk style manager and use the clam theme because it
        # allows the custom colors to display consistently.
        style = ttk.Style()
        style.theme_use("clam")

        style.configure("Page.TFrame", background=self.BACKGROUND)
        style.configure("Card.TFrame", background=self.PANEL)
        style.configure(
            "Title.TLabel",
            background=self.BACKGROUND,
            foreground=self.ACCENT_DARK,
            font=("Segoe UI", 22, "bold"),
        )
        style.configure(
            "Subtitle.TLabel",
            background=self.BACKGROUND,
            foreground=self.TEXT,
            font=("Segoe UI", 10),
        )
        style.configure(
            "Section.TLabel",
            background=self.PANEL,
            foreground=self.ACCENT_DARK,
            font=("Segoe UI", 13, "bold"),
        )
        style.configure(
            "Field.TLabel",
            background=self.PANEL,
            foreground=self.TEXT,
            font=("Segoe UI", 10),
        )
        style.configure(
            "ResultName.TLabel",
            background=self.PANEL,
            foreground=self.TEXT,
            font=("Segoe UI", 10),
        )
        style.configure(
            "ResultValue.TLabel",
            background=self.PANEL,
            foreground=self.ACCENT_DARK,
            font=("Consolas", 10, "bold"),
        )
        style.configure(
            "Accent.TButton",
            background=self.ACCENT,
            foreground="white",
            font=("Segoe UI", 10, "bold"),
            padding=(14, 8),
        )
        style.map("Accent.TButton", background=[("active", self.ACCENT_DARK)])
        style.configure("Secondary.TButton", font=("Segoe UI", 10), padding=(14, 8))

    def _build_interface(self) -> None:
        """Create all visible GUI controls."""
        # The page frame acts as the main container for everything in the window.
        # fill and expand allow it to grow when the user resizes the window.
        page = ttk.Frame(self.root, style="Page.TFrame", padding=24)
        page.pack(fill="both", expand=True)

        ttk.Label(page, text="Cylindrical Water Tank Calculator", style="Title.TLabel").pack()
        ttk.Label(
            page,
            text="Enter the tank dimensions in feet to calculate capacity, water weight, and paint area.",
            style="Subtitle.TLabel",
        ).pack(pady=(4, 18))

        # This white card groups the two input boxes and the action buttons.
        input_card = ttk.Frame(page, style="Card.TFrame", padding=20)
        input_card.pack(fill="x")

        ttk.Label(input_card, text="Tank Dimensions", style="Section.TLabel").grid(
            row=0, column=0, columnspan=3, sticky="w", pady=(0, 14)
        )

        ttk.Label(input_card, text="Height (feet):", style="Field.TLabel").grid(
            row=1, column=0, sticky="w", padx=(0, 10), pady=6
        )
        # The height entry is linked to height_var so calculate() can read it.
        self.height_entry = ttk.Entry(input_card, textvariable=self.height_var, width=24)
        self.height_entry.grid(row=1, column=1, sticky="ew", pady=6)

        ttk.Label(input_card, text="Radius (feet):", style="Field.TLabel").grid(
            row=2, column=0, sticky="w", padx=(0, 10), pady=6
        )
        # The radius entry is linked to radius_var in the same way.
        self.radius_entry = ttk.Entry(input_card, textvariable=self.radius_var, width=24)
        self.radius_entry.grid(row=2, column=1, sticky="ew", pady=6)

        # A smaller frame keeps the Calculate and Clear buttons together.
        button_frame = ttk.Frame(input_card, style="Card.TFrame")
        button_frame.grid(row=1, column=2, rowspan=2, padx=(24, 0))
        ttk.Button(
            button_frame,
            text="Calculate",
            style="Accent.TButton",
            command=self.calculate,
        ).pack(fill="x", pady=(0, 8))
        ttk.Button(
            button_frame,
            text="Clear",
            style="Secondary.TButton",
            command=self.clear,
        ).pack(fill="x")

        # Giving column 1 a weight allows the entry boxes to stretch horizontally.
        input_card.columnconfigure(1, weight=1)

        # This second card contains all calculated output values.
        result_card = ttk.Frame(page, style="Card.TFrame", padding=20)
        result_card.pack(fill="both", expand=True, pady=(18, 0))

        ttk.Label(result_card, text="Calculated Results", style="Section.TLabel").grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 12)
        )

        results = [
            ("Volume:", "volume_ft3", "cubic feet"),
            ("Capacity:", "gallons", "gallons"),
            ("Water weight:", "weight", "pounds"),
            ("Top surface area:", "top_area", "square feet"),
            ("Outside surface area:", "outside_area", "square feet"),
            ("Total paint area:", "paint_area", "square feet"),
        ]

        # Loop through the result descriptions instead of writing six nearly
        # identical groups of labels by hand.
        for row, (label, key, unit) in enumerate(results, start=1):
            ttk.Label(result_card, text=label, style="ResultName.TLabel").grid(
                row=row, column=0, sticky="w", pady=7
            )
            value_frame = ttk.Frame(result_card, style="Card.TFrame")
            value_frame.grid(row=row, column=1, sticky="e", pady=7)
            ttk.Label(
                value_frame,
                textvariable=self.output_vars[key],
                style="ResultValue.TLabel",
            ).pack(side="left")
            ttk.Label(
                value_frame,
                text=f" {unit}",
                style="ResultName.TLabel",
            ).pack(side="left")

        result_card.columnconfigure(1, weight=1)

        formula_text = (
            "Formulas: V = πr²h  |  gallons = ft³ × 7.48052  |  "
            "water weight = gallons × 8.34"
        )
        ttk.Label(
            page,
            text=formula_text,
            style="Subtitle.TLabel",
            anchor="center",
        ).pack(fill="x", pady=(14, 0))

        # Place the cursor in the first box when the app opens.
        self.height_entry.focus_set()

        # Pressing Enter calculates the results, while Escape clears the form.
        self.root.bind("<Return>", lambda _event: self.calculate())
        self.root.bind("<Escape>", lambda _event: self.clear())

    @staticmethod
    def _read_positive_number(raw_value: str, field_name: str) -> float:
        """Convert an entry value to a positive floating-point number."""
        # Attempt to convert the text from the entry box into a decimal number.
        try:
            value = float(raw_value)
        except ValueError as exc:
            raise ValueError(f"{field_name} must be a number.") from exc

        # Reject zero and negative measurements before any calculations occur.
        if value <= 0:
            raise ValueError(f"{field_name} must be greater than zero.")

        # Return the validated number to calculate().
        return value

    def calculate(self) -> None:
        """Validate entries, create a Tank, and display every result."""
        # Read and validate both measurements. If they are valid,
        # use them to create one Tank object.
        try:
            height = self._read_positive_number(self.height_var.get().strip(), "Height")
            radius = self._read_positive_number(self.radius_var.get().strip(), "Radius")
            tank = Tank(height, radius)
        except ValueError as error:
            # Show the user exactly what is wrong and stop the calculation.
            messagebox.showerror("Invalid Input", str(error), parent=self.root)
            return

        # Run each Tank method and place the formatted result into its label.
        # The comma adds thousands separators and .2f displays two decimals.
        self.output_vars["volume_ft3"].set(f"{tank.volume_cubic_feet():,.2f}")
        self.output_vars["gallons"].set(f"{tank.volume_gallons():,.2f}")
        self.output_vars["weight"].set(f"{tank.water_weight_pounds():,.2f}")
        self.output_vars["top_area"].set(f"{tank.top_surface_area():,.2f}")
        self.output_vars["outside_area"].set(f"{tank.outside_surface_area():,.2f}")
        self.output_vars["paint_area"].set(f"{tank.total_paint_area():,.2f}")

    def clear(self) -> None:
        """Clear inputs and reset all displayed outputs."""
        # Remove the two user-entered measurements.
        self.height_var.set("")
        self.radius_var.set("")

        # Reset every output label to its original placeholder.
        for variable in self.output_vars.values():
            variable.set("--")
        self.height_entry.focus_set()

    def load_demo_values(self) -> None:
        """Populate test values and run a calculation for demonstrations."""
        # These sample values make it easy to open a completed demonstration.
        self.height_var.set("10")
        self.radius_var.set("4")
        self.calculate()


def main() -> None:
    """Start the Tkinter event loop."""
    # Create the main Tkinter window and pass it into the GUI class.
    root = tk.Tk()
    app = TankCalculatorGUI(root)

    # When the file is started with --demo, automatically enter sample values
    # shortly after the window appears.
    if "--demo" in sys.argv:
        root.after(400, app.load_demo_values)

    # Keep the application open and listen for clicks and keyboard input.
    root.mainloop()


if __name__ == "__main__":
    main()
