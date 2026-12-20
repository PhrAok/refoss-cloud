"""Canaux ToggleX : fonctions pures, sans dépendance à Home Assistant.

Canal 0 = interrupteur général, puis un canal par prise (et USB le cas échéant).
"""

from __future__ import annotations


def device_channels(device):
    """Canaux d'un appareil d'après sa fiche cloud ; l'index de channels est le canal."""
    channels = device.get("channels")

    if not isinstance(channels, list) or len(channels) <= 1:
        return [0]

    return list(range(len(channels)))


def channel_name(device, channel):
    """Nom donné au canal dans l'appli Refoss (devName), ou None s'il est vide."""
    channels = device.get("channels")

    if not isinstance(channels, list) or not 0 <= channel < len(channels):
        return None

    info = channels[channel]
    name = str(info.get("devName") or "").strip() if isinstance(info, dict) else ""
    return name or None


def togglex_payload(channel, onoff):
    """Charge utile d'un SET Appliance.Control.ToggleX."""
    return {
        "togglex": {
            "channel": channel,
            "onoff": 1 if onoff else 0,
        }
    }


def apply_togglex(state, togglex):
    """Applique un bloc togglex à l'état et renvoie {canal: bool} des canaux lus.

    Accepte une liste (System.All, push prise simple) ou un dict seul
    (push MSS425F). Le canal 0 met aussi à jour state["onoff"].
    """
    if isinstance(togglex, dict):
        togglex = [togglex]

    if not isinstance(togglex, list):
        return {}

    changed = {
        item.get("channel", 0): bool(item.get("onoff", 0))
        for item in togglex
        if isinstance(item, dict)
    }
    state.setdefault("channels", {}).update(changed)

    if 0 in changed:
        state["onoff"] = changed[0]

    return changed
