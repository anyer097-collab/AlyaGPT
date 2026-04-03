import os
from kivy.lang import Builder
from kivy.clock import Clock
from kivy.uix.screenmanager import ScreenManager
from kivymd.app import MDApp
from kivymd.uix.screen import MDScreen
from kivymd.uix.label import MDLabel
from kivymd.uix.button import MDRaisedButton, MDIconButton
from kivymd.uix.textfield import MDTextField
from kivymd.uix.dialog import MDDialog
from kivymd.uix.list import OneLineListItem, MDList, TwoLineListItem
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.toolbar import MDTopAppBar
from kivymd.uix.navigationdrawer import MDNavigationDrawer
from kivymd.uix.scrollview import MDScrollView

from database import AlyaDatabase
from openrouter_client import OpenRouterClient
from alya_persona import AlyaPersona

KV = '''
<RegistrationScreen>:
    name: "registration"
    MDBoxLayout:
        orientation: "vertical"
        padding: "20dp"
        spacing: "20dp"
        
        MDLabel:
            text: "¡Hola! Soy Alya."
            halign: "center"
            font_style: "H4"
            theme_text_color: "Primary"
            
        MDLabel:
            text: "Cuéntame un poco sobre ti para empezar."
            halign: "center"
            theme_text_color: "Secondary"
            
        MDTextField:
            id: name_input
            hint_text: "Tu nombre"
            mode: "rectangle"
            
        MDTextField:
            id: age_input
            hint_text: "Tu edad"
            mode: "rectangle"
            input_filter: "int"
            
        MDRaisedButton:
            text: "Comenzar"
            pos_hint: {"center_x": .5}
            on_release: root.register_user()

<ChatScreen>:
    name: "chat"
    MDBoxLayout:
        orientation: "vertical"
        
        MDTopAppBar:
            title: "AlyaGPT"
            elevation: 4
            left_action_items: [["menu", lambda x: nav_drawer.set_state("open")]]
            right_action_items: [["music", lambda x: app.show_credits()]]
            
        MDScrollView:
            id: scroll
            MDList:
                id: chat_list
                spacing: "10dp"
                padding: "10dp"
                
        MDBoxLayout:
            adaptive_height: True
            padding: "10dp"
            spacing: "10dp"
            
            MDTextField:
                id: message_input
                hint_text: "Escribe algo a Alya..."
                mode: "round"
                multiline: False
                on_text_validate: root.send_message()
                
            MDIconButton:
                icon: "send"
                on_release: root.send_message()

    MDNavigationDrawer:
        id: nav_drawer
        radius: (0, 16, 16, 0)
        
        MDBoxLayout:
            orientation: "vertical"
            padding: "10dp"
            spacing: "10dp"
            
            MDLabel:
                id: user_info
                text: "Perfil"
                font_style: "Button"
                adaptive_height: True
                
            MDLabel:
                id: usage_info
                text: "Mensajes hoy: 0/250"
                font_style: "Caption"
                adaptive_height: True
                
            MDSeparator:
            
            MDLabel:
                text: "Temas"
                font_style: "Subtitle1"
                adaptive_height: True
                
            MDList:
                OneLineListItem:
                    text: "Rosa (Alya)"
                    on_release: app.change_theme("Pink")
                OneLineListItem:
                    text: "Oscuro"
                    on_release: app.change_theme("Dark")
                OneLineListItem:
                    text: "Blanco"
                    on_release: app.change_theme("White")
                OneLineListItem:
                    text: "Negro"
                    on_release: app.change_theme("Black")
                OneLineListItem:
                    text: "Azul"
                    on_release: app.change_theme("Blue")
                OneLineListItem:
                    text: "Rojo"
                    on_release: app.change_theme("Red")
'''

class RegistrationScreen(MDScreen):
    def register_user(self):
        name = self.ids.name_input.text
        age = self.ids.age_input.text
        if name and age:
            app = MDApp.get_running_app()
            user_id = app.db.register_user(name, int(age))
            app.user_data = {"id": user_id, "name": name, "age": int(age)}
            app.root.current = "chat"
            app.root.get_screen("chat").load_user_info()

class ChatScreen(MDScreen):
    def load_user_info(self):
        app = MDApp.get_running_app()
        if app.user_data:
            self.ids.user_info.text = f"{app.user_data['name']}, {app.user_data['age']} años"
            self.update_usage_display()
            self.load_history()

    def update_usage_display(self):
        app = MDApp.get_running_app()
        _, count = app.db.check_and_update_usage(app.user_data['id'], limit=1000) # Dry run check
        self.ids.usage_info.text = f"Mensajes hoy: {count-1}/250"

    def load_history(self):
        app = MDApp.get_running_app()
        history = app.db.get_history(app.user_data['id'])
        for role, content in history:
            self.add_chat_bubble(role, content)

    def add_chat_bubble(self, role, content):
        is_user = role == "user"
        bg_color = [0.9, 0.9, 0.9, 1] if is_user else [1, 0.8, 0.9, 1]
        if not is_user:
             # Use the Pink default color or theme-based
             pass
        
        item = TwoLineListItem(
            text=content,
            secondary_text="Tú" if is_user else "Alya",
            bg_color=[0,0,0,0] # Managed by theme usually
        )
        self.ids.chat_list.add_widget(item)
        Clock.schedule_once(self.scroll_to_bottom)

    def scroll_to_bottom(self, dt):
        self.ids.scroll.scroll_y = 0

    def send_message(self):
        msg = self.ids.message_input.text
        if not msg:
            return
            
        app = MDApp.get_running_app()
        can_send, count = app.db.check_and_update_usage(app.user_data['id'])
        
        if not can_send:
            self.add_chat_bubble("system", "Has alcanzado el límite de 250 mensajes por hoy. ¡Vuelve mañana!")
            return

        self.add_chat_bubble("user", msg)
        app.db.save_message(app.user_data['id'], "user", msg)
        self.ids.message_input.text = ""
        self.update_usage_display()
        
        # Call API
        history = app.db.get_history(app.user_data['id'], limit=10)
        persona = AlyaPersona(app.user_data['name'], app.user_data['age'])
        
        # Async call placeholder or simple blocking for now (Kivy usually needs threads)
        # For simplicity in this script, we use the client
        response = app.api.send_message(persona.get_system_prompt(), history[:-1], msg)
        
        self.add_chat_bubble("assistant", response)
        app.db.save_message(app.user_data['id'], "assistant", response)

class AlyaGPTApp(MDApp):
    def build(self):
        self.title = "AlyaGPT"
        self.db = AlyaDatabase()
        self.api = OpenRouterClient("../APIs_de_openrouter.txt")
        self.user_data = self.db.get_user()
        
        self.theme_cls.primary_palette = "Pink"
        self.theme_cls.theme_style = "Light"
        
        Builder.load_string(KV)
        sm = ScreenManager()
        sm.add_widget(RegistrationScreen(name="registration"))
        sm.add_widget(ChatScreen(name="chat"))
        
        if self.user_data:
            user = self.user_data
            self.user_data = {"id": user[0], "name": user[1], "age": user[2]}
            sm.current = "chat"
            Clock.schedule_once(lambda dt: sm.get_screen("chat").load_user_info())
        else:
            sm.current = "registration"
            
        return sm

    def change_theme(self, theme_name):
        if theme_name == "Pink":
            self.theme_cls.primary_palette = "Pink"
            self.theme_cls.theme_style = "Light"
        elif theme_name == "Dark":
            self.theme_cls.primary_palette = "Gray"
            self.theme_cls.theme_style = "Dark"
        elif theme_name == "White":
            self.theme_cls.primary_palette = "Gray"
            self.theme_cls.theme_style = "Light"
        elif theme_name == "Black":
            self.theme_cls.primary_palette = "DeepOrange"
            self.theme_cls.theme_style = "Dark"
        elif theme_name == "Blue":
            self.theme_cls.primary_palette = "Blue"
            self.theme_cls.theme_style = "Light"
        elif theme_name == "Red":
            self.theme_cls.primary_palette = "Red"
            self.theme_cls.theme_style = "Light"

    def show_credits(self):
        dialog = MDDialog(
            title="AlyaGPT",
            text="Créditos a Anyer\\nAlya tiene 19 años y es una melómana apasionada.",
            buttons=[MDRaisedButton(text="OK", on_release=lambda x: dialog.dismiss())]
        )
        dialog.open()

if __name__ == "__main__":
    AlyaGPTApp().run()
