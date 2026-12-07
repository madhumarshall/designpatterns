from __future__ import annotations

from programs.common import source


JAVA_PROGRAMS: dict[str, str] = {
    "singleton": source("""
        class Main {
            static class Config {
                private static final Config INSTANCE = new Config();
                final String mode = "production";
                private Config() {}
                static Config getInstance() { return INSTANCE; }
            }
            public static void main(String[] args) {
                System.out.println(Config.getInstance() == Config.getInstance());
            }
        }
    """),
    "factory_method": source("""
        class Main {
            interface Transport { String deliver(); }
            static class Truck implements Transport { public String deliver(){ return "deliver by road"; } }
            static class Ship implements Transport { public String deliver(){ return "deliver by sea"; } }
            static abstract class Logistics { abstract Transport create(); }
            static class RoadLogistics extends Logistics { Transport create(){ return new Truck(); } }
            static class SeaLogistics extends Logistics { Transport create(){ return new Ship(); } }
            public static void main(String[] args) {
                Logistics logistics = new SeaLogistics();
                System.out.println(logistics.create().deliver());
            }
        }
    """),
    "abstract_factory": source("""
        class Main {
            interface Button { String draw(); }
            static class LightButton implements Button { public String draw(){ return "light button"; } }
            static class DarkButton implements Button { public String draw(){ return "dark button"; } }
            interface ThemeFactory { Button button(); }
            static class LightFactory implements ThemeFactory { public Button button(){ return new LightButton(); } }
            static class DarkFactory implements ThemeFactory { public Button button(){ return new DarkButton(); } }
            public static void main(String[] args) {
                ThemeFactory factory = new DarkFactory();
                System.out.println(factory.button().draw());
            }
        }
    """),
    "builder": source("""
        class Main {
            static class Request { String method, url; int timeout;
                Request(String method,String url,int timeout){this.method=method;this.url=url;this.timeout=timeout;}
            }
            static class RequestBuilder {
                String method="GET", url="/"; int timeout=30;
                RequestBuilder url(String value){url=value;return this;}
                RequestBuilder post(){method="POST";return this;}
                RequestBuilder timeout(int value){timeout=value;return this;}
                Request build(){return new Request(method,url,timeout);}
            }
            public static void main(String[] args) {
                Request request=new RequestBuilder().url("/orders").post().timeout(5).build();
                System.out.println(request.method+" "+request.url+" "+request.timeout);
            }
        }
    """),
    "prototype": source("""
        import java.util.*;
        class Main {
            static class ReportTemplate implements Cloneable {
                String title; List<String> sections;
                ReportTemplate(String title,List<String> sections){this.title=title;this.sections=sections;}
                public ReportTemplate clone(){
                    return new ReportTemplate(title,new ArrayList<>(sections));
                }
            }
            public static void main(String[] args) {
                ReportTemplate template=new ReportTemplate("Monthly",List.of("Summary","Totals"));
                ReportTemplate april=template.clone(); april.title="April";
                System.out.println(april.title+" "+april.sections);
            }
        }
    """),
    "adapter": source("""
        class Main {
            static class LegacyPayment { String chargeCents(int cents){return "charged "+cents+" cents";} }
            interface Gateway { String pay(double amount); }
            static class Adapter implements Gateway {
                LegacyPayment legacy;
                Adapter(LegacyPayment legacy){this.legacy=legacy;}
                public String pay(double amount){return legacy.chargeCents((int)Math.round(amount*100));}
            }
            public static void main(String[] args) {
                System.out.println(new Adapter(new LegacyPayment()).pay(12.50));
            }
        }
    """),
    "bridge": source("""
        class Main {
            interface Sender { String send(String text); }
            static class Email implements Sender { public String send(String t){return "email: "+t;} }
            static class Sms implements Sender { public String send(String t){return "sms: "+t;} }
            static abstract class Notification {
                protected Sender sender; Notification(Sender sender){this.sender=sender;}
            }
            static class Alert extends Notification {
                Alert(Sender sender){super(sender);}
                String publish(String text){return sender.send("ALERT "+text);}
            }
            public static void main(String[] args) {System.out.println(new Alert(new Sms()).publish("service down"));}
        }
    """),
    "composite": source("""
        import java.util.*;
        class Main {
            interface Entry { int bytes(); }
            static class File implements Entry {
                int size; File(int size){this.size=size;} public int bytes(){return size;}
            }
            static class Folder implements Entry {
                List<Entry> children=new ArrayList<>();
                void add(Entry child){children.add(child);}
                public int bytes(){return children.stream().mapToInt(Entry::bytes).sum();}
            }
            public static void main(String[] args){
                Folder root=new Folder();root.add(new File(100));root.add(new File(200));
                System.out.println(root.bytes());
            }
        }
    """),
    "decorator": source("""
        class Main {
            interface Text { String render(); }
            static class Plain implements Text { public String render(){return "hello";} }
            static class Upper implements Text {
                Text wrapped; Upper(Text t){wrapped=t;}
                public String render(){return wrapped.render().toUpperCase();}
            }
            static class Brackets implements Text {
                Text wrapped; Brackets(Text t){wrapped=t;}
                public String render(){return "["+wrapped.render()+"]";}
            }
            public static void main(String[] args){System.out.println(new Brackets(new Upper(new Plain())).render());}
        }
    """),
    "facade": source("""
        import java.util.*;
        class Main {
            static class Inventory {String reserve(String p){return "reserved "+p;}}
            static class Payment {String charge(int amount){return "charged "+amount;}}
            static class Shipping {String schedule(){return "shipping scheduled";}}
            static class Checkout {
                Inventory inventory=new Inventory();Payment payment=new Payment();Shipping shipping=new Shipping();
                List<String> place(String p,int amount){return List.of(inventory.reserve(p),payment.charge(amount),shipping.schedule());}
            }
            public static void main(String[] args){System.out.println(new Checkout().place("book",20));}
        }
    """),
    "flyweight": source("""
        import java.util.*;
        class Main {
            static class Icon {String color;Icon(String c){color=c;}}
            static class IconFactory {
                static Map<String,Icon> cache=new HashMap<>();
                static Icon get(String color){return cache.computeIfAbsent(color,Icon::new);}
            }
            public static void main(String[] args){
                Icon a=IconFactory.get("red"),b=IconFactory.get("red"),c=IconFactory.get("blue");
                System.out.println((a==b)+" "+(a==c));
            }
        }
    """),
    "proxy": source("""
        import java.util.*;
        class Main {
            static class ReportService {String report(String user){return "private report for "+user;}}
            static class SecuredProxy {
                Set<String> allowed;ReportService service=new ReportService();
                SecuredProxy(Set<String> allowed){this.allowed=allowed;}
                String report(String user){return allowed.contains(user)?service.report(user):"access denied";}
            }
            public static void main(String[] args){SecuredProxy proxy=new SecuredProxy(Set.of("Madhu"));
                System.out.println(proxy.report("Madhu"));System.out.println(proxy.report("Other"));}
        }
    """),
    "chain_of_responsibility": source("""
        class Main {
            static class Request {String user;int amount;Request(String u,int a){user=u;amount=a;}}
            static abstract class Handler {Handler next;Handler(Handler n){next=n;}abstract String handle(Request r);}
            static class Auth extends Handler {
                Auth(Handler n){super(n);}String handle(Request r){return r.user.isEmpty()?"reject: no user":next.handle(r);}
            }
            static class Limit extends Handler {
                Limit(){super(null);}String handle(Request r){return r.amount>100?"reject: limit":"approved";}
            }
            public static void main(String[] args){System.out.println(new Auth(new Limit()).handle(new Request("Madhu",50)));}
        }
    """),
    "command": source("""
        class Main {
            static class Light {boolean on;}
            interface Command {void execute();void undo();}
            static class Toggle implements Command {
                Light light;Toggle(Light light){this.light=light;}
                public void execute(){light.on=!light.on;}
                public void undo(){light.on=!light.on;}
            }
            public static void main(String[] args){Light light=new Light();Command command=new Toggle(light);
                command.execute();System.out.println(light.on);command.undo();System.out.println(light.on);}
        }
    """),
    "interpreter": source("""
        class Main {
            interface Expression {int evaluate();}
            static class Number implements Expression {int value;Number(int v){value=v;}public int evaluate(){return value;}}
            static class Add implements Expression {
                Expression left,right;Add(Expression l,Expression r){left=l;right=r;}
                public int evaluate(){return left.evaluate()+right.evaluate();}
            }
            public static void main(String[] args){
                Expression expression=new Add(new Add(new Number(2),new Number(3)),new Number(4));
                System.out.println(expression.evaluate());
            }
        }
    """),
    "iterator": source("""
        import java.util.*;
        class Main {
            static class Playlist implements Iterable<String> {
                List<String> songs;Playlist(List<String> songs){this.songs=songs;}
                public Iterator<String> iterator(){return songs.iterator();}
            }
            public static void main(String[] args){
                for(String song:new Playlist(List.of("Intro","Main","End")))System.out.println(song);
            }
        }
    """),
    "mediator": source("""
        class Main {
            static class ChatRoom {void send(String sender,String message){System.out.println(sender+": "+message);}}
            static class User {String name;ChatRoom room;User(String n,ChatRoom r){name=n;room=r;}void say(String m){room.send(name,m);}}
            public static void main(String[] args){ChatRoom room=new ChatRoom();new User("A",room).say("hello");new User("B",room).say("hi");}
        }
    """),
    "memento": source("""
        import java.util.*;
        class Main {
            static class Editor {String text="";String save(){return text;}void restore(String snapshot){text=snapshot;}}
            public static void main(String[] args){Editor editor=new Editor();Stack<String> history=new Stack<>();
                editor.text="version 1";history.push(editor.save());editor.text="version 2";editor.restore(history.pop());
                System.out.println(editor.text);}
        }
    """),
    "observer": source("""
        import java.util.*;
        import java.util.function.Consumer;
        class Main {
            static class Store {
                List<Consumer<Integer>> observers=new ArrayList<>();
                void subscribe(Consumer<Integer> observer){observers.add(observer);}
                void setPrice(int price){for(Consumer<Integer> observer:observers)observer.accept(price);}
            }
            public static void main(String[] args){Store store=new Store();
                store.subscribe(p->System.out.println("screen "+p));store.subscribe(p->System.out.println("log "+p));
                store.setPrice(25);}
        }
    """),
    "state": source("""
        class Main {
            interface State {State next();String publish();}
            static class Draft implements State {public State next(){return new Review();}public String publish(){return "cannot publish draft";}}
            static class Review implements State {public State next(){return new Published();}public String publish(){return "published";}}
            static class Published implements State {public State next(){return this;}public String publish(){return "already published";}}
            static class Document {State state=new Draft();void advance(){state=state.next();}String publish(){return state.publish();}}
            public static void main(String[] args){Document document=new Document();document.advance();System.out.println(document.publish());}
        }
    """),
    "strategy": source("""
        class Main {
            interface Discount {double apply(double amount);}
            static class Fixed implements Discount {public double apply(double a){return a-5;}}
            static class Percentage implements Discount {public double apply(double a){return a*.9;}}
            static class Checkout {Discount strategy;Checkout(Discount s){strategy=s;}double total(double amount){return strategy.apply(amount);}}
            public static void main(String[] args){System.out.println(new Checkout(new Fixed()).total(50));System.out.println(new Checkout(new Percentage()).total(50));}
        }
    """),
    "template_method": source("""
        class Main {
            static abstract class ImportJob {
                final void run(){String data=read();String clean=transform(data);save(clean);}
                abstract String read();String transform(String data){return data.trim().toUpperCase();}
                void save(String data){System.out.println("saved "+data);}
            }
            static class CsvImport extends ImportJob {String read(){return "  alice  ";}}
            public static void main(String[] args){new CsvImport().run();}
        }
    """),
    "visitor": source("""
        class Main {
            interface Element {void accept(Visitor visitor);}
            interface Visitor {void visitText(Text t);void visitImage(Image i);}
            static class Text implements Element {public void accept(Visitor v){v.visitText(this);}}
            static class Image implements Element {public void accept(Visitor v){v.visitImage(this);}}
            static class HtmlExport implements Visitor {
                public void visitText(Text t){System.out.println("<p>text</p>");}
                public void visitImage(Image i){System.out.println("<img />");}
            }
            public static void main(String[] args){Visitor v=new HtmlExport();new Text().accept(v);new Image().accept(v);}
        }
    """),
}


def java_program(pattern_id: str) -> str:
    try:
        return JAVA_PROGRAMS[pattern_id]
    except KeyError as exc:
        raise ValueError(f"No Java program for {pattern_id!r}") from exc
