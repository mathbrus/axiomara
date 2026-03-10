#!/usr/bin/env python3
"""Main entry point for engine.

This module serves as the entry point when running engine as a Python module.
It imports and executes the main function from the main module.

Example:
-------
    To launch engine as a module:
    ```bash
    python -m main  # with Python >= 3.10
    ```

"""

import main

if __name__ == "__main__":
    main.main()
