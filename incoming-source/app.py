import json
import os
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from decimal import Decimal, InvalidOperation

import customtkinter as ctk

APP_NAME = "PETRICK"
DATA_DIR = os.path.join(os.getenv("APPDATA") or os.path.expanduser("~"), "PETRICK")
DATA_FILE = os.path.join(DATA_DIR, "data.json")

BG = "#17131F"
PANEL = "#211A2D"
PANEL_2 = "#2B2238"
PURPLE = "#7545B8"
PURPLE_HOVER = "#8959CC"
TEXT = "#E8DDF5"
MUTED = "#BFAED4"
ACCENT_TEXT = "#CBA9F4"

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")


def money(value):
    return f"{value:,.2f}".replace(",", " ").replace(".00", "") + " ₽"


class PetrickApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("PETRICK — STALCRAFT Loot Calculator")
        self.geometry("1120x760")
        self.minsize(900, 620)
        self.configure(fg_color=BG)

        self.data = self.load_data()
        self.current_image = None

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=24, pady=(20, 10))
        ctk.CTkLabel(
            header, text="PETRICK", font=("Times New Roman", 30, "bold"),
            text_color=ACCENT_TEXT
        ).pack(side="left")
        ctk.CTkLabel(
            header, text="  STALCRAFT: X  •  LOOT CALCULATOR",
            font=("Times New Roman", 14), text_color=MUTED
        ).pack(side="left", padx=(8, 0), pady=(10, 0))
        ctk.CTkLabel(
            header, text="АВТОСОХРАНЕНИЕ ВКЛЮЧЕНО",
            font=("Times New Roman", 12, "bold"), text_color="#B99AE0"
        ).pack(side="right", pady=(10, 0))

        self.tabs = ctk.CTkTabview(
            self, fg_color=PANEL, segmented_button_fg_color=PANEL_2,
            segmented_button_selected_color=PURPLE,
            segmented_button_selected_hover_color=PURPLE_HOVER,
            segmented_button_unselected_color=PANEL_2,
            segmented_button_unselected_hover_color="#3A2D4B",
            text_color=TEXT, corner_radius=18
        )
        self.tabs.grid(row=1, column=0, sticky="nsew", padx=24, pady=(4, 24))
        self.tabs.add("Цены")
        self.tabs.add("Разделить поровну")
        self.build_prices_tab()
        self.build_split_tab()
        self.refresh_prices()
        self.refresh_catalog()
        self.refresh_raid_list()
        self.calculate_split()
        self.protocol("WM_DELETE_WINDOW", self.on_close)

    def load_data(self):
        os.makedirs(DATA_DIR, exist_ok=True)
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                data.setdefault("items", [])
                data.setdefault("last_raid", [])
                return data
            except Exception:
                pass
        return {"items": [], "last_raid": []}

    def save_data(self):
        os.makedirs(DATA_DIR, exist_ok=True)
        temp = DATA_FILE + ".tmp"
        with open(temp, "w", encoding="utf-8") as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)
        os.replace(temp, DATA_FILE)

    def rounded_button(self, parent, text, command, width=170):
        return ctk.CTkButton(
            parent, text=text, command=command, width=width, height=42,
            corner_radius=22, fg_color=PURPLE, hover_color=PURPLE_HOVER,
            text_color="#FFFFFF", font=("Times New Roman", 15, "bold")
        )

    def build_prices_tab(self):
        tab = self.tabs.tab("Цены")
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(tab, text="База предметов и цен",
                     font=("Times New Roman", 24, "bold"),
                     text_color=ACCENT_TEXT).grid(row=0, column=0, sticky="w", padx=18, pady=(18, 12))

        body = ctk.CTkFrame(tab, fg_color="transparent")
        body.grid(row=1, column=0, sticky="nsew", padx=18, pady=(0, 12))
        body.grid_columnconfigure(0, weight=1)
        body.grid_rowconfigure(0, weight=1)

        self.price_list = tk.Listbox(
            body, bg=PANEL_2, fg=TEXT, selectbackground=PURPLE,
            selectforeground="#FFFFFF", font=("Times New Roman", 14),
            relief="flat", highlightthickness=0, activestyle="none"
        )
        self.price_list.grid(row=0, column=0, sticky="nsew")
        scroll = ttk.Scrollbar(body, orient="vertical", command=self.price_list.yview)
        scroll.grid(row=0, column=1, sticky="ns")
        self.price_list.configure(yscrollcommand=scroll.set)

        form = ctk.CTkFrame(tab, fg_color=PANEL_2, corner_radius=16)
        form.grid(row=2, column=0, sticky="ew", padx=18, pady=(0, 18))
        self.item_name = ctk.CTkEntry(
            form, placeholder_text="Название предмета",
            font=("Times New Roman", 15), height=40, corner_radius=14
        )
        self.item_name.grid(row=0, column=0, padx=(14, 8), pady=14, sticky="ew")
        self.item_price = ctk.CTkEntry(
            form, placeholder_text="Цена за 1 шт. (руб.)",
            font=("Times New Roman", 15), height=40, corner_radius=14, width=190
        )
        self.item_price.grid(row=0, column=1, padx=8, pady=14)
        self.rounded_button(form, "Добавить / сохранить", self.add_or_update_item, 190).grid(row=0, column=2, padx=8, pady=14)
        self.rounded_button(form, "Удалить выбранное", self.delete_item, 170).grid(row=0, column=3, padx=(8, 14), pady=14)
        form.grid_columnconfigure(0, weight=1)

        self.price_list.bind("<<ListboxSelect>>", self.on_price_select)

    def build_split_tab(self):
        tab = self.tabs.tab("Разделить поровну")
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(1, weight=1)

        top = ctk.CTkFrame(tab, fg_color="transparent")
        top.grid(row=0, column=0, sticky="ew", padx=18, pady=(18, 10))
        ctk.CTkLabel(top, text="Расчёт добычи",
                     font=("Times New Roman", 24, "bold"),
                     text_color=ACCENT_TEXT).pack(side="left")
        self.player_count = tk.StringVar(value="2")
        ctk.CTkLabel(top, text="Игроков:",
                     font=("Times New Roman", 15), text_color=TEXT).pack(side="right", padx=(12, 6))
        self.player_menu = ctk.CTkOptionMenu(
            top, values=["2", "3", "4", "5"], variable=self.player_count,
            command=lambda _: self.calculate_split(), width=90, height=38,
            corner_radius=18, fg_color=PURPLE, button_color=PURPLE_HOVER,
            button_hover_color=PURPLE_HOVER, font=("Times New Roman", 14)
        )
        self.player_menu.pack(side="right")

        middle = ctk.CTkFrame(tab, fg_color="transparent")
        middle.grid(row=1, column=0, sticky="nsew", padx=18, pady=8)
        middle.grid_columnconfigure(0, weight=3)
        middle.grid_columnconfigure(1, weight=2)
        middle.grid_rowconfigure(0, weight=1)

        left = ctk.CTkFrame(middle, fg_color=PANEL_2, corner_radius=16)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        left.grid_columnconfigure(0, weight=1)
        left.grid_rowconfigure(1, weight=1)
        ctk.CTkLabel(left, text="Предметы в рейде",
                     font=("Times New Roman", 18, "bold"), text_color=ACCENT_TEXT
                     ).grid(row=0, column=0, sticky="w", padx=14, pady=12)
        self.raid_list = tk.Listbox(
            left, bg=PANEL, fg=TEXT, selectbackground=PURPLE,
            selectforeground="#FFFFFF", font=("Times New Roman", 14),
            relief="flat", highlightthickness=0, activestyle="none"
        )
        self.raid_list.grid(row=1, column=0, sticky="nsew", padx=12, pady=(0, 8))
        addrow = ctk.CTkFrame(left, fg_color="transparent")
        addrow.grid(row=2, column=0, sticky="ew", padx=12, pady=(4, 12))
        self.catalog_menu = ctk.CTkOptionMenu(
            addrow, values=["Нет предметов"], width=180, corner_radius=18,
            fg_color=PURPLE, button_color=PURPLE_HOVER,
            font=("Times New Roman", 13)
        )
        self.catalog_menu.pack(side="left", padx=(0, 8))
        self.quantity_entry = ctk.CTkEntry(
            addrow, placeholder_text="Кол-во", width=90,
            font=("Times New Roman", 14), corner_radius=14
        )
        self.quantity_entry.pack(side="left", padx=(0, 8))
        self.rounded_button(addrow, "Добавить", self.add_raid_item, 120).pack(side="left")
        self.rounded_button(left, "Удалить выбранное", self.remove_raid_item, 170).grid(row=3, column=0, padx=12, pady=(0, 12), sticky="w")

        right = ctk.CTkFrame(middle, fg_color=PANEL_2, corner_radius=16)
        right.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        ctk.CTkLabel(right, text="Итог деления",
                     font=("Times New Roman", 18, "bold"), text_color=ACCENT_TEXT
                     ).pack(anchor="w", padx=16, pady=(16, 8))
        self.total_label = ctk.CTkLabel(right, text="0 ₽",
                     font=("Times New Roman", 30, "bold"), text_color="#D7B9FF")
        self.total_label.pack(anchor="w", padx=16, pady=(4, 2))
        ctk.CTkLabel(right, text="Общая стоимость",
                     font=("Times New Roman", 13), text_color=MUTED).pack(anchor="w", padx=16)
        self.per_player_label = ctk.CTkLabel(right, text="На каждого: 0 ₽",
                     font=("Times New Roman", 20, "bold"), text_color=TEXT)
        self.per_player_label.pack(anchor="w", padx=16, pady=(24, 10))
        self.shares_frame = ctk.CTkFrame(right, fg_color="transparent")
        self.shares_frame.pack(fill="x", padx=16, pady=4)
        self.rounded_button(right, "Очистить рейд", self.clear_raid, 170).pack(anchor="w", padx=16, pady=(20, 10))
        self.rounded_button(right, "Добавить скриншот", self.choose_screenshot, 190).pack(anchor="w", padx=16, pady=(0, 8))
        ctk.CTkLabel(right, text="Скриншот можно прикрепить для просмотра.\nРаспознавание предметов будет добавлено отдельно.",
                     font=("Times New Roman", 11), text_color=MUTED, justify="left"
                     ).pack(anchor="w", padx=16, pady=(0, 14))

    def refresh_prices(self):
        self.price_list.delete(0, tk.END)
        for item in self.data["items"]:
            self.price_list.insert(tk.END, f'{item["name"]}   —   {money(float(item["price"]))} / шт.')
        self.refresh_catalog()

    def refresh_catalog(self):
        names = [item["name"] for item in self.data["items"]]
        self.catalog_menu.configure(values=names if names else ["Нет предметов"])
        if names:
            self.catalog_menu.set(names[0])
        else:
            self.catalog_menu.set("Нет предметов")

    def on_price_select(self, _event=None):
        selection = self.price_list.curselection()
        if not selection:
            return
        item = self.data["items"][selection[0]]
        self.item_name.delete(0, tk.END)
        self.item_name.insert(0, item["name"])
        self.item_price.delete(0, tk.END)
        self.item_price.insert(0, str(item["price"]))

    def add_or_update_item(self):
        name = self.item_name.get().strip()
        raw_price = self.item_price.get().strip().replace(" ", "").replace(",", ".")
        if not name:
            messagebox.showwarning("PETRICK", "Введите название предмета.")
            return
        try:
            price = float(Decimal(raw_price))
            if price < 0:
                raise ValueError()
        except (InvalidOperation, ValueError):
            messagebox.showwarning("PETRICK", "Введите корректную цену, например 12500.")
            return

        selection = self.price_list.curselection()
        existing = next((i for i, x in enumerate(self.data["items"]) if x["name"].casefold() == name.casefold()), None)
        if selection:
            idx = selection[0]
            self.data["items"][idx] = {"name": name, "price": price}
        elif existing is not None:
            self.data["items"][existing]["price"] = price
        else:
            self.data["items"].append({"name": name, "price": price})
        self.save_data()
        self.refresh_prices()
        self.item_name.delete(0, tk.END)
        self.item_price.delete(0, tk.END)
        self.calculate_split()

    def delete_item(self):
        selection = self.price_list.curselection()
        if not selection:
            return
        del self.data["items"][selection[0]]
        self.save_data()
        self.refresh_prices()
        self.calculate_split()

    def add_raid_item(self):
        name = self.catalog_menu.get()
        if name == "Нет предметов":
            messagebox.showinfo("PETRICK", "Сначала добавьте предметы и цены во вкладке «Цены».")
            return
        try:
            qty = int(self.quantity_entry.get().strip())
            if qty <= 0:
                raise ValueError()
        except ValueError:
            messagebox.showwarning("PETRICK", "Введите количество больше нуля.")
            return
        self.data["last_raid"].append({"name": name, "quantity": qty})
        self.quantity_entry.delete(0, tk.END)
        self.save_data()
        self.refresh_raid_list()
        self.calculate_split()

    def refresh_raid_list(self):
        self.raid_list.delete(0, tk.END)
        prices = {x["name"]: float(x["price"]) for x in self.data["items"]}
        for row in self.data["last_raid"]:
            unit = prices.get(row["name"], 0)
            self.raid_list.insert(tk.END, f'{row["name"]}  ×{row["quantity"]}   =   {money(unit * row["quantity"])}')

    def remove_raid_item(self):
        selection = self.raid_list.curselection()
        if not selection:
            return
        del self.data["last_raid"][selection[0]]
        self.save_data()
        self.refresh_raid_list()
        self.calculate_split()

    def clear_raid(self):
        self.data["last_raid"] = []
        self.save_data()
        self.refresh_raid_list()
        self.calculate_split()

    def calculate_split(self):
        prices = {x["name"]: float(x["price"]) for x in self.data["items"]}
        total = sum(prices.get(x["name"], 0) * int(x["quantity"]) for x in self.data["last_raid"])
        players = int(self.player_count.get())
        share = total / players if players else 0
        self.total_label.configure(text=money(total))
        self.per_player_label.configure(text=f"На каждого: {money(share)}")
        for child in self.shares_frame.winfo_children():
            child.destroy()
        for i in range(players):
            ctk.CTkLabel(
                self.shares_frame, text=f"Игрок {i+1}     {money(share)}",
                font=("Times New Roman", 15, "bold"), text_color=TEXT
            ).pack(anchor="w", pady=4)
        self.refresh_raid_list()

    def choose_screenshot(self):
        path = filedialog.askopenfilename(
            title="Выберите скриншот STALCRAFT",
            filetypes=[("Изображения", "*.png *.jpg *.jpeg *.webp *.bmp"), ("Все файлы", "*.*")]
        )
        if path:
            self.current_image = path
            messagebox.showinfo(
                "PETRICK",
                "Скриншот выбран. В этой первой версии он прикрепляется для дальнейшей обработки, "
                "а предметы пока добавляются вручную."
            )

    def on_close(self):
        self.save_data()
        self.destroy()


if __name__ == "__main__":
    app = PetrickApp()
    app.mainloop()
