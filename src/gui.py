import os
import tkinter as tk
import warnings
from pathlib import Path
from tkinter import filedialog, messagebox

import customtkinter as ctk
from Wastewater_Analysis_RCPHL.src.load_config import load_target_config
from Wastewater_Analysis_RCPHL.src.main import pipeline
from PIL import (
    Image,
    ImageTk,
)

#################################################################
                # 1. APPLICATION CONFIGURATION
#################################################################

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

#import config
#TODO: MODIFY BEFORE USE
YAML_PATH = r'\\SERVER-NAME\SHARE-NAME\Folder\Subfolder\Wastewater\CONFIGURATION\config.yaml'

config = load_target_config(YAML_PATH)

#Canvas is not DPI-scaled by CustomTkinter, so turn scaling off to keep the image and the widgets lined up on every monitor. 
#Trade-off: the window will look smaller on high-DPI screens.
ctk.set_widget_scaling(1.0)
ctk.set_window_scaling(1.0)

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

WIN_W, WIN_H = 800, 550

COLORS = {
    "frame": "#796E6E",
    "primary": "#2864A5",
    "primary_hover": "#194675",
    "secondary": "#BDBBBB",
    "secondary_hover": "#999999",
    "text": "#333333",            #darkened from #A7A4A4 for readability
    "button-field_text": "#000000",
    "muted_text": "#666666",
    "border": "#B8D7FF",
}

FONTS = {
    "title": ("Segoe UI", 20, "bold"),
    "heading": ("Segoe UI", 14, "bold"),
    "default": ("Segoe UI", 12),
    "small": ("Segoe UI", 10),
}

#################################################################
      # 2. BACKGROUND IMAGE (picture + translucent panel)
#################################################################

def create_transluscent_panel(width: int, height: int, opacity: int = 190):
    
    panel = Image.new("RGBA", (width, height), (255, 255, 255, 0))
    overlay = Image.new("RGBA", (width, height), (255, 255, 255, opacity))
    panel.alpha_composite(overlay)
    
    return panel

#Frosted panel produces a similar effect. Up to aesthetic preference.
# def apply_frosted_panel(img, x, y, w, h, blur=6, opacity=200):
#     region = img.crop((x, y, x + w, y + h)).filter(ImageFilter.GaussianBlur(blur))
#     img.paste(region, (x, y))
#     img.alpha_composite(Image.new("RGBA", (w, h), (255, 255, 255, opacity)), (x, y))

background_path = Path(__file__).parent / "assets" / "WW_Picture.png"

background = Image.open(background_path).convert("RGBA")
background = background.resize((WIN_W, WIN_H))        # match the window exactly

panel = create_transluscent_panel(740, 490, opacity=220)
background.alpha_composite(panel, (30, 30))

#for frosted panel
# apply_frosted_panel(background, 30, 30, 740, 490, blur=3, opacity=150)

def bg_color_at(x, y, w, h):
    """
    Average color of the background under a widget, as a hex string.
    Used so the rounded corners of CTk widgets blend into the image.
    """
    r, g, b, _ = background.crop((x, y, x + w, y + h)).resize((1, 1)).getpixel((0, 0))
    return f"#{r:02x}{g:02x}{b:02x}"

#################################################################
                # 3. REUSABLE WIDGET FACTORIES
#################################################################

def create_button(parent, text, command, primary=False, width=150):
    if primary:
        button_color = COLORS["primary"]
        hover_color = COLORS["primary_hover"]
        text_color = "#FFFFFF"
    else:
        button_color = COLORS["secondary"]
        hover_color = COLORS["secondary_hover"]
        text_color = COLORS["text"]

    return ctk.CTkButton(
        master=parent,
        text=text,
        command=command,
        width=width,
        height=35,
        fg_color=button_color,
        hover_color=hover_color,
        text_color=text_color,
        font=FONTS["default"],
        corner_radius=6,
    )


def create_entry(parent, width=350):
    return ctk.CTkEntry(
        master=parent,
        width=width,
        height=35,
        fg_color="#FFFFFF",
        text_color=COLORS["button-field_text"],
        border_color=COLORS["border"],
        font=FONTS["default"],
        corner_radius=6,
    )

#################################################################
                # 4. APPLICATION WINDOW + CANVAS
#################################################################

main = ctk.CTk()
main.title("Wastewater Analysis Tool v1.0")
main.geometry(f"{WIN_W}x{WIN_H}")
main.resizable(False, False)       # canvas layouts use fixed positions

canvas = tk.Canvas(main, width=WIN_W, height=WIN_H, highlightthickness=0, bd=0)
canvas.pack(fill="both", expand=True)

bg_photo = ImageTk.PhotoImage(background)     # keep a reference or it vanishes
canvas.create_image(0, 0, image=bg_photo, anchor="nw")


def place_widget(widget, x, y):
    """
    Put a CTk widget on the canvas at (x, y), with corners matching the image.
    """
    w, h = widget.cget("width"), widget.cget("height")
    widget.configure(bg_color=bg_color_at(x, y, w, h))
    canvas.create_window(x, y, window=widget, anchor="nw")

#################################################################
                 # 5. APPLICATION FUNCTIONS
#################################################################

def close():
    main.destroy()

def select_file(target_entry):
    file_path = filedialog.askopenfilename(
        parent=main,
        title="Select a file",
        filetypes=[
            ("Excel Files", "*.xlsx"),
            ("CSV Data", "*.csv"),
            ("All Files", "*.*"),
        ],
    )

    if file_path:
        target_entry.delete(0, "end")
        target_entry.insert(0, file_path)

def run_analysis():
    specimen_log_path = log_path_entry.get().strip()
    raw_data_path = data_path_entry.get().strip()
    analyst = analyst_dropdown.get().strip()

    #catching empty paths
    if not specimen_log_path or not raw_data_path:
        messagebox.showwarning(
            parent=main,
            title="Missing Files",
            message="Please select both a Specimen Log and Raw QX600 Data File.",
        )
        return

    #ensuring analyst is present
    if not analyst:
        messagebox.showwarning(
            parent=main,
            title="No Analyst Selected",
            message="Please select an analyst for reporting purposes."
        )

    try:
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
        
            pipeline(
                input_log=specimen_log_path,
                raw_data_input=raw_data_path,
                config=config, 
                cdph_output_dir=config["output_paths"]["cdph"], 
                epi_output_dir=config["output_paths"]["epi"],
                analyst_name = analyst
                )

        if caught:
            warning_text = "\n".join(str(warn.message) for warn in caught)
            #display warning text to user.
            messagebox.showwarning(
                parent=main,
                title="Analysis Complete with Warnings",
                message=warning_text
                )
        else:
            #display success message to user. 
            messagebox.showinfo(
                parent=main,
                title="Analysis Complete",
                message="Analysis has completed successfully!",
            )

    #if an error is encountered display the error to user
    except Exception as error:
        messagebox.showerror(
            parent=main,
            title="Analysis Failed",
            message=f"An error occurred:\n\n{error}",
        )

#################################################################
# 6. GUI LAYOUT
# Text is drawn straight onto the canvas for a true transparent
# effect

# Widgets are placed at fixed x/y coordinates inside the panel,
# which spans x = 30-770 and y = 30-520.
#################################################################

LEFT = 65          #left edge of content
ENTRY_W = 540      #entry width
BROWSE_W = 120     #browse button width
GAP = 10

# Title
canvas.create_text(WIN_W // 2, 85, text="Wastewater Analysis Tool",
                   font=FONTS["title"], fill=COLORS["text"])
canvas.create_text(WIN_W // 2, 115, text="QX600 Digital PCR Data Processing",
                   font=FONTS["default"], fill=COLORS["muted_text"])

#Instructions (plain canvas text instead of a textbox, so it stays see-through)
canvas.create_text(
    LEFT, 150, anchor="nw", width=670,
    font=FONTS["small"], fill=COLORS["text"],
    text=(
        "Instructions for Use:\n\n"
        "1. Upload Specimen Log (.xlsx).\n"
        "2. Upload Raw QX600 Data File (.xlsx or .csv).\n"
        "3. Select Analyst from Dropdown.\n"
        "4. Click Analyze to begin processing."
    ),
)

#Specimen Log row
canvas.create_text(LEFT, 275, text="Specimen Log", anchor="w",
                   font=FONTS["heading"], fill=COLORS["text"])

log_path_entry = create_entry(canvas, width=ENTRY_W)
place_widget(log_path_entry, LEFT, 295)

log_browse = create_button(canvas, "Browse...",
                           lambda: select_file(log_path_entry), width=BROWSE_W)
place_widget(log_browse, LEFT + ENTRY_W + GAP, 295)

#Raw Data row
canvas.create_text(LEFT, 355, text="Raw QX600 Data", anchor="w",
                   font=FONTS["heading"], fill=COLORS["text"])

data_path_entry = create_entry(canvas, width=ENTRY_W)
place_widget(data_path_entry, LEFT, 375)

data_browse = create_button(canvas, "Browse...",
                            lambda: select_file(data_path_entry), width=BROWSE_W)
place_widget(data_browse, LEFT + ENTRY_W + GAP, 375)

#adding analyst dropdown for reporting
analyst_dropdown = ctk.CTkComboBox(canvas, values = list(config["analysts"]), width = 180, height = 35,
                                 state="readonly", font=FONTS["default"],
                                 text_color=COLORS["button-field_text"],
                                 fg_color="#FFFFFF", border_color=COLORS["border"])

canvas.create_text(LEFT, 435, text="Select Analyst", anchor="w",
                   font=FONTS["heading"], fill=COLORS["text"])
place_widget(analyst_dropdown, LEFT, 455)


#Action buttons (right-aligned to x=735)
cancel_btn = create_button(canvas, 
                           "Cancel", 
                           close, 
                           width=110)
place_widget(cancel_btn, 735 - 110, 455)

analyze_btn = create_button(canvas, 
                            "Analyze", 
                            run_analysis, 
                            primary=True, 
                            width=140)
place_widget(analyze_btn, 735 - 110 - GAP - 140, 455)

#################################################################
                # 7. START APPLICATION
#################################################################

if __name__ == "__main__":
    main.mainloop()