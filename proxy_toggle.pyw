"""
Proxy Toggle - Windows System Tray App
=======================================
Green icon  = Proxy ON  (Work WiFi)
Red icon    = Proxy OFF (Personal WiFi)

Left-click the tray icon  → toggle proxy
Right-click               → menu with status, toggle, quit

Requirements: pip install pystray Pillow
"""

import winreg
import ctypes
import pystray
from PIL import Image, ImageDraw

REGISTRY_PATH = r"Software\Microsoft\Windows\CurrentVersion\Internet Settings"


# ── Registry helpers ─────────────────────────────────────────────────────────

def get_proxy_enabled() -> bool:
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, REGISTRY_PATH) as key:
            val, _ = winreg.QueryValueEx(key, "ProxyEnable")
            return bool(val)
    except OSError:
        return False


def get_proxy_server() -> str:
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, REGISTRY_PATH) as key:
            val, _ = winreg.QueryValueEx(key, "ProxyServer")
            return val
    except OSError:
        return "Not configured"


def set_proxy_enabled(enabled: bool) -> None:
    with winreg.OpenKey(
        winreg.HKEY_CURRENT_USER, REGISTRY_PATH, 0, winreg.KEY_SET_VALUE
    ) as key:
        winreg.SetValueEx(key, "ProxyEnable", 0, winreg.REG_DWORD, int(enabled))

    # Tell Windows to apply the new settings immediately (no restart needed)
    wininet = ctypes.WinDLL("wininet")
    wininet.InternetSetOptionW(0, 39, 0, 0)  # INTERNET_OPTION_SETTINGS_CHANGED
    wininet.InternetSetOptionW(0, 37, 0, 0)  # INTERNET_OPTION_REFRESH


# ── Icon drawing ──────────────────────────────────────────────────────────────

def make_icon(enabled: bool) -> Image.Image:
    """Green circle = proxy on, Red circle = proxy off."""
    size = 64
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    fill = (30, 180, 30, 255) if enabled else (210, 40, 40, 255)
    draw.ellipse([4, 4, size - 4, size - 4], fill=fill, outline=(255, 255, 255, 160), width=3)
    return img


# ── Menu & toggle ─────────────────────────────────────────────────────────────

def toggle(icon: pystray.Icon, _item) -> None:
    new_state = not get_proxy_enabled()
    set_proxy_enabled(new_state)
    icon.icon  = make_icon(new_state)
    icon.title = _title(new_state)
    icon.menu  = _build_menu()


def _title(enabled: bool) -> str:
    return f"Proxy {'ON — Work WiFi' if enabled else 'OFF — Personal WiFi'}"


def _build_menu() -> pystray.Menu:
    enabled = get_proxy_enabled()
    server  = get_proxy_server()
    label   = "ON  (Work WiFi) ✓" if enabled else "OFF (Personal WiFi) ✓"

    return pystray.Menu(
        pystray.MenuItem(f"Proxy: {label}",   toggle, default=True),
        pystray.MenuItem(f"Server: {server}", None,   enabled=False),
        pystray.Menu.SEPARATOR,
        pystray.MenuItem("Toggle Proxy",      toggle),
        pystray.Menu.SEPARATOR,
        pystray.MenuItem("Quit",              lambda icon, _: icon.stop()),
    )


# ── Entry point ───────────────────────────────────────────────────────────────

def main() -> None:
    enabled = get_proxy_enabled()
    icon = pystray.Icon(
        name  = "proxy_toggle",
        icon  = make_icon(enabled),
        title = _title(enabled),
        menu  = _build_menu(),
    )
    icon.run()


if __name__ == "__main__":
    main()
