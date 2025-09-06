import darkdetect_patch as darkdetect
import customtkinter as ctk
import pygame

pygame.init()
pygame.joystick.init()

ctk.set_appearance_mode(darkdetect.theme().lower())

app = ctk.CTk()
app.geometry("400x600")
app.title("Joystick Visualizer")

# Use ThemeManager to get frame background color
bg_color = ctk.ThemeManager.theme["CTkFrame"]["fg_color"]

# Global storage
joystick_refs = []  # list of pygame.joystick.Joystick objects
current_selection_index = None  # selected joystick index

axis_labels = []
button_labels = []


def update_joysticks(js_element: ctk.CTkComboBox):
    """Update combo box values while preserving selection."""
    global joystick_refs, current_selection_index

    # Remember current joystick object
    selected_joystick = None
    if current_selection_index is not None and current_selection_index < len(joystick_refs):
        selected_joystick = joystick_refs[current_selection_index]

    # Rebuild joystick list
    joystick_refs = []
    values = []
    for i in range(pygame.joystick.get_count()):
        joystick = pygame.joystick.Joystick(i)
        joystick.init()
        joystick_refs.append(joystick)
        values.append(f"{i}: {joystick.get_name()}")

    js_element.configure(values=values)

    # Restore selection
    if selected_joystick and selected_joystick in joystick_refs:
        current_selection_index = joystick_refs.index(selected_joystick)
    elif current_selection_index is not None and current_selection_index < len(joystick_refs):
        pass  # keep index if still valid
    else:
        current_selection_index = 0 if joystick_refs else None

    if current_selection_index is not None:
        js_element.set(f"{current_selection_index}: {joystick_refs[current_selection_index].get_name()}")
        setup_joystick_display(joystick_refs[current_selection_index])
    else:
        js_element.set("")


def setup_joystick_display(joystick):
    """Create axis and button labels for the selected joystick."""
    global axis_labels, button_labels

    # Clear previous labels
    for widget in axes_frame.winfo_children():
        widget.destroy()
    for widget in buttons_frame.winfo_children():
        widget.destroy()
    axis_labels.clear()
    button_labels.clear()

    # Axes
    tk_label = ctk.CTkLabel(axes_frame, text="Axes", font=ctk.CTkFont(size=14, weight="bold"))
    tk_label.pack(anchor="w", pady=(0, 5))
    for i in range(joystick.get_numaxes()):
        label = ctk.CTkLabel(axes_frame, text=f"Axis {i}: 0.000")
        label.pack(anchor="w")
        axis_labels.append(label)

    # Buttons
    tk_label = ctk.CTkLabel(buttons_frame, text="Buttons", font=ctk.CTkFont(size=14, weight="bold"))
    tk_label.pack(anchor="w", pady=(0, 5))
    for i in range(joystick.get_numbuttons()):
        label = ctk.CTkLabel(buttons_frame, text=f"Button {i}: Released")
        label.pack(anchor="w")
        button_labels.append(label)


def joystick_selected(choice):
    """Handle joystick selection and provide joystick reference."""
    global current_selection_index
    if choice:
        index_str, name = choice.split(": ", 1)
        index = int(index_str)
        current_selection_index = index
        joystick = joystick_refs[index]
        setup_joystick_display(joystick)


# Combo box for joystick selection
joystick_selector = ctk.CTkComboBox(app, values=[], command=joystick_selected)
joystick_selector.grid(row=0, column=0, columnspan=2, pady=20, padx=20, sticky="ew")

# Scrollable frames for axes and buttons
axes_frame = ctk.CTkScrollableFrame(
    app,
    scrollbar_fg_color=bg_color,
    scrollbar_button_color=bg_color,
    scrollbar_button_hover_color=bg_color
)
buttons_frame = ctk.CTkScrollableFrame(
    app,
    scrollbar_fg_color=bg_color,
    scrollbar_button_color=bg_color,
    scrollbar_button_hover_color=bg_color
)

axes_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)
buttons_frame.grid(row=1, column=1, sticky="nsew", padx=10, pady=10)
app.grid_rowconfigure(1, weight=1)
app.grid_columnconfigure(0, weight=1)
app.grid_columnconfigure(1, weight=1)

# Initial population
update_joysticks(joystick_selector)


def update_joystick_values():
    """Update axes and button labels with live joystick data."""
    if current_selection_index is not None and current_selection_index < len(joystick_refs):
        joystick = joystick_refs[current_selection_index]
        pygame.event.pump()
        for i, label in enumerate(axis_labels):
            value = joystick.get_axis(i)
            label.configure(text=f"Axis {i}: {value:>6.3f}")
        for i, label in enumerate(button_labels):
            state = joystick.get_button(i)
            status = "Pressed" if state else "Released"
            label.configure(text=f"Button {i}: {status}")
    app.after(50, update_joystick_values)


# Poll pygame events for joystick add/remove
def poll_pygame_events():
    for event in pygame.event.get():
        if event.type == pygame.JOYDEVICEADDED:
            update_joysticks(joystick_selector)
        elif event.type == pygame.JOYDEVICEREMOVED:
            update_joysticks(joystick_selector)
    app.after(100, poll_pygame_events)


app.after(50, update_joystick_values)
app.after(100, poll_pygame_events)
app.mainloop()