import os
import sys
import sysconfig
import shutil

def copy_headers(venv_path):
    """Copy Python C header files to the venv Include directory."""
    # Target include directory in the venv
    venv_include = os.path.join(venv_path, 'Include')
    
    if not os.path.exists(venv_include):
        print(f"Creating {venv_include}...")
        os.makedirs(venv_include, exist_ok=True)
    else:
        print(f"Include directory exists: {venv_include}")
        # Clear existing headers to ensure clean state
        for item in os.listdir(venv_include):
            item_path = os.path.join(venv_include, item)
            if os.path.isfile(item_path) and item.endswith('.h'):
                os.remove(item_path)
        print("Cleared existing header files.")
    
    # Source include directory from the system python
    base_prefix = getattr(sys, 'base_prefix', sys.prefix)
    source_include = os.path.join(base_prefix, 'include')
    
    if not os.path.exists(source_include):
        print(f"Could not find source include directory at {source_include}")
        # Try sysconfig as a fallback
        source_include = sysconfig.get_path('include')
        print(f"Trying sysconfig path: {source_include}")
    
    if not os.path.exists(source_include):
        print("ERROR: Failed to locate Python headers.")
        return False

    print(f"\nCopying headers from:\n  {source_include}")
    print(f"To:\n  {venv_include}\n")
    
    copied_count = 0
    for item in os.listdir(source_include):
        s = os.path.join(source_include, item)
        d = os.path.join(venv_include, item)
        if os.path.isfile(s) and s.endswith('.h'):
            shutil.copy2(s, d)
            copied_count += 1
            
    print(f"✓ Successfully copied {copied_count} header files.")
    return True

def verify_headers(venv_path):
    """Verify that critical headers are present."""
    venv_include = os.path.join(venv_path, 'Include')
    critical_headers = ['Python.h', 'pyconfig.h', 'object.h']
    
    print(f"\nVerifying headers in {venv_include}...")
    all_present = True
    for header in critical_headers:
        header_path = os.path.join(venv_include, header)
        if os.path.exists(header_path):
            print(f"  ✓ {header}")
        else:
            print(f"  ✗ {header} MISSING!")
            all_present = False
    
    return all_present

if __name__ == "__main__":
    print("=" * 60)
    print("Python Virtual Environment Header Setup")
    print("=" * 60)
    
    # Check for venv in current directory or parent
    possible_venvs = [
        ('venv', 'venv'),
        ('.venv', '.venv'),
        ('../venv', 'parent venv'),
        ('../.venv', 'parent .venv')
    ]
    
    found = False
    success_count = 0
    
    for venv_path, venv_name in possible_venvs:
        if os.path.exists(venv_path) and os.path.isdir(os.path.join(venv_path, 'Scripts')):
            print(f"\n{'=' * 60}")
            print(f"Processing: {venv_name}")
            print(f"Path: {os.path.abspath(venv_path)}")
            print(f"{'=' * 60}")
            
            if copy_headers(venv_path):
                if verify_headers(venv_path):
                    success_count += 1
                    print(f"\n✓ {venv_name} setup complete and verified.")
                else:
                    print(f"\n✗ {venv_name} setup incomplete - verification failed.")
            else:
                print(f"\n✗ {venv_name} setup failed.")
            
            found = True
    
    print(f"\n{'=' * 60}")
    if not found:
        print("✗ No virtual environment found in standard locations.")
    else:
        print(f"✓ Successfully configured {success_count} virtual environment(s).")
    print("=" * 60)
