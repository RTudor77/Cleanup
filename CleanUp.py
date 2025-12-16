#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Client Cleanup INI Generator - All-in-One Edition
=================================================
Moderne Windows-GUI zur Generierung von Cleanup-INI-Dateien

Verwendung:
    python client_cleanup_tool.py

Features:
    - Moderne Windows-Oberfläche
    - JSON-Konfiguration (automatisch)
    - Live-Vorschau und Statistiken
    - Mehrere Dateien gleichzeitig verwalten

Autor: Erstellt für VS4 Client-Management
Version: 2.0 All-in-One
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog, scrolledtext
import json
import os
from pathlib import Path
from datetime import datetime
from typing import List


# ============================================================================
# Backend: Cleanup Generator Logik
# ============================================================================

class CleanupGenerator:
    """Backend-Logik für die Generierung von Cleanup-Dateien"""

    def __init__(self, config_file: str = "cleanup_config.json"):
        self.config_file = config_file
        self.config = self._load_config()

    def _load_config(self) -> dict:
        """Lädt die Konfiguration aus der JSON-Datei"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return self._default_config()
        else:
            config = self._default_config()
            self._save_config(config)
            return config

    def _default_config(self) -> dict:
        """Gibt die Standard-Konfiguration zurück"""
        return {
            "basispfad": "C:\\DuG-Software\\VS4",
            "anzahl_clients": 50,
            "verzeichnis_praefix": "User",
            "dateien_zum_loeschen": []
        }

    def _save_config(self, config: dict):
        """Speichert die Konfiguration"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=4, ensure_ascii=False)
            self.config = config
            return True
        except Exception as e:
            print(f"Fehler beim Speichern: {e}")
            return False

    def update_config(self, basispfad: str = None, anzahl_clients: int = None,
                      verzeichnis_praefix: str = None, dateien: List[str] = None):
        """Aktualisiert die Konfiguration"""
        if basispfad is not None:
            self.config['basispfad'] = basispfad
        if anzahl_clients is not None:
            self.config['anzahl_clients'] = anzahl_clients
        if verzeichnis_praefix is not None:
            self.config['verzeichnis_praefix'] = verzeichnis_praefix
        if dateien is not None:
            self.config['dateien_zum_loeschen'] = dateien
        return self._save_config(self.config)

    def add_datei(self, datei: str) -> bool:
        """Fügt eine Datei zur Liste hinzu"""
        if datei not in self.config['dateien_zum_loeschen']:
            self.config['dateien_zum_loeschen'].append(datei)
            return self._save_config(self.config)
        return False

    def remove_datei(self, datei: str) -> bool:
        """Entfernt eine Datei aus der Liste"""
        if datei in self.config['dateien_zum_loeschen']:
            self.config['dateien_zum_loeschen'].remove(datei)
            return self._save_config(self.config)
        return False

    def clear_dateien(self) -> bool:
        """Löscht alle Dateien aus der Liste"""
        self.config['dateien_zum_loeschen'] = []
        return self._save_config(self.config)

    def generate_ini(self, output_file: str) -> tuple:
        """
        Generiert die INI-Datei
        Returns: (success: bool, entry_count: int, error_msg: str)
        """
        try:
            basispfad = self.config['basispfad']
            anzahl_clients = self.config['anzahl_clients']
            praefix = self.config.get('verzeichnis_praefix', 'User')
            dateien = self.config['dateien_zum_loeschen']

            entry_count = 0

            with open(output_file, 'w', encoding='utf-8') as f:
                for client_nr in range(1, anzahl_clients + 1):
                    user_pfad = f"{basispfad}\\{praefix}{client_nr:02d}"
                    for datei in dateien:
                        vollstaendiger_pfad = f"{user_pfad}\\{datei}"
                        f.write(f"{vollstaendiger_pfad}\n")
                        entry_count += 1

            return (True, entry_count, "")
        except Exception as e:
            return (False, 0, str(e))

    def get_preview_paths(self, max_count: int = 50) -> List[str]:
        """Gibt eine Liste von Vorschau-Pfaden zurück"""
        basispfad = self.config['basispfad']
        anzahl_clients = self.config['anzahl_clients']
        praefix = self.config.get('verzeichnis_praefix', 'User')
        dateien = self.config['dateien_zum_loeschen']

        paths = []
        count = 0

        for client_nr in range(1, anzahl_clients + 1):
            if count >= max_count:
                break
            user_pfad = f"{basispfad}\\{praefix}{client_nr:02d}"
            for datei in dateien:
                if count >= max_count:
                    break
                paths.append(f"{user_pfad}\\{datei}")
                count += 1

        return paths

    def get_total_entries(self) -> int:
        """Berechnet die Gesamtanzahl der Einträge"""
        return self.config['anzahl_clients'] * len(self.config['dateien_zum_loeschen'])


# ============================================================================
# Frontend: Windows GUI
# ============================================================================

class ModernButton(tk.Button):
    """Moderner Button mit Hover-Effekt"""

    def __init__(self, master, **kwargs):
        hover_bg = kwargs.pop('hover_bg', '#0056b3')
        normal_bg = kwargs.pop('bg', '#007bff')

        super().__init__(master, **kwargs)
        self.config(
            bg=normal_bg,
            fg='white',
            font=('Segoe UI', 10, 'bold'),
            relief=tk.FLAT,
            cursor='hand2',
            padx=20,
            pady=10
        )

        self.normal_bg = normal_bg
        self.hover_bg = hover_bg

        self.bind('<Enter>', lambda e: self.config(bg=self.hover_bg))
        self.bind('<Leave>', lambda e: self.config(bg=self.normal_bg))


class CleanupGeneratorGUI:
    """Hauptfenster der Anwendung"""

    def __init__(self, root):
        self.root = root
        self.root.title("Client Cleanup INI Generator")
        self.root.geometry("900x700")
        self.root.minsize(800, 600)

        # Farben
        self.bg_color = '#f0f0f0'
        self.panel_color = '#ffffff'
        self.accent_color = '#007bff'
        self.success_color = '#28a745'
        self.danger_color = '#dc3545'
        self.text_color = '#333333'

        # Backend initialisieren
        self.generator = CleanupGenerator()

        # UI aufbauen
        self._setup_ui()
        self._load_data_to_ui()

    def _setup_ui(self):
        """Erstellt die Benutzeroberfläche"""
        self.root.configure(bg=self.bg_color)

        # Header
        self._create_header()

        # Hauptcontainer
        main_container = tk.Frame(self.root, bg=self.bg_color)
        main_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        # Linke Seite - Konfiguration
        left_panel = self._create_config_panel(main_container)
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))

        # Rechte Seite - Dateiliste
        right_panel = self._create_files_panel(main_container)
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(10, 0))

        # Footer mit Buttons
        self._create_footer()

    def _create_header(self):
        """Erstellt den Header-Bereich"""
        header = tk.Frame(self.root, bg=self.accent_color, height=80)
        header.pack(fill=tk.X)
        header.pack_propagate(False)

        title_label = tk.Label(
            header,
            text="🗑️ Client Cleanup INI Generator",
            font=('Segoe UI', 20, 'bold'),
            bg=self.accent_color,
            fg='white'
        )
        title_label.pack(pady=15)

        subtitle_label = tk.Label(
            header,
            text="Automatische Generierung von Cleanup-Dateien für VS4-Clients",
            font=('Segoe UI', 10),
            bg=self.accent_color,
            fg='white'
        )
        subtitle_label.pack()

    def _create_config_panel(self, parent):
        """Erstellt das Konfigurations-Panel"""
        panel = tk.LabelFrame(
            parent,
            text="⚙️ Konfiguration",
            font=('Segoe UI', 12, 'bold'),
            bg=self.panel_color,
            fg=self.text_color,
            relief=tk.RIDGE,
            borderwidth=2
        )

        # Basispfad
        basispfad_frame = tk.Frame(panel, bg=self.panel_color)
        basispfad_frame.pack(fill=tk.X, padx=20, pady=(20, 10))

        tk.Label(
            basispfad_frame,
            text="📁 Basispfad:",
            font=('Segoe UI', 10, 'bold'),
            bg=self.panel_color,
            fg=self.text_color
        ).pack(anchor=tk.W)

        path_entry_frame = tk.Frame(basispfad_frame, bg=self.panel_color)
        path_entry_frame.pack(fill=tk.X, pady=(5, 0))

        self.basispfad_var = tk.StringVar()
        self.basispfad_entry = tk.Entry(
            path_entry_frame,
            textvariable=self.basispfad_var,
            font=('Segoe UI', 10),
            relief=tk.SOLID,
            borderwidth=1
        )
        self.basispfad_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=5)

        browse_btn = tk.Button(
            path_entry_frame,
            text="📂",
            command=self._browse_path,
            font=('Segoe UI', 10),
            bg='#6c757d',
            fg='white',
            relief=tk.FLAT,
            cursor='hand2',
            padx=10
        )
        browse_btn.pack(side=tk.RIGHT, padx=(5, 0))

        # Verzeichnis-Präfix
        praefix_frame = tk.Frame(panel, bg=self.panel_color)
        praefix_frame.pack(fill=tk.X, padx=20, pady=10)

        tk.Label(
            praefix_frame,
            text="📂 Verzeichnis-Präfix:",
            font=('Segoe UI', 10, 'bold'),
            bg=self.panel_color,
            fg=self.text_color
        ).pack(anchor=tk.W)

        praefix_entry_frame = tk.Frame(praefix_frame, bg=self.panel_color)
        praefix_entry_frame.pack(fill=tk.X, pady=(5, 0))

        self.praefix_var = tk.StringVar()
        self.praefix_entry = tk.Entry(
            praefix_entry_frame,
            textvariable=self.praefix_var,
            font=('Segoe UI', 10),
            relief=tk.SOLID,
            borderwidth=1,
            width=15
        )
        self.praefix_entry.pack(side=tk.LEFT, ipady=5)

        praefix_info = tk.Label(
            praefix_entry_frame,
            text='z.B. "User", "Gruppe", "Client"',
            font=('Segoe UI', 9),
            bg=self.panel_color,
            fg='#666666'
        )
        praefix_info.pack(side=tk.LEFT, padx=(10, 0))

        # Anzahl Clients
        clients_frame = tk.Frame(panel, bg=self.panel_color)
        clients_frame.pack(fill=tk.X, padx=20, pady=10)

        tk.Label(
            clients_frame,
            text="👥 Anzahl Clients:",
            font=('Segoe UI', 10, 'bold'),
            bg=self.panel_color,
            fg=self.text_color
        ).pack(anchor=tk.W)

        clients_control_frame = tk.Frame(clients_frame, bg=self.panel_color)
        clients_control_frame.pack(fill=tk.X, pady=(5, 0))

        self.clients_var = tk.IntVar()
        self.clients_spinbox = tk.Spinbox(
            clients_control_frame,
            from_=1,
            to=100,
            textvariable=self.clients_var,
            font=('Segoe UI', 10),
            relief=tk.SOLID,
            borderwidth=1,
            width=10,
            command=self._update_stats
        )
        self.clients_spinbox.pack(side=tk.LEFT, ipady=3)

        self.clients_label = tk.Label(
            clients_control_frame,
            text="Clients (User01 - User50)",
            font=('Segoe UI', 9),
            bg=self.panel_color,
            fg='#666666'
        )
        self.clients_label.pack(side=tk.LEFT, padx=(10, 0))

        # Info-Box
        info_frame = tk.Frame(panel, bg='#e7f3ff', relief=tk.SOLID, borderwidth=1)
        info_frame.pack(fill=tk.X, padx=20, pady=20)

        info_icon = tk.Label(
            info_frame,
            text="ℹ️",
            font=('Segoe UI', 16),
            bg='#e7f3ff'
        )
        info_icon.pack(side=tk.LEFT, padx=(10, 5), pady=10)

        self.info_text = tk.Label(
            info_frame,
            text="Die Verzeichnisse werden nummeriert: User01, User02, ...\n"
                 "Bei 50 Clients: User01 bis User50",
            font=('Segoe UI', 9),
            bg='#e7f3ff',
            fg='#004085',
            justify=tk.LEFT
        )
        self.info_text.pack(side=tk.LEFT, padx=(0, 10), pady=10)

        # Speichern-Button
        save_btn = ModernButton(
            panel,
            text="💾 Konfiguration speichern",
            command=self._save_configuration,
            bg=self.success_color,
            hover_bg='#218838'
        )
        save_btn.pack(pady=(10, 20))

        return panel

    def _create_files_panel(self, parent):
        """Erstellt das Dateilisten-Panel"""
        panel = tk.LabelFrame(
            parent,
            text="📄 Zu löschende Dateien",
            font=('Segoe UI', 12, 'bold'),
            bg=self.panel_color,
            fg=self.text_color,
            relief=tk.RIDGE,
            borderwidth=2
        )

        # Eingabefeld für neue Datei
        input_frame = tk.Frame(panel, bg=self.panel_color)
        input_frame.pack(fill=tk.X, padx=20, pady=(20, 10))

        tk.Label(
            input_frame,
            text="Neue Datei hinzufügen:",
            font=('Segoe UI', 10, 'bold'),
            bg=self.panel_color,
            fg=self.text_color
        ).pack(anchor=tk.W)

        add_frame = tk.Frame(input_frame, bg=self.panel_color)
        add_frame.pack(fill=tk.X, pady=(5, 0))

        self.new_file_var = tk.StringVar()
        self.new_file_entry = tk.Entry(
            add_frame,
            textvariable=self.new_file_var,
            font=('Segoe UI', 10),
            relief=tk.SOLID,
            borderwidth=1
        )
        self.new_file_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=5)
        self.new_file_entry.bind('<Return>', lambda e: self._add_file())

        add_btn = tk.Button(
            add_frame,
            text="➕ Hinzufügen",
            command=self._add_file,
            font=('Segoe UI', 9, 'bold'),
            bg=self.success_color,
            fg='white',
            relief=tk.FLAT,
            cursor='hand2',
            padx=15,
            pady=5
        )
        add_btn.pack(side=tk.RIGHT, padx=(5, 0))

        # Listbox mit Scrollbar
        list_frame = tk.Frame(panel, bg=self.panel_color)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        tk.Label(
            list_frame,
            text="Aktuelle Dateien:",
            font=('Segoe UI', 10, 'bold'),
            bg=self.panel_color,
            fg=self.text_color
        ).pack(anchor=tk.W, pady=(0, 5))

        # Scrollbar
        scrollbar = tk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Listbox
        self.files_listbox = tk.Listbox(
            list_frame,
            font=('Consolas', 10),
            relief=tk.SOLID,
            borderwidth=1,
            yscrollcommand=scrollbar.set,
            selectmode=tk.SINGLE,
            bg='#f8f9fa'
        )
        self.files_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.files_listbox.yview)

        # Button-Frame
        btn_frame = tk.Frame(panel, bg=self.panel_color)
        btn_frame.pack(fill=tk.X, padx=20, pady=(0, 20))

        remove_btn = tk.Button(
            btn_frame,
            text="🗑️ Ausgewählte entfernen",
            command=self._remove_file,
            font=('Segoe UI', 9, 'bold'),
            bg=self.danger_color,
            fg='white',
            relief=tk.FLAT,
            cursor='hand2',
            padx=15,
            pady=5
        )
        remove_btn.pack(side=tk.LEFT)

        clear_btn = tk.Button(
            btn_frame,
            text="🗑️ Alle löschen",
            command=self._clear_files,
            font=('Segoe UI', 9, 'bold'),
            bg='#6c757d',
            fg='white',
            relief=tk.FLAT,
            cursor='hand2',
            padx=15,
            pady=5
        )
        clear_btn.pack(side=tk.RIGHT)

        # Dateianzahl-Label
        self.file_count_label = tk.Label(
            panel,
            text="0 Dateien",
            font=('Segoe UI', 9),
            bg=self.panel_color,
            fg='#666666'
        )
        self.file_count_label.pack(pady=(0, 10))

        return panel

    def _create_footer(self):
        """Erstellt den Footer mit Hauptaktionen"""
        footer = tk.Frame(self.root, bg=self.bg_color)
        footer.pack(fill=tk.X, padx=20, pady=(10, 20))

        # Statistik-Frame
        stats_frame = tk.Frame(footer, bg='#fff3cd', relief=tk.SOLID, borderwidth=1)
        stats_frame.pack(fill=tk.X, pady=(0, 10))

        self.stats_label = tk.Label(
            stats_frame,
            text="📊 Bereit zur Generierung",
            font=('Segoe UI', 10),
            bg='#fff3cd',
            fg='#856404',
            pady=10
        )
        self.stats_label.pack()

        # Button-Frame
        button_frame = tk.Frame(footer, bg=self.bg_color)
        button_frame.pack()

        preview_btn = ModernButton(
            button_frame,
            text="👁️ Vorschau anzeigen",
            command=self._show_preview,
            bg='#17a2b8',
            hover_bg='#138496'
        )
        preview_btn.pack(side=tk.LEFT, padx=5)

        generate_btn = ModernButton(
            button_frame,
            text="⚡ INI-Datei generieren",
            command=self._generate_ini,
            bg=self.success_color,
            hover_bg='#218838'
        )
        generate_btn.pack(side=tk.LEFT, padx=5)

    def _browse_path(self):
        """Öffnet einen Dialog zur Pfadauswahl"""
        path = filedialog.askdirectory(
            title="Basispfad auswählen",
            initialdir=self.basispfad_var.get() or "C:\\"
        )
        if path:
            self.basispfad_var.set(path)

    def _add_file(self):
        """Fügt eine Datei zur Liste hinzu"""
        filename = self.new_file_var.get().strip()
        if not filename:
            messagebox.showwarning("Warnung", "Bitte einen Dateinamen eingeben!")
            return

        if filename in self.generator.config['dateien_zum_loeschen']:
            messagebox.showinfo("Info", f"Die Datei '{filename}' ist bereits in der Liste!")
            return

        if self.generator.add_datei(filename):
            self.files_listbox.insert(tk.END, filename)
            self.new_file_var.set("")
            self._update_file_count()
            self._update_stats()
            self.new_file_entry.focus()

    def _remove_file(self):
        """Entfernt die ausgewählte Datei"""
        selection = self.files_listbox.curselection()
        if not selection:
            messagebox.showwarning("Warnung", "Bitte eine Datei auswählen!")
            return

        index = selection[0]
        filename = self.files_listbox.get(index)

        if messagebox.askyesno("Bestätigung", f"Datei '{filename}' wirklich entfernen?"):
            if self.generator.remove_datei(filename):
                self.files_listbox.delete(index)
                self._update_file_count()
                self._update_stats()

    def _clear_files(self):
        """Löscht alle Dateien aus der Liste"""
        if not self.generator.config['dateien_zum_loeschen']:
            messagebox.showinfo("Info", "Die Liste ist bereits leer!")
            return

        if messagebox.askyesno("Bestätigung", "Wirklich alle Dateien aus der Liste entfernen?"):
            if self.generator.clear_dateien():
                self.files_listbox.delete(0, tk.END)
                self._update_file_count()
                self._update_stats()

    def _update_file_count(self):
        """Aktualisiert die Dateianzahl-Anzeige"""
        count = len(self.generator.config['dateien_zum_loeschen'])
        text = f"{count} Datei" if count == 1 else f"{count} Dateien"
        self.file_count_label.config(text=text)

    def _update_stats(self):
        """Aktualisiert die Statistik-Anzeige"""
        clients = self.clients_var.get()
        files = len(self.generator.config['dateien_zum_loeschen'])
        total = clients * files

        if files == 0:
            self.stats_label.config(
                text="⚠️ Bitte mindestens eine Datei hinzufügen!",
                bg='#f8d7da',
                fg='#721c24'
            )
        else:
            self.stats_label.config(
                text=f"📊 {clients} Clients × {files} Dateien = {total} Einträge",
                bg='#d4edda',
                fg='#155724'
            )

    def _save_configuration(self):
        """Speichert die aktuelle Konfiguration"""
        basispfad = self.basispfad_var.get().strip()
        praefix = self.praefix_var.get().strip()

        if not basispfad:
            messagebox.showerror("Fehler", "Bitte einen Basispfad eingeben!")
            return

        if not praefix:
            messagebox.showerror("Fehler", "Bitte ein Verzeichnis-Präfix eingeben!")
            return

        try:
            clients = self.clients_var.get()
            if clients < 1 or clients > 100:
                raise ValueError()
        except:
            messagebox.showerror("Fehler", "Bitte eine gültige Anzahl Clients (1-100) eingeben!")
            return

        if self.generator.update_config(basispfad=basispfad, anzahl_clients=clients,
                                        verzeichnis_praefix=praefix):
            end_user = clients
            self.clients_label.config(text=f"Clients ({praefix}01 - {praefix}{end_user:02d})")

            # Info-Text aktualisieren
            self.info_text.config(
                text=f"Die Verzeichnisse werden nummeriert: {praefix}01, {praefix}02, ...\n"
                     f"Bei {clients} Clients: {praefix}01 bis {praefix}{end_user:02d}"
            )

            self._update_stats()
            messagebox.showinfo("Erfolg", "✓ Konfiguration wurde gespeichert!")

    def _show_preview(self):
        """Zeigt eine Vorschau der generierten Pfade"""
        if not self.generator.config['dateien_zum_loeschen']:
            messagebox.showwarning("Warnung", "Bitte mindestens eine Datei hinzufügen!")
            return

        # Vorschau-Fenster
        preview_window = tk.Toplevel(self.root)
        preview_window.title("Vorschau der INI-Einträge")
        preview_window.geometry("700x500")
        preview_window.configure(bg=self.bg_color)

        # Header
        total = self.generator.get_total_entries()
        header = tk.Label(
            preview_window,
            text=f"👁️ Vollständige Vorschau - {total} Einträge",
            font=('Segoe UI', 14, 'bold'),
            bg=self.accent_color,
            fg='white',
            pady=15
        )
        header.pack(fill=tk.X)

        # Info-Label
        info_label = tk.Label(
            preview_window,
            text="💡 Mit STRG+A alles markieren, dann STRG+C kopieren",
            font=('Segoe UI', 9),
            bg='#e7f3ff',
            fg='#004085',
            pady=5
        )
        info_label.pack(fill=tk.X, padx=20, pady=(10, 0))

        # Text-Widget mit Scrollbar
        text_frame = tk.Frame(preview_window, bg=self.panel_color)
        text_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        scrollbar = tk.Scrollbar(text_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        text_widget = scrolledtext.ScrolledText(
            text_frame,
            font=('Consolas', 9),
            wrap=tk.NONE,
            yscrollcommand=scrollbar.set
        )
        text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=text_widget.yview)

        # ALLE Pfade anzeigen (nicht nur 50!)
        basispfad = self.generator.config['basispfad']
        anzahl_clients = self.generator.config['anzahl_clients']
        praefix = self.generator.config.get('verzeichnis_praefix', 'User')
        dateien = self.generator.config['dateien_zum_loeschen']

        for client_nr in range(1, anzahl_clients + 1):
            user_pfad = f"{basispfad}\\{praefix}{client_nr:02d}"
            for datei in dateien:
                vollstaendiger_pfad = f"{user_pfad}\\{datei}"
                text_widget.insert(tk.END, vollstaendiger_pfad + "\n")

        # Text ist editierbar und kann kopiert werden
        # Nicht auf DISABLED setzen, damit STRG+A funktioniert

        # Button-Frame
        button_frame = tk.Frame(preview_window, bg=self.bg_color)
        button_frame.pack(fill=tk.X, padx=20, pady=10)

        # Alles markieren Button
        def select_all():
            text_widget.tag_add(tk.SEL, "1.0", tk.END)
            text_widget.mark_set(tk.INSERT, "1.0")
            text_widget.see(tk.INSERT)
            text_widget.focus_set()

        select_btn = tk.Button(
            button_frame,
            text="📋 Alles markieren (STRG+A)",
            command=select_all,
            font=('Segoe UI', 9, 'bold'),
            bg='#17a2b8',
            fg='white',
            relief=tk.FLAT,
            cursor='hand2',
            padx=15,
            pady=5
        )
        select_btn.pack(side=tk.LEFT)

        # In Zwischenablage kopieren Button
        def copy_to_clipboard():
            content = text_widget.get("1.0", tk.END)
            preview_window.clipboard_clear()
            preview_window.clipboard_append(content.strip())
            messagebox.showinfo("Erfolg", "✓ Inhalt in Zwischenablage kopiert!")

        copy_btn = tk.Button(
            button_frame,
            text="📄 In Zwischenablage kopieren",
            command=copy_to_clipboard,
            font=('Segoe UI', 9, 'bold'),
            bg=self.success_color,
            fg='white',
            relief=tk.FLAT,
            cursor='hand2',
            padx=15,
            pady=5
        )
        copy_btn.pack(side=tk.LEFT, padx=(10, 0))

        # Footer
        footer_label = tk.Label(
            preview_window,
            text=f"Gesamt: {total} Einträge - Vollständige Ansicht",
            font=('Segoe UI', 10, 'bold'),
            bg='#d4edda',
            fg='#155724',
            pady=10
        )
        footer_label.pack(fill=tk.X, side=tk.BOTTOM)

    def _generate_ini(self):
        """Generiert die INI-Datei"""
        if not self.generator.config['dateien_zum_loeschen']:
            messagebox.showwarning("Warnung", "Bitte mindestens eine Datei hinzufügen!")
            return

        # Speichern-Dialog
        filename = filedialog.asksaveasfilename(
            title="INI-Datei speichern",
            defaultextension=".ini",
            filetypes=[("INI-Dateien", "*.ini"), ("Alle Dateien", "*.*")],
            initialfile="cleanup.ini"
        )

        if not filename:
            return

        success, entry_count, error = self.generator.generate_ini(filename)

        if success:
            clients = self.generator.config['anzahl_clients']
            files = len(self.generator.config['dateien_zum_loeschen'])

            success_msg = (
                f"✓ INI-Datei erfolgreich erstellt!\n\n"
                f"📁 Datei: {os.path.basename(filename)}\n"
                f"📍 Pfad: {os.path.dirname(filename)}\n\n"
                f"📊 Statistik:\n"
                f"   • {clients} Clients\n"
                f"   • {files} Dateien pro Client\n"
                f"   • {entry_count} Einträge gesamt"
            )

            messagebox.showinfo("Erfolg", success_msg)

            if messagebox.askyesno("Datei öffnen", "Möchten Sie die Datei jetzt öffnen?"):
                try:
                    os.startfile(filename)
                except:
                    messagebox.showinfo("Info", "Datei konnte nicht automatisch geöffnet werden.")
        else:
            messagebox.showerror("Fehler", f"Fehler beim Erstellen der Datei:\n{error}")

    def _load_data_to_ui(self):
        """Lädt die gespeicherten Daten in die UI"""
        self.basispfad_var.set(self.generator.config['basispfad'])
        self.clients_var.set(self.generator.config['anzahl_clients'])
        self.praefix_var.set(self.generator.config.get('verzeichnis_praefix', 'User'))

        # Dateien laden
        self.files_listbox.delete(0, tk.END)
        for datei in self.generator.config['dateien_zum_loeschen']:
            self.files_listbox.insert(tk.END, datei)

        # UI aktualisieren
        end_user = self.generator.config['anzahl_clients']
        praefix = self.generator.config.get('verzeichnis_praefix', 'User')
        self.clients_label.config(text=f"Clients ({praefix}01 - {praefix}{end_user:02d})")

        # Info-Text aktualisieren
        self.info_text.config(
            text=f"Die Verzeichnisse werden nummeriert: {praefix}01, {praefix}02, ...\n"
                 f"Bei {end_user} Clients: {praefix}01 bis {praefix}{end_user:02d}"
        )

        self._update_file_count()
        self._update_stats()


# ============================================================================
# Hauptprogramm
# ============================================================================

def main():
    """Hauptfunktion - Startet die Anwendung"""
    root = tk.Tk()

    # App initialisieren
    app = CleanupGeneratorGUI(root)

    # Fenster zentrieren
    root.update_idletasks()
    width = root.winfo_width()
    height = root.winfo_height()
    x = (root.winfo_screenwidth() // 2) - (width // 2)
    y = (root.winfo_screenheight() // 2) - (height // 2)
    root.geometry(f'{width}x{height}+{x}+{y}')

    # Programm starten
    root.mainloop()


if __name__ == "__main__":
    main()