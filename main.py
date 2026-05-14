#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Casio fx-991ES PLUS - Entry Point
Initializes and launches the calculator application.
"""

import customtkinter as ctk
from interface import CalculatorApp


def main():
    """
    Main entry point for the calculator application.
    Sets up CustomTkinter theme and creates the calculator window.
    """
    # Set dark theme for modern appearance
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("dark-blue")

    # Create and run calculator
    app = CalculatorApp()
    app.mainloop()


if __name__ == "__main__":
    main()