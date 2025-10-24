import time
import socket
import psutil
import subprocess
import re
import platform
import winsound
import threading
from plyer import notification
import pystray
from PIL import Image, ImageDraw

running = True  # Controls the monitor loop


def is_connected():
    """Check if the computer is connected to the internet."""
    try:
        socket.create_connection(("8.8.8.8", 53), timeout=2)
        return True
    except OSError:
        return False
def get_wifi_name():
    """Get Wi-Fi SSID (works on multilingual Windows)."""
    try:
        result = subprocess.check_output(["netsh", "wlan", "show", "interfaces"], text=True, stderr=subprocess.DEVNULL)
        # Find the first SSID line not containing BSSID
        matches = re.findall(r"SSID\s*:\s*(.+)", result)
        for ssid in matches:
            if ssid.strip() and not ssid.strip().lower().startswith("bssid"):
                return ssid.strip()
    except Exception:
        pass
    return None


def play_sound(disconnected=True):
    """Play a sound alert when Wi-Fi connects/disconnects."""
    if disconnected:
        for _ in range(2):
            winsound.Beep(900, 100)   # frequency, duration(ms)
            time.sleep(0.1)
    else:
        # three light, quick clicks for reconnect
         for _ in range(3):
            winsound.Beep(1200, 60)
            time.sleep(0.08)


def show_notification(title, message):
    """Display a desktop notification."""
    notification.notify(
        title=title,
        message=message,
        app_name="Wi-Fi Monitor",
        timeout=5
    )


def monitor_wifi():
    """Monitor Wi-Fi and alert user on connection changes."""
    global running
    was_connected = is_connected()
    ssid = get_wifi_name() if was_connected else None

    if was_connected:
        print(f"✅ Connected to {ssid or 'Unknown Network'}")
    else:
        print("❌ Not connected to the internet.")

    while running:
        connected = is_connected()
        current_ssid = get_wifi_name()

        if was_connected and not connected:
            print("⚠️ Disconnected from Wi-Fi!")
            show_notification("⚠️ Wi-Fi Disconnected", "Your system has lost internet connection.")
            play_sound(True)

        elif not was_connected and connected:
            print(f"✅ Reconnected to Wi-Fi: {current_ssid or 'Unknown'}")
            show_notification("✅ Wi-Fi Reconnected", f"Connected to {current_ssid or 'a network'}.")
            play_sound(False)

        was_connected = connected
        time.sleep(5)


def create_icon():
    """Create a small tray icon."""
    image = Image.new('RGB', (64, 64), color=(0, 102, 204))
    draw = ImageDraw.Draw(image)
    draw.ellipse((16, 16, 48, 48), fill=(255, 255, 255))
    return image


def start_tray_icon():
    """Run app silently in system tray."""
    icon = pystray.Icon("wifi_monitor")
    icon.icon = create_icon()
    icon.title = "Wi-Fi Monitor"

    def on_start(icon, item):
        global running
        if not running:
            running = True
            threading.Thread(target=monitor_wifi, daemon=True).start()

    def on_stop(icon, item):
        global running
        running = False

    def on_exit(icon, item):
        global running
        running = False
        icon.stop()

    icon.menu = pystray.Menu(
        pystray.MenuItem("Start Monitoring", on_start),
        pystray.MenuItem("Stop Monitoring", on_stop),
        pystray.MenuItem("Exit", on_exit)
    )

    threading.Thread(target=monitor_wifi, daemon=True).start()
    icon.run()


if __name__ == "__main__":
    print("📡 Wi-Fi Monitor running silently in system tray...")
    start_tray_icon()

