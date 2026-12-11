"""Simple local profile editor, launched explicitly before the camera starts."""
import copy
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from settings import GESTURES, ACTIONS, DEFAULT_PROFILE, save_store, load_store, validate_profile
from i18n import gesture_name, gesture_label, tr

TEXT = {
 'de': {'title':'Einstellungen & Profile', 'profile':'Profil (neuer Name erstellt Profil)', 'language':'Sprache / Language',
        'camera':'Kamera-Index (leer: Auswahl)', 'sensitivity':'Empfindlichkeit (0–1)', 'dead_zone':'Totzone (0–0,25)',
        'screenshot_hold':'Screenshot-Haltedauer (Sek.)', 'screenshot_dir':'Screenshot-Ordner', 'browse':'Durchsuchen',
        'start_paused':'Pausiert starten', 'pointer_only':'Nur Zeiger', 'training':'Trainingsmodus (keine Eingaben)',
        'sound':'Töne aktivieren', 'visual_feedback':'Diagnoseanzeige', 'mapping':'Gesten → Aktionen (KEINE = deaktiviert)',
        'save':'Speichern', 'cancel':'Abbrechen', 'load':'Profil laden', 'saved':'Gespeichert. Änderungen gelten beim nächsten Start.',
        'error':'Ungültige Einstellungen', 'langhint':'Sprachwechsel gilt nach erneutem Öffnen.', 'hand':'Bevorzugte Hand', 'reverse_scroll':'Scrollrichtung umkehren', 'auto_update':'Automatisch nach Updates suchen', 'export':'Profile exportieren', 'import':'Profile importieren', 'confirm_import':'Alle lokalen Profile durch die Sicherung ersetzen?', 'backup_saved':'Sicherung gespeichert.', 'backup_imported':'Sicherung importiert.'},
 'en': {'title':'Settings & profiles', 'profile':'Profile (new name creates profile)', 'language':'Language / Sprache',
        'camera':'Camera index (empty: choose)', 'sensitivity':'Sensitivity (0–1)', 'dead_zone':'Dead zone (0–0.25)',
        'screenshot_hold':'Screenshot hold (seconds)', 'screenshot_dir':'Screenshot directory', 'browse':'Browse',
        'start_paused':'Start paused', 'pointer_only':'Pointer only', 'training':'Training mode (no input)',
        'sound':'Enable sounds', 'visual_feedback':'Diagnostic display', 'mapping':'Gestures → actions (KEINE = disabled)',
        'save':'Save', 'cancel':'Cancel', 'load':'Load profile', 'saved':'Saved. Changes apply on next launch.',
        'error':'Invalid settings', 'langhint':'Reopen to apply the language change.', 'hand':'Preferred hand', 'reverse_scroll':'Reverse scroll direction', 'auto_update':'Automatically check for updates', 'export':'Export profiles', 'import':'Import profiles', 'confirm_import':'Replace all local profiles with the backup?', 'backup_saved':'Backup saved.', 'backup_imported':'Backup imported.'},
}


def show_settings(store):
    root = tk.Tk()
    selected = store['active']
    lang = store['profiles'][selected]['language']
    t = TEXT[lang]
    root.title(t['title'])
    profile_name = tk.StringVar(value=selected)
    outer = ttk.Frame(root, padding=12)
    outer.pack(fill='both', expand=True)
    ttk.Label(outer, text=t['profile']).grid(row=0, column=0, sticky='w')
    profile_box = ttk.Combobox(outer, textvariable=profile_name, values=list(store['profiles']))
    profile_box.grid(row=0, column=1, sticky='ew')
    existing_bounds = [store['profiles'][selected]['bounds']]
    hand_display = {'any': 'Beide' if lang == 'de' else 'Either', 'left': 'Links' if lang == 'de' else 'Left', 'right': 'Rechts' if lang == 'de' else 'Right'}
    hand_lookup = {label: key for key, label in hand_display.items()}
    fields = {}
    for row, key in enumerate(('language','camera','sensitivity','dead_zone','screenshot_hold','screenshot_dir','hand'), 2):
        ttk.Label(outer, text=t[key]).grid(row=row, column=0, sticky='w', pady=2)
        fields[key] = tk.StringVar()
        if key == 'language':
            ttk.Combobox(outer, textvariable=fields[key], values=('de','en'), state='readonly', width=12).grid(row=row, column=1, sticky='ew')
        elif key == 'hand':
            ttk.Combobox(outer, textvariable=fields[key], values=list(hand_display.values()), state='readonly', width=12).grid(row=row, column=1, sticky='ew')
        else:
            ttk.Entry(outer, textvariable=fields[key]).grid(row=row, column=1, sticky='ew')
        if key == 'screenshot_dir':
            def browse():
                path = filedialog.askdirectory(parent=root)
                if path: fields['screenshot_dir'].set(path)
            ttk.Button(outer, text=t['browse'], command=browse).grid(row=row, column=2)
    checks = {}
    for row, key in enumerate(('start_paused','pointer_only','training','sound','visual_feedback','reverse_scroll','auto_update'), 9):
        checks[key] = tk.BooleanVar()
        ttk.Checkbutton(outer, text=t[key], variable=checks[key]).grid(row=row, column=0, columnspan=3, sticky='w')
    ttk.Label(outer, text=t['mapping']).grid(row=16, column=0, columnspan=3, sticky='w', pady=(8,2))
    maps = {}
    action_display = {action: f'{gesture_label(lang, action)} [{action}]' for action in ACTIONS}
    action_lookup = {label: action for action, label in action_display.items()}
    for i, gesture in enumerate(GESTURES):
        col = (i // 7) * 2
        row = 17 + i % 7
        ttk.Label(outer, text=gesture_name(lang, gesture)).grid(row=row, column=col, sticky='w')
        maps[gesture] = tk.StringVar()
        ttk.Combobox(outer, textvariable=maps[gesture], values=list(action_display.values()), state='readonly', width=20).grid(row=row, column=col+1, sticky='ew')
    ttk.Label(outer, text=t['langhint']).grid(row=24, column=0, columnspan=4, sticky='w')
    def populate(profile):
        existing_bounds[0] = copy.deepcopy(profile['bounds'])
        for key, var in fields.items():
            value = profile[key]
            var.set(hand_display[value] if key == 'hand' else ('' if value is None else str(value)))
        for key, var in checks.items(): var.set(profile[key])
        for key, var in maps.items(): var.set(action_display[profile['mapping'][key]])
    def load():
        name = profile_name.get().strip()
        populate(store['profiles'].get(name, copy.deepcopy(DEFAULT_PROFILE)))
    def save():
        try:
            name = profile_name.get().strip()
            if not name or len(name) > 80: raise ValueError('Profilname / profile name: 1–80')
            camera = fields['camera'].get().strip()
            profile = {key: var.get() for key, var in fields.items()}
            profile['camera'] = int(camera) if camera else None
            profile['hand'] = hand_lookup[profile['hand']]
            for key in ('sensitivity','dead_zone','screenshot_hold'): profile[key] = float(profile[key].replace(',', '.'))
            profile.update({key: var.get() for key, var in checks.items()})
            profile['mapping'] = {key: action_lookup[var.get()] for key, var in maps.items()}
            profile['bounds'] = existing_bounds[0]
            profile = validate_profile(profile)
            updated = copy.deepcopy(store)
            updated['profiles'][name] = profile
            updated['active'] = name
            save_store(updated)
            messagebox.showinfo(t['title'], t['saved'], parent=root)
            root.destroy()
        except (ValueError, OSError) as exc:
            messagebox.showerror(t['error'], str(exc), parent=root)
    ttk.Button(outer, text=t['load'], command=load).grid(row=1, column=1, sticky='e')
    buttons = ttk.Frame(outer)
    buttons.grid(row=26, column=0, columnspan=4, pady=8)
    ttk.Button(buttons, text=t['save'], command=save).pack(side='left', padx=4)
    ttk.Button(buttons, text=t['cancel'], command=root.destroy).pack(side='left', padx=4)
    def reset_bounds():
        existing_bounds[0] = None
        messagebox.showinfo(t['title'], tr(lang, 'calibration_reset'), parent=root)
    def export_profiles():
        path = filedialog.asksaveasfilename(parent=root, defaultextension='.json', filetypes=[('JSON', '*.json')])
        if path:
            try:
                save_store(store, path)
                messagebox.showinfo(t['title'], t['backup_saved'], parent=root)
            except (OSError, ValueError) as exc:
                messagebox.showerror(t['error'], str(exc), parent=root)
    def import_profiles():
        path = filedialog.askopenfilename(parent=root, filetypes=[('JSON', '*.json')])
        if path and messagebox.askyesno(t['import'], t['confirm_import'], parent=root):
            try:
                imported = load_store(path)
                save_store(imported)
                messagebox.showinfo(t['title'], t['backup_imported'], parent=root)
                root.destroy()
            except (OSError, ValueError) as exc:
                messagebox.showerror(t['error'], str(exc), parent=root)
    utilities = ttk.Frame(outer)
    utilities.grid(row=25, column=0, columnspan=4)
    ttk.Button(utilities, text=tr(lang, 'reset_calibration'), command=reset_bounds).pack(side='left', padx=2)
    ttk.Button(utilities, text=t['export'], command=export_profiles).pack(side='left', padx=2)
    ttk.Button(utilities, text=t['import'], command=import_profiles).pack(side='left', padx=2)
    populate(store['profiles'][selected])
    root.mainloop()
