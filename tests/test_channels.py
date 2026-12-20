"""Tests des fonctions pures de gestion des canaux ToggleX.

Fixtures tirées du diagnostic d'une MSS425F et d'une capture MQTT réelle,
noms et identifiants retirés. Les cas « prise simple » sont construits d'après
le code existant : aucune prise simple n'était disponible pour la capture.
"""

import sys
from pathlib import Path

# Import direct du module : le paquet refoss_cloud importe Home Assistant.
sys.path.insert(
    0, str(Path(__file__).resolve().parent.parent / "custom_components" / "refoss_cloud")
)

from channels import apply_togglex, channel_name, device_channels, togglex_payload  # noqa: E402

# Fiche cloud (devList) d'une MSS425F : canal 0 vide, 4 prises, 1 USB.
MSS425F_DEVICE = {
    "deviceType": "mss425f",
    "channels": [
        {},
        {"type": "Switch", "devName": "Prise A", "devIconId": "device001"},
        {"type": "Switch", "devName": "Prise B", "devIconId": "device001"},
        {"type": "Switch", "devName": "Prise C", "devIconId": "device001"},
        {"type": "Switch", "devName": "Prise D", "devIconId": "device001"},
        {"type": "USB", "devName": "USB", "devIconId": "device001"},
    ],
}

# payload.all.digest.togglex de la réponse Appliance.System.All (MSS425F).
MSS425F_SYSTEM_ALL_TOGGLEX = [
    {"channel": 0, "onoff": 1, "lmTime": 1797757200},
    {"channel": 1, "onoff": 0, "lmTime": 1797727507},
    {"channel": 2, "onoff": 0, "lmTime": 1797764521},
    {"channel": 3, "onoff": 0, "lmTime": 1797727507},
    {"channel": 4, "onoff": 1, "lmTime": 1797775260},
    {"channel": 5, "onoff": 0, "lmTime": 1797764522},
]

# payload.togglex d'un PUSH Appliance.Control.ToggleX (MSS425F) : dict seul.
MSS425F_PUSH_TOGGLEX = {"lmTime": 1797776104, "channel": 5, "onoff": 1}


def new_state():
    return {"onoff": None, "channels": {}}


# Extraction de la liste des canaux


def test_canaux_multiprise():
    assert device_channels(MSS425F_DEVICE) == [0, 1, 2, 3, 4, 5]


def test_canaux_prise_simple_sans_champ_channels():
    assert device_channels({"deviceType": "mss310"}) == [0]


def test_canaux_prise_simple_un_seul_canal():
    assert device_channels({"deviceType": "mss310", "channels": [{}]}) == [0]


def test_canaux_champ_invalide():
    assert device_channels({"channels": None}) == [0]


# Nom donné au canal dans l'appli


def test_nom_prise_depuis_appli():
    assert channel_name(MSS425F_DEVICE, 2) == "Prise B"
    assert channel_name(MSS425F_DEVICE, 5) == "USB"


def test_nom_general_absent():
    assert channel_name(MSS425F_DEVICE, 0) is None


def test_nom_vide_ou_canal_inconnu():
    device = {"channels": [{}, {"type": "Switch", "devName": "  "}]}
    assert channel_name(device, 1) is None
    assert channel_name(device, 7) is None
    assert channel_name({"deviceType": "mss310"}, 0) is None


# Construction de la charge utile on/off


def test_payload_prise():
    assert togglex_payload(3, True) == {"togglex": {"channel": 3, "onoff": 1}}


def test_payload_general_inchange():
    # Même charge utile que l'ancienne commande, figée sur le canal 0.
    assert togglex_payload(0, False) == {"togglex": {"channel": 0, "onoff": 0}}


# Mise à jour de l'état


def test_etat_depuis_system_all():
    state = new_state()
    apply_togglex(state, MSS425F_SYSTEM_ALL_TOGGLEX)
    assert state["channels"] == {0: True, 1: False, 2: False, 3: False, 4: True, 5: False}
    assert state["onoff"] is True


def test_push_dict_ne_modifie_que_son_canal():
    state = new_state()
    apply_togglex(state, MSS425F_SYSTEM_ALL_TOGGLEX)
    changed = apply_togglex(state, MSS425F_PUSH_TOGGLEX)
    assert changed == {5: True}
    assert state["channels"] == {0: True, 1: False, 2: False, 3: False, 4: True, 5: True}
    assert state["onoff"] is True


def test_push_general_met_a_jour_onoff():
    state = new_state()
    apply_togglex(state, MSS425F_SYSTEM_ALL_TOGGLEX)
    apply_togglex(state, {"channel": 0, "onoff": 0, "lmTime": 1797776200})
    assert state["onoff"] is False
    assert state["channels"][0] is False


def test_push_prise_simple_liste():
    state = new_state()
    changed = apply_togglex(state, [{"channel": 0, "onoff": 1}])
    assert changed == {0: True}
    assert state["onoff"] is True


def test_push_sans_canal_vaut_canal_0():
    state = new_state()
    apply_togglex(state, [{"onoff": 0}])
    assert state["onoff"] is False


def test_togglex_absent_ou_invalide():
    state = {"onoff": True, "channels": {0: True}}
    assert apply_togglex(state, None) == {}
    assert apply_togglex(state, []) == {}
    assert apply_togglex(state, "x") == {}
    assert state == {"onoff": True, "channels": {0: True}}
