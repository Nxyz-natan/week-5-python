import json 
from browser import document, html, aio, local_storage, window

API_KEY = local_storage.get("api_key")

def set_api_key(key):
    global API_KEY
    API_KEY = key
    local_storage["api_key"] = key

def clear_api_key():
    global API_KEY
    API_KEY = None
    del local_storage["api_key"]

def api_headers(extra=None):
    h = {"x-api-key": API_KEY} if API_KEY else {}
    if extra:
        h.update(extra)
    return h


def show_message(container, text, kind="info"):
    msg = html.DIV(text, Class=f"message {kind}")
    container.insertBefore(msg, container.firstChild)
    return msg

def make_button(label, handler, **kwargs):
    cls = kwargs.pop("Class", "")
    btn = html.BUTTON(label, Class=cls)
    btn.bind("click", handler)
    for k, v in kwargs.items():
        setattr(btn, k, v)
    return btn



