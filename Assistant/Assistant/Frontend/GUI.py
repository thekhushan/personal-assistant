import tkinter as tk
from PIL import Image, ImageTk, ImageSequence
import os

GRAPHICS_PATH = r"D:\Assistant\Frontend\Graphics"

class AIBotGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("JARVIS AI")
        self.root.configure(bg="white")
        self.root.state("zoomed")  # Fullscreen

        self.mic_state = False
        self.gif_mode = "center"
        self.frames = []
        self.chat_frame = None
        self.overlay_window = None
        self.current_gif_size = (300, 300)

        self.gif_label = tk.Label(self.root, bg="white")
        self.gif_label.place(relx=0.5, rely=0.4, anchor="center")
        self.load_gif_dynamic(os.path.join(GRAPHICS_PATH, "jarvis.gif.gif"), size=self.current_gif_size)

        self.mic_button = self.create_image_button("mic_off.png", 0, 0, self.toggle_mic, "mic")
        self.add_buttons()
        self.root.after(50, self.place_mic_below_gif)

    def load_gif_dynamic(self, gif_path, size):
        self.frames.clear()
        self.current_gif_size = size
        try:
            gif = Image.open(gif_path)
            self.frames = [
                ImageTk.PhotoImage(frame.copy().convert("RGBA").resize(size))
                for frame in ImageSequence.Iterator(gif)
            ]
        except Exception as e:
            print(f"Error loading GIF: {e}")
            return

        self.frame_index = 0
        self.animate_gif()

    def animate_gif(self):
        if self.frames:
            self.gif_label.configure(image=self.frames[self.frame_index])
            self.frame_index = (self.frame_index + 1) % len(self.frames)
            self.root.after(40, self.animate_gif)

    def place_mic_below_gif(self):
        if self.gif_mode == "center":
            self.mic_button.place(relx=0.5, rely=0.4, anchor="n", y=self.current_gif_size[1] // 2 + 20)
        else:
            self.mic_button.place(relx=1.0, rely=0.95, anchor="se", x=-10)

    def create_image_button(self, img_name, x, y, command, tag):
        try:
            img_path = os.path.join(GRAPHICS_PATH, img_name)
            img = Image.open(img_path).resize((50, 50))
            photo = ImageTk.PhotoImage(img)
            button = tk.Button(self.root, image=photo, bd=0, bg="white", activebackground="white", command=command)
            button.image = photo
            button.place(x=x, y=y)
            setattr(self, f"{tag}_button", button)
            return button
        except Exception as e:
            print(f"Error loading {img_name}: {e}")
            return None

    def create_gif_button(self, gif_path, x, y, command, tag):
        try:
            gif = Image.open(gif_path)
            frame = gif.copy().convert("RGBA").resize((50, 50))
            photo = ImageTk.PhotoImage(frame)
            button = tk.Button(self.root, image=photo, bd=0, bg="white", activebackground="white", command=command)
            button.image = photo
            button.place(x=x, y=y)
            setattr(self, f"{tag}_button", button)
            return button
        except Exception as e:
            print(f"Error loading GIF for button: {e}")
            return None

    def toggle_mic(self):
        self.mic_state = not self.mic_state
        new_img = "mic_on.png" if self.mic_state else "mic_off.png"
        img_path = os.path.join(GRAPHICS_PATH, new_img)
        img = Image.open(img_path).resize((50, 50))
        self.mic_button.image = ImageTk.PhotoImage(img)
        self.mic_button.configure(image=self.mic_button.image)
        print("Mic ON" if self.mic_state else "Mic OFF")

    def add_buttons(self):
        self.create_image_button("Home.png", 20, 20, self.go_home, "home")
        self.create_image_button("chat.png", 100, 20, self.show_chat, "chat")
        self.create_gif_button(os.path.join(GRAPHICS_PATH, "jarvis.gif.gif"), 180, 20, self.toggle_overlay, "overlay")

    def reset_ui(self):
        if self.chat_frame:
            self.chat_frame.destroy()
            self.chat_frame = None

        self.gif_mode = "center"
        self.load_gif_dynamic(os.path.join(GRAPHICS_PATH, "jarvis.gif.gif"), size=(300, 300))
        self.gif_label.place(relx=0.5, rely=0.4, anchor="center")
        self.place_mic_below_gif()
        print("UI reset to initial state.")

    def show_chat(self):
        if self.gif_mode != "corner":
            self.gif_mode = "corner"
            self.load_gif_dynamic(os.path.join(GRAPHICS_PATH, "jarvis.gif.gif"), size=(150, 150))
            self.gif_label.place(relx=1.0, rely=1.0, anchor="se", x=-10, y=-10)
            self.place_mic_below_gif()

        if not self.chat_frame:
            self.chat_frame = tk.Frame(self.root, bg="white")
            self.chat_frame.place(x=50, y=100, width=700, height=400)

            self.chat_log = tk.Text(self.chat_frame, bg="white", fg="black", wrap=tk.WORD)
            self.chat_log.pack(padx=10, pady=(10, 5), fill=tk.BOTH, expand=True)

            scroll = tk.Scrollbar(self.chat_log)
            scroll.pack(side=tk.RIGHT, fill=tk.Y)
            self.chat_log.config(yscrollcommand=scroll.set)
            scroll.config(command=self.chat_log.yview)

            self.chat_log.insert(tk.END, "User: Hello\nAI: Hi there! How can I help you?\n")

    def go_home(self):
        self.reset_ui()

    def toggle_overlay(self):
        if self.overlay_window and self.overlay_window.winfo_exists():
            self.overlay_window.destroy()
            self.overlay_window = None
            print("Overlay closed.")
            return

        self.overlay_window = tk.Toplevel(self.root)
        self.overlay_window.overrideredirect(True)
        self.overlay_window.attributes("-topmost", True)

        # Transparent background setup
        self.overlay_window.config(bg='pink')
        self.overlay_window.wm_attributes("-transparentcolor", "pink")

        screen_width = self.overlay_window.winfo_screenwidth()
        screen_height = self.overlay_window.winfo_screenheight()
        gif_size = (150, 150)
        x_pos = screen_width - gif_size[0] - 20
        y_pos = screen_height - gif_size[1] - 60
        self.overlay_window.geometry(f"{gif_size[0]}x{gif_size[1]}+{x_pos}+{y_pos}")

        label = tk.Label(self.overlay_window, bg="pink", bd=0)
        label.pack()

        frames = []
        gif_path = os.path.join(GRAPHICS_PATH, "jarvis.gif.gif")
        gif = Image.open(gif_path)
        for frame in ImageSequence.Iterator(gif):
            transparent_frame = frame.convert("RGBA").resize(gif_size)
            frames.append(ImageTk.PhotoImage(transparent_frame))

        def animate(index=0):
            if not self.overlay_window or not self.overlay_window.winfo_exists():
                return
            label.configure(image=frames[index])
            self.overlay_window.after(40, animate, (index + 1) % len(frames))

        animate()
        print("Overlay opened.")

if __name__ == "__main__":
    root = tk.Tk()
    app = AIBotGUI(root)
    root.mainloop()
