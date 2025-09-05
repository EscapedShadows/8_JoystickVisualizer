import pygame
import tkinter as tk

pygame.init()
pygame.joystick.init()
joystick = pygame.joystick.Joystick(0)
joystick.init()

num_axes = joystick.get_numaxes()
num_buttons = joystick.get_numbuttons()

root = tk.Tk()
root.title(f"Joystick: {joystick.get_name()}")

axes_frame = tk.Frame(root, padx=10, pady=10)
axes_frame.pack(side=tk.LEFT, fill=tk.BOTH)
buttons_frame = tk.Frame(root, padx=10, pady=10)
buttons_frame.pack(side=tk.RIGHT, fill=tk.BOTH)

axis_labels = []
tk.Label(axes_frame, text="Axes", font=("Arial", 14, "bold")).pack()
for i in range(num_axes):
    label = tk.Label(axes_frame, text=f"Axis {i}: 0.000", font=("Arial", 12))
    label.pack(anchor="w")
    axis_labels.append(label)

button_labels = []
tk.Label(buttons_frame, text="Buttons", font=("Arial", 14, "bold")).pack()
for i in range(num_buttons):
    label = tk.Label(buttons_frame, text=f"Button {i}: Released", font=("Arial", 12))
    label.pack(anchor="w")
    button_labels.append(label)

def update_joystick():
    pygame.event.pump()
    for i in range(num_axes):
        value = joystick.get_axis(i)
        axis_labels[i].config(text=f"Axis {i}: {value:>6.3f}")
    for i in range(num_buttons):
        state = joystick.get_button(i)
        status = "Pressed" if state else "Released"
        button_labels[i].config(text=f"Button {i}: {status}")
    root.after(50, update_joystick)

update_joystick()
root.mainloop()