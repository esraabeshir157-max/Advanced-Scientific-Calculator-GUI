#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Casio fx-991ES PLUS - Calculator Interface Module
Handles all GUI components, button layouts, and mode dialogs.
"""

import customtkinter as ctk
import math
from logic import CalculatorLogic


# ============================================================
# DIALOG WINDOWS
# ============================================================

class ModeDialog(ctk.CTkToplevel):
    """
    MODE setup dialog for selecting calculator modes and settings.
    Allows switching between COMP, STAT, TABLE, EQN, BASE, MATRIX, VECTOR, CMPLX.
    """

    def __init__(self, parent, logic, app_ref):
        super().__init__(parent)
        self.logic = logic
        self.app_ref = app_ref

        # Window configuration
        self.title("MODE Setup")
        self.geometry("420x550")
        self.configure(fg_color="#1a1a1a")
        self.resizable(False, False)

        # Initialize StringVar variables BEFORE creating UI
        self.mode_var = ctk.StringVar(value=self.logic.mode)
        self.angle_var = ctk.StringVar(value=self.logic.angle_mode)

        self._create_ui()
        self.grab_set()

    def _create_ui(self):
        """Create the MODE dialog user interface."""
        # Title label
        title = ctk.CTkLabel(
            self,
            text="MODE SETUP",
            font=("Arial", 22, "bold"),
            text_color="#FFD700"
        )
        title.pack(pady=15)

        # --- Main Modes Section ---
        modes_frame = ctk.CTkFrame(self, fg_color="transparent")
        modes_frame.pack(pady=10, padx=25, fill="x")

        ctk.CTkLabel(
            modes_frame,
            text="Main Mode:",
            font=("Arial", 14, "bold"),
            text_color="#87CEEB"
        ).pack(anchor="w")

        # Mode buttons with descriptions
        modes = [
            ("COMP", "Computation", "Basic calculations and scientific functions"),
            ("STAT", "Statistics", "Statistical analysis and regression"),
            ("TABLE", "Table", "Generate function value tables"),
            ("EQN", "Equation", "Solve equations and systems"),
            ("BASE", "Base-N", "Binary, Octal, Hexadecimal conversions"),
            ("MATRIX", "Matrix", "Matrix operations and determinants"),
            ("VECTOR", "Vector", "Vector calculations"),
            ("CMPLX", "Complex", "Complex number arithmetic")
        ]

        for mode, name, desc in modes:
            btn_frame = ctk.CTkFrame(modes_frame, fg_color="transparent")
            btn_frame.pack(pady=2, fill="x")

            btn = ctk.CTkButton(
                btn_frame,
                text=f"{mode}",
                width=80,
                fg_color="#3d3d3d",
                hover_color="#4d4d4d",
                font=("Arial", 12, "bold"),
                command=lambda m=mode: self._set_mode(m)
            )
            btn.pack(side="left", padx=5)

            ctk.CTkLabel(
                btn_frame,
                text=f"{name} - {desc}",
                font=("Arial", 10),
                text_color="#aaaaaa"
            ).pack(side="left", padx=5)

        # --- Angle Unit Section ---
        angle_frame = ctk.CTkFrame(self, fg_color="transparent")
        angle_frame.pack(pady=10, padx=25, fill="x")

        ctk.CTkLabel(
            angle_frame,
            text="Angle Unit:",
            font=("Arial", 14, "bold"),
            text_color="#87CEEB"
        ).pack(anchor="w")

        angle_btn_frame = ctk.CTkFrame(angle_frame, fg_color="transparent")
        angle_btn_frame.pack(pady=5)

        for angle in ["DEG", "RAD", "GRA"]:
            btn = ctk.CTkButton(
                angle_btn_frame,
                text=angle,
                width=90,
                fg_color="#3d3d3d",
                hover_color="#4d4d4d",
                font=("Arial", 12, "bold"),
                command=lambda a=angle: self._set_angle(a)
            )
            btn.pack(side="left", padx=5)

        # --- Display Format Section ---
        disp_frame = ctk.CTkFrame(self, fg_color="transparent")
        disp_frame.pack(pady=10, padx=25, fill="x")

        ctk.CTkLabel(
            disp_frame,
            text="Display Format:",
            font=("Arial", 14, "bold"),
            text_color="#87CEEB"
        ).pack(anchor="w")

        disp_btn_frame = ctk.CTkFrame(disp_frame, fg_color="transparent")
        disp_btn_frame.pack(pady=5)

        for disp in ["NORM", "FIX", "SCI", "ENG"]:
            btn = ctk.CTkButton(
                disp_btn_frame,
                text=disp,
                width=80,
                fg_color="#3d3d3d",
                hover_color="#4d4d4d",
                font=("Arial", 12, "bold"),
                command=lambda d=disp: self._set_display(d)
            )
            btn.pack(side="left", padx=5)

        # Current settings display
        self.settings_label = ctk.CTkLabel(
            self,
            text=f"Current: {self.logic.mode} | {self.logic.angle_mode} | {self.logic.display_mode}",
            font=("Consolas", 12),
            text_color="#00ff00"
        )
        self.settings_label.pack(pady=10)

        # Close button
        close_btn = ctk.CTkButton(
            self,
            text="CLOSE",
            fg_color="#8B0000",
            hover_color="#A52A2A",
            font=("Arial", 14, "bold"),
            command=self.destroy
        )
        close_btn.pack(pady=15)

    def _set_mode(self, mode):
        """Set calculator main mode and update display."""
        self.logic.mode = mode
        self.mode_var.set(mode)
        self.settings_label.configure(
            text=f"Current: {self.logic.mode} | {self.logic.angle_mode} | {self.logic.display_mode}"
        )
        # Update main app indicators
        if self.app_ref:
            self.app_ref._update_mode_display()
            self.app_ref.mode_display.configure(text=f"Mode: {mode}")

    def _set_angle(self, angle):
        """Set angle unit and update display."""
        self.logic.angle_mode = angle
        self.angle_var.set(angle)
        self.settings_label.configure(
            text=f"Current: {self.logic.mode} | {self.logic.angle_mode} | {self.logic.display_mode}"
        )
        if self.app_ref:
            self.app_ref._update_mode_display()
            self.app_ref.mode_display.configure(text=f"Angle: {angle}")

    def _set_display(self, display):
        """Set display format."""
        self.logic.display_mode = display
        self.settings_label.configure(
            text=f"Current: {self.logic.mode} | {self.logic.angle_mode} | {self.logic.display_mode}"
        )
        if self.app_ref:
            self.app_ref._update_mode_display()


class StatDialog(ctk.CTkToplevel):
    """
    Statistics data entry dialog.
    Allows input of data points for statistical analysis.
    """

    def __init__(self, parent, logic):
        super().__init__(parent)
        self.logic = logic

        # Window configuration
        self.title("STAT Data Entry")
        self.geometry("380x450")
        self.configure(fg_color="#1a1a1a")

        self._create_ui()
        self.grab_set()

    def _create_ui(self):
        """Create statistics dialog interface."""
        ctk.CTkLabel(
            self,
            text="STATISTICS DATA",
            font=("Arial", 18, "bold"),
            text_color="#FFD700"
        ).pack(pady=10)

        # Data display area
        self.data_text = ctk.CTkTextbox(
            self,
            width=340,
            height=220,
            fg_color="#2d2d2d",
            text_color="#ffffff",
            font=("Consolas", 12)
        )
        self.data_text.pack(pady=10)

        # Show existing data
        if self.logic.stat_data:
            self.data_text.insert("end", "\n".join(map(str, self.logic.stat_data)))

        # Data entry field
        self.entry = ctk.CTkEntry(
            self,
            width=200,
            font=("Consolas", 14),
            placeholder_text="Enter value..."
        )
        self.entry.pack(pady=5)

        # Button frame
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(pady=10)

        ctk.CTkButton(
            btn_frame,
            text="ADD",
            width=90,
            fg_color="#006400",
            hover_color="#228B22",
            font=("Arial", 12, "bold"),
            command=self._add_data
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            btn_frame,
            text="CLEAR",
            width=90,
            fg_color="#8B0000",
            hover_color="#A52A2A",
            font=("Arial", 12, "bold"),
            command=self._clear_data
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            btn_frame,
            text="CLOSE",
            width=90,
            fg_color="#555555",
            hover_color="#666666",
            font=("Arial", 12, "bold"),
            command=self.destroy
        ).pack(side="left", padx=5)

        # Statistics summary
        if self.logic.stat_data:
            self._show_summary()

    def _show_summary(self):
        """Display summary statistics."""
        n = len(self.logic.stat_data)
        mean = sum(self.logic.stat_data) / n
        ctk.CTkLabel(
            self,
            text=f"n={n}  x̄={mean:.4f}",
            font=("Consolas", 12),
            text_color="#87CEEB"
        ).pack(pady=5)

    def _add_data(self):
        """Add data point to statistics."""
        try:
            val = float(self.entry.get())
            self.logic.add_stat_data(val)
            self.data_text.insert("end", f"\n{val}")
            self.entry.delete(0, "end")
        except ValueError:
            pass

    def _clear_data(self):
        """Clear all statistics data."""
        self.logic.clear_stat_data()
        self.data_text.delete("1.0", "end")


class TableDialog(ctk.CTkToplevel):
    """
    Table generation dialog for creating function value tables.
    """

    def __init__(self, parent, logic):
        super().__init__(parent)
        self.logic = logic

        # Window configuration
        self.title("TABLE Generation")
        self.geometry("400x320")
        self.configure(fg_color="#1a1a1a")

        self._create_ui()
        self.grab_set()

    def _create_ui(self):
        """Create table generation interface."""
        ctk.CTkLabel(
            self,
            text="TABLE GENERATION",
            font=("Arial", 18, "bold"),
            text_color="#FFD700"
        ).pack(pady=10)

        # Function input
        ctk.CTkLabel(
            self,
            text="f(x) =",
            font=("Arial", 12),
            text_color="#ffffff"
        ).pack()

        self.func_entry = ctk.CTkEntry(
            self,
            width=320,
            font=("Consolas", 14)
        )
        self.func_entry.pack(pady=5)
        self.func_entry.insert(0, "x^2")

        # Range inputs
        range_frame = ctk.CTkFrame(self, fg_color="transparent")
        range_frame.pack(pady=10)

        ctk.CTkLabel(
            range_frame,
            text="Start:",
            font=("Arial", 11),
            text_color="#ffffff"
        ).grid(row=0, column=0, padx=5)

        self.start_entry = ctk.CTkEntry(range_frame, width=80, font=("Consolas", 12))
        self.start_entry.grid(row=0, column=1, padx=5)
        self.start_entry.insert(0, "1")

        ctk.CTkLabel(
            range_frame,
            text="End:",
            font=("Arial", 11),
            text_color="#ffffff"
        ).grid(row=0, column=2, padx=5)

        self.end_entry = ctk.CTkEntry(range_frame, width=80, font=("Consolas", 12))
        self.end_entry.grid(row=0, column=3, padx=5)
        self.end_entry.insert(0, "10")

        ctk.CTkLabel(
            range_frame,
            text="Step:",
            font=("Arial", 11),
            text_color="#ffffff"
        ).grid(row=1, column=0, padx=5, pady=5)

        self.step_entry = ctk.CTkEntry(range_frame, width=80, font=("Consolas", 12))
        self.step_entry.grid(row=1, column=1, padx=5, pady=5)
        self.step_entry.insert(0, "1")

        # Generate button
        ctk.CTkButton(
            self,
            text="GENERATE TABLE",
            fg_color="#006400",
            hover_color="#228B22",
            font=("Arial", 14, "bold"),
            command=self._generate
        ).pack(pady=15)

    def _generate(self):
        """Generate and display function value table."""
        try:
            func = self.func_entry.get()
            start = float(self.start_entry.get())
            end = float(self.end_entry.get())
            step = float(self.step_entry.get())

            # Create result window
            result_window = ctk.CTkToplevel(self)
            result_window.title("TABLE Result")
            result_window.geometry("320x450")
            result_window.configure(fg_color="#1a1a1a")

            text = ctk.CTkTextbox(
                result_window,
                width=300,
                height=400,
                fg_color="#2d2d2d",
                text_color="#ffffff",
                font=("Consolas", 12)
            )
            text.pack(pady=10)

            # Header
            text.insert("end", f"f(x) = {func}\n")
            text.insert("end", "=" * 25 + "\n")
            text.insert("end", "  X\t\tf(X)\n")
            text.insert("end", "-" * 25 + "\n")

            # Generate values
            x = start
            while x <= end:
                try:
                    val = eval(
                        func.replace('x', str(x)),
                        {"__builtins__": None},
                        {
                            "sin": math.sin,
                            "cos": math.cos,
                            "tan": math.tan,
                            "sqrt": math.sqrt,
                            "log": math.log10,
                            "ln": math.log,
                            "pi": math.pi,
                            "e": math.e,
                            "abs": abs
                        }
                    )
                    text.insert("end", f"  {x}\t\t{val:.6f}\n")
                except:
                    text.insert("end", f"  {x}\t\tERROR\n")
                x += step

        except Exception as e:
            print(f"Table generation error: {e}")


class EqSolverDialog(ctk.CTkToplevel):
    """
    Equation solver dialog for solving various equation types.
    """

    def __init__(self, parent, logic):
        super().__init__(parent)
        self.logic = logic

        # Window configuration
        self.title("Equation Solver")
        self.geometry("420x400")
        self.configure(fg_color="#1a1a1a")

        self._create_ui()
        self.grab_set()

    def _create_ui(self):
        """Create equation solver interface."""
        ctk.CTkLabel(
            self,
            text="EQUATION SOLVER",
            font=("Arial", 18, "bold"),
            text_color="#FFD700"
        ).pack(pady=10)

        ctk.CTkLabel(
            self,
            text="Select Equation Type:",
            font=("Arial", 12),
            text_color="#ffffff"
        ).pack(pady=5)

        # Equation type selection
        types = [
            ("Linear (ax + b = 0)", "linear"),
            ("Quadratic (ax² + bx + c = 0)", "quadratic"),
            ("Cubic (ax³ + bx² + cx + d = 0)", "cubic"),
            ("System 2×2 (two equations)", "system2"),
            ("System 3×3 (three equations)", "system3")
        ]

        self.type_var = ctk.StringVar(value="quadratic")

        for text, val in types:
            ctk.CTkRadioButton(
                self,
                text=text,
                variable=self.type_var,
                value=val,
                text_color="#ffffff",
                font=("Arial", 11)
            ).pack(anchor="w", padx=50, pady=3)

        # Coefficient inputs
        ctk.CTkLabel(
            self,
            text="Enter coefficients (comma separated):",
            font=("Arial", 11),
            text_color="#aaaaaa"
        ).pack()

        self.coeff_entry = ctk.CTkEntry(
            self,
            width=300,
            font=("Consolas", 14),
            placeholder_text="1, -5, 6  (for x² - 5x + 6 = 0)"
        )
        self.coeff_entry.pack(pady=5)
        self.coeff_entry.insert(0, "1, -5, 6")

        # Solve button
        ctk.CTkButton(
            self,
            text="SOLVE",
            fg_color="#006400",
            hover_color="#228B22",
            font=("Arial", 14, "bold"),
            command=self._solve
        ).pack(pady=15)

        # Result display
        self.result_label = ctk.CTkLabel(
            self,
            text="",
            text_color="#00ff00",
            font=("Consolas", 14)
        )
        self.result_label.pack(pady=10)

    def _solve(self):
        """Solve equation based on selected type."""
        eq_type = self.type_var.get()

        try:
            coeffs = [float(c.strip()) for c in self.coeff_entry.get().split(',')]
        except:
            self.result_label.configure(text="Invalid coefficients")
            return

        if eq_type == "linear" and len(coeffs) >= 2:
            result = self._solve_linear(coeffs[0], coeffs[1])
        elif eq_type == "quadratic" and len(coeffs) >= 3:
            result = self._solve_quadratic(coeffs[0], coeffs[1], coeffs[2])
        elif eq_type == "cubic":
            result = self._solve_cubic()
        else:
            result = "Use matrix mode for systems"

        self.result_label.configure(text=str(result))

    def _solve_linear(self, a, b):
        """Solve linear equation ax + b = 0."""
        if a == 0:
            return "No solution" if b != 0 else "Infinite solutions"
        return f"x = {-b / a:.6f}"

    def _solve_quadratic(self, a, b, c):
        """Solve quadratic equation ax² + bx + c = 0."""
        discriminant = b ** 2 - 4 * a * c

        if discriminant < 0:
            real = -b / (2 * a)
            imag = math.sqrt(-discriminant) / (2 * a)
            return f"x₁ = {real:.4f} + {imag:.4f}i\nx₂ = {real:.4f} - {imag:.4f}i"
        elif discriminant == 0:
            return f"x = {-b / (2 * a):.6f}"
        else:
            x1 = (-b + math.sqrt(discriminant)) / (2 * a)
            x2 = (-b - math.sqrt(discriminant)) / (2 * a)
            return f"x₁ = {x1:.6f}\nx₂ = {x2:.6f}"

    def _solve_cubic(self):
        """Placeholder for cubic equation solver."""
        return "Cubic: Use Cardano's formula\nor numerical methods"


# ============================================================
# MAIN CALCULATOR APPLICATION
# ============================================================

class CalculatorApp(ctk.CTk):
    """
    Main calculator application window.
    Replicates the Casio fx-991ES PLUS physical calculator layout.
    """

    def __init__(self):
        super().__init__()

        # Initialize calculator logic
        self.logic = CalculatorLogic()

        # ============================================================
        # WINDOW SIZE CONFIGURATION - CHANGE HERE
        # ============================================================
        # Option 1: Fixed small size (default)
        self.geometry("520x760")
        self.resizable(False, False)  # Prevent resizing

        # Option 2: Fullscreen (uncomment next 2 lines to use)
        # self.attributes('-fullscreen', True)
        # self.resizable(True, True)

        # Option 3: Maximized window (uncomment next line to use)
        # self.state('zoomed')

        # Window styling
        self.title("Casio fx-991ES PLUS - Esraa Bashir")
        self.configure(fg_color="#0d0d0d")

        # Grid layout configuration
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(3, weight=1)

        # Create all UI components
        self._create_display()
        self._create_solar_panel()
        self._create_mode_indicators()
        self._create_buttons()

        # Keyboard bindings
        self.bind('<Key>', self._key_press)
        self.bind('<Return>', lambda e: self.on_press('='))
        self.bind('<BackSpace>', lambda e: self.on_press('DEL'))
        self.bind('<Escape>', lambda e: self.on_press('AC'))
        self.bind('<Delete>', lambda e: self.on_press('DEL'))

        # Dialog references (prevent multiple instances)
        self.mode_dialog = None
        self.stat_dialog = None
        self.table_dialog = None
        self.eq_dialog = None

    # ==================== DISPLAY AREA ====================

    def _create_display(self):
        """Create the LCD display area with Casio branding."""
        # Outer calculator body frame
        outer_frame = ctk.CTkFrame(
            self,
            fg_color="#1a1a1a",
            border_width=4,
            border_color="#333333",
            corner_radius=15
        )
        outer_frame.grid(row=0, column=0, padx=15, pady=(12, 4), sticky="ew")
        outer_frame.grid_columnconfigure(0, weight=1)

        # Brand header frame
        brand_frame = ctk.CTkFrame(outer_frame, fg_color="transparent")
        brand_frame.grid(row=0, column=0, padx=10, pady=(6, 0), sticky="w")

        # Casio logo and model info
        ctk.CTkLabel(
            brand_frame,
            text="CASIO",
            font=("Arial", 14, "bold"),
            text_color="#cccccc"
        ).pack(side="left")

        ctk.CTkLabel(
            brand_frame,
            text="fx-991ES PLUS",
            font=("Arial", 10),
            text_color="#888888"
        ).pack(side="left", padx=8)

        ctk.CTkLabel(
            brand_frame,
            text="NATURAL-V.P.A.M.",
            font=("Arial", 8),
            text_color="#666666"
        ).pack(side="left")

        # LCD screen frame (green backlight)
        lcd_frame = ctk.CTkFrame(
            outer_frame,
            fg_color="#7a8b6e",
            border_width=3,
            border_color="#555555",
            corner_radius=3
        )
        lcd_frame.grid(row=1, column=0, padx=10, pady=6, sticky="ew")
        lcd_frame.grid_columnconfigure(0, weight=1)

        # Main expression display
        self.display = ctk.CTkEntry(
            lcd_frame,
            width=460,
            height=75,  # Reduced from 95
            font=("Consolas", 28, "bold"),
            justify="right",
            fg_color="#7a8b6e",
            text_color="#1a1a1a",
            border_width=0,
            corner_radius=0
        )
        self.display.grid(row=0, column=0, padx=4, pady=4, sticky="ew")

        # Mode indicator line (bottom-left of LCD)
        self.mode_display = ctk.CTkLabel(
            lcd_frame,
            text="",
            font=("Consolas", 10),
            fg_color="transparent",
            text_color="#1a1a1a"
        )
        self.mode_display.grid(row=1, column=0, padx=4, pady=(0, 2), sticky="w")

        # Cursor position indicator (bottom-right of LCD)
        self.cursor_display = ctk.CTkLabel(
            lcd_frame,
            text="",
            font=("Consolas", 9),
            fg_color="transparent",
            text_color="#1a1a1a"
        )
        self.cursor_display.grid(row=1, column=0, padx=4, pady=(0, 2), sticky="e")

    def _create_solar_panel(self):
        """Create decorative solar panel (like real calculator)."""
        solar_frame = ctk.CTkFrame(
            self,
            fg_color="#2a2a2a",
            height=22,  # Reduced from 28
            corner_radius=2
        )
        solar_frame.grid(row=1, column=0, padx=20, pady=(0, 4), sticky="ew")
        solar_frame.grid_propagate(False)

        # Solar cell rectangles
        for i in range(5):
            cell = ctk.CTkFrame(
                solar_frame,
                fg_color="#1a1a2e",
                width=50,
                height=18,  # Reduced from 22
                corner_radius=1,
                border_width=1,
                border_color="#333344"
            )
            cell.grid(row=0, column=i, padx=2, pady=2)

        # Power label
        ctk.CTkLabel(
            solar_frame,
            text="TWO WAY POWER",
            font=("Arial", 8),
            text_color="#666666"
        ).grid(row=0, column=5, padx=10)

    # ==================== MODE INDICATORS ====================

    def _create_mode_indicators(self):
        """Create status indicator labels below display."""
        mode_frame = ctk.CTkFrame(self, fg_color="transparent")
        mode_frame.grid(row=2, column=0, padx=15, pady=(0, 4), sticky="ew")

        self.mode_labels = {}

        # Indicator definitions: (display_text, internal_key)
        indicators = [
            ("S", "SHIFT"),  # SHIFT mode active
            ("A", "ALPHA"),  # ALPHA mode active
            ("M", "MODE"),  # MODE menu
            ("D", "DEG"),  # Degrees
            ("R", "RAD"),  # Radians
            ("G", "GRA"),  # Gradians
            ("FIX", "FIX"),  # Fixed decimal
            ("SCI", "SCI"),  # Scientific notation
            ("NORM", "NORM"),  # Normal display
            ("STAT", "STAT"),  # Statistics mode
            ("CMPLX", "CMPLX"),  # Complex mode
            ("MAT", "MATRIX"),  # Matrix mode
            ("VCT", "VECTOR"),  # Vector mode
            ("BASE", "BASE")  # Base-N mode
        ]

        for i, (text, key) in enumerate(indicators):
            lbl = ctk.CTkLabel(
                mode_frame,
                text=text,
                font=("Arial", 8, "bold"),  # Reduced from 9
                fg_color="transparent",
                text_color="#333333",
                width=32  # Reduced from 35
            )
            lbl.grid(row=0, column=i, padx=1)
            self.mode_labels[key] = lbl

        # Set initial indicator states
        self._update_mode_display()

    def _update_mode_display(self):
        """Update mode indicator colors based on current state."""
        for key, lbl in self.mode_labels.items():
            if key == "SHIFT" and self.logic.shift_active:
                lbl.configure(text_color="#FFD700")  # Yellow for SHIFT
            elif key == "ALPHA" and self.logic.alpha_active:
                lbl.configure(text_color="#FF69B4")  # Pink for ALPHA
            elif key == self.logic.angle_mode:
                lbl.configure(text_color="#00ff00")  # Green for active angle
            elif key == self.logic.display_mode:
                lbl.configure(text_color="#00ff00")  # Green for active display
            elif key == self.logic.mode:
                lbl.configure(text_color="#00ff00")  # Green for active mode
            else:
                lbl.configure(text_color="#333333")  # Dark for inactive

    # ==================== BUTTON LAYOUT ====================

    def _create_buttons(self):
        """
        Create calculator buttons matching Casio fx-991ES PLUS layout.
        Each button has: main function, SHIFT function (yellow), ALPHA function (pink)
        """
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.grid(row=3, column=0, padx=10, pady=4, sticky="nsew")

        for i in range(4):
            btn_frame.grid_columnconfigure(i, weight=1)
        for i in range(10):
            btn_frame.grid_rowconfigure(i, weight=1)

        # Button definitions with SHIFT and ALPHA labels
        # Format: (main_text, fg_color, text_color, row, col, height, font_size, shift_text, alpha_text)
        buttons = [
            # Row 0: Modifier keys - height 32 (was 40)
            ('SHIFT', '#2a2a2a', '#FFD700', 0, 0, 32, 10, None, None),
            ('ALPHA', '#2a2a2a', '#FF69B4', 0, 1, 32, 10, None, None),
            ('MODE', '#2a2a2a', '#ffffff', 0, 2, 32, 10, 'SETUP', None),
            ('ON', '#2a2a2a', '#ffffff', 0, 3, 32, 10, 'OFF', None),

            # Row 1: Advanced functions - height 35 (was 45)
            ('SOLVE', '#3a3a3a', '#87CEEB', 1, 0, 35, 10, 'CALC', None),
            ('d/dx', '#3a3a3a', '#87CEEB', 1, 1, 35, 10, '∫dx', None),
            ('∫', '#3a3a3a', '#87CEEB', 1, 2, 35, 13, 'd/dx', None),
            ('x⁻¹', '#3a3a3a', '#87CEEB', 1, 3, 35, 10, 'x!', None),

            # Row 2: Logarithmic and power - height 35 (was 45)
            ('log', '#3a3a3a', '#87CEEB', 2, 0, 35, 11, '10ˣ', None),
            ('ln', '#3a3a3a', '#87CEEB', 2, 1, 35, 11, 'eˣ', None),
            ('^', '#3a3a3a', '#87CEEB', 2, 2, 35, 13, 'x√', None),
            ('√', '#3a3a3a', '#87CEEB', 2, 3, 35, 13, 'x²', None),

            # Row 3: Trigonometric - height 35 (was 45)
            ('sin', '#3a3a3a', '#87CEEB', 3, 0, 35, 11, 'sin⁻¹', None),
            ('cos', '#3a3a3a', '#87CEEB', 3, 1, 35, 11, 'cos⁻¹', None),
            ('tan', '#3a3a3a', '#87CEEB', 3, 2, 35, 11, 'tan⁻¹', None),
            ('abs', '#3a3a3a', '#87CEEB', 3, 3, 35, 10, 'hyp', None),

            # Row 4: Parentheses and storage - height 38 (was 50)
            ('(', '#4a4a4a', '#ffffff', 4, 0, 38, 13, '{', None),
            (')', '#4a4a4a', '#ffffff', 4, 1, 38, 13, '}', None),
            ('STO', '#4a4a4a', '#ffffff', 4, 2, 38, 10, 'RCL', None),
            ('ENG', '#4a4a4a', '#ffffff', 4, 3, 38, 10, '←', None),

            # Row 5: Number row 1 + DEL - height 42 (was 55)
            ('7', '#1a1a1a', '#ffffff', 5, 0, 42, 17, None, None),
            ('8', '#1a1a1a', '#ffffff', 5, 1, 42, 17, None, None),
            ('9', '#1a1a1a', '#ffffff', 5, 2, 42, 17, None, None),
            ('DEL', '#8B0000', '#ffffff', 5, 3, 42, 11, 'INS', None),

            # Row 6: Number row 2 + Multiply - height 42 (was 55)
            ('4', '#1a1a1a', '#ffffff', 6, 0, 42, 17, None, None),
            ('5', '#1a1a1a', '#ffffff', 6, 1, 42, 17, None, None),
            ('6', '#1a1a1a', '#ffffff', 6, 2, 42, 17, None, None),
            ('×', '#FF8C00', '#ffffff', 6, 3, 42, 17, 'nCr', None),

            # Row 7: Number row 3 + Divide - height 42 (was 55)
            ('1', '#1a1a1a', '#ffffff', 7, 0, 42, 17, None, None),
            ('2', '#1a1a1a', '#ffffff', 7, 1, 42, 17, None, None),
            ('3', '#1a1a1a', '#ffffff', 7, 2, 42, 17, None, None),
            ('÷', '#FF8C00', '#ffffff', 7, 3, 42, 17, 'nPr', None),

            # Row 8: Number row 4 + Add - height 42 (was 55)
            ('0', '#1a1a1a', '#ffffff', 8, 0, 42, 17, 'Rnd', None),
            ('.', '#1a1a1a', '#ffffff', 8, 1, 42, 17, 'Ran#', None),
            ('x10ˣ', '#1a1a1a', '#ffffff', 8, 2, 42, 10, 'π', None),
            ('+', '#FF8C00', '#ffffff', 8, 3, 42, 17, 'Pol', None),

            # Row 9: Bottom row - height 42 (was 55)
            ('Ans', '#1a1a1a', '#ffffff', 9, 0, 42, 11, 'DRG►', None),
            ('=', '#006400', '#ffffff', 9, 1, 42, 17, '≈', None),
            ('AC', '#8B0000', '#ffffff', 9, 2, 42, 11, 'OFF', None),
            ('-', '#FF8C00', '#ffffff', 9, 3, 42, 17, 'Rec', None),
        ]

        # Create buttons and store references
        self.buttons = {}
        for text, fg_color, text_color, row, col, height, font_size, shift_text, alpha_text in buttons:
            btn = ctk.CTkButton(
                btn_frame,
                text=text,
                width=110,
                height=height,
                fg_color=fg_color,
                text_color=text_color,
                font=("Arial", font_size, "bold"),
                corner_radius=5,
                hover_color=self._lighten_color(fg_color),
                command=lambda t=text: self.on_press(t)
            )
            btn.grid(row=row, column=col, padx=2, pady=2, sticky="nsew")

            # Store button with its alternate functions
            self.buttons[text] = {
                'button': btn,
                'shift': shift_text,
                'alpha': alpha_text,
                'original': text
            }

    def _lighten_color(self, hex_color):
        """Return a lighter version of a color for hover effects."""
        color_map = {
            '#2a2a2a': '#3a3a3a',
            '#3a3a3a': '#4a4a4a',
            '#4a4a4a': '#5a5a5a',
            '#1a1a1a': '#2a2a2a',
            '#8B0000': '#A52A2A',
            '#FF8C00': '#FFA500',
            '#006400': '#228B22'
        }
        return color_map.get(hex_color, hex_color)

    # ==================== BUTTON HANDLING ====================

    def on_press(self, char):
        """
        Handle all button presses.
        Checks for SHIFT or ALPHA modifiers first, then routes to appropriate handler.
        """
        # --- Handle SHIFT mode (yellow labels) ---
        if self.logic.shift_active:
            self.logic.shift_active = False
            self._update_mode_display()

            # SHIFT function mapping
            shift_map = {
                'MODE': 'SETUP',
                'ON': 'OFF',
                'SOLVE': 'CALC',
                'd/dx': '∫dx',
                '∫': 'd/dx',
                'x⁻¹': 'x!',
                'log': '10ˣ',
                'ln': 'eˣ',
                '^': 'x√',
                '√': 'x²',
                'sin': 'asin',
                'cos': 'acos',
                'tan': 'atan',
                'abs': 'hyp',
                '(': '{',
                ')': '}',
                'STO': 'RCL',
                'ENG': '←',
                'DEL': 'INS',
                '×': 'nCr',
                '÷': 'nPr',
                '0': 'Rnd',
                '.': 'Ran#',
                'x10ˣ': 'π',
                '+': 'Pol',
                'Ans': 'DRG',
                '=': '≈',
                'AC': 'OFF',
                '-': 'Rec',
            }

            if char in shift_map:
                char = shift_map[char]

        # --- Handle ALPHA mode (pink labels) ---
        elif self.logic.alpha_active:
            self.logic.alpha_active = False
            self._update_mode_display()

            # ALPHA character mapping (letters on number keys)
            alpha_map = {
                '7': 'A', '8': 'B', '9': 'C',
                '4': 'D', '5': 'E', '6': 'F',
                '1': 'X', '2': 'Y', '3': 'M',
                '0': 'θ', '.': ':', 'x10ˣ': 'e',
            }

            if char in alpha_map:
                char = alpha_map[char]

        # --- Main button action routing ---
        if char == '=':
            self._calculate()
        elif char == 'AC':
            self._clear_all()
        elif char == 'DEL':
            self._delete_last()
        elif char == 'ON':
            self._power_on()
        elif char == 'OFF':
            self._power_off()
        elif char == 'MODE':
            self._open_mode_dialog()
        elif char == 'SETUP':
            self._open_mode_dialog()
        elif char == 'SHIFT':
            self._toggle_shift()
        elif char == 'ALPHA':
            self._toggle_alpha()
        elif char == 'Ans':
            self.display.insert('end', 'Ans')
        elif char == 'DRG':
            self._cycle_angle_mode()
        elif char == 'STO':
            self._store_value()
        elif char == 'RCL':
            self._recall_value()
        elif char == 'ENG':
            self._eng_format()
        elif char == '←':
            self._eng_format_prev()
        elif char == 'π':
            self.display.insert('end', 'π')
        elif char == 'e':
            self.display.insert('end', 'e')
        elif char == 'nCr':
            self.display.insert('end', 'nCr(')
        elif char == 'nPr':
            self.display.insert('end', 'nPr(')
        elif char == 'Pol':
            self.display.insert('end', 'Pol(')
        elif char == 'Rec':
            self.display.insert('end', 'Rec(')
        elif char == 'Rnd':
            self.display.insert('end', 'Rnd(')
        elif char == 'Ran#':
            self.display.insert('end', 'Ran#')
        elif char == 'x!':
            self.display.insert('end', '!')
        elif char == 'x²':
            self.display.insert('end', '^2')
        elif char == 'x√':
            self.display.insert('end', '^(1/')
        elif char == '10ˣ':
            self.display.insert('end', '10^')
        elif char == 'eˣ':
            self.display.insert('end', 'e^')
        elif char == 'x⁻¹':
            self.display.insert('end', '^(-1)')
        elif char == 'asin':
            self.display.insert('end', 'asin(')
        elif char == 'acos':
            self.display.insert('end', 'acos(')
        elif char == 'atan':
            self.display.insert('end', 'atan(')
        elif char == 'hyp':
            self.display.insert('end', 'sinh(')
        elif char == 'sin':
            self.display.insert('end', 'sin(')
        elif char == 'cos':
            self.display.insert('end', 'cos(')
        elif char == 'tan':
            self.display.insert('end', 'tan(')
        elif char == 'log':
            self.display.insert('end', 'log(')
        elif char == 'ln':
            self.display.insert('end', 'ln(')
        elif char == '√':
            self.display.insert('end', 'sqrt(')
        elif char == 'abs':
            self.display.insert('end', 'abs(')
        elif char == 'd/dx':
            self.display.insert('end', 'd/dx(')
        elif char == '∫':
            self.display.insert('end', '∫(')
        elif char == '∫dx':
            self.display.insert('end', '∫(')
        elif char == 'SOLVE':
            self.display.insert('end', 'SOLVE(')
        elif char == 'CALC':
            self.display.insert('end', 'CALC(')
        elif char == 'INS':
            self._toggle_insert_mode()
        elif char in ['A', 'B', 'C', 'D', 'E', 'F', 'X', 'Y', 'M']:
            self.display.insert('end', char)
        elif char == 'θ':
            self.display.insert('end', 'θ')
        elif char == ':':
            self.display.insert('end', ':')
        elif char == '{':
            self.display.insert('end', '{')
        elif char == '}':
            self.display.insert('end', '}')
        elif char == '≈':
            self._calculate()
        elif char == 'OFF':
            self.destroy()
        else:
            # Default: insert character into display
            self.display.insert('end', char)

    # ==================== ACTION METHODS ====================

    def _calculate(self):
        """Evaluate the current expression and display result."""
        expression = self.display.get()
        if expression:
            result = self.logic.calculate(expression)
            self.display.delete(0, 'end')
            self.display.insert(0, str(result))
            self.mode_display.configure(text=f"= {result}")

    def _clear_all(self):
        """Clear display and reset modifiers."""
        self.display.delete(0, 'end')
        self.mode_display.configure(text="")
        self.logic.shift_active = False
        self.logic.alpha_active = False
        self._update_mode_display()

    def _delete_last(self):
        """Delete last character from display."""
        current = self.display.get()
        if current:
            self.display.delete(0, 'end')
            self.display.insert(0, current[:-1])

    def _power_on(self):
        """Power on display."""
        self.display.delete(0, 'end')
        self.mode_display.configure(text="CASIO fx-991ES PLUS")

    def _power_off(self):
        """Power off display."""
        self.display.delete(0, 'end')
        self.display.insert(0, "")
        self.mode_display.configure(text="")

    def _toggle_shift(self):
        """Toggle SHIFT modifier state."""
        self.logic.shift_active = not self.logic.shift_active
        self.logic.alpha_active = False
        self._update_mode_display()

    def _toggle_alpha(self):
        """Toggle ALPHA modifier state."""
        self.logic.alpha_active = not self.logic.alpha_active
        self.logic.shift_active = False
        self._update_mode_display()

    def _toggle_insert_mode(self):
        """Toggle between insert and overwrite modes."""
        pass  # Placeholder for insert mode

    def _cycle_angle_mode(self):
        """Cycle through DEG -> RAD -> GRA."""
        modes = ["DEG", "RAD", "GRA"]
        idx = modes.index(self.logic.angle_mode)
        self.logic.angle_mode = modes[(idx + 1) % len(modes)]
        self._update_mode_display()
        self.mode_display.configure(text=f"Angle: {self.logic.angle_mode}")

    def _store_value(self):
        """Store current display value to variable A."""
        try:
            val = float(self.display.get())
            self.logic.sto_vars['A'] = val
            self.mode_display.configure(text=f"STO A = {val}")
        except:
            self.mode_display.configure(text="STO ERROR")

    def _recall_value(self):
        """Recall variable A value to display."""
        val = self.logic.sto_vars.get('A', 0)
        self.display.insert('end', str(val))
        self.mode_display.configure(text=f"RCL A = {val}")

    def _eng_format(self):
        """Convert display to engineering notation."""
        try:
            val = float(self.display.get())
            if val == 0:
                return
            exp = int(math.floor(math.log10(abs(val))))
            exp = (exp // 3) * 3
            mantissa = val / (10 ** exp)
            self.display.delete(0, 'end')
            self.display.insert(0, f"{mantissa}E{exp}")
            self.mode_display.configure(text="ENG")
        except:
            pass

    def _eng_format_prev(self):
        """Previous engineering notation (lower exponent)."""
        try:
            val = float(self.display.get())
            if val == 0:
                return
            exp = int(math.floor(math.log10(abs(val))))
            exp = ((exp // 3) - 1) * 3
            mantissa = val / (10 ** exp)
            self.display.delete(0, 'end')
            self.display.insert(0, f"{mantissa}E{exp}")
        except:
            pass

    # ==================== DIALOG HANDLERS ====================

    def _open_mode_dialog(self):
        """Open MODE setup dialog."""
        if self.mode_dialog is None or not self.mode_dialog.winfo_exists():
            self.mode_dialog = ModeDialog(self, self.logic, self)
        else:
            self.mode_dialog.focus()

    def _open_stat_dialog(self):
        """Open statistics data entry dialog."""
        if self.stat_dialog is None or not self.stat_dialog.winfo_exists():
            self.stat_dialog = StatDialog(self, self.logic)

    def _open_table_dialog(self):
        """Open table generation dialog."""
        if self.table_dialog is None or not self.table_dialog.winfo_exists():
            self.table_dialog = TableDialog(self, self.logic)

    def _open_eq_dialog(self):
        """Open equation solver dialog."""
        if self.eq_dialog is None or not self.eq_dialog.winfo_exists():
            self.eq_dialog = EqSolverDialog(self, self.logic)

    # ==================== KEYBOARD SUPPORT ====================

    def _key_press(self, event):
        """Handle keyboard input for faster typing."""
        key = event.char

        # Special key mappings
        keys_map = {
            '\r': '=',  # Enter key
            '\x08': 'DEL',  # Backspace
            '\x1b': 'AC',  # Escape
            '\x7f': 'DEL',  # Delete
        }

        if key in keys_map:
            self.on_press(keys_map[key])
        elif key.isdigit() or key in '+-*/().^=':
            self.display.insert('end', key)
        elif key.lower() == 's':
            self.on_press('SHIFT')
        elif key.lower() == 'a':
            self.on_press('ALPHA')
        elif key.lower() == 'm':
            self.on_press('MODE')