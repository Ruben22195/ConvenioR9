import webbrowser
import urllib.parse  # Agregado para arreglar el enlace del correo
from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen, FadeTransition
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.actionbar import ActionBar, ActionView, ActionPrevious, ActionButton
from kivy.uix.textinput import TextInput
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.uix.popup import Popup
from kivy.graphics import Color, RoundedRectangle
from kivy.core.window import Window
from kivy.network.urlrequest import UrlRequest

# --- CONFIGURACIÓN GLOBAL ---
Window.clearcolor = (1, 1, 1, 1)

# --- BASE DE DATOS (INICIA VACÍA, SE LLENA CON FIREBASE) ---
convenios_db = []

# --- CONEXIÓN A SUPABASE ---
SUPABASE_URL = "https://TU_URL_DE_SUPABASE.supabase.co/rest/v1/convenios?select=*"
SUPABASE_KEY = "hlgxgjvqamsoodrqnpsm"

headers_supabase = {
    "apikey": SUPABASE_KEY,
    "Authorization": f"Bearer {SUPABASE_KEY}"
}

categorias_raw = [
    {"nombre": "Restoran", "icono": "🍴"}, {"nombre": "Cochera", "icono": "🅿️"},
    {"nombre": "Veterinaria", "icono": "🐾"}, {"nombre": "Floreria", "icono": "🌸"},
    {"nombre": "Alojamiento", "icono": "🏨"}, {"nombre": "Vinoteca", "icono": "🍷"},
    {"nombre": "Confiteria", "icono": "🍰"}, {"nombre": "Club y Deportes", "icono": "⚽"},
    {"nombre": "Camping", "icono": "🏕️"}, {"nombre": "Farmacia", "icono": "💊"},
    {"nombre": "Supermercados", "icono": "🛒"}, {"nombre": "Comercio", "icono": "🏪"},
    {"nombre": "Educacion", "icono": "📚"}
]

categorias = sorted(categorias_raw, key=lambda x: x['nombre'])

# --- WIDGET PERSONALIZADO: TARJETA MEJORADA ---
class ConvenioCard(BoxLayout):
    def __init__(self, data, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.size_hint_y = None
        self.height = 340  # Ajustado para que sea más compacta
        self.padding = [15, 10, 15, 10]
        self.spacing = 5

        with self.canvas.before:
            Color(0.98, 0.98, 0.98, 1)  
            self.rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[15,])
        self.bind(pos=self.update_rect, size=self.update_rect)

        # Nombre con fuente del sistema para emojis
        name_text = f"[b]{data.get('icono', '🔹')} {data.get('nombre', '')}[/b]"
        name_label = Label(text=name_text, markup=True, font_size=28, color=(0, 0.2, 0.4, 1), 
                          halign="left", valign="middle", size_hint_y=None, height=40)
        name_label.bind(size=name_label.setter('text_size'))
        self.add_widget(name_label)

        # Fila de Descuento y Botones de acción
        row_middle = BoxLayout(orientation='horizontal', size_hint_y=None, height=100, spacing=10)
        
        # Info izquierda (Agregado el # en el color markup para evitar error de Kivy)
        col_info = BoxLayout(orientation='vertical', size_hint_x=0.6)
        desc_label = Label(text=f"[color=#1A9944][b]Desc: {data.get('descuento', '-%')}[/b][/color]", 
                           markup=True, font_size=24, halign="left")
        desc_label.bind(size=desc_label.setter('text_size'))
        dir_label = Label(text=f"{data.get('direccion', '')}\n{data.get('localidad', '')}", 
                          font_size=18, color=(0.4, 0.4, 0.4, 1), halign="left")
        dir_label.bind(size=dir_label.setter('text_size'))
        col_info.add_widget(desc_label)
        col_info.add_widget(dir_label)
        
        # Botones derecha (más pequeños y prolijos)
        col_btns = BoxLayout(orientation='vertical', size_hint_x=0.4, spacing=5)
        clean_phone = data.get('telefono', '').replace(" ", "").replace("-", "").replace("+", "")
        
        btn_llamar = Button(text="Llamar", background_normal='', background_color=(0.1, 0.4, 0.8, 1), bold=True)
        btn_llamar.bind(on_press=lambda x: webbrowser.open(f"tel:{clean_phone}"))
        
        btn_whatsapp = Button(text="WhatsApp", background_normal='', background_color=(0.15, 0.68, 0.37, 1), bold=True)
        btn_whatsapp.bind(on_press=lambda x: webbrowser.open(f"https://wa.me/{clean_phone}"))
        
        col_btns.add_widget(btn_llamar)
        col_btns.add_widget(btn_whatsapp)
        
        row_middle.add_widget(col_info)
        row_middle.add_widget(col_btns)
        self.add_widget(row_middle)

        # Observación y Horario
        obs = data.get('observacion', '')
        if obs:
            obs_label = Label(text=f"[i]Nota: {obs}[/i]", markup=True, font_size=16, 
                              color=(0.5, 0.5, 0.5, 1), halign="left", size_hint_y=None, height=40)
            obs_label.bind(size=obs_label.setter('text_size'))
            self.add_widget(obs_label)
        
        hr_label = Label(text=f"🕒 {data.get('horario', '')} | 📞 {data.get('telefono', '')}", 
                         font_size=16, color=(0.6, 0.6, 0.6, 1), halign="left", size_hint_y=None, height=30)
        hr_label.bind(size=hr_label.setter('text_size'))
        self.add_widget(hr_label)

    def update_rect(self, instance, value):
        self.rect.pos = instance.pos
        self.rect.size = instance.size
        
# --- PANTALLAS ---
class LoginScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = BoxLayout(orientation='vertical', padding=[35, 30, 35, 20], spacing=10)
        layout.add_widget(Label(text="[b]CONVENIOS R9[/b]", markup=True, font_size=65, color=(0, 0.2, 0.4, 1), size_hint_y=None, height=70))
        layout.add_widget(Label(text="[b]Bienvenido a tu red de convenios[/b]", markup=True, font_size=40, color=(0.1, 0.4, 0.7, 1), size_hint_y=None, height=40, halign="center"))
        layout.add_widget(Label(size_hint_y=0.2))
        self.email = TextInput(hint_text="Correo Electrónico", multiline=False, size_hint_y=None, height=60)
        self.password = TextInput(hint_text="Contraseña", password=True, multiline=False, size_hint_y=None, height=60)
        layout.add_widget(self.email); layout.add_widget(self.password)
        btn_login = Button(text="[b]INICIAR SESIÓN[/b]", markup=True, size_hint_y=None, height=60, background_normal='', background_color=(0, 0.3, 0.6, 1))
        btn_login.bind(on_press=self.login)
        layout.add_widget(btn_login)
        btn_adherirme = Button(text="[b]QUIERO ADHERIRME[/b]", markup=True, size_hint_y=None, height=60, background_normal='', background_color=(0.1, 0.6, 0.4, 1))
        btn_adherirme.bind(on_press=lambda x: setattr(self.manager, 'current', 'adhesion'))
        layout.add_widget(btn_adherirme)
        btn_sitio = Button(text="[b]SITIO OFICIAL[/b]", markup=True, size_hint_y=None, height=60, background_normal='', background_color=(0.2, 0.2, 0.2, 1))
        btn_sitio.bind(on_press=lambda x: webbrowser.open("https://judiciales.com.ar"))
        layout.add_widget(btn_sitio)
        btn_somos = Button(text="[b]QUIENES SOMOS[/b]", markup=True, size_hint_y=None, height=60, background_normal='', background_color=(0.4, 0.4, 0.4, 1))
        btn_somos.bind(on_press=lambda x: setattr(self.manager, 'current', 'about'))
        layout.add_widget(btn_somos)
        layout.add_widget(Label(size_hint_y=1))
        layout.add_widget(Label(text="¿Olvidaste tu contraseña?", color=(0, 0.3, 0.6, 1), size_hint_y=None, height=30))
        self.add_widget(layout)

    def login(self, instance):
        self.manager.current = "home"

class AboutScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = BoxLayout(orientation='vertical')
        ab = ActionBar(pos_hint={'top': 1}); av = ActionView()
        av.add_widget(ActionPrevious(title="Quienes Somos", with_previous=False))
        btn_back = ActionButton(text="Volver")
        btn_back.bind(on_press=lambda x: setattr(self.manager, 'current', 'login'))
        av.add_widget(btn_back); ab.add_widget(av); layout.add_widget(ab)
        content = BoxLayout(orientation='vertical', padding=40, spacing=20)
        content.add_widget(Label(text="[b]GREMIO R9[/b]", markup=True, font_size=80, color=(0, 0.2, 0.4, 1), size_hint_y=None, height=60))
        reseña = Label(text="Fue creado el año 2022 compuesto por Julio Piumato como director general de la nacion.", font_size=32, color=(0.2, 0.2, 0.2, 1), halign="center", valign="top", text_size=(Window.width - 80, None))
        content.add_widget(reseña); content.add_widget(Label()) 
        layout.add_widget(content); self.add_widget(layout)

class AdhesionScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        main_layout = BoxLayout(orientation='vertical')
        ab = ActionBar(pos_hint={'top': 1}); av = ActionView()
        av.add_widget(ActionPrevious(title="Solicitud de Adhesión", with_previous=False))
        btn_back = ActionButton(text="Volver")
        btn_back.bind(on_press=lambda x: setattr(self.manager, 'current', 'login'))
        av.add_widget(btn_back); ab.add_widget(av); main_layout.add_widget(ab)
        scroll = ScrollView(); form = BoxLayout(orientation='vertical', padding=30, spacing=15, size_hint_y=None)
        form.bind(minimum_height=form.setter('height'))
        form.add_widget(Label(text="Completa tus datos para adherirte", font_size=32, color=(0, 0.2, 0.4, 1), size_hint_y=None, height=50, bold=True))
        self.fields = {
            "nombre": TextInput(hint_text="Nombre Completo", multiline=False, size_hint_y=None, height=60),
            "tel": TextInput(hint_text="Teléfono", multiline=False, size_hint_y=None, height=60),
            "lugar": TextInput(hint_text="Fiscalía o Tribunal donde trabajas", multiline=False, size_hint_y=None, height=60),
            "area": TextInput(hint_text="Área", multiline=False, size_hint_y=None, height=60),
            "correo": TextInput(hint_text="Tu Correo", multiline=False, size_hint_y=None, height=60)
        }
        for f in self.fields.values(): form.add_widget(f)
        btn_enviar = Button(text="ENVIAR SOLICITUD", size_hint_y=None, height=70, background_normal='', background_color=(0, 0.3, 0.6, 1), bold=True)
        btn_enviar.bind(on_press=self.enviar_datos); form.add_widget(btn_enviar)
        scroll.add_widget(form); main_layout.add_widget(scroll); self.add_widget(main_layout)

    def enviar_datos(self, instance):
        body = f"Solicitud Adhesion:\nNombre: {self.fields['nombre'].text}\nTel: {self.fields['tel'].text}\nLugar: {self.fields['lugar'].text}"
        # Solución para evitar que los celulares recorten el mail por espacios y enters:
        body_encoded = urllib.parse.quote(body)
        webbrowser.open(f"mailto:mercedesroberto942@gmail.com?subject=Nueva%20Adhesion&body={body_encoded}")
        
        content = BoxLayout(orientation='vertical', padding=20, spacing=10)
        content.add_widget(Label(text="A la brevedad un asesor se estará\ncomunicando muchas gracias.", halign="center", font_size=30))
        btn_ok = Button(text="Cerrar", size_hint_y=None, height=80)
        popup = Popup(title='Solicitud Enviada', content=content, size_hint=(0.8, 0.4))
        btn_ok.bind(on_press=popup.dismiss); content.add_widget(btn_ok); popup.open()

# --- PANTALLA PRINCIPAL (CONECTADA A FIREBASE) ---
class HomeScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.main_layout = BoxLayout(orientation='vertical')
        self.action_bar = ActionBar(pos_hint={'top': 1}); self.action_view = ActionView()
        self.action_view.add_widget(ActionPrevious(title="CONVENIOS R9", with_previous=False))
        self.btn_salir = ActionButton(text="Salir")
        self.btn_salir.bind(on_press=lambda x: App.get_running_app().stop())
        self.action_view.add_widget(self.btn_salir); self.action_bar.add_widget(self.action_view); self.main_layout.add_widget(self.action_bar)

        content_layout = BoxLayout(orientation='vertical', padding=15, spacing=15)
        search_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=60, spacing=10)
        self.search_input = TextInput(hint_text="Buscar convenio...", multiline=False, size_hint_x=0.8)
        self.search_input.bind(text=self.real_time_search)
        btn_search = Button(text="Buscar", size_hint_x=0.2, background_normal='', background_color=(0, 0.2, 0.4, 1))
        search_layout.add_widget(self.search_input); search_layout.add_widget(btn_search); content_layout.add_widget(search_layout)

        cat_grid = GridLayout(cols=3, spacing=10, size_hint_y=None, height=310)
        for cat in categorias:
            btn_cat = Button(text=f"{cat['nombre']}", halign="center", font_size=18, background_normal='', background_color=(0.9, 0.9, 0.9, 1), color=(0, 0, 0, 1))
            btn_cat.bind(on_press=self.filtrar_categoria); cat_grid.add_widget(btn_cat)
        content_layout.add_widget(cat_grid)

        self.results_scroll = ScrollView(); self.results_list = GridLayout(cols=1, spacing=15, size_hint_y=None)
        self.results_list.bind(minimum_height=self.results_list.setter('height'))
        
        # Etiqueta temporal de carga
        self.loading_label = Label(text="Descargando convenios...", color=(0,0,0,1), font_size=30)
        self.results_list.add_widget(self.loading_label)
        
        self.results_scroll.add_widget(self.results_list); content_layout.add_widget(self.results_scroll)
        self.main_layout.add_widget(content_layout); self.add_widget(self.main_layout)

    def on_enter(self, *args):
        global convenios_db
        if not convenios_db:
            # Agregamos los headers (req_headers) que Supabase exige
            UrlRequest(
                SUPABASE_URL, 
                req_headers=headers_supabase, 
                on_success=self.datos_descargados, 
                on_error=self.error_descarga, 
                on_failure=self.error_descarga
            )
        else:
            self.update_results(convenios_db)

    def datos_descargados(self, request, result):
        global convenios_db
        # Corrección: Evalúa si Firebase envía Diccionario (claves dinámicas) o Lista (arrays numéricos)
        if isinstance(result, dict):
            convenios_db = [v for k, v in result.items() if v is not None]
        elif isinstance(result, list):
            convenios_db = [item for item in result if item is not None]
        else:
            convenios_db = []
            
        self.update_results(convenios_db)

    def error_descarga(self, request, error):
        self.results_list.clear_widgets()
        self.results_list.add_widget(Label(text="Error al conectar. Revisa tu internet.", color=(1,0,0,1), font_size=30))

    def update_results(self, data_list):
        self.results_list.clear_widgets()
        if not data_list:
            self.results_list.add_widget(Label(text="No se encontraron convenios.", color=(0,0,0,1)))
            return
            
        for data in data_list: 
            self.results_list.add_widget(ConvenioCard(data=data))

    def real_time_search(self, instance, text):
        global convenios_db
        query_words = text.lower().strip().split()
        if not query_words:
            self.update_results(convenios_db)
            return

        filtered = []
        for item in convenios_db:
            search_text = f"{item.get('nombre','')} {item.get('categoria','')} {item.get('localidad','')} {item.get('provincia','')} {item.get('observacion', '')}".lower()
            if all(word in search_text for word in query_words):
                filtered.append(item)
                
        self.update_results(filtered)

    def filtrar_categoria(self, instance): 
        # Como quitamos los emojis de los botones para evitar los cuadrados, ya no hace falta dividir por salto de línea
        self.search_input.text = instance.text

# --- CONFIGURACIÓN FINAL ---
class ConveniosApp(App):
    def build(self):
        sm = ScreenManager(transition=FadeTransition())
        sm.add_widget(LoginScreen(name="login"))
        sm.add_widget(AdhesionScreen(name="adhesion"))
        sm.add_widget(AboutScreen(name="about"))
        sm.add_widget(HomeScreen(name="home"))
        return sm

if __name__ == "__main__":
    ConveniosApp().run()
