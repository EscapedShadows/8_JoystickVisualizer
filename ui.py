import darkdetect_patch as darkdetect
import customtkinter as ctk
import pygame

# Init pygame
pygame.init()
pygame.joystick.init()

ctk.set_appearance_mode(darkdetect.theme().lower())

app = ctk.CTk()
app.geometry("400x600")
app.title("Joystick Visualizer")

# Globals
joystick_refs = []
axis_labels = []
button_labels = []
current_selection = None

# Joystick update functions
def update_joysticks(js_element: ctk.CTkComboBox):
    global joystick_refs
    selected_joystick = None

    joystick_refs = []
    values = []
    for i in range(pygame.joystick.get_count()):
        joystick = pygame.joystick.Joystick(i)
        joystick.init()
        joystick_refs.append(joystick)
        values.append(f"{i+1}: {joystick.get_name()}")
    
    js_element.configure(values=values)
    if joystick_refs:
        setup_joystick_display(joystick_refs[0])
        global current_selection
        current_selection = joystick_refs[0]


def setup_joystick_display(joystick):
    global axis_labels, button_labels

    # Clear previous
    for widget in axes_frame.winfo_children():
        widget.destroy()
    for widget in buttons_frame.winfo_children():
        widget.destroy()
    axis_labels.clear()
    button_labels.clear()

    def get_scaled_font(frame, text="Axes"):
        frame_width = frame.winfo_width() or 200
        size = max(10, int(frame_width / 12))
        return ctk.CTkFont(size=size, weight="bold")
    
    # Axes header
    ctk.CTkLabel(axes_frame, text="Axes", font=get_scaled_font(axes_frame), anchor="center").pack(fill="x", pady=(0, 5))

    # Axis bars
    for i in range(joystick.get_numaxes()):
        bar_frame = ctk.CTkFrame(axes_frame, height=30, fg_color="black", corner_radius=5)
        bar_frame.pack(fill="x", pady=5)

        # Fill frame for positive/negative
        fill_frame = ctk.CTkFrame(bar_frame, height=30, fg_color="white", corner_radius=5, width=0)
        fill_frame.place(relx=0.5, rely=0.5, anchor="center")

        # Transparent text label on top
        value_label = ctk.CTkLabel(bar_frame, text=f"Axis {i+1}: 0.000", anchor="center")
        value_label.place(relx=0.5, rely=0.5, anchor="center")
        axis_labels.append((bar_frame, fill_frame, value_label))

    # Buttons header
    ctk.CTkLabel(buttons_frame, text="Buttons", font=get_scaled_font(buttons_frame), anchor="center").pack(fill="x", pady=(0, 5))

    for i in range(joystick.get_numbuttons()):
        label = ctk.CTkLabel(buttons_frame, text=f"Button {i+1}: Released", font=get_scaled_font(buttons_frame), anchor="center", text_color="red")
        label.pack(fill="x", pady=2)
        button_labels.append(label)

    # Resize fonts dynamically
    def resize_fonts(event):
        for _, _, lbl in axis_labels:
            lbl.configure(font=get_scaled_font(event.widget, lbl.cget("text")))
        for lbl in button_labels:
            lbl.configure(font=get_scaled_font(event.widget, lbl.cget("text")))

    axes_frame.bind("<Configure>", resize_fonts)
    buttons_frame.bind("<Configure>", resize_fonts)

def joystick_selected(choice):
    global current_selection
    if choice:
        index_str, name = choice.split(": ", 1)
        index = int(index_str) - 1
        joystick = joystick_refs[index]
        current_selection = joystick_refs[index]
        setup_joystick_display(joystick)

joystick_selector = ctk.CTkComboBox(app, values=[], command=joystick_selected)
joystick_selector.grid(row=0, column=0, columnspan=2, pady=20, padx=20, sticky="ew")

# Axes scrollable frame inside container
axes_container = ctk.CTkFrame(app)
axes_container.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)
axes_frame = ctk.CTkScrollableFrame(axes_container)
axes_frame.pack(fill="both", expand=True)

# Buttons scrollable frame inside container
buttons_container = ctk.CTkFrame(app)
buttons_container.grid(row=1, column=1, sticky="nsew", padx=10, pady=10)
buttons_frame = ctk.CTkScrollableFrame(buttons_container)
buttons_frame.pack(fill="both", expand=True)

# Configure weights
app.grid_rowconfigure(1, weight=1)
app.grid_columnconfigure(0, weight=1)
app.grid_columnconfigure(1, weight=1)

update_joysticks(joystick_selector)

# Joystick update loop
def update_joystick_values():
    global current_selection
    joystick = current_selection
    if current_selection is not None:
        pygame.event.pump()
        for i, (bar_frame, fill_frame, value_label) in enumerate(axis_labels):
            value = joystick.get_axis(i)
            value_label.configure(text=f"Axis {i+1}: {value:>6.3f}")

            bar_width = bar_frame.winfo_width() / 2
            fill_width = bar_width * abs(value)
            fill_frame.configure(width=fill_width)

            if value >= 0:
                fill_frame.place(relx=0.5, rely=0.5, anchor="w")
            else:
                fill_frame.place(relx=0.5, rely=0.5, anchor="e")

        for i, label in enumerate(button_labels):
            state = joystick.get_button(i)
            label.configure(text=f"Button {i+1}: {'Pressed' if state else 'Released'}", text_color="green" if state else "red")

    app.after(50, update_joystick_values)

# Poll for joystick connect / disconnect
def poll_pygame_events():
    for event in pygame.event.get():
        if event.type == pygame.JOYDEVICEADDED or event.type == pygame.JOYDEVICEREMOVED:
            update_joysticks(joystick_selector)
    app.after(500, poll_pygame_events)

app.after(50, update_joystick_values)
app.after(100, poll_pygame_events)
app.mainloop()