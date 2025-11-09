"""
Build script to create standalone .exe for the Minecraft Auto-Clicker
Run: python build_exe.py
"""
import PyInstaller.__main__
import os

# Get the directory of this script
script_dir = os.path.dirname(os.path.abspath(__file__))
main_script = os.path.join(script_dir, 'main.py')

PyInstaller.__main__.run([
    main_script,
    '--name=MinecraftBlazeAutoClicker',
    '--onefile',
    '--windowed',  # No console window
    '--icon=NONE',  # You can add an icon later if you want
    '--clean',
])

print("\n✅ Build complete! Check the 'dist' folder for MinecraftBlazeAutoClicker.exe")
