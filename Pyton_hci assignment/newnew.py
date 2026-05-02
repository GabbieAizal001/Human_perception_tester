import customtkinter as ctk
import tkinter as tk
from PIL import Image, ImageTk, ImageEnhance
import time
import csv
import random
from tkinter import messagebox
import os

# -------------------------------
# APP SETUP
# -------------------------------
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

app = ctk.CTk()
app.title("Human Perception & Performance Tester")
app.geometry("1100x850")

# -------------------------------
# GLOBAL VARIABLES
# -------------------------------
contrast_mode = "High"
size_mode = "Medium"
brightness_level = 1.0
current_task = ""
start_time = 0
illusion_image_original = None
illusion_image_display = None
ease_var = tk.StringVar(value="") 

# List to keep track of widgets that need color updates
text_widgets = []
radio_buttons = []

CSV_FILE = "performance_data.csv"

if not os.path.exists(CSV_FILE):
    with open(CSV_FILE, "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["Visual Condition", "Task Type", "Time Taken (seconds)", "Ease of Use (1-5)"])

# -------------------------------
# HELPER FUNCTIONS
# -------------------------------
def refresh_ease_rating():
    ease_var.set("")

# -------------------------------
# UI FRAME
# -------------------------------
main_frame = ctk.CTkFrame(app, corner_radius=25)
main_frame.pack(fill="both", expand=True, padx=20, pady=20)

title_label = ctk.CTkLabel(main_frame, text="Human Perception & Performance Tester", font=("Arial", 28, "bold"))
title_label.pack(pady=10)
text_widgets.append(title_label)

instruction_label = ctk.CTkLabel(main_frame, text="Select a task to begin", font=("Arial", 18))
instruction_label.pack(pady=5)
text_widgets.append(instruction_label)

canvas = tk.Canvas(main_frame, width=900, height=400, highlightthickness=0, bg="#EAEAEA")
canvas.pack(pady=10)

# -------------------------------
# VISUAL CONTROLS
# -------------------------------
def apply_contrast(mode):
    global contrast_mode
    contrast_mode = mode
    refresh_ease_rating() 

    # HCI Color Mapping
    colors = {"High": "#000000", "Medium": "#444444", "Low": "#ffffff"}
    # Use dark gray for "Low" contrast text to ensure 4.5:1 contrast ratio on white
    text_colors = {"High": "#ffffff", "Medium": "#ffffff", "Low": "#2b2b2b"}

    bg_color = colors[mode]
    txt_color = text_colors[mode]

    main_frame.configure(fg_color=bg_color)
    canvas.configure(bg=bg_color)
    
    # Update all standard labels
    for widget in text_widgets:
        widget.configure(text_color=txt_color)
    
    # Update all radio button text colors
    for rb in radio_buttons:
        rb.configure(text_color=txt_color)

def apply_size(mode):
    global size_mode
    size_mode = mode
    refresh_ease_rating() 

    if mode == "Small":
        title_label.configure(font=("Arial", 20, "bold"))
        instruction_label.configure(font=("Arial", 14))
    elif mode == "Medium":
        title_label.configure(font=("Arial", 28, "bold"))
        instruction_label.configure(font=("Arial", 18))
    else:
        title_label.configure(font=("Arial", 36, "bold"))
        instruction_label.configure(font=("Arial", 24))

    if current_task == "Identification" and illusion_image_original:
        update_illusion_image()

def adjust_brightness(value):
    global brightness_level
    brightness_level = float(value)
    refresh_ease_rating() 
    if illusion_image_original:
        update_illusion_image()

# -------------------------------
# TASKS & LOGGING
# -------------------------------
def start_identification_task():
    global current_task, illusion_image_original
    current_task = "Identification"
    instruction_label.configure(text="What do you see in the image below?")
    canvas.delete("all")
    refresh_ease_rating()
    try:
        illusion_image_original = Image.open("illusion.png").convert("RGB")
        update_illusion_image()
    except Exception as e:
        messagebox.showerror("Error", f"Could not load illusion.png: {e}")

def update_illusion_image():
    global illusion_image_display
    img = illusion_image_original.copy()
    resizes = {"Small": (250, 250), "Medium": (350, 350), "Large": (500, 500)}
    img = img.resize(resizes[size_mode])
    img = ImageEnhance.Brightness(img).enhance(brightness_level)
    illusion_image_display = ImageTk.PhotoImage(img)
    canvas.delete("all")
    canvas.image = illusion_image_display 
    canvas.create_image(450, 200, image=illusion_image_display)

def submit_identification():
    if not ease_var.get():
        messagebox.showwarning("Incomplete", "Please select an Ease of Use rating first!")
        return
    log_data(0, ease_var.get())
    messagebox.showinfo("Saved", "Identification recorded!")

def start_target_task():
    global current_task, start_time
    current_task = "Target Hitting"
    canvas.delete("all")
    refresh_ease_rating()
    instruction_label.configure(text="Click the red target as fast as possible!")
    t_size = random.choice([40, 70, 120])
    x, y = random.randint(50, 750), random.randint(50, 280)
    canvas.create_oval(x, y, x + t_size, y + t_size, fill="#FF6BF0", outline="white", tags="target")
    canvas.tag_bind("target", "<Button-1>", target_clicked)
    start_time = time.time()

def target_clicked(event):
    if not ease_var.get():
        messagebox.showwarning("Incomplete", "Please select an Ease of Use rating first!")
        return
    log_data(round(time.time() - start_time, 4), ease_var.get())
    messagebox.showinfo("Result", "Target hit logged!")
    canvas.delete("target")

def log_data(time_taken, rating):
    cond = f"Contrast: {contrast_mode}, Size: {size_mode}, Brightness: {round(brightness_level,2)}"
    with open(CSV_FILE, "a", newline="") as file:
        writer = csv.writer(file)
        writer.writerow([cond, current_task, time_taken, rating])

# -------------------------------
# CONTROLS PANEL
# -------------------------------
controls = ctk.CTkFrame(main_frame, corner_radius=20)
controls.pack(pady=10)

# Contrast
clbl = ctk.CTkLabel(controls, text="Contrast")
clbl.grid(row=0, column=0, padx=10)
text_widgets.append(clbl)
for i, m in enumerate(["High", "Medium", "Low"]):
    ctk.CTkButton(controls, text=m, corner_radius=20, width=100,
                  command=lambda mode=m: apply_contrast(mode)).grid(row=0, column=i+1, padx=5, pady=5)

# Size
slbl = ctk.CTkLabel(controls, text="Size")
slbl.grid(row=1, column=0, padx=10)
text_widgets.append(slbl)
for i, m in enumerate(["Small", "Medium", "Large"]):
    ctk.CTkButton(controls, text=m, corner_radius=20, width=100,
                  command=lambda mode=m: apply_size(mode)).grid(row=1, column=i+1, padx=5, pady=5)

# Brightness
blbl = ctk.CTkLabel(controls, text="Brightness")
blbl.grid(row=2, column=0, padx=10)
text_widgets.append(blbl)
brightness_slider = ctk.CTkSlider(controls, from_=0.3, to=1.5, command=adjust_brightness)
brightness_slider.set(1.0)
brightness_slider.grid(row=2, column=1, columnspan=3, sticky="ew", padx=10, pady=5)

# Task Action Buttons
btn_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
btn_frame.pack(pady=10)
ctk.CTkButton(btn_frame, text="Start ID Task", corner_radius=25, fg_color="#4ECDC4", 
              text_color="black", command=start_identification_task).grid(row=0, column=0, padx=10)
ctk.CTkButton(btn_frame, text="Submit ID", corner_radius=25, fg_color="#556270", 
              command=submit_identification).grid(row=0, column=1, padx=10)
ctk.CTkButton(btn_frame, text="Start Target Task", corner_radius=25, fg_color="#FF6BD3", 
              command=start_target_task).grid(row=0, column=2, padx=10)

# -------------------------------
# RADIO BUTTONS FOR EASE RATING
# -------------------------------
rating_lbl = ctk.CTkLabel(main_frame, text="Rate Ease of Use (1 = Hard, 5 = Easy)", font=("Arial", 16, "bold"))
rating_lbl.pack(pady=(10, 5))
text_widgets.append(rating_lbl)

radio_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
radio_frame.pack(pady=5)

for i in range(1, 6):
    rb = ctk.CTkRadioButton(
        radio_frame, 
        text=str(i), 
        variable=ease_var, 
        value=str(i), 
        width=50,
        fg_color="#1f538d",      # Deep blue for high contrast on light/dark
        hover_color="#14375e",   # Feedback on hover
        border_color="#1f538d"
    )
    rb.grid(row=0, column=i-1, padx=15)
    radio_buttons.append(rb)

# Initialize with High Contrast colors
apply_contrast("High")

app.mainloop()