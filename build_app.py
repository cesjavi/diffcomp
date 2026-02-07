import PyInstaller.__main__
import customtkinter
import os
import shutil

# Get customtkinter location
ctk_path = os.path.dirname(customtkinter.__file__)
print(f"CustomTkinter path: {ctk_path}")

# Construct arguments
# --add-data source:dest (On Linux/Mac use :, on Windows use ;)
# We are currently on Linux.
add_data_sep = ":" if os.name == 'posix' else ";"
add_data_arg = f"{ctk_path}{add_data_sep}customtkinter"

print("Building executable...")

PyInstaller.__main__.run([
    'gui.py',
    '--name=DiffCompPro',
    '--noconfirm',
    '--onedir',
    '--windowed',
    f'--add-data={add_data_arg}',
    '--clean',
])

print("Build complete. Check 'dist/DiffCompPro' folder.")
