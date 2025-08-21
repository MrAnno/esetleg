import signal

import gi

# ruff: noqa: E402
gi.require_version("AppIndicator3", "0.1")
gi.require_version("Gtk", "3.0")

from importlib import resources
from gi.repository import AppIndicator3, Gtk, GLib
from pystemd.systemd1 import Unit


ESETLEG_ACTIVE_ICON_PATH = resources.files("esetleg.assets") / "eset.svg"
ESETLEG_INACTIVE_ICON_PATH = resources.files("esetleg.assets") / "noeset.svg"

ESETLEG_ACTIVE = False


def is_eea_active():
    try:
        with Unit(b"eea.service") as u:
            return u.Unit.ActiveState == b"active"
    except Exception:
        return False


def set_esetleg_icon(indicator, active):
    global ESETLEG_ACTIVE
    if ESETLEG_ACTIVE != active:
        ESETLEG_ACTIVE = active
        icon = (
            str(ESETLEG_ACTIVE_ICON_PATH) if active else str(ESETLEG_INACTIVE_ICON_PATH)
        )
        indicator.set_icon(icon)


def update_eea_state(indicator):
    if is_eea_active():
        set_esetleg_icon(indicator, True)
    else:
        set_esetleg_icon(indicator, False)


def quit(_):
    Gtk.main_quit()


def main() -> None:
    signal.signal(signal.SIGINT, lambda signum, frame: Gtk.main_quit())

    indicator = AppIndicator3.Indicator.new(
        "ESETleg",
        str(ESETLEG_INACTIVE_ICON_PATH),
        AppIndicator3.IndicatorCategory.APPLICATION_STATUS,
    )
    indicator.set_title("ESETleg")
    indicator.set_status(AppIndicator3.IndicatorStatus.ACTIVE)

    menu = Gtk.Menu()
    quit_item = Gtk.MenuItem(label="Quit")
    quit_item.connect("activate", quit)
    menu.append(quit_item)
    menu.show_all()

    indicator.set_menu(menu)

    def timeout_handler(_):
        update_eea_state(indicator)
        return True

    update_eea_state(indicator)
    GLib.timeout_add_seconds(15, timeout_handler, None)

    Gtk.main()
