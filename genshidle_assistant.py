#!/usr/bin/env python3.12

from math import floor
from collections import Counter
import tkinter as tk
from tkinter import ttk
from collections import defaultdict
from typing import List, Callable, Any, Optional

class Character:
    def __init__(self, init_line):
        parts = init_line.split()
        if len(parts) < 6:
            print('insufficient parameters: ', parts)
        else:
            self.name = parts[0].replace('_', ' ')
            self.height = parts[1]
            self.gender = parts[2]
            self.rarity = int(parts[3])
            self.element = parts[4]
            self.weapon = parts[5]
            self.affiliation = parts[6]
            self.release = float(parts[7])
    
    def __str__(self):
        return self.name

def load_characters():
    with open('characters.dat', 'r') as infile:
        return [Character(line) for line in infile]

class Criteria:
    def __init__(self, last_patch):
        self.last_patch = last_patch
        self.rarity = None
        self.gender = None
        self.height = None
        self.rheight = []
        self.element = None
        self.relement = []
        self.weapon = None
        self.rweapon = []
        self.affiliation = None
        self.raffiliation = []
        self.release_begin, self.release_end = 1.0, last_patch

    def set(self, attribute, value):
        if attribute == 'rarity':
            self.rarity = value
        elif attribute == 'gender':
            self.gender = value
        elif 'release' in attribute:
            setattr(self, attribute, value)
        else:
            setattr(self, attribute, value)

    def reset(self, attr='All'):
        if attr=='All':
            self.rarity = None
            self.gender = None
            self.height = None
            self.rheight.clear()
            self.element = None
            self.relement.clear()
            self.weapon = None
            self.rweapon.clear()
            self.affiliation = None
            self.raffiliation.clear()
            self.release_begin, self.release_end = 1.0, self.last_patch
        elif attr=='release':
            self.release = None
            self.release_begin, self.release_end = 1.0, self.last_patch
        else:
            setattr(self, attr, None)
            if 'rarity' not in attr and 'gender' not in attr:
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
        if self.gender:
            if self.gender != character.gender:
                return False
        if self.height:
            if self.height != character.height:
                return False
        elif character.height in self.rheight:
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
    weapon = ['Claymore', 'Catalyst', 'Sword', 'Bow', 'Polearm']
    element = ['Anemo', 'Geo', 'Electro', 'Dendro', 'Hydro', 'Pyro', 'Cryo']
    affiliation = ['Mondstadt', 'Liyue', 'Inazuma', 'Sumeru', 'Fontaine', 'Natlan', 'Nod-Krai', 'Snezhnaya', 'Other']
    height = ['Tall', 'Medium', 'Short']
    patches = [1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 2.0, 2.1, 2.2, 2.3, 2.4, 2.5, 2.8, 3.0, 3.1, 3.2, 3.3, 3.4, 3.5, 3.6, 3.7, 3.8, 4.0, 4.1, 4.2, 4.3, 4.4, 4.5, 4.6, 4.7, 4.8, 5.0, 5.1, 5.2, 5.3, 5.4, 5.5, 5.6, 5.7, 5.8, 6.0, 6.1, 6.2, 6.3, 6.4, 6.5, 6.6, 6.7]
    def __init__(self):
        self.characters = load_characters()
        self.criteria = Criteria(self.patches[-1])
    
    def set(self, attribute, value):
        self.criteria.set(attribute, value)
    
    def remove(self, attribute, value):
        self.criteria.remove(attribute, value)
    
    def reset(self, attribute):
        self.criteria.reset(attribute)
    
    def collect(self, attributes=None):
        return [character for character in self.characters if self.criteria.check(character)]

engine = Engine()
font_style = ("Arial", 10, "bold")

class TwoStateFilter(tk.Frame):
    def __init__(self, parent, quality, A=True, B=False, **kwargs):
        super().__init__(parent, **kwargs)
        self.parent = parent
        self.quality = quality
        self.state = None
        self.A, self.B = A, B
        self.button_a = tk.Button(self, text=str(A), font=font_style, width=3, height=1, bg="gray", fg="black", activebackground="gray", command = self.press_a)
        self.button_b = tk.Button(self, text=str(B), font=font_style, width=3, height=1, bg="gray", fg="black", activebackground="gray", command = self.press_b)
        self.button_a.pack(side=tk.LEFT, padx=0)
        self.button_b.pack(side=tk.LEFT, padx=0)
    def press_a(self):
        match(self.state):
            case None | self.B:
                self.state = self.A
                self.button_a.config(fg="white", bg='green', activebackground='green')
                self.button_b.config(fg="white", bg='red', activebackground='red')
            case self.A:
                self.state = None
                self.button_a.config(fg="black", bg='gray', activebackground='gray')
                self.button_b.config(fg="black", bg='gray', activebackground='gray')
        self.execute()
    def press_b(self):
        match(self.state):
            case None | self.A:
                self.state = self.B
                self.button_b.config(fg="white", bg='green', activebackground='green')
                self.button_a.config(fg="white", bg='red', activebackground='red')
            case self.B:
                self.state = None
                self.button_a.config(fg="black", bg='gray', activebackground='gray')
                self.button_b.config(fg="black", bg='gray', activebackground='gray')
        self.execute()
    def execute(self):
        if self.state is None:
            engine.reset(self.quality)
        else:
            engine.set(self.quality, self.state)
    def reset(self):
        self.state = None
        self.button_a.config(fg="black", bg='gray', activebackground='gray')
        self.button_b.config(fg="black", bg='gray', activebackground='gray')
        engine.reset(self.quality)
class ChoiceButton(tk.Button):
    def __init__(self, parent, text, **kwargs):
        self.parent = parent
        self.current_index = 0
        self.name = text
        super().__init__(parent, text=text, font=font_style, width=parent.width, height=parent.height, bg=parent.colors[self.current_index], fg="black", activebackground=parent.colors[self.current_index], command = self.execute, **kwargs)
    def switch_colour(self):
        self.current_index = (self.current_index + 1) % len(self.parent.colors)
        new_color = self.parent.colors[self.current_index]
        self.config(bg=new_color, activebackground=new_color)
        self.config(fg="black" if self.current_index == 0 else "white")
    def execute(self):
        self.switch_colour()
        match(self.current_index):
            case 0:
                engine.reset(self.parent.quality)
            case 1:
                engine.remove(self.parent.quality, self.name)
            case 2:
                engine.set(self.parent.quality, self.name)
    def reset(self):
        self.current_index = 0
        self.config(bg="gray", activebackground="gray", fg="black")

class MultichoiceFilter(tk.Frame):
    def __init__(self, parent, quality, **kwargs):
        super().__init__(parent, **kwargs)
        self.width = 5
        self.height = 1
        self.quality = quality
        self.colors = ['gray', 'red', 'green']
        self.buttons = [ChoiceButton(self, name) for name in getattr(engine, quality)]
        for button in self.buttons:
            button.pack(side=tk.LEFT, padx=10)
    def reset(self):
        engine.reset(self.quality)
        for button in self.buttons:
            button.reset()

class DynamicButtonList(tk.Frame):
    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)
        
        self.buttons_data = []
        self.entry_var = tk.StringVar()
        self.entry = tk.Entry(
            self,
            textvariable=self.entry_var,
            font=("Arial", 11),
            width=30,
            relief="solid",
            bd=1
        )
        self.entry.pack(fill=tk.X, pady=(0, 8))
        self.entry.bind("<Return>", self.on_enter_pressed)

        self.button_frame = tk.Frame(self)
        self.button_frame.pack(fill=tk.BOTH, expand=True)
    
    def on_enter_pressed(self, event=None):
        text = self.entry_var.get().strip()
        if text:
            self.add_button(text)
            self.entry_var.set("")
            self.entry.focus_set()
    
    def add_button(self, text: str):
        text = text.strip()
        if text and text not in self.buttons_data:
            self.buttons_data.append(text)
            self.buttons_data.sort()
            self._refresh_buttons()
    
    def remove_button(self, text: str):
        if text in self.buttons_data:
            self.buttons_data.remove(text)
            self._refresh_buttons()
    
    def _refresh_buttons(self):
        for widget in self.button_frame.winfo_children():
            widget.destroy()
        
        for text in self.buttons_data:
            btn = tk.Button(
                self.button_frame,
                text=text,
                font=("Arial", 10),
                relief="raised",
                bd=2,
                command=lambda t=text: self.remove_button(t)
            )
            btn.pack(fill=tk.X, pady=3)
    
    def set(self, values: list[str]):
        self.buttons_data = sorted({str(v).strip() for v in values if str(v).strip()})
        self._refresh_buttons()
    
    def get(self) -> list[str]:
        return self.buttons_data.copy()

class SliderHandle:
    def __init__(self, slider:int, width:int, init_x:int, fill="gray95", outline="green"):
        self.slider = slider
        self.init_x, self.cur_x = init_x, init_x
        self.width=width
        width, height = int(self.slider["width"]), int(self.slider["height"])
        self.rectangle = slider.create_rectangle(self.slider.h_boarder, self.slider.v_boarder, self.slider.h_boarder+self.width, height-self.slider.v_boarder, fill=fill, outline=outline, width=3)
        self.text = slider.create_text(self.slider.h_boarder, height-self.slider.v_boarder//2, text="", font=font_style)
        self.update()
    
    def update(self):
        width, height = int(self.slider["width"]), int(self.slider["height"])
        self.slider.coords(self.rectangle, self.cur_x-self.width//2, self.slider.v_boarder, self.cur_x+self.width//2, height-self.slider.v_boarder)
        self.slider.coords(self.text, self.cur_x, height-self.slider.v_boarder//2)
        self.slider.itemconfig(self.text, text=self.slider.value_presentation(self.slider.get_val(self.cur_x)))
    
    def get(self):
        return self.slider.get_val(self.cur_x)
    
    def set(self, x):
        self.cur_x = x
    
    def reset(self):
        self.cur_x = self.init_x
    
    def delete(self):
        self.slider.delete(self.rectangle)
        self.slider.delete(self.text)
        
class Multislider(tk.Canvas):
    def __init__(self, parent, values=[0.0, 0.2, 0.4, 0.6, 0.8, 1.0], value_presentation = str, **kwargs):
        super().__init__(parent, **kwargs)
        self.v_boarder, self.h_boarder = kwargs.pop('v_boarder', 10), kwargs.pop('h_boarder', 20)
        self.handle_size = kwargs.pop('handle_size', 10)
        self.value_presentation = value_presentation
        l = len(values)
        width, height = int(self["width"]), int(self["height"])
        self.x_step = (width-2*self.h_boarder)/(l-1)
        self.values = {self.h_boarder + floor(i*self.x_step): values[i] for i in range(l)}
        h=(height-2*self.v_boarder)//5
        self.trough = self.create_rectangle(self.h_boarder, self.v_boarder+2*h, width-self.h_boarder, self.v_boarder+3*h, fill="gray95", outline="black")
        self.handles=[]
        self.bind("<Button-1>", self.on_click)
        self.bind("<B1-Motion>", self.on_drag)
        self.bind("<ButtonRelease-1>", self.on_release)
    def snap_to_grid(self, x:int):
        w, l = int(self["width"]) - 2*self.h_boarder, len(self.values)
        grid_x = floor(round((max(self.h_boarder, min(x, w+self.h_boarder))-self.h_boarder)/self.x_step)*self.x_step+self.h_boarder)
        return grid_x
    def get_val(self, x:int):
        return self.values[self.snap_to_grid(x)]
    def get_handle(self, x:int):
        if len(self.handles) < 1:
            return None
        dx = [abs(x-handle.cur_x) for handle in self.handles]
        closest_handle, min_dx = 0, dx[0]
        for i in range(1, len(dx)):
            if dx[i] < min_dx:
                closest_handle, min_dx = i, dx[i]
        return closest_handle
        
    def add_handle(self, init_value):
        for x, val in self.values.items():
            if val == init_value:
                index = len(self.handles)
                for i in range(index):
                    if self.handles[i].cur_x > x:
                        self.handles.insert(i, SliderHandle(self, self.handle_size, x))
                        self.handles[i].update()
                        return i
                self.handles.insert(index, SliderHandle(self, self.handle_size, x))
                self.handles[index].update()
                return index

    def reset(self):
        for handle in self.handles:
            handle.reset()
        self.update_positions()
    
    def update_positions(self):
        engine.set('release_begin', self.get_val(self.handles[0].cur_x))
        engine.set('release_end', self.get_val(self.handles[1].cur_x))
        for handle in self.handles:
            handle.update()
    
    def on_click(self, event):
        self.dragging = self.get_handle(event.x)
    
    def on_drag(self, event):
        width = int(self["width"])
        start = self.h_boarder if self.dragging==0 else floor(self.handles[self.dragging-1].cur_x+self.x_step)
        finish = width-self.h_boarder if self.dragging == len(self.handles)-1 else floor(self.handles[self.dragging+1].cur_x - self.x_step)
        self.handles[self.dragging].set(max(start, min(self.snap_to_grid(event.x), finish)))
        self.update_positions()
    
    def on_release(self, event):
        self.dragging = None

class ValueTable:
    def __init__(self, root, data, rattr:str, cattr:str, rheight=20, cwidth=120):
        self.r_val = sorted(list(set(getattr(val, rattr.lower()) for val in data)))
        self.c_val = sorted(list(set(getattr(val, cattr.lower()) for val in data)))
        self.data = [[[item for item in data if getattr(item, rattr.lower())==row and getattr(item, cattr.lower())==col] for col in self.c_val] for row in self.r_val]
        
        self.canvas = tk.Canvas(root, bg="white", highlightthickness=0)
        self.objects = [self.canvas.create_rectangle(cwidth*(i+1), 0, cwidth*(i+2), rheight) for i in range(len(self.c_val))]
        for x in range(len(self.c_val)):
            self.objects.append(self.canvas.create_text(cwidth*(x+1)+cwidth//2, rheight//2, text=self.c_val[x]))
        y_cumulative_offset = 0
        for y in range(len(self.r_val)):
            max_items = max(len(self.data[y][x]) for x in range(len(self.c_val)))
            self.objects.append(self.canvas.create_rectangle(0, (y+1)*rheight+y_cumulative_offset, cwidth, (y+1+max_items)*rheight+y_cumulative_offset))
            self.objects.append(self.canvas.create_text(cwidth//2, (y+2)*rheight - rheight//2+y_cumulative_offset, text=self.r_val[y]))
            for x in range(len(self.c_val)):
                self.objects.append(self.canvas.create_rectangle(cwidth*(x+1), (y+1)*rheight+y_cumulative_offset, cwidth*(x+2), (y+1+max_items)*rheight+y_cumulative_offset))
                items = self.data[y][x]
                for i in range(len(items)):
                    self.objects.append(self.canvas.create_text(cwidth*(x+1)+cwidth//2, (y+2+i)*rheight - rheight//2+y_cumulative_offset, text=items[i]))
            y_cumulative_offset += (max_items-1)*rheight
        height, width = rheight*(len(self.r_val)+1)+y_cumulative_offset, cwidth*(len(self.c_val)+1)
        self.canvas.config(height=height, width=width, scrollregion=(0,0,width,height))
        self.v_scrollbar = tk.Scrollbar(self.canvas, orient="vertical", command=self.canvas.yview)
        self.h_scrollbar = tk.Scrollbar(self.canvas, orient="horizontal", command=self.canvas.xview)
        self.canvas.config(xscrollcommand=self.h_scrollbar.set, yscrollcommand=self.v_scrollbar.set)
        self.v_scrollbar.pack(side="right", fill="y")
        self.h_scrollbar.pack(side="bottom", fill="x")

class Switch(tk.Button):
    def __init__(self, parent, text="Switch", init_state=False, command=None, **kwargs):
        self.state = init_state
        self._on_color = kwargs.pop("on_color", "#4CAF50")
        self._off_color = kwargs.pop("off_color", "#9E9E9E")
        self._on_fg = kwargs.pop("on_fg", "white")
        self._off_fg = kwargs.pop("off_fg", "black")
        super().__init__(
            parent,
            text=text,
            width=kwargs.pop("width", 8),
            fg=self._on_fg if init_state else self._off_fg,
            bg=self._on_color if init_state else self._off_color,
            relief="raised",
            **kwargs
        )
        self._external_command = command
        self.config(command=self.toggle)

    def toggle(self):
        self.state = not self.state
        self.config(
            fg=self._on_fg if self.state else self._off_fg,
            bg=self._on_color if self.state else self._off_color
        )
        if self._external_command:
            try:
                self._external_command()
            except Exception as e:
                print(f"Error in switch command: {e}")

    def get_state(self):
        return self.state

    def set_state(self, new_state: bool, trigger_command=True):
        if self.state == new_state:
            return
        self.state = new_state
        self.config(
            fg=self._on_fg if self.state else self._off_fg,
            bg=self._on_color if self.state else self._off_color
        )
        if trigger_command and self._external_command:
            try:
                self._external_command()
            except Exception as e:
                print(f"Error in switch command: {e}")

class SwitchPannel(tk.Frame):
    def __init__(self, root, names=[], **kwargs):
        super().__init__(root, **kwargs)
        self.buttons = {name:Switch(self, name) for name in names}
        for button in self.buttons.values():
            button.pack(side=tk.LEFT, padx=2)
    def set(self, names):
        for name in names:
            if name in self.buttons:
                switch = self.buttons[name]
                if not switch.state:
                    switch.toggle()
    def get(self):
        return [name for name, switch in self.buttons.items() if switch.state]


class InterfaceSettings:
    def __init__(self, root, update):
        self.root = root
        self.update = update
        self.filter_options = {'weapon':True, 'element':True, 'affiliation':True, 'height':False, 'rarity':True, 'gender':False, 'patch':True}
        self.filter_qualities = ['weapon', 'element', 'affiliation', 'height']
        self.tab_configs = [("Weapon", "Element"), ("Element", "Affiliation"), ("Weapon", "Affiliation")]
    def view(self, event=None):
        popup = tk.Toplevel(self.root)
        popup.title("Settings")
        popup.resizable(False, False)
        popup.buttons = SwitchPannel(popup, self.filter_options.keys())
        popup.buttons.set([key for key, value in self.filter_options.items() if value])
        popup.buttons.pack()
        popup.nodes = DynamicButtonList(popup)
        popup.nodes.set([f"{tab[0]} {tab[1]}" for tab in self.tab_configs])
        popup.nodes.pack()
        def confirm():
            keys = self.filter_options.keys()
            ON = popup.buttons.get()
            for b in keys:
                self.filter_options[b] = b in ON
            self.tab_configs.clear()
            self.tab_configs = [tuple(tabs.split()) for tabs in popup.nodes.get()]
            popup.destroy()
            self.update()
        confirm_btn = tk.Button(popup, text="Confirm", command=confirm)
        confirm_btn.pack(pady=5)

class MenuGroup:
    def __init__(self, menubar: tk.Menu, label: str, tearoff: bool = False):
        self.label = label
        self.menu = tk.Menu(menubar, tearoff=tearoff)
        menubar.add_cascade(label=label, menu=self.menu)

    def append(self, label: str, command: Callable[[], Any], **kwargs) -> None:
        self.menu.add_command(label=label, command=command, **kwargs)

    def separator(self) -> None:
        self.menu.add_separator()

    def append_submenu(self, label: str) -> 'MenuGroup':
        submenu = tk.Menu(self.menu, tearoff=False)
        self.menu.add_cascade(label=label, menu=submenu)
        
        wrapper = MenuGroup.__new__(MenuGroup)
        wrapper.menu = submenu
        wrapper.label = label
        return wrapper

    def clear(self) -> None:
        self.menu.delete(0, tk.END)

    def remove(self, label: str) -> None:
        for i in range(self.menu.index("end") + 1):
            if self.menu.entrycget(i, "label") == label:
                self.menu.delete(i)
                break


class GUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Genshidle Assistant")
        self.root.geometry("1200x800")
        self.root.resizable(False, False)
        self.menubar = tk.Menu(self.root)
        self.root.config(menu=self.menubar)
        self.menu = MenuGroup(self.menubar, "Settings")
        
        self.settings = InterfaceSettings(self.root, self.update)
        self.menu.append('Filters', self.settings.view)
        self.notebook, self.aggregation_frame, self.filters = None, None, []
        self.update()
        
    def update(self, event=None):
        if self.notebook:
            self.notebook.destroy()
        self.notebook = ttk.Notebook(self.root)
        
        if self.aggregation_frame:
            self.aggregation_frame.destroy()
        self.aggregation_frame = tk.Frame(self.root)
        self.aggregation_frame.rarity = TwoStateFilter(self.aggregation_frame, 'rarity', 4, 5)
        self.aggregation_frame.gender = TwoStateFilter(self.aggregation_frame, 'gender', 'Male', 'Female')
        self.aggregation_frame.slider = Multislider(self.aggregation_frame, values=engine.patches, width=200, height=50)
        self.aggregation_frame.slider.add_handle(1.0)
        self.aggregation_frame.slider.add_handle(engine.patches[-1])
        
        self.aggregation_frame.reset = tk.Button(self.aggregation_frame, text="reset", font=font_style, bg="gray", fg="white", width=5, height=1, command=self.reset_all)
        self.aggregation_frame.search = tk.Button(self.aggregation_frame, text="search", font=font_style, bg="gray", fg="white", width=5, height=1, command=self.refresh_tabs)

        for f in self.filters:
            f.destroy()
        self.filters = [MultichoiceFilter(self.root, quality) for quality in self.settings.filter_qualities]
        
        for f in self.filters:
            if self.settings.filter_options[f.quality]:
                f.pack(side=tk.TOP, pady=2)
        self.aggregation_frame.pack(pady=10)
        if self.settings.filter_options['rarity']:
            self.aggregation_frame.rarity.pack(side=tk.LEFT, pady=2)
        if self.settings.filter_options['gender']:
            self.aggregation_frame.gender.pack(side=tk.LEFT, padx=2)
        if self.settings.filter_options['patch']:
            self.aggregation_frame.slider.pack(side=tk.LEFT, padx=10)
        self.aggregation_frame.reset.pack(side=tk.LEFT, padx=10)
        self.aggregation_frame.search.pack(side=tk.LEFT, padx=10)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=10)
        self.refresh_tabs()
        self.reset_all()
        
    def refresh_tabs(self):
        for tab in self.notebook.tabs():
            self.notebook.forget(tab)
        items = engine.collect()
        for row_attr, col_attr in self.settings.tab_configs:
            tab = ValueTable(self.notebook, items, row_attr, col_attr)
            self.notebook.add(tab.canvas, text=f"{row_attr} × {col_attr}")

    def reset_all(self):
        for f in self.filters:
            f.reset()
        self.aggregation_frame.rarity.reset()
        self.aggregation_frame.gender.reset()
        self.aggregation_frame.slider.reset()
        engine.reset('All')
        self.refresh_tabs()

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    app = GUI()
    app.run()  
