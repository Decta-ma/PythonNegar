import win32con
import time
import customtkinter as ctk
import win32com.client
import win32gui

TOP_OFFSET = 75
COLLAPSED_HEIGHT = 30
WORD_WINDOW_CLASS = "OpusApp"
WORD_MAXIMIZED = 1  # wdWindowStateMaximize
BAR_HEIGHT = 120


def open_word_maximized():
    word = win32com.client.Dispatch("Word.Application")
    word.Visible = True
    word.WindowState = WORD_MAXIMIZED
    return word


def get_word_hwnd():
    return win32gui.FindWindow(WORD_WINDOW_CLASS, None)


def get_word_rect(hwnd):
    left, top, right, bottom = win32gui.GetWindowRect(hwnd)
    return left, top, right - left, bottom - top


def place_bar(bar, hwnd):
    x, y, width, _ = get_word_rect(hwnd)
    height = BAR_HEIGHT if bar.expanded else COLLAPSED_HEIGHT
    bar.geometry(f"{width}x{height}+{x}+{y + TOP_OFFSET}")


def toggle_bar(bar, hwnd, button):
    bar.expanded = not bar.expanded
    button.configure(text="▲" if bar.expanded else "▼")
    place_bar(bar, hwnd)


def attach_to_word(bar, word_hwnd):
    bar.update_idletasks()
    bar_hwnd = win32gui.GetParent(bar.winfo_id()) or bar.winfo_id()
    win32gui.SetWindowLong(bar_hwnd, win32con.GWL_HWNDPARENT, word_hwnd)


def follow_word(bar, word_hwnd):
    if not win32gui.IsWindow(word_hwnd):
        bar.destroy()
        return
    if not win32gui.IsIconic(word_hwnd):
        place_bar(bar, word_hwnd)
    bar.after(100, follow_word, bar, word_hwnd)

def run_bar_test():
    open_word_maximized()
    time.sleep(2)
    hwnd = get_word_hwnd()

    bar = ctk.CTk()
    bar.overrideredirect(True)
    bar.expanded = True

    toggle = ctk.CTkButton(bar, text="▲", height=26)
    toggle.configure(command=lambda: toggle_bar(bar, hwnd, toggle))
    toggle.pack(fill="x")

    ctk.CTkLabel(bar, text="PythonNegar").pack(expand=True)
    ctk.CTkButton(bar, text="Close", command=bar.destroy).pack(pady=5)

    place_bar(bar, hwnd)
    attach_to_word(bar, hwnd)
    follow_word(bar, hwnd)
    bar.mainloop()

if __name__ == "__main__":
    run_bar_test()