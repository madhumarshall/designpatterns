from __future__ import annotations

from programs.common import source


PYTHON_PROGRAMS: dict[str, str] = {
    "singleton": source("""
        class Config:
            _instance = None

            def __new__(cls):
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance.mode = "production"
                return cls._instance

        first, second = Config(), Config()
        print(first is second, first.mode)
    """),
    "factory_method": source("""
        from abc import ABC, abstractmethod

        class Transport(ABC):
            @abstractmethod
            def deliver(self): ...

        class Truck(Transport):
            def deliver(self): return "deliver by road"

        class Ship(Transport):
            def deliver(self): return "deliver by sea"

        class Logistics:
            def make_transport(self): return Truck()

        class SeaLogistics(Logistics):
            def make_transport(self): return Ship()

        print(Logistics().make_transport().deliver())
        print(SeaLogistics().make_transport().deliver())
    """),
    "abstract_factory": source("""
        class LightButton:
            def draw(self): return "light button"

        class DarkButton:
            def draw(self): return "dark button"

        class LightFactory:
            def button(self): return LightButton()

        class DarkFactory:
            def button(self): return DarkButton()

        factory = DarkFactory()
        print(factory.button().draw())
    """),
    "builder": source("""
        class Request:
            def __init__(self, method, url, timeout):
                self.method, self.url, self.timeout = method, url, timeout

        class RequestBuilder:
            def __init__(self):
                self.method, self.url, self.timeout = "GET", "/", 30

            def at(self, url):
                self.url = url
                return self

            def post(self):
                self.method = "POST"
                return self

            def timeout_after(self, seconds):
                self.timeout = seconds
                return self

            def build(self):
                return Request(self.method, self.url, self.timeout)

        request = RequestBuilder().at("/orders").post().timeout_after(5).build()
        print(request.method, request.url, request.timeout)
    """),
    "prototype": source("""
        import copy

        class ReportTemplate:
            def __init__(self, title, sections):
                self.title, self.sections = title, sections

            def clone(self):
                return copy.deepcopy(self)

        template = ReportTemplate("Monthly", ["Summary", "Totals"])
        april = template.clone()
        april.title = "April"
        print(april.title, april.sections)
    """),
    "adapter": source("""
        class LegacyPayment:
            def charge_cents(self, cents):
                return f"charged {cents} cents"

        class PaymentGateway:
            def pay(self, amount):
                ...

        class PaymentAdapter(PaymentGateway):
            def __init__(self, legacy):
                self.legacy = legacy

            def pay(self, amount):
                return self.legacy.charge_cents(round(amount * 100))

        gateway = PaymentAdapter(LegacyPayment())
        print(gateway.pay(12.50))
    """),
    "bridge": source("""
        class EmailSender:
            def send(self, text):
                return f"email: {text}"

        class SmsSender:
            def send(self, text):
                return f"sms: {text}"

        class Notification:
            def __init__(self, sender):
                self.sender = sender

        class Alert(Notification):
            def publish(self, text):
                return self.sender.send("ALERT " + text)

        print(Alert(SmsSender()).publish("service down"))
    """),
    "composite": source("""
        class File:
            def __init__(self, name, size):
                self.name, self.size = name, size

            def bytes(self):
                return self.size

        class Folder:
            def __init__(self, name):
                self.name, self.children = name, []

            def add(self, child):
                self.children.append(child)

            def bytes(self):
                return sum(child.bytes() for child in self.children)

        root = Folder("src")
        root.add(File("a.py", 100))
        root.add(File("b.py", 200))
        print(root.bytes())
    """),
    "decorator": source("""
        class Text:
            def render(self):
                return "hello"

        class Uppercase:
            def __init__(self, wrapped):
                self.wrapped = wrapped

            def render(self):
                return self.wrapped.render().upper()

        class Brackets:
            def __init__(self, wrapped):
                self.wrapped = wrapped

            def render(self):
                return f"[{self.wrapped.render()}]"

        view = Brackets(Uppercase(Text()))
        print(view.render())
    """),
    "facade": source("""
        class Inventory:
            def reserve(self, product): return f"reserved {product}"

        class Payment:
            def charge(self, amount): return f"charged {amount}"

        class Shipping:
            def schedule(self): return "shipping scheduled"

        class Checkout:
            def __init__(self):
                self.inventory, self.payment, self.shipping = Inventory(), Payment(), Shipping()

            def place(self, product, amount):
                return [self.inventory.reserve(product), self.payment.charge(amount), self.shipping.schedule()]

        print(Checkout().place("book", 20))
    """),
    "flyweight": source("""
        class Icon:
            def __init__(self, color):
                self.color = color

        class IconFactory:
            cache = {}

            @classmethod
            def get(cls, color):
                return cls.cache.setdefault(color, Icon(color))

        red1, red2 = IconFactory.get("red"), IconFactory.get("red")
        blue = IconFactory.get("blue")
        print(red1 is red2, red1 is blue)
    """),
    "proxy": source("""
        class ReportService:
            def report(self, user):
                return f"private report for {user}"

        class SecuredReportProxy:
            def __init__(self, allowed):
                self.allowed, self.service = allowed, ReportService()

            def report(self, user):
                if user not in self.allowed:
                    return "access denied"
                return self.service.report(user)

        proxy = SecuredReportProxy({"Madhu"})
        print(proxy.report("Madhu"))
        print(proxy.report("Other"))
    """),
    "chain_of_responsibility": source("""
        class Handler:
            def __init__(self, next_handler=None):
                self.next = next_handler

            def handle(self, request):
                if self.next:
                    return self.next.handle(request)
                return f"unhandled {request}"

        class Auth(Handler):
            def handle(self, request):
                if not request["user"]:
                    return "reject: no user"
                return super().handle(request)

        class Limit(Handler):
            def handle(self, request):
                if request["amount"] > 100:
                    return "reject: limit"
                return "approved"

        chain = Auth(Limit())
        print(chain.handle({"user": "Madhu", "amount": 50}))
    """),
    "command": source("""
        class Light:
            def __init__(self): self.on = False

            def toggle(self): self.on = not self.on

        class ToggleCommand:
            def __init__(self, light): self.light = light
            def execute(self): self.light.toggle()
            def undo(self): self.light.toggle()

        light = Light()
        command = ToggleCommand(light)
        command.execute()
        print(light.on)
        command.undo()
        print(light.on)
    """),
    "interpreter": source("""
        class Number:
            def __init__(self, value): self.value = value
            def evaluate(self): return self.value

        class Add:
            def __init__(self, left, right): self.left, self.right = left, right
            def evaluate(self): return self.left.evaluate() + self.right.evaluate()

        expression = Add(Add(Number(2), Number(3)), Number(4))
        print(expression.evaluate())
    """),
    "iterator": source("""
        class Playlist:
            def __init__(self, songs): self.songs = songs
            def __iter__(self):
                return iter(self.songs)

        for song in Playlist(["Intro", "Main", "End"]):
            print(song)
    """),
    "mediator": source("""
        class ChatRoom:
            def send(self, sender, message):
                print(f"{sender}: {message}")

        class User:
            def __init__(self, name, room): self.name, self.room = name, room
            def say(self, message): self.room.send(self.name, message)

        room = ChatRoom()
        User("A", room).say("hello")
        User("B", room).say("hi")
    """),
    "memento": source("""
        class Editor:
            def __init__(self): self.text = ""
            def save(self): return self.text
            def restore(self, snapshot): self.text = snapshot

        class History:
            def __init__(self): self.values = []

        editor, history = Editor(), History()
        editor.text = "version 1"
        history.values.append(editor.save())
        editor.text = "version 2"
        editor.restore(history.values.pop())
        print(editor.text)
    """),
    "observer": source("""
        class Store:
            def __init__(self):
                self.price, self.observers = 0, []

            def subscribe(self, observer): self.observers.append(observer)
            def set_price(self, price):
                self.price = price
                for observer in self.observers:
                    observer(price)

        store = Store()
        store.subscribe(lambda price: print("screen", price))
        store.subscribe(lambda price: print("log", price))
        store.set_price(25)
    """),
    "state": source("""
        class Draft:
            def next(self): return Review()
            def publish(self): return "cannot publish draft"

        class Review:
            def next(self): return Published()
            def publish(self): return "published"

        class Published:
            def next(self): return self
            def publish(self): return "already published"

        class Document:
            def __init__(self): self.state = Draft()
            def advance(self): self.state = self.state.next()
            def publish(self): return self.state.publish()

        document = Document()
        document.advance()
        print(document.publish())
    """),
    "strategy": source("""
        class FixedDiscount:
            def apply(self, amount): return amount - 5

        class PercentageDiscount:
            def apply(self, amount): return amount * 0.9

        class Checkout:
            def __init__(self, strategy): self.strategy = strategy
            def total(self, amount): return self.strategy.apply(amount)

        print(Checkout(FixedDiscount()).total(50))
        print(Checkout(PercentageDiscount()).total(50))
    """),
    "template_method": source("""
        from abc import ABC, abstractmethod

        class ImportJob(ABC):
            def run(self):
                data = self.read()
                clean = self.transform(data)
                self.save(clean)

            @abstractmethod
            def read(self): ...

            def transform(self, data): return data.strip().upper()
            def save(self, data): print("saved", data)

        class CsvImport(ImportJob):
            def read(self): return "  alice  "

        CsvImport().run()
    """),
    "visitor": source("""
        class Text:
            def accept(self, visitor): visitor.visit_text(self)

        class Image:
            def accept(self, visitor): visitor.visit_image(self)

        class HtmlExport:
            def visit_text(self, element): print("<p>text</p>")
            def visit_image(self, element): print("<img />")

        visitor = HtmlExport()
        for element in [Text(), Image()]:
            element.accept(visitor)
    """),
}


def python_program(pattern_id: str) -> str:
    try:
        return PYTHON_PROGRAMS[pattern_id]
    except KeyError as exc:
        raise ValueError(f"No Python program for {pattern_id!r}") from exc
