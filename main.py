import ast
import operator as op
import re

from kivy.app import App
from kivy.core.window import Window
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.graphics import Color, RoundedRectangle

Window.clearcolor = (0.025, 0.035, 0.07, 1)


def calculate(expression):

    operators = {
        ast.Add: op.add,
        ast.Sub: op.sub,
        ast.Mult: op.mul,
        ast.Div: op.truediv
    }

    def solve(node):

        if isinstance(node, ast.Expression):
            return solve(node.body)

        if isinstance(node, ast.Constant):
            if type(node.value) in (int, float):
                return node.value
            raise ValueError()

        if isinstance(node, ast.BinOp):
            func = operators.get(type(node.op))

            if func is None:
                raise ValueError()

            return func(
                solve(node.left),
                solve(node.right)
            )

        if isinstance(node, ast.UnaryOp):
            value = solve(node.operand)

            if isinstance(node.op, ast.USub):
                return -value

            if isinstance(node.op, ast.UAdd):
                return value

        raise ValueError()

    tree = ast.parse(expression, mode="eval")
    result = solve(tree)

    if abs(result) > 1e100:
        raise ValueError()

    return result


class RoundButton(Button):

    def __init__(self, bg, **kwargs):
        super().__init__(**kwargs)

        self.background_normal = ""
        self.background_down = ""
        self.background_color = (0, 0, 0, 0)
        self.color = (1, 1, 1, 1)
        self.font_size = 70

        with self.canvas.before:
            Color(*bg)
            self.rect = RoundedRectangle(
                pos=self.pos,
                size=self.size,
                radius=[18]
            )

        self.bind(
            pos=self.update_rect,
            size=self.update_rect
        )

    def update_rect(self, *args):
        self.rect.pos = self.pos
        self.rect.size = self.size


class HomeScreen(Screen):

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        layout = BoxLayout(
            orientation="vertical",
            padding=25,
            spacing=20
        )

        layout.add_widget(Label(
            text="AH CALCULATOR",
            font_size=65,
            bold=True
        ))

        normal = RoundButton(
            (0.05, 0.30, 0.75, 1),
            text="NORMAL"
        )

        fraction = RoundButton(
            (0.05, 0.50, 0.65, 1),
            text="FRACTION"
        )

        normal.bind(
            on_press=lambda x:
            setattr(self.manager, "current", "normal")
        )

        fraction.bind(
            on_press=lambda x:
            setattr(self.manager, "current", "fraction")
        )

        layout.add_widget(normal)
        layout.add_widget(fraction)

        self.add_widget(layout)


class CalculatorScreen(Screen):

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.expression = ""
        self.just_calculated = False

        main = BoxLayout(
            orientation="vertical",
            padding=15,
            spacing=10
        )

        main.add_widget(Label(
            text="AH CALCULATOR",
            font_size=45,
            bold=True,
            size_hint=(1, 0.08)
        ))

        self.expression_label = Label(
            text="",
            font_size=55,
            color=(0.20, 0.65, 1, 1),
            halign="center",
            valign="middle",
            size_hint=(1, 0.15)
        )

        self.expression_label.bind(
            size=lambda obj, value:
            setattr(obj, "text_size", value)
        )

        main.add_widget(self.expression_label)

        self.result_label = Label(
            text="0",
            font_size=70, 
            bold=True,
            halign="center",
            valign="middle",
            size_hint=(1, 0.25)
        )

        self.result_label.bind(
            size=lambda obj, value:
            setattr(obj, "text_size", value)
        )

        main.add_widget(self.result_label)

        grid = GridLayout(
            cols=4,
            spacing=9
        )

        keys = [
            "AC", "DEL", "(", ")",
            "7", "8", "9", "÷",
            "4", "5", "6", "×",
            "1", "2", "3", "−",
            "%", "0", ".", "+"
        ]

        for key in keys:

            if key in ["÷", "×", "−", "+"]:
                color = (0.05, 0.30, 0.70, 1)

            elif key in ["AC", "DEL", "(", ")", "%"]:
                color = (0.20, 0.25, 0.38, 1)

            else:
                color = (0.09, 0.12, 0.21, 1)

            button = RoundButton(color, text=key)
            button.bind(on_press=self.press)
            grid.add_widget(button)

        main.add_widget(grid)

        equal = RoundButton(
            (0.0, 0.55, 0.95, 1),
            text="="
        )

        equal.font_size = 100
        equal.size_hint = (1, 0.12)
        equal.bind(on_press=self.press)

        main.add_widget(equal)

        home = RoundButton(
            (0.18, 0.22, 0.32, 1),
            text="HOME"
        )

        home.font_size = 48
        home.size_hint = (1, 0.09)

        home.bind(
            on_press=lambda x:
            setattr(self.manager, "current", "home")
        )

        main.add_widget(home)

        creator = Label(
            text="Created by Amirhosein Hoseingolizadeh",
            font_size=30,
            color=(0.35, 0.55, 0.75, 1),
            size_hint=(1, 0.045)
        )

        main.add_widget(creator)

        self.add_widget(main)

    def press(self, button):

        key = button.text

        if key == "AC":
            self.expression = ""
            self.just_calculated = False
            self.result_label.text = "0"

        elif key == "DEL":
            self.expression = self.expression[:-1]
            self.just_calculated = False

        elif key == "=":
            self.finish()
            return

        else:

            if self.just_calculated:
                if key in "0123456789.":
                    self.expression = ""

                self.just_calculated = False

            if key == ".":
                number = re.split(
                    r"[+\-*/()]",
                    self.expression
                )[-1]

                if "." in number:
                    return

                if not number or number[-1] in "+-*/":
                    self.expression += "0"

                self.expression += "."

            elif key == "%":
                self.expression += "/100"

            elif key in ["+", "−", "×", "÷"]:

                mapping = {
                    "−": "-",
                    "×": "*",
                    "÷": "/"
                }

                self.expression += mapping.get(key, key)

            else:
                self.expression += key

        self.update_screen()

    def update_screen(self):

        display = self.expression

        display = display.replace("*", "×")
        display = display.replace("/", "÷")
        display = display.replace("-", "−")

        self.expression_label.text = display

    def finish(self):

        try:
            if not self.expression:
                return

            result = calculate(self.expression)

            if isinstance(result, float):
                result = round(result, 10)

            self.result_label.text = str(result)
            self.just_calculated = True

        except Exception:
            self.result_label.text = "Error"


class CalculatorApp(App):

    def build(self):

        manager = ScreenManager()

        manager.add_widget(HomeScreen(name="home"))

        manager.add_widget(
            CalculatorScreen(name="normal")
        )

        manager.add_widget(
            HomeScreen(name="fraction")
        )

        return manager


CalculatorApp().run()