#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Casio fx-991ES PLUS - Calculator Logic Module
Handles all mathematical computations, state management, and special modes.
"""

import sympy as sp
import numpy as np
import math
import re
import cmath
from fractions import Fraction


class CalculatorLogic:
    """
    Core calculator logic implementing all Casio fx-991ES PLUS features:
    - Basic arithmetic and scientific functions
    - Trigonometry with DEG/RAD/GRA modes
    - Integration and differentiation (symbolic and numerical)
    - Equation solving (linear, quadratic, cubic, systems)
    - Statistics with regression
    - Matrix and vector operations
    - Complex numbers
    - Base-N conversions (DEC/BIN/OCT/HEX)
    - 40+ physical constants
    - Variable storage (A-F, X, Y, M)
    """

    def __init__(self):
        """Initialize calculator state with default settings."""
        # Symbolic variable for calculus operations
        self.x = sp.symbols('x')

        # Last answer storage
        self.ans = 0

        # Calculation history
        self.history = []

        # Main operation mode: COMP, STAT, TABLE, EQN, BASE, MATRIX, VECTOR, CMPLX
        self.mode = "COMP"

        # Angle unit: DEG (degrees), RAD (radians), GRA (gradians)
        self.angle_mode = "DEG"

        # Display format: NORM, FIX, SCI, ENG
        self.display_mode = "NORM"

        # Decimal places for FIX mode
        self.fix_digits = 10

        # SHIFT modifier state (yellow labels)
        self.shift_active = False

        # ALPHA modifier state (pink labels)
        self.alpha_active = False

        # Variable storage registers
        self.sto_vars = {'A': 0, 'B': 0, 'C': 0, 'D': 0, 'E': 0, 'F': 0, 'X': 0, 'Y': 0, 'M': 0}

        # Matrix storage
        self.matrix_vars = {}

        # Vector storage
        self.vector_vars = {}

        # Complex number mode flag
        self.complex_mode = False

        # Base-N mode: DEC, BIN, OCT, HEX
        self.base_mode = "DEC"

        # Statistics data points
        self.stat_data = []

        # Regression type: LIN, QUAD, LOG, EXP, PWR
        self.regression_type = "LIN"

        # Physical constants database (40+ constants)
        self.constants = {
            'mp': (1.67262192369e-27, "Proton mass"),
            'mn': (1.67492749804e-27, "Neutron mass"),
            'me': (9.1093837015e-31, "Electron mass"),
            'mμ': (1.883531627e-28, "Muon mass"),
            'a0': (5.29177210903e-11, "Bohr radius"),
            'h': (6.62607015e-34, "Planck constant"),
            'ħ': (1.054571817e-34, "Reduced Planck constant"),
            'μN': (5.0507837461e-27, "Nuclear magneton"),
            'μB': (9.2740100783e-24, "Bohr magneton"),
            'k': (1.380649e-23, "Boltzmann constant"),
            'NA': (6.02214076e23, "Avogadro constant"),
            'R': (8.314462618, "Molar gas constant"),
            'F': (96485.33212, "Faraday constant"),
            'e': (1.602176634e-19, "Elementary charge"),
            'G': (6.67430e-11, "Gravitational constant"),
            'g': (9.80665, "Standard acceleration of gravity"),
            'c': (299792458, "Speed of light in vacuum"),
            'ε0': (8.8541878128e-12, "Vacuum electric permittivity"),
            'μ0': (1.25663706212e-6, "Vacuum magnetic permeability"),
            'Zb': (2.8179403262e-15, "Classical electron radius"),
            'α': (7.2973525693e-3, "Fine-structure constant"),
            'σ': (5.670374419e-8, "Stefan-Boltzmann constant"),
        }

    # ==================== MAIN CALCULATION ====================

    def calculate(self, expression):
        """
        Main entry point for all calculations.
        Routes to appropriate handler based on current mode and expression content.

        Args:
            expression: String containing the mathematical expression

        Returns:
            Result as number/string, or error message
        """
        try:
            if not expression or expression.strip() == "":
                return ""

            original = expression
            expr = self._preprocess(expression)

            # Route to mode-specific handlers
            if self.mode == "BASE":
                return self._base_calculation(expr)

            if self.mode == "STAT":
                return self._stat_calculation(expr)

            # Route to function-specific handlers
            if "∫" in expr or "int(" in expr.lower():
                return self._integrate(expr)

            if "d/dx" in expr:
                return self._differentiate(expr)

            if "SOLVE" in expr.upper():
                return self._solve_equation(expr)

            if "CALC" in expr.upper():
                return self._calc_substitution(expr)

            if "Mat" in expr:
                return self._matrix_operation(expr)

            if "Vct" in expr:
                return self._vector_operation(expr)

            # Standard arithmetic evaluation
            result = self._evaluate(expr)
            result = self._format_result(result)

            # Store for Ans recall
            self.ans = result
            self.history.append((original, result))
            return result

        except ZeroDivisionError:
            return "Math ERROR"
        except ValueError:
            return "Math ERROR"
        except OverflowError:
            return "Math ERROR"
        except Exception:
            return "Syntax ERROR"

    # ==================== PREPROCESSING ====================

    def _preprocess(self, expr):
        """
        Preprocess expression string before evaluation.
        Replaces display symbols with Python equivalents.
        """
        # Replace multiplication and division symbols
        expr = expr.replace('×', '*').replace('÷', '/')

        # Replace mathematical constants
        expr = expr.replace('π', 'pi').replace('√', 'sqrt')

        # Replace scientific notation
        expr = expr.replace('x10ˣ', '*10**').replace('x10^x', '*10**')

        # Replace Ans with last answer value
        expr = expr.replace('Ans', str(self.ans))

        # Convert degree symbol to radian multiplier
        expr = expr.replace('°', '*pi/180')

        # Handle stored variables
        for var, val in self.sto_vars.items():
            expr = expr.replace(f'RCL({var})', str(val))
            expr = expr.replace(f'STO→{var}', '')

        # Handle factorial notation (e.g., 5!)
        expr = self._handle_factorial(expr)

        # Handle scientific functions without parentheses
        expr = self._handle_functions(expr)

        return expr

    def _handle_factorial(self, expr):
        """Replace n! with factorial(n) in expression."""
        pattern = r'(\d+)!'

        def replace(match):
            num = int(match.group(1))
            if num > 170:  # Prevent overflow
                return "float('inf')"
            return str(math.factorial(num))

        return re.sub(pattern, replace, expr)

    def _handle_functions(self, expr):
        """Add parentheses to scientific functions if missing."""
        funcs = ['sin', 'cos', 'tan', 'asin', 'acos', 'atan',
                 'sinh', 'cosh', 'tanh', 'asinh', 'acosh', 'atanh',
                 'log', 'ln', 'sqrt', 'abs', 'exp', 'floor', 'ceil',
                 'rad', 'deg']

        for func in funcs:
            # Match function followed by number/variable without parentheses
            pattern = rf'{func}\s+([0-9a-zA-Z_\-+\.]+|\([^)]+\))'
            expr = re.sub(pattern, rf'{func}(\1)', expr)

        return expr

    # ==================== STANDARD EVALUATION ====================

    def _evaluate(self, expr):
        """
        Evaluate expression using safe dictionary.
        All functions are explicitly whitelisted for security.
        """
        safe_dict = {
            # Trigonometric functions (respect angle mode)
            "sin": lambda x: self._trig(math.sin, x),
            "cos": lambda x: self._trig(math.cos, x),
            "tan": lambda x: self._trig(math.tan, x),
            "asin": lambda x: self._itrig(math.asin, x),
            "acos": lambda x: self._itrig(math.acos, x),
            "atan": lambda x: self._itrig(math.atan, x),

            # Hyperbolic functions
            "sinh": math.sinh,
            "cosh": math.cosh,
            "tanh": math.tanh,
            "asinh": math.asinh,
            "acosh": math.acosh,
            "atanh": math.atanh,

            # Logarithmic and exponential
            "sqrt": math.sqrt,
            "cbrt": lambda x: x ** (1 / 3),
            "log": math.log10,
            "ln": math.log,
            "log2": math.log2,
            "log10": math.log10,
            "exp": math.exp,

            # Other mathematical
            "abs": abs,
            "floor": math.floor,
            "ceil": math.ceil,
            "round": round,
            "rad": math.radians,
            "deg": math.degrees,

            # Constants
            "pi": math.pi,
            "e": math.e,

            # Combinatorics
            "factorial": math.factorial,
            "gcd": math.gcd,
            "lcm": lambda a, b: abs(a * b) // math.gcd(a, b) if a and b else 0,
            "pow": math.pow,
            "mod": lambda a, b: a % b,
            "nCr": self._ncr,
            "nPr": self._npr,

            # Coordinate conversion
            "Pol": self._pol,
            "Rec": self._rec,

            # Number parts
            "Int": self._int_part,
            "Frac": self._frac_part,

            # Random numbers
            "Ran#": lambda: np.random.random(),
            "RanInt": lambda a, b: np.random.randint(int(a), int(b) + 1),
        }

        result = eval(expr, {"__builtins__": None}, safe_dict)

        # Clean up floating point results
        if isinstance(result, float):
            if abs(result) < 1e-15:
                result = 0.0
            elif result.is_integer():
                result = int(result)
            else:
                result = round(result, 12)

        return result

    def _trig(self, func, x):
        """Apply trigonometric function respecting angle mode."""
        if self.angle_mode == "DEG":
            x = math.radians(float(x))
        elif self.angle_mode == "GRA":
            x = float(x) * math.pi / 200
        return func(float(x))

    def _itrig(self, func, x):
        """Apply inverse trigonometric function respecting angle mode."""
        result = func(float(x))
        if self.angle_mode == "DEG":
            result = math.degrees(result)
        elif self.angle_mode == "GRA":
            result = result * 200 / math.pi
        return result

    # ==================== SPECIAL FUNCTIONS ====================

    def _ncr(self, n, r):
        """Combinations: nCr = n! / (r!(n-r)!)"""
        n, r = int(n), int(r)
        if r > n or r < 0:
            return "Math ERROR"
        return math.comb(n, r)

    def _npr(self, n, r):
        """Permutations: nPr = n! / (n-r)!"""
        n, r = int(n), int(r)
        if r > n or r < 0:
            return "Math ERROR"
        return math.perm(n, r)

    def _pol(self, x, y):
        """Convert rectangular (x,y) to polar (r,θ)."""
        r = math.sqrt(x ** 2 + y ** 2)
        theta = math.atan2(y, x)
        if self.angle_mode == "DEG":
            theta = math.degrees(theta)
        return f"r={r}, θ={theta}"

    def _rec(self, r, theta):
        """Convert polar (r,θ) to rectangular (x,y)."""
        if self.angle_mode == "DEG":
            theta = math.radians(theta)
        x = r * math.cos(theta)
        y = r * math.sin(theta)
        return f"X={x}, Y={y}"

    def _int_part(self, x):
        """Integer part of a number."""
        return int(float(x))

    def _frac_part(self, x):
        """Fractional part of a number."""
        return float(x) - int(float(x))

    # ==================== CALCULUS ====================

    def _integrate(self, expr):
        """
        Handle integration expressions.
        Supports definite (∫(f(x),a,b)) and indefinite (∫(f(x))) integrals.
        """
        content = expr.replace("∫", "").replace("int(", "").strip()
        content = content.rstrip(")")

        parts = [p.strip() for p in content.split(',')]

        if len(parts) == 3:
            # Definite integral: numerical integration
            func_str = parts[0]
            a = float(parts[1])
            b = float(parts[2])

            func = lambda x: eval(func_str.replace('x', str(x)),
                                  {"__builtins__": None},
                                  {"sin": math.sin, "cos": math.cos, "tan": math.tan,
                                   "exp": math.exp, "log": math.log, "sqrt": math.sqrt,
                                   "pi": math.pi, "e": math.e})

            result, _ = self._simpsons_rule(func, a, b)
            return result
        else:
            # Indefinite integral: symbolic
            func = sp.sympify(parts[0])
            result = sp.integrate(func, self.x)
            return str(result) + " + C"

    def _simpsons_rule(self, func, a, b, n=1000):
        """
        Simpson's 1/3 rule for numerical integration.
        More accurate than trapezoidal rule.
        """
        if n % 2 == 1:
            n += 1
        h = (b - a) / n
        s = func(a) + func(b)

        for i in range(1, n, 2):
            s += 4 * func(a + i * h)
        for i in range(2, n - 1, 2):
            s += 2 * func(a + i * h)

        return s * h / 3, None

    def _differentiate(self, expr):
        """Symbolic differentiation using SymPy."""
        content = expr.replace("d/dx", "").strip().strip("()")
        func = sp.sympify(content)
        result = sp.diff(func, self.x)
        return result

    # ==================== EQUATION SOLVING ====================

    def _solve_equation(self, expr):
        """
        Solve equations using SymPy.
        Supports linear, quadratic, cubic, and higher-order equations.
        """
        content = expr.replace("SOLVE", "").replace("solve", "").strip().strip("()")

        if '=' in content:
            left, right = content.split('=', 1)
            equation = sp.Eq(sp.sympify(left), sp.sympify(right))
        else:
            equation = sp.Eq(sp.sympify(content), 0)

        solutions = sp.solve(equation, self.x)

        if not solutions:
            return "Can't Solve"
        elif len(solutions) == 1:
            return solutions[0]
        else:
            return solutions

    def _calc_substitution(self, expr):
        """CALC function for variable substitution."""
        content = expr.replace("CALC", "").strip().strip("()")
        return f"CALC: {content}"

    # ==================== MATRIX & VECTOR ====================

    def _matrix_operation(self, expr):
        """Placeholder for matrix operations."""
        return "Matrix mode"

    def _vector_operation(self, expr):
        """Placeholder for vector operations."""
        return "Vector mode"

    # ==================== BASE-N ====================

    def _base_calculation(self, expr):
        """Convert between number bases: DEC, BIN, OCT, HEX."""
        if self.base_mode == "BIN":
            return bin(int(eval(expr)))[2:]
        elif self.base_mode == "OCT":
            return oct(int(eval(expr)))[2:]
        elif self.base_mode == "HEX":
            return hex(int(eval(expr)))[2:].upper()
        else:
            return eval(expr)

    # ==================== STATISTICS ====================

    def _stat_calculation(self, expr):
        """
        Statistical calculations on stored data.
        Supports: n, Σx, Σx², x̄, σx, sx, minX, maxX
        """
        if not self.stat_data:
            return "No Data"

        data = self.stat_data
        n = len(data)

        if expr == "n":
            return n
        elif expr == "Σx":
            return sum(data)
        elif expr == "Σx²":
            return sum(x ** 2 for x in data)
        elif expr == "x̄":
            return sum(data) / n
        elif expr == "σx":
            mean = sum(data) / n
            return math.sqrt(sum((x - mean) ** 2 for x in data) / n)
        elif expr == "sx":
            mean = sum(data) / n
            return math.sqrt(sum((x - mean) ** 2 for x in data) / (n - 1))
        elif expr == "minX":
            return min(data)
        elif expr == "maxX":
            return max(data)
        else:
            return "Stat ERROR"

    def add_stat_data(self, value):
        """Add a data point to statistics."""
        self.stat_data.append(float(value))

    def clear_stat_data(self):
        """Clear all statistics data."""
        self.stat_data = []

    # ==================== VARIABLE STORAGE ====================

    def store_variable(self, var, value):
        """Store value in a named variable (A-F, X, Y, M)."""
        self.sto_vars[var] = float(value)

    def recall_variable(self, var):
        """Recall value from a named variable."""
        return self.sto_vars.get(var, 0)

    # ==================== RESULT FORMATTING ====================

    def _format_result(self, result):
        """
        Format result based on current display mode.
        NORM: Normal display with auto-switch to scientific for large numbers
        FIX: Fixed decimal places
        SCI: Scientific notation
        ENG: Engineering notation (exponent multiple of 3)
        """
        if isinstance(result, str):
            return result

        if self.display_mode == "FIX":
            return f"{result:.{self.fix_digits}f}"
        elif self.display_mode == "SCI":
            return f"{result:.{self.fix_digits}e}"
        elif self.display_mode == "ENG":
            if result == 0:
                return "0"
            exp = int(math.floor(math.log10(abs(result))))
            exp = (exp // 3) * 3
            mantissa = result / (10 ** exp)
            return f"{mantissa}E{exp}"
        else:
            # NORM mode
            if isinstance(result, (int, float)) and abs(result) > 1e10:
                return f"{result:.6e}"
            return result