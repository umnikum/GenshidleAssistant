from collections import Counter
import tkinter as tk
from tkinter import ttk
from collections import defaultdict
from typing import List

class Character:
    def __init__(self, init_line):
        parts = init_line.split()
        if len(parts) < 6:
            print('insufficient parameters: ', parts)
        else:
            self.name = parts[0]
            self.rarity = int(parts[1])
            self.element = parts[2]
            self.weapon = parts[3]
            self.affiliation = parts[4]
            self.release = float(parts[5])
    
    def __str__(self):
        return self.name

def load_characters():
    with open('characters.dat', 'r') as infile:
        return [Character(line) for line in infile]

class Criteria:
    def __init__(self):
        self.rarity = None
        self.element = None
        self.relement = []
        self.weapon = None
        self.rweapon = []
        self.affiliation = None
        self.raffiliation = []
        self.release_begin, self.release_end = 1.0, 6.6

    def set(self, attribute, value):
        if attribute == 'rarity':
            self.rarity = value
        elif 'release' in attribute:
            setattr(self, attribute, value)
        else:
            setattr(self, attribute, value)

    def reset(self, attr='All'):
        if attr=='All':
            self.rarity = None
            self.element = None
            self.relement.clear()
            self.weapon = None
            self.rweapon.clear()
            self.affiliation = None
            self.raffiliation.clear()
            self.release_begin, self.release_end = 1.0, 6.6
        elif attr=='release':
            self.release = None
            self.release_begin, self.release_end = 1.0, 6.6
        else:
            setattr(self, attr, None)
            if 'rarity' not in attr:
                getattr(self, f'r{attr}').clear()
    
    def remove(self, attribute, value):
        setattr(self, attribute, None)
        lst = getattr(self, f'r{attribute}')
        if value not in lst:
            lst.append(value)
    
    def check(self, character):
        if self.rarity:
            if self.rarity != character.rarity:
                return False
        if self.element:
            if self.element != character.element:
                return False
        elif character.element in self.relement:
            return False
        if self.weapon:
            if self.weapon != character.weapon:
                return False
        elif character.weapon in self.rweapon:
            return False
        if self.affiliation:
            if self.affiliation != character.affiliation:
                return False
        elif character.affiliation in self.raffiliation:
            return False
        if character.release < self.release_begin or character.release > self.release_end:
            return False
        return True
    
    def __str__(self):
        ans = ''
        if self.rarity:
            ans += str(self.rarity)
        if self.element:
            if ans != '':
                ans += '\t'
            ans += self.element
        if self.weapon:
            if ans != '':
                ans += '\t'
            ans += self.weapon
        if self.affiliation:
            if ans != '':
                ans += '\t'
            ans += self.affiliation
        ans += f"{self.release_begin}-{self.release_end}"
        return ans

class Engine:
    def __init__(self):
        self.characters = load_characters()
        self.criteria = Criteria()
    
    def set(self, attribute, value):
        self.criteria.set(attribute, value)
    
    def remove(self, attribute, value):
        self.criteria.remove(attribute, value)
    
    def reset(self, attribute):
        self.criteria.reset(attribute)
    
    def collect(self, attributes=None):
        return [character for character in self.characters if self.criteria.check(character)]

engine = Engine()
weapons = ['Claymore', 'Catalyst', 'Sword', 'Bow', 'Polearm']
elements = ['Anemo', 'Geo', 'Electro', 'Dendro', 'Hydro', 'Pyro', 'Cryo']
affiliations = ['Mondstadt', 'Liyue', 'Inazuma', 'Sumeru', 'Fontaine', 'Natlan', 'Nod-Krai', 'Snezhnaya', 'Other']
font_style = ("Arial", 10, "bold")

class ValueButton:
    def __init__(self, root, name):
        self.root = root
        self.colors = ["gray", "red", "green"]
        self.current_index = 0
        self.name = name
        self.button = tk.Button(
                root,
                text=name,
                font=font_style,
                width=5,
                height=2,
                bg=self.colors[self.current_index],
                fg="black",
                activebackground=self.colors[self.current_index],
                command = self.execute
        )
    
    def switch_colour(self):
        self.current_index = (self.current_index + 1) % len(self.colors)
        new_color = self.colors[self.current_index]
        self.button.config(
            bg=new_color,
            activebackground=new_color
        )
        self.button.config(fg="black" if self.current_index == 0 else "white")

    def execute(self):
        self.switch_colour()
        match(self.current_index):
            case 0:
                engine.reset(self.root.name)
            case 1:
                engine.remove(self.root.name, self.name)
            case 2:
                engine.set(self.root.name, self.name)
        
    
    def reset(self):
        self.current_index = 0
        self.button.config(
            bg="gray",
            activebackground="gray",
            fg="black"
        )
        engine.reset(self.root.name)

class RarityButton:
    def __init__(self, root):
        self.root = root
        self.texts = [None, 4, 5]
        self.colors = ["gray", "green", "green"]
        self.current_index = 0
        self.name = 'rarity'
        self.button = tk.Button(
                root,
                text='None',
                font=font_style,
                width=5,
                height=2,
                bg=self.colors[self.current_index],
                fg="black",
                activebackground=self.colors[self.current_index],
                command = self.execute
        )
    
    def switch_colour(self):
        self.current_index = (self.current_index + 1) % len(self.colors)
        new_color = self.colors[self.current_index]
        self.button.config(
            text=str(self.texts[self.current_index]),
            bg=new_color,
            activebackground=new_color
        )
        self.button.config(fg="black" if self.current_index == 0 else "white")

    def execute(self):
        self.switch_colour()
        if self.current_index==0:
            engine.reset(self.name)
        else:
            engine.set(self.name, self.current_index+3)

    def reset(self):
        self.current_index = 0
        self.button.config(
        	text="None",
            bg="gray",
            activebackground="gray",
            fg="black"
        )
        engine.reset(self.name)

class RangeSlider:
    def __init__(self, parent, min_val=1.0, max_val=6.6, initial_min=1.0, initial_max=6.6, width=200, height=50):
        self.canvas = tk.Canvas(parent, width=width, height=height, bg="gray95", highlightthickness=1)
        
        self.min_val = min_val
        self.max_val = max_val
        self.width = width
        self.height = height
        
        self.current_min = tk.DoubleVar(value=initial_min)
        self.current_max = tk.DoubleVar(value=initial_max)
        
        self.trough = self.canvas.create_rectangle(20, 25, self.width-20, self.height//2, fill="gray95", outline="black")
        
        self.min_handle = self.canvas.create_rectangle(0, 10, 0, self.height, fill="gray95", outline="green", width=3)
        self.max_handle = self.canvas.create_rectangle(0, 10, 0, self.height, fill="gray95", outline="green", width=3)

        self.min_text = self.canvas.create_text(0, self.height//2+10, text="", font=font_style)
        self.max_text = self.canvas.create_text(0, self.height//2+10, text="", font=font_style)
        
        self.update_positions()
        
        self.canvas.bind("<Button-1>", self.on_click)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)
    
    def value_to_x(self, value):
        ratio = (value - self.min_val) / (self.max_val - self.min_val)
        return 20 + ratio * (self.width - 40)
    
    def x_to_value(self, x):
        ratio = (x - 20) / (self.width - 40)
        value = self.min_val + ratio * (self.max_val - self.min_val)
        return max(self.min_val, min(self.max_val, round(value, 1)))
    
    def update_positions(self):
        min_x = self.value_to_x(self.current_min.get())
        max_x = self.value_to_x(self.current_max.get())
        
        # Update handles
        self.canvas.coords(self.min_handle, min_x-8, 12, min_x+8, 48)
        self.canvas.coords(self.max_handle, max_x-8, 12, max_x+8, 48)

        self.canvas.coords(self.min_text, min_x, (self.height)//2+10)
        self.canvas.itemconfig(self.min_text, text=f"{self.current_min.get():.1f}")

        engine.set('release_begin', self.current_min.get())
        engine.set('release_end', self.current_max.get())
        
        self.canvas.coords(self.max_text, max_x, (self.height)//2+10)
        self.canvas.itemconfig(self.max_text, text=f"{self.current_max.get():.1f}")
    
    def on_click(self, event):
        x = event.x
        min_x = self.value_to_x(self.current_min.get())
        max_x = self.value_to_x(self.current_max.get())
        
        self.dragging = "min" if abs(x - min_x) <= abs(x - max_x) else "max"
    
    def on_drag(self, event):
        x = max(20, min(event.x, self.width-20))
        new_value = self.x_to_value(x)
        
        if self.dragging == "min":
            if new_value <= self.current_max.get():
                self.current_min.set(new_value)
        else:
            if new_value >= self.current_min.get():
                self.current_max.set(new_value)
        
        self.update_positions()
    
    def on_release(self, event):
        self.dragging = None

    def reset(self):
        self.current_min.set(self.min_val)
        self.current_max.set(self.max_val)
        self.update_positions()


class GUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Genshidle Assistant")
        self.root.geometry("1200x800")
        self.root.resizable(False, False)
        
        self.weapon_frame = tk.Frame(self.root)
        self.weapon_frame.name = 'weapon'
        self.weapon_frame.pack(pady=10)
        self.weapon_frame.buttons = [ValueButton(self.weapon_frame, name) for name in weapons]
        for button in self.weapon_frame.buttons:
            button.button.pack(side=tk.LEFT, padx=10)
        
        self.element_frame = tk.Frame(self.root)
        self.element_frame.name = 'element'
        self.element_frame.pack(pady=10)
        self.element_frame.buttons = [ValueButton(self.element_frame, name) for name in elements]
        for button in self.element_frame.buttons:
            button.button.pack(side=tk.LEFT, padx=10)
        
        self.affiliation_frame = tk.Frame(self.root)
        self.affiliation_frame.name = 'affiliation'
        self.affiliation_frame.pack(pady=10)
        self.affiliation_frame.buttons = [ValueButton(self.affiliation_frame, name) for name in affiliations]
        for button in self.affiliation_frame.buttons:
            button.button.pack(side=tk.LEFT, padx=10)
        
        self.aggregation_frame = tk.Frame(self.root)
        self.aggregation_frame.pack(pady=10)
        self.aggregation_frame.rarity = RarityButton(self.aggregation_frame)
        self.aggregation_frame.slider = RangeSlider(self.aggregation_frame)
        self.aggregation_frame.reset = tk.Button(
            self.aggregation_frame,
            text="reset",
            font=font_style,
            bg="gray",
            fg="white",
            width=5,
            height=2,
            command=self.reset_all
        )
        self.aggregation_frame.search = tk.Button(
            self.aggregation_frame,
            text="search",
            font=font_style,
            bg="gray",
            fg="white",
            width=5,
            height=2,
            command=self.refresh_tabs
        )
        self.aggregation_frame.rarity.button.pack(side=tk.LEFT, padx=10)
        self.aggregation_frame.slider.canvas.pack(side=tk.LEFT, padx=10)
        self.aggregation_frame.reset.pack(side=tk.LEFT, padx=10)
        self.aggregation_frame.search.pack(side=tk.LEFT, padx=10)
        
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=10)
        self.tab_configs = [
            ("Element", "Weapon", "Affiliation"),
            ("Element", "Affiliation", "Weapon"),
            ("Weapon", "Affiliation", "Element"),
        ]
        self.refresh_tabs()
    
    def refresh_tabs(self):
        for tab in self.notebook.tabs():
            self.notebook.forget(tab)
        for row_attr, col_attr, sort_attr in self.tab_configs:
            self.create_pair_tab(row_attr, col_attr, sort_attr)
        
    def create_pair_tab(self, row_attr: str, col_attr: str, cell_sort_attr: str):
        items = engine.collect()
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text=f"{row_attr} × {col_attr}")

        row_values = sorted(list(set(getattr(item, row_attr.lower()) for item in items)))
        col_values = sorted(list(set(getattr(item, col_attr.lower()) for item in items)))

        table_data = defaultdict(lambda: defaultdict(list))
        for item in items:
            r_val = getattr(item, row_attr.lower())
            c_val = getattr(item, col_attr.lower())
            table_data[r_val][c_val].append(item)

        columns = ["Row Header"] + col_values
        tree = ttk.Treeview(tab, columns=columns, show="headings", height=25)

        style = ttk.Style()
        style.configure("Treeview", rowheight=78)
        style.configure("Treeview.Heading", font=("Arial", 10, "bold"))

        tree.heading("Row Header", text=row_attr)
        tree.column("Row Header", width=80, anchor="w", minwidth=70)
        
        for col in col_values:
            tree.heading(col, text=col)
            tree.column(col, width=205, anchor="center", minwidth=190)

        for r_val in row_values:
            values = [r_val]
            for c_val in col_values:
                cell_items = table_data[r_val][c_val]
                
                if cell_items:
                    cell_items.sort(key=lambda x: getattr(x, cell_sort_attr.lower()))
                    cell_text = "\n".join([f"{item.name}" for item in cell_items])
                else:
                    cell_text = ""
                
                values.append(cell_text)
            
            tree.insert("", "end", values=values)

        v_scrollbar = ttk.Scrollbar(tab, orient="vertical", command=tree.yview)
        h_scrollbar = ttk.Scrollbar(tab, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)

        tree.pack(side="left", fill="both", expand=True)
        v_scrollbar.pack(side="right", fill="y")
        h_scrollbar.pack(side="bottom", fill="x")
    
    def reset_all(self):
        for button in self.weapon_frame.buttons:
            button.reset()
        for button in self.affiliation_frame.buttons:
            button.reset()
        for button in self.element_frame.buttons:
            button.reset()
        self.aggregation_frame.rarity.reset()
        self.aggregation_frame.slider.reset()
        engine.reset('All')

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    app = GUI()
    app.run() 
