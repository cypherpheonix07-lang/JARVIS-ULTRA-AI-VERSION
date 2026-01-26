"""
Main entry point for the Deep J.A.R.V.I.S. Architecture.
Realizes the 'Daddy's home' protocol via Advanced Clap Detection and Agentic Intent Resolution.
"""
import os
import sys

# Ensure PYTHONPATH is correct for deep imports
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), 'src'))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from jarvis_core.bootstrap.startup_sequence import JarvisBootstrapper

if __name__ == "__main__":
    print("--- PROJECT JATAYAVU: J.A.R.V.I.S. PROTOCOL INITIALIZED ---")
    boot = JarvisBootstrapper()
    boot.run_idle_loop()
