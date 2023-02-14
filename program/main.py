import kivy

from kivy.app import App
from kivy.uix.label import Label
from kivy.graphics import Rectangle
from kivy.uix.widget import Widget
from kivy.core.window import Window

class GameWidget(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        
        with self.canvas:
            Rectangle(source="assert/Background.jpg", pos=(0, 0), size=(Window.width, Window.height))
        
class MyApp(App):
    def build(self):
        return GameWidget()

if __name__ == '__main__':
    MyApp().run()