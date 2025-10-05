import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

def test_main_import():
    try:
        import src.main
        print("✅ SUCCESS: src.main imported without exceptions")
        assert True
    except Exception as e:
        print(f"❌ FAIL: Failed to import src.main - {e}")
        assert False, f"Import failed: {e}"

if __name__ == "__main__":
    test_main_import()
    print("\n✅ All basic import tests passed!")
