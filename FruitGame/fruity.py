from kivy.config import Config

Config.set('input', 'mouse', 'mouse, disable_multitouch')
Config.set('graphics', 'resizable', False)
Config.set('graphics', 'width', 600)
Config.set('graphics', 'height', 800)

import random
from functools import partial
from kivy.clock import Clock
from kivy.core.text import LabelBase
from kivy.lang import Builder
from kivy.metrics import dp
from kivy.properties import (
    NumericProperty, ObjectProperty, StringProperty,
    ListProperty, ReferenceListProperty, BooleanProperty
)
from kivy.uix.label import Label
from kivy.uix.widget import Widget
from kivy.uix.screenmanager import Screen, ScreenManager, WipeTransition
from kivy.vector import Vector
from kivymd.app import MDApp
from kivymd.uix.button import MDRectangleFlatButton
from kivymd.uix.pickers import MDTimePicker
from kivy.core.audio import SoundLoader

def collide_1_1(spr1, spr2):
    return spr1.collide_widget(spr2)

def collide_1_9(spr, spr_list):
    for spr2 in spr_list:
        if collide_1_1(spr, spr2):
            return True, spr, spr2
    return False, None, None

def collide_9_9(spr_list1, spr_list2):
    for spr in spr_list1:
        collided, spr1, spr2 = collide_1_9(spr, spr_list2)
        if collided:
            return collided, spr1, spr2
    return False, None, None

class Sprite(Widget):
    hp = NumericProperty(0)
    source = StringProperty(None)
    vel_x = NumericProperty(0)
    vel_y = NumericProperty(0)
    velocity = ReferenceListProperty(vel_x, vel_y)
    angle = NumericProperty(0)

    __source = {
        'blade': '../assets/blade.png',
        'bonus': '../assets/bonus.png',
        'watermelon': '../assets/watermelon.png',
        'apple': '../assets/apple.png',
        'mango': '../assets/mango.png',
        'banana': '../assets/banana.png',
        'kiwi': '../assets/kiwi.png',
        'lime': '../assets/lime.png',
        'peach': '../assets/peach.png',
        'pear': '../assets/pear.png',
        'pineapple': '../assets/pineapple.png',
        'strawberry': '../assets/strawberry.png'
    }

    def __init__(self, model, pos, size, **kwargs):
        super().__init__(**kwargs)
        self.model = model
        self.pos = pos
        self.size = size
        self.exploded = False
        self.spawn()
        Clock.schedule_interval(self.move, 1 / 60)
        
    def spawn(self):
        self.source = Sprite.__source[self.model]

        if self.model == 'blade':
            self.vel_x = 0
            self.vel_y = 10
        elif self.model == 'bonus':
            self.velocity = Vector(2, 2).rotate(random.randint(135, 315))
        elif self.model in ('watermelon'):
            self.hp = 4
            self.velocity = Vector(2, 2).rotate(random.randint(205, 245))
        elif self.model in ('mango'):
            self.hp = 3
            self.velocity = Vector(2, 2).rotate(random.randint(205, 245))
        elif self.model in ('apple'):
            self.hp = 3
            self.velocity = Vector(2, 2).rotate(random.randint(205, 245))
        elif self.model in ('banana'):
            self.hp = 2
            self.velocity = Vector(2, 2).rotate(random.randint(205, 245))
        elif self.model in ('kiwi'):
            self.hp = 2
            self.velocity = Vector(2, 2).rotate(random.randint(205, 245))
        elif self.model in ('lime'):
            self.hp = 2
            self.velocity = Vector(2, 2).rotate(random.randint(205, 245))
        elif self.model in ('peach'):
            self.hp = 3
            self.velocity = Vector(2, 2).rotate(random.randint(205, 245))
        elif self.model in ('pear'):
            self.hp = 3
            self.velocity = Vector(2, 2).rotate(random.randint(205, 245))
        elif self.model in ('pineapple'):
            self.hp = 4
            self.velocity = Vector(2, 2).rotate(random.randint(205, 245))
        elif self.model in ('strawberry'):
            self.hp = 2
            self.velocity = Vector(2, 2).rotate(random.randint(205, 245))

    def revive(self):
        self.model = 'bonus'
        self.source = '../assets/bonus.png'
        self.angle = 0
        self.size = 80, 80
        self.velocity = Vector(2, 2).rotate(random.randint(0, 360))

    def explode(self):
        if self.model != 'bonus':
            self.source = '../assets/splash.png'
            self.size = 130, 130
        else:
            self.source = '../assets/wingwing.png'
            self.size = 170, 170

        self.angle = 0
        self.vel_x = 0
        self.vel_y = 0
        self.exploded = True

    def move(self, interval):
        if self.model == 'bonus':
            if self.exploded:
                self.opacity -= 0.02
            elif self.x <= 0 or (self.x >= 600 - self.size[0]):
                self.vel_x *= -1
                
        if self.model in ('watermelon', 'apple', 'mango', 'bonus', 'banana', 'kiwi', 'lime', 'peach', 'pear', 'pineapple', 'strawberry'):
            if self.exploded:
                self.opacity -= 0.02
            else:
                self.angle += 2

        if self.model == 'static':
            return False

        self.pos = Vector(*self.velocity) + self.pos

class ninja(Widget):
    ninjacloud = BooleanProperty(False)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.offset_x = None
        self.offset_y = None

    def shoot(self):
        size = (40, 40)
        pos = self.pos[0] + 154 / 3 - size[0] / 2, self.pos[1] + 224 / 2 + 30 - size[1] / 2
        blademissile = Sprite(model='blade', pos=pos, size=size)
        return blademissile

class Login(Screen):
    ...

class Fruit_Board(Screen):
    in_play = BooleanProperty(False)
    timer = NumericProperty(0)
    shield_time = NumericProperty(0)

    rgba_label = ListProperty([1, 1, 1, 0])

    score = NumericProperty(0)
    ninja = ObjectProperty(None)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        Clock.schedule_interval(self.tick, 0.2)
        Clock.schedule_interval(self.spawn_fruitall, 0.2)
        Clock.schedule_interval(self.garbage_collect, 1 / 60)
        Clock.schedule_interval(self.auto_shoot, 0.3)

        self.sound = SoundLoader.load('../assets/sound/soundtrack.mp3')
        self.sound.bind(on_stop=self.on_sound_finish)
        self.sound.play()

        self.bonus = []
        self.blades = []
        self.fruitall = []

        self.time_dialog = MDTimePicker()

    def on_sound_finish(self, sound):
        sound.play()

    def tick(self, interval):
        if self.in_play:
            self.timer += 1
            self.shield_time += 1
            self.rgba_label = self.format_rgba()
            if __debug__:
                print(len(self.bonus))
                print(len(self.blades))
                print(len(self.fruitall))

    def format_rgba(self):
        if self.shield_time < 40 and self.shield_time % 2 == 0:
            return 1, 1, 1, 1
        elif 20000 <= self.shield_time <= 20020 and self.shield_time % 2 == 0:
            return 1, 1, 0, 1
        return 1, 1, 1, 0

    def spawn_fruitall(self, interval):
        if self.in_play:
            if self.timer % 5 == 0:
                menu = ['watermelon', 'apple', 'mango', 'bonus', 'banana', 'kiwi', 'lime', 'peach', 'pear', 'pineapple', 'strawberry']
                model = random.choice(menu)

                if model == 'watermelon':
                    size = (120, 120)
                elif model == 'mango':
                    size = (70, 70)
                elif model == 'apple':
                    size = (70, 70)
                elif model == 'bonus':
                    size = (70, 70)
                elif model == 'banana':
                    size = (60, 80)
                elif model == 'kiwi':
                    size = (60, 60)
                elif model == 'lime':
                    size = (60, 60)
                elif model == 'peach':
                    size = (70, 80)
                elif model == 'pear':
                    size = (70, 100)
                elif model == 'pineapple':
                    size = (120, 140)
                elif model == 'strawberry':
                    size = (60, 60)

                pos = random.randint(int(size[0] / 2), int(self.size[0] - size[0] * 1.5)), self.size[1]
                fruit = Sprite(model=model, pos=pos, size=size)
                self.fruitall.append(fruit)
                self.add_widget(fruit)

    def clear_sprite(self, *args, spr=None):
        self.remove_widget(spr)

    def garbage_collect(self, interval):
        if not self.in_play:
            return

        for wid in self.blades.copy():
            if self.out_of_bound(wid):
                self.blades.remove(wid)
                self.remove_widget(wid)

        for wid in self.fruitall.copy():
            if self.out_of_bound(wid):
                self.fruitall.remove(wid)
                self.remove_widget(wid)

            elif wid.hp <= 0:
                self.fruitall.remove(wid)
                if random.random() > 0.9:
                    wid.revive()
                    self.bonus.append(wid)
                else:
                    wid.explode()
                    callback = partial(self.clear_sprite, spr=wid)
                    Clock.schedule_once(callback, timeout=2)
            else:
                collided, fruit, blade = collide_1_9(wid, self.blades)
                if collided:
                    self.remove_widget(blade)
                    self.blades.remove(blade)
                    self.sound = SoundLoader.load('../assets/sound/splashfruit.mp3')
                    self.sound.play()
                    fruit.hp -= 1
                    self.score += 1

        for wid in self.bonus.copy():
            if wid.y < -150 or wid.y > self.size[1]:
                self.bonus.remove(wid)
                self.remove_widget(wid)

            elif collide_1_1(wid, self.ninja):
                self.bonus.remove(wid)
                self.sound = SoundLoader.load('../assets/sound/bonussound.mp3')
                self.sound.play()

                wid.explode()
                callback = partial(self.clear_sprite, spr=wid)
                Clock.schedule_once(callback, timeout=2)

                self.score += 1000
                self.shield_time = 20000

    def out_of_bound(self, spr):
        if spr.x < -spr.size[0] or spr.x > self.size[0]:
            return True
        if spr.y < -spr.size[1] or spr.y > self.size[1]:
            return True
        return False

    def on_touch_down(self, touch):
        if not self.in_play:
            return super().on_touch_down(touch)

        if self.ninja.collide_point(touch.x, touch.y):
            self.ninja.offset_x = self.ninja.center_x - touch.x
            self.ninja.offset_y = self.ninja.center_y - touch.y

    def on_touch_up(self, touch):
        if not self.in_play:
            return super().on_touch_down(touch)

        self.ninja.thrust = False
        self.ninja.offset_x = None
        self.ninja.offset_y = None

    def on_touch_move(self, touch):
        if not self.in_play:
            return super().on_touch_down(touch)

        if self.ninja.offset_x and self.ninja.offset_y:
            self.ninja.ninjacloud = True
            self.ninja.center_x = min(max(touch.x + self.ninja.offset_x, self.ninja.size[0] / 2),
                                       self.width - self.ninja.size[0] / 2)
            self.ninja.center_y = min(max(touch.y + self.ninja.offset_y, self.ninja.size[1] / 2),
                                       self.width - self.ninja.size[1] / 2)
            
    def switch_screen(self, *args):
        self.remove_widget(self.pause_label)
        self.remove_widget(self.resume_label)
        self.remove_widget(self.pause_button)
        self.remove_widget(self.time_button)

        self.manager.transition = WipeTransition()
        self.manager.current = 'login'
    
    def auto_shoot(self, dt):
        if self.in_play:
            blademissile = self.ninja.shoot()           
            self.blades.append(blademissile)
            self.add_widget(blademissile)
            self.sound = SoundLoader.load('../assets/sound/bladeshoot.mp3')
            self.sound.play()

class Root(ScreenManager):
    ...

class Game(MDApp):
    title = 'fruity'

    def build(self):
        self.theme_cls.primary_palette = "LightBlue"
        self.theme_cls.theme_style = "Dark"
        self.theme_cls.primary_hue = "600"
        return Root()

if __name__ == '__main__':
    Builder.load_file('fruity.kv')

    LabelBase.register(name='perpeta', fn_regular='../assets/perpeta.ttf')
    LabelBase.register(name='Lato', fn_regular='../assets/Lato-Regular.ttf')
    LabelBase.register(name='OpenSans', fn_regular='../assets/OpenSans-Regular.ttf')

    Game().run()