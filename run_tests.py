import sys
import os
import unittest

# Add backend to sys.path
backend_path = os.path.abspath(os.path.join(os.getcwd(), 'backend'))
sys.path.append(backend_path)
print(f"Added {backend_path} to sys.path")

# Now we can import from app
try:
    from app.mcp.test_tools_mock import TestMCPTools
    print("Successfully imported TestMCPTools")
except ImportError as e:
    print(f"Import failed: {e}")
    sys.exit(1)

# Run tests
suite = unittest.TestLoader().loadTestsFromTestCase(TestMCPTools)
result = unittest.TextTestRunner(verbosity=2).run(suite)

if not result.wasSuccessful():
    sys.exit(1)
