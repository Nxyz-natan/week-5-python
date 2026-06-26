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


def render_register(container):
    container.clear()
    container <= html.H1("Flash card Study")
    container <= html.P("I think tou know how Flash cards work", Class = "subtitle")
    card = html.DIV(Class="card")
    card <= html.H2("Get you API key")
    name_input = html.INPUT(type="text", placeholder="Your name")
    card <= name_input
    msg_holder = html.DIV()
    card <= msg_holder
    container <= card
    async def on_register(event):
        name = name_input.value.strip()
        if not name:
            show_message(msg_holder, "Enter a name first", "error")
            return
        req = await aio.post(
            "/register",
            headers={"Content-Type": "application/json"},
            data=json.dumps({"name": name}),
        )
        if req.status == 200:
            data = json.loads(req.data)
            set_api_key(data["api_key"])
            show_message(msg_holder, "Key saved! Reloading...", "succsess")
            window.setTimeout(lambda: render_app(), 600)
        else:
            show_message(msg_holder, f"Error: {req.status}", "error")
    btn =make_button("Register", on_register)
    btn.attrs["style"]= "width: 100%;"
    card <= btn


def render_decks(container):
    container.clear()
    container <= html.H1("Your Decks")
    container <= html.P("Build flashcard decks and study with simple spaced repetition.", Class="subtitle")
    key_card = html.DIV(API_KEY, Class= "card")
    key_card <= html.H2("Your API key")
    key_card <= html.DIV(API_KEY, Class="key-display")
    logout_btn = make_button(
        "Log out / clear key",
        lambda e: (clear_api_key(), render_app())
        Class = "secondary",
    )
    key_card <= logout_btn
    container <= key_card
    new_card <= deck_name
    new_msg = html.DIV()
    new_card <= new_msg
    async def on_create(event):
        name= deck_name.value.strip()
        if not name:
            show_message(new_msg, "Enter a name first", "error")
            return
        req = await aio.post(
            "/decks",
            headers= api_headers({"Content-Type": "application/json"}),
            data=json.dumps({"name": name}),
        )
        if req.status == 200:
            deck_name.value = ""
            render_decks(container)
        else:
            show_message(new_msg, f"Error: {req.status}", "error")
    btn = make_button("Create deck", on_create)
    new_card <= btn
    container <= new_card
    decks_card = html.DIV(Class="card")
    decks_card <= html.H2("Your decks")
    list_holder = html.DIV(id="decks-list")
    decks_card <= list_holder
    container <= decks_card
    async def load_decks():
        req = await aio.get("/decks", headers=api_headers())
        list_holder.clear()
        if req.status == 200:
            decks = json.loads(req.data)
            if not decks:
                list_holder <= html.P("No decks yet — create one above!", Class="muted")
            for deck in decks:
                row = html.DIV(Class="deck")
                name_link = html.A(deck["name"], href=f"#deck-{deck['id']}")
                name_link.style.cursor = "pointer"
                name_link.style.textDecoration = "underline"
                name_link.bind("click", lambda ev, d=deck: open_deck(container, d))
                row <= html.SPAN(name_link, Class="deck-name")
                async def on_delete(event, d=deck):
                    req = await aio.ajax(
                        "DELETE",
                        f"/decks/{d['id']}",
                        headers=api_headers(),
                    ) 
                    if req.status == 200:
                        render_decks(container)
                    else:
                        window.alert(f"Delete failed: {req.status}")
                row <= make_button("Delete", on_delete, Class="danger")
                list_holder <= row
        else:
            list_holder <= html.P(f"Error loading decks: {req.status}", Class="message error")
    aio.run(load_decks())




