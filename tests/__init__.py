import os
import sys

"""
Prepend the `src` to Python’s sys.path
 so that we can import modules directly
"""
package_source_path = os.path.join(os.path.dirname(__file__), "..", "src")
sys.path.insert(0, package_source_path)
