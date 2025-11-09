import tkinter as tk
from tkinter import ttk
import threading
import time
import win32gui
import win32con
import win32api
import ctypes
import cv2
import numpy as np
from PIL import Image, ImageGrab

class MinecraftAutoClicker:
    def __init__(self, root):
        self.root = root
        self.root.title("Auto-Clicker")
        self.root.geometry("520x280")
        self.root.resizable(False, False)
        self.root.configure(bg="#f0f0f0")
        
        self.clicking = False
        self.click_thread = None
        self.minecraft_hwnd = None
        self.detect_mobs = tk.BooleanVar(value=True)
        self.countdown_active = False
        
        # Variables
        self.left_button_var = tk.BooleanVar(value=True)
        self.right_button_var = tk.BooleanVar(value=False)
        self.left_hold_var = tk.BooleanVar(value=False)
        self.right_hold_var = tk.BooleanVar(value=False)
        self.left_delay_var = tk.StringVar(value="100")
        self.right_delay_var = tk.StringVar(value="200")
        
        self.setup_ui()
        
    def setup_ui(self):
        # Main frame
        main_frame = tk.Frame(self.root, bg="#f0f0f0")
        main_frame.pack(padx=20, pady=20, fill=tk.BOTH, expand=True)
        
        # Left side
        left_frame = tk.Frame(main_frame, bg="#f0f0f0")
        left_frame.grid(row=0, column=0, padx=10, sticky="n")
        
        self.left_check = tk.Checkbutton(
            left_frame, 
            text="Left mouse button",
            variable=self.left_button_var,
            bg="#f0f0f0",
            font=("Segoe UI", 10),
            activebackground="#f0f0f0"
        )
        self.left_check.pack(anchor="w", pady=(0, 10))
        
        self.left_hold_check = tk.Checkbutton(
            left_frame,
            text="Hold button",
            variable=self.left_hold_var,
            bg="#f0f0f0",
            font=("Segoe UI", 10),
            activebackground="#f0f0f0"
        )
        self.left_hold_check.pack(anchor="w", pady=(0, 15))
        
        delay_frame_left = tk.Frame(left_frame, bg="#f0f0f0")
        delay_frame_left.pack(anchor="w")
        
        tk.Label(
            delay_frame_left,
            text="Delay (ms):",
            bg="#f0f0f0",
            font=("Segoe UI", 10)
        ).pack(side=tk.LEFT, padx=(0, 10))
        
        self.left_delay_spinbox = tk.Spinbox(
            delay_frame_left,
            from_=1,
            to=10000,
            textvariable=self.left_delay_var,
            width=10,
            font=("Segoe UI", 10)
        )
        self.left_delay_spinbox.pack(side=tk.LEFT)
        
        # Right side
        right_frame = tk.Frame(main_frame, bg="#f0f0f0")
        right_frame.grid(row=0, column=1, padx=10, sticky="n")
        
        self.right_check = tk.Checkbutton(
            right_frame,
            text="Right mouse button",
            variable=self.right_button_var,
            bg="#f0f0f0",
            font=("Segoe UI", 10),
            activebackground="#f0f0f0"
        )
        self.right_check.pack(anchor="w", pady=(0, 10))
        
        self.right_hold_check = tk.Checkbutton(
            right_frame,
            text="Hold button",
            variable=self.right_hold_var,
            bg="#f0f0f0",
            font=("Segoe UI", 10),
            state=tk.DISABLED,
            activebackground="#f0f0f0"
        )
        self.right_hold_check.pack(anchor="w", pady=(0, 15))
        
        delay_frame_right = tk.Frame(right_frame, bg="#f0f0f0")
        delay_frame_right.pack(anchor="w")
        
        tk.Label(
            delay_frame_right,
            text="Delay (ms):",
            bg="#f0f0f0",
            font=("Segoe UI", 10)
        ).pack(side=tk.LEFT, padx=(0, 10))
        
        self.right_delay_spinbox = tk.Spinbox(
            delay_frame_right,
            from_=1,
            to=10000,
            textvariable=self.right_delay_var,
            width=10,
            font=("Segoe UI", 10)
        )
        self.right_delay_spinbox.pack(side=tk.LEFT)
        
        # Mob detection checkbox
        mob_detect_frame = tk.Frame(main_frame, bg="#f0f0f0")
        mob_detect_frame.grid(row=1, column=0, columnspan=2, pady=(10, 5))
        
        self.mob_detect_check = tk.Checkbutton(
            mob_detect_frame,
            text="Only click when Blaze detected (Yellow mob)",
            variable=self.detect_mobs,
            bg="#f0f0f0",
            font=("Segoe UI", 10, "bold"),
            activebackground="#f0f0f0",
            fg="#ff8800"
        )
        self.mob_detect_check.pack()
        
        # Buttons frame
        button_frame = tk.Frame(main_frame, bg="#f0f0f0")
        button_frame.grid(row=2, column=0, columnspan=2, pady=15)
        
        self.stop_button = tk.Button(
            button_frame,
            text="STOP!",
            command=self.stop_clicking,
            width=12,
            height=2,
            font=("Segoe UI", 10),
            state=tk.DISABLED,
            bg="white",
            relief=tk.RAISED
        )
        self.stop_button.pack(side=tk.LEFT, padx=10)
        
        self.start_button = tk.Button(
            button_frame,
            text="START",
            command=self.start_clicking,
            width=12,
            height=2,
            font=("Segoe UI", 10, "bold"),
            bg="white",
            relief=tk.RAISED
        )
        self.start_button.pack(side=tk.LEFT, padx=10)
        
        # Status label
        self.status_label = tk.Label(
            main_frame,
            text="Status: Idle | Waiting for Minecraft window...",
            bg="#f0f0f0",
            font=("Segoe UI", 9),
            fg="#666"
        )
        self.status_label.grid(row=3, column=0, columnspan=2, pady=(0, 10))
        
    def find_minecraft_window(self):
        """Find Minecraft/Lunar Client window"""
        def callback(hwnd, windows):
            if win32gui.IsWindowVisible(hwnd):
                title = win32gui.GetWindowText(hwnd)
                # Support Lunar Client, regular Minecraft, and other clients
                if ("Minecraft" in title or "Lunar Client" in title) and ("1.8" in title or "Lunar" in title):
                    windows.append((hwnd, title))
            return True
        
        windows = []
        win32gui.EnumWindows(callback, windows)
        return windows[0] if windows else (None, None)
    
    def capture_window_screenshot(self, hwnd):
        """Capture screenshot of specific window"""
        try:
            # Get window dimensions
            rect = win32gui.GetWindowRect(hwnd)
            x, y, x2, y2 = rect
            
            # Capture the window - works across all monitors
            screenshot = ImageGrab.grab(bbox=(x, y, x2, y2), all_screens=True)
            
            if screenshot is None or screenshot.size[0] == 0 or screenshot.size[1] == 0:
                return None
                
            return cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
        except Exception as e:
            return None
    
    def detect_blaze(self, image):
        """Detect yellow/gold Blaze mob, avoiding the sword area in bottom right"""
        if image is None:
            return False
        
        try:
            # Get image dimensions
            height, width = image.shape[:2]
            
            # Check multiple regions to avoid sword in bottom right
            # Upper center (where Blaze head/body is)
            upper_center = image[int(height * 0.20):int(height * 0.50), 
                                int(width * 0.30):int(width * 0.70)]
            
            # Middle left (left side of Blaze, away from sword)
            middle_left = image[int(height * 0.30):int(height * 0.60), 
                               int(width * 0.20):int(width * 0.50)]
            
            # Center (main Blaze body)
            center = image[int(height * 0.25):int(height * 0.55), 
                          int(width * 0.35):int(width * 0.65)]
            
            # Check all regions
            regions = [upper_center, middle_left, center]
            
            for region in regions:
                if region.size == 0:
                    continue
                    
                # Convert to HSV for better color detection
                hsv = cv2.cvtColor(region, cv2.COLOR_BGR2HSV)
                
                # Define yellow/gold/orange color range for Blaze
                # Expanded to catch different lighting and monitor colors
                lower_yellow = np.array([10, 100, 100])  # Include more orange tones
                upper_yellow = np.array([40, 255, 255])  # Wider hue range
                
                # Create mask for yellow colors
                mask = cv2.inRange(hsv, lower_yellow, upper_yellow)
                
                # Count yellow pixels
                yellow_pixels = cv2.countNonZero(mask)
                total_pixels = region.shape[0] * region.shape[1]
                
                # If any region has enough yellow, Blaze is detected
                yellow_percentage = (yellow_pixels / total_pixels) * 100
                
                if yellow_percentage > 0.5:  # Even lower threshold for varied colors
                    return True
            
            return False
        except Exception as e:
            print(f"Error detecting blaze: {e}")
            return False
    
    def send_click_to_window(self, hwnd, button="left", hold=False):
        """Send click directly to window handle"""
        try:
            # Get window rect to calculate center point
            rect = win32gui.GetWindowRect(hwnd)
            width = rect[2] - rect[0]
            height = rect[3] - rect[1]
            
            # Click at center of window
            x = width // 2
            y = height // 2
            
            # Create lParam for position
            lParam = win32api.MAKELONG(x, y)
            
            if button == "left":
                if hold:
                    win32gui.PostMessage(hwnd, win32con.WM_LBUTTONDOWN, win32con.MK_LBUTTON, lParam)
                else:
                    win32gui.PostMessage(hwnd, win32con.WM_LBUTTONDOWN, win32con.MK_LBUTTON, lParam)
                    time.sleep(0.01)
                    win32gui.PostMessage(hwnd, win32con.WM_LBUTTONUP, 0, lParam)
            else:  # right
                if hold:
                    win32gui.PostMessage(hwnd, win32con.WM_RBUTTONDOWN, win32con.MK_RBUTTON, lParam)
                else:
                    win32gui.PostMessage(hwnd, win32con.WM_RBUTTONDOWN, win32con.MK_RBUTTON, lParam)
                    time.sleep(0.01)
                    win32gui.PostMessage(hwnd, win32con.WM_RBUTTONUP, 0, lParam)
        except Exception as e:
            print(f"Error sending click: {e}")
    
    def click_loop(self):
        """Main clicking loop with mob detection"""
        left_enabled = self.left_button_var.get()
        right_enabled = self.right_button_var.get()
        left_hold = self.left_hold_var.get()
        right_hold = self.right_hold_var.get()
        mob_detection_enabled = self.detect_mobs.get()
        
        try:
            left_delay = int(self.left_delay_var.get()) / 1000.0
        except:
            left_delay = 0.1
            
        try:
            right_delay = int(self.right_delay_var.get()) / 1000.0
        except:
            right_delay = 0.2
        
        last_left_click = 0
        last_right_click = 0
        last_detection_check = 0
        blaze_detected = False
        
        while self.clicking:
            current_time = time.time()
            
            # Check if window still exists
            if not win32gui.IsWindow(self.minecraft_hwnd):
                self.root.after(0, self.stop_clicking)
                self.root.after(0, lambda: self.status_label.config(
                    text="Status: Stopped | Minecraft window closed"
                ))
                break
            
            # Check for Blaze every 0.05 seconds if mob detection is enabled (faster response)
            if mob_detection_enabled and current_time - last_detection_check >= 0.05:
                screenshot = self.capture_window_screenshot(self.minecraft_hwnd)
                blaze_detected = self.detect_blaze(screenshot)
                last_detection_check = current_time
                
                # Update status
                if blaze_detected:
                    self.root.after(0, lambda: self.status_label.config(
                        text="Status: Running | Blaze DETECTED - Clicking!",
                        fg="orange"
                    ))
                else:
                    self.root.after(0, lambda: self.status_label.config(
                        text="Status: Running | Waiting for Blaze...",
                        fg="blue"
                    ))
            
            # Determine if we should click
            should_click = not mob_detection_enabled or blaze_detected
            
            # Hold mode - send once and keep held when mob detected
            if should_click:
                if left_enabled and left_hold and current_time - last_left_click >= 1.0:
                    self.send_click_to_window(self.minecraft_hwnd, "left", hold=True)
                    last_left_click = current_time
                if right_enabled and right_hold and current_time - last_right_click >= 1.0:
                    self.send_click_to_window(self.minecraft_hwnd, "right", hold=True)
                    last_right_click = current_time
            
            # Left click
            if should_click and left_enabled and not left_hold:
                if current_time - last_left_click >= left_delay:
                    self.send_click_to_window(self.minecraft_hwnd, "left", hold=False)
                    last_left_click = current_time
            
            # Right click
            if should_click and right_enabled and not right_hold:
                if current_time - last_right_click >= right_delay:
                    self.send_click_to_window(self.minecraft_hwnd, "right", hold=False)
                    last_right_click = current_time
            
            time.sleep(0.001)  # Small sleep to prevent CPU spinning
    
    def countdown_timer(self, seconds_left, window_title):
        """Countdown timer before starting"""
        if seconds_left > 0:
            self.status_label.config(
                text=f"Status: Starting in {seconds_left}... | Target: {window_title}",
                fg="orange"
            )
            self.root.after(1000, lambda: self.countdown_timer(seconds_left - 1, window_title))
        else:
            self.countdown_active = False
            self.status_label.config(
                text=f"Status: Running | Target: {window_title}",
                fg="green"
            )
            # Start clicking thread
            self.click_thread = threading.Thread(target=self.click_loop, daemon=True)
            self.click_thread.start()
    
    def start_clicking(self):
        """Start the auto-clicker with 5-second countdown"""
        if self.countdown_active:
            return
        
        # Find Minecraft window
        result = self.find_minecraft_window()
        
        if isinstance(result, tuple):
            self.minecraft_hwnd, window_title = result
        else:
            self.minecraft_hwnd = result
            window_title = None
        
        if not self.minecraft_hwnd:
            self.status_label.config(
                text="Status: Error | Minecraft/Lunar Client window not found!",
                fg="red"
            )
            return
        
        if not window_title:
            window_title = win32gui.GetWindowText(self.minecraft_hwnd)
        
        # Disable start button and enable stop button
        self.start_button.config(state=tk.DISABLED)
        self.stop_button.config(state=tk.NORMAL)
        
        # Set clicking flag and start countdown
        self.clicking = True
        self.countdown_active = True
        self.countdown_timer(5, window_title)
    
    def stop_clicking(self):
        """Stop the auto-clicker"""
        self.clicking = False
        
        # Release any held buttons
        if self.minecraft_hwnd and win32gui.IsWindow(self.minecraft_hwnd):
            try:
                rect = win32gui.GetWindowRect(self.minecraft_hwnd)
                width = rect[2] - rect[0]
                height = rect[3] - rect[1]
                x = width // 2
                y = height // 2
                lParam = win32api.MAKELONG(x, y)
                
                win32gui.PostMessage(self.minecraft_hwnd, win32con.WM_LBUTTONUP, 0, lParam)
                win32gui.PostMessage(self.minecraft_hwnd, win32con.WM_RBUTTONUP, 0, lParam)
            except:
                pass
        
        self.start_button.config(state=tk.NORMAL)
        self.stop_button.config(state=tk.DISABLED)
        self.status_label.config(
            text="Status: Stopped",
            fg="#666"
        )

def main():
    root = tk.Tk()
    app = MinecraftAutoClicker(root)
    root.mainloop()

if __name__ == "__main__":
    main()
