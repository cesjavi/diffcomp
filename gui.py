import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import os
import folder_diff
import difflib

ctk.set_appearance_mode("Dark")  # Modes: "System" (standard), "Dark", "Light"
ctk.set_default_color_theme("blue")  # Themes: "blue" (standard), "green", "dark-blue"

class DiffApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("DiffComp Pro")
        self.title("DiffComp Pro")
        
        # Load Config
        self.config_dir = os.path.expanduser("~/.config/DiffCompPro")
        self.config_file = os.path.join(self.config_dir, "config.json")
        self.config = self.load_config()

        # Set Geometry from Config or Default
        width = self.config.get("width", 900)
        height = self.config.get("height", 700)
        x = self.config.get("x", 100)
        y = self.config.get("y", 100)
        self.geometry(f"{width}x{height}+{x}+{y}")
        
        # Set App Icon
        try:
            from PIL import Image, ImageTk
            icon_path = os.path.join(os.path.dirname(__file__), "app_icon.png")
            if os.path.exists(icon_path):
                icon_image = ImageTk.PhotoImage(file=icon_path)
                self.iconphoto(False, icon_image)
        except Exception as e:
            print(f"Failed to load icon: {e}")
            # Fallback for simple cases if PIL fails or is missing (though we just import it)
            try:
                icon_path = os.path.join(os.path.dirname(__file__), "app_icon.png")
                if os.path.exists(icon_path):
                     img = tk.PhotoImage(file=icon_path)
                     self.iconphoto(False, img)
            except:
                pass

        self.protocol("WM_DELETE_WINDOW", self.on_closing)

        # Configure grid layout (4x4)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # Folder 1 Selection
        self.folder1_label = ctk.CTkLabel(self, text="Folder 1:")
        self.folder1_label.grid(row=0, column=0, padx=10, pady=10, sticky="w")
        
        self.folder1_entry = ctk.CTkEntry(self)
        self.folder1_entry.grid(row=0, column=1, padx=10, pady=10, sticky="ew")
        
        self.folder1_btn = ctk.CTkButton(self, text="Browse", command=self.select_folder1)
        self.folder1_btn.grid(row=0, column=2, padx=10, pady=10)

        # Folder 2 Selection
        self.folder2_label = ctk.CTkLabel(self, text="Folder 2:")
        self.folder2_label.grid(row=1, column=0, padx=10, pady=10, sticky="w")
        
        self.folder2_entry = ctk.CTkEntry(self)
        self.folder2_entry.grid(row=1, column=1, padx=10, pady=10, sticky="ew")
        
        self.folder2_btn = ctk.CTkButton(self, text="Browse", command=self.select_folder2)
        self.folder2_btn.grid(row=1, column=2, padx=10, pady=10)

        # Compare Button
        self.compare_btn = ctk.CTkButton(self, text="COMPARE", command=self.run_comparison, fg_color="green")
        self.compare_btn.grid(row=1, column=3, padx=10, pady=10)

        # Results Tabview
        self.tabview = ctk.CTkTabview(self)
        self.tabview.grid(row=2, column=0, columnspan=4, padx=10, pady=10, sticky="nsew")
        
        self.tab_left = self.tabview.add("Left Only")
        self.tab_right = self.tabview.add("Right Only")
        self.tab_changes = self.tabview.add("Changes")
        
        # Configure tab grids
        self.tab_left.grid_columnconfigure(0, weight=1)
        self.tab_left.grid_rowconfigure(0, weight=1)
        self.tab_right.grid_columnconfigure(0, weight=1)
        self.tab_right.grid_rowconfigure(0, weight=1)
        self.tab_changes.grid_columnconfigure(0, weight=1)
        self.tab_changes.grid_rowconfigure(0, weight=1)

        # Text/List widgets for results
        self.list_left = ctk.CTkTextbox(self.tab_left)
        self.list_left.grid(row=0, column=0, sticky="nsew")
        
        self.list_right = ctk.CTkTextbox(self.tab_right)
        self.list_right.grid(row=0, column=0, sticky="nsew")

        # Changes tab needs listing + optional diff view
        # Changes tab structure:
        # Top: Scrollable list of files (left) | View Options (right)?
        # Better: Top = List of changed files. Bottom = Diff View.
        # Or: Left Panel = List. Right Panel = Diff.
        
        # Let's go with Split View for the changes tab: Left = File List, Right = Diff View.
        # Changes tab structure with Resizable Panes
        self.tab_changes.grid_columnconfigure(0, weight=1)
        self.tab_changes.grid_rowconfigure(0, weight=1)

        # Outer PanedWindow (Horizontal Split: Tree | Diff)
        self.outer_paned = tk.PanedWindow(self.tab_changes, orient=tk.HORIZONTAL, sashwidth=4, bg="#2b2b2b")
        self.outer_paned.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)

        # File Tree Frame (Left Pane)
        self.tree_frame = ctk.CTkFrame(self.outer_paned)
        # We need to pack/grid content into this frame, then add to paned
        
        # Configure Treeview Style
        style = ttk.Style()
        style.theme_use("default")
        style.configure("Treeview", 
                        background="#333333", 
                        foreground="white", 
                        fieldbackground="#333333", 
                        borderwidth=0)
        style.map('Treeview', background=[('selected', '#1f538d')])
        
        # Tree View
        self.tree = ttk.Treeview(self.tree_frame, selectmode="browse", show="tree")
        self.tree.pack(side="left", fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self.on_tree_select)
        
        # Scrollbar for tree
        self.tree_scroll = ctk.CTkScrollbar(self.tree_frame, command=self.tree.yview)
        self.tree_scroll.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=self.tree_scroll.set)

        self.outer_paned.add(self.tree_frame, minsize=200)

        # Right Pane (Diff View Container)
        self.diff_container = ctk.CTkFrame(self.outer_paned)
        self.diff_container.grid_columnconfigure(0, weight=1)
        self.diff_container.grid_rowconfigure(1, weight=1)
        
        self.outer_paned.add(self.diff_container, minsize=300)

        # Toolbar Frame
        self.toolbar_frame = ctk.CTkFrame(self.diff_container, fg_color="transparent")
        self.toolbar_frame.grid(row=0, column=0, sticky="ew", pady=5)
        self.toolbar_frame.grid_columnconfigure(0, weight=1)

        # View Switcher
        self.view_switcher = ctk.CTkSegmentedButton(
            self.toolbar_frame, 
            values=["Unified Diff", "Side-by-Side"],
            command=self.switch_view_mode
        )
        self.view_switcher.set("Unified Diff")
        self.view_switcher.pack(side="left", padx=10)
        
        # Sync Scroll Checkbox
        self.sync_scroll_var = ctk.BooleanVar(value=True)
        self.sync_scroll_chk = ctk.CTkCheckBox(
            self.toolbar_frame, 
            text="Sync Scroll", 
            variable=self.sync_scroll_var,
            onvalue=True, 
            offvalue=False
        )
        # Only show/pack when Side-by-Side is active? Let's leave it hidden initially
        # Font Size Controls
        self.btn_zoom_out = ctk.CTkButton(self.toolbar_frame, text="-", width=30, command=lambda: self.change_font_size(-1))
        self.btn_zoom_out.pack(side="right", padx=5)
        
        self.lbl_font_size = ctk.CTkLabel(self.toolbar_frame, text="12")
        self.lbl_font_size.pack(side="right", padx=5)
        
        self.btn_zoom_in = ctk.CTkButton(self.toolbar_frame, text="+", width=30, command=lambda: self.change_font_size(1))
        self.btn_zoom_in.pack(side="right", padx=5)

        # Unified Diff Textbox 

        # Unified Diff Textbox
        self.unified_diff_text = ctk.CTkTextbox(self.diff_container, font=("Courier", 12))
        self.unified_diff_text.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)
        
        # Side-by-Side Container (Holds PanedWindow + Minimap)
        self.side_by_side_container = ctk.CTkFrame(self.diff_container, fg_color="transparent")
        self.side_by_side_container.grid_columnconfigure(0, weight=1)
        self.side_by_side_container.grid_rowconfigure(1, weight=1)

        # Legend Frame (Top of Side-by-Side)
        self.legend_frame = ctk.CTkFrame(self.side_by_side_container, height=30, fg_color="transparent")
        self.legend_frame.grid(row=0, column=0, columnspan=2, sticky="ew", padx=5, pady=2)
        
        # Legend Items
        self.lbl_legend_mod = ctk.CTkLabel(self.legend_frame, text="Modified", text_color="#ffff00", font=("Arial", 10, "bold"))
        self.lbl_legend_mod.pack(side="left", padx=10)
        
        self.lbl_legend_add = ctk.CTkLabel(self.legend_frame, text="Added", text_color="#00ff00", font=("Arial", 10, "bold"))
        self.lbl_legend_add.pack(side="left", padx=10)
        
        self.lbl_legend_del = ctk.CTkLabel(self.legend_frame, text="Deleted", text_color="#ff0000", font=("Arial", 10, "bold"))
        self.lbl_legend_del.pack(side="left", padx=10)

        self.side_by_side_paned = tk.PanedWindow(self.side_by_side_container, orient=tk.HORIZONTAL, sashwidth=4, bg="#2b2b2b")
        self.side_by_side_paned.grid(row=1, column=0, sticky="nsew")
        
        # Helper to create Editor with Line Numbers
        def create_editor_frame(parent):
            frame = ctk.CTkFrame(parent, fg_color="transparent")
            frame.grid_columnconfigure(1, weight=1)
            frame.grid_rowconfigure(0, weight=1)
            
            linenos = ctk.CTkTextbox(frame, width=40, font=("Courier", 12), text_color="gray", fg_color="#232323")
            linenos.grid(row=0, column=0, sticky="ns")
            linenos.configure(state="disabled")
            
            text = ctk.CTkTextbox(frame, font=("Courier", 12))
            text.grid(row=0, column=1, sticky="nsew")
            
            return frame, linenos, text

        self.left_frame, self.left_linenos, self.left_file_text = create_editor_frame(self.side_by_side_paned)
        self.right_frame, self.right_linenos, self.right_file_text = create_editor_frame(self.side_by_side_paned)
        
        self.side_by_side_paned.add(self.left_frame)
        self.side_by_side_paned.add(self.right_frame)
        
        # Configure scroll callbacks for sync
        # We need direct access to the scroll command or bind events.
        # CTkTextbox doesn't expose yscrollcommand easily (it has its own scrollbar).
        # We'll bind <MouseWheel> and <Button-4/5> and Map/scroll events.
        # Or better: hook into the scrollbar command if possible. 
        # For simplicity, let's just bind text widget yview.
        # But CTkTextbox is a Frame containing a Text and a Scrollbar.
        # Let's bind to the internal textbox widget's scrolling.
        
        self.left_file_text._textbox.configure(yscrollcommand=lambda *a: self.on_scroll(self.left_file_text, self.left_linenos, self.right_file_text, self.right_linenos, *a))
        self.right_file_text._textbox.configure(yscrollcommand=lambda *a: self.on_scroll(self.right_file_text, self.right_linenos, self.left_file_text, self.left_linenos, *a))

        # Minimap (Right side of the container)
        self.minimap = tk.Canvas(self.side_by_side_container, width=15, bg="#2b2b2b", highlightthickness=0)
        self.minimap.grid(row=1, column=1, sticky="ns")
        self.minimap.bind("<Button-1>", self.on_minimap_click)

        # Configure tags for highlighting
        for text_widget in [self.left_file_text, self.right_file_text]:
            t = text_widget._textbox
            t.tag_config("diff_insert", background="#2d4a2d") # Greenish
            t.tag_config("diff_delete", background="#4a2d2d") # Reddish
            t.tag_config("diff_change", background="#4a4a2d") # Yellowish

        # Store state
        self.comparison_data = None
        self.flattened_results = None
        self.current_selected_file = None
        self._syncing_scroll = False
        
        # Configure Tree Tags for Colors
        self.tree.tag_configure('modified', foreground='#e6db74') # Yellow
        self.tree.tag_configure('added', foreground='#a6e22e') # Green
        self.tree.tag_configure('deleted', foreground='#f92672') # Red
        self.tree.tag_configure('dir', foreground='#66d9ef') # Blue
        
        # Font size state
        self.current_font_size = self.config.get("font_size", 12)
        
        # Apply initial font size (need to update UI first or do it via method)
        # We can't call change_font_size(0) yet because widgets aren't fully ready? 
        # Actually they are initialized, but let's do it after mainloop starts or just set defaults on creation.
        # Simpler: just call change_font_size(0) at the end of init to sync everything.
        self.after(100, lambda: self.change_font_size(0))

    def load_config(self):
        if not os.path.exists(self.config_dir):
            os.makedirs(self.config_dir, exist_ok=True)
            
        if not os.path.exists(self.config_file):
            return {"width": 900, "height": 700, "x": 100, "y": 100, "font_size": 12}
            
        try:
            import json
            with open(self.config_file, "r") as f:
                return json.load(f)
        except Exception as e:
            print(f"Error loading config: {e}")
            return {}

    def save_config(self):
        # Update current geometry
        # geometry() returns string like "900x700+100+100"
        try:
            geom = self.geometry()
            size = geom.split('+')[0].split('x')
            pos = geom.split('+')[1:]
            
            self.config["width"] = int(size[0])
            self.config["height"] = int(size[1])
            self.config["x"] = int(pos[0])
            self.config["y"] = int(pos[1])
            self.config["font_size"] = self.current_font_size
            
            import json
            with open(self.config_file, "w") as f:
                json.dump(self.config, f)
        except Exception as e:
            print(f"Error saving config: {e}")

    def on_closing(self):
        self.save_config()
        self.destroy()

    def on_scroll(self, source_text, source_lines, target_text, target_lines, *args):
        if self._syncing_scroll:
            return

        self._syncing_scroll = True
        try:
            # args from yscrollcommand are (first, last)
            # We sync views to the new 'first' position
            
            # Update source linenos
            source_lines.yview_moveto(args[0])
            
            # Sync target if enabled
            if self.sync_scroll_var.get():
                 target_text.yview_moveto(args[0])
                 target_lines.yview_moveto(args[0])
        finally:
            self._syncing_scroll = False

    def select_folder1(self):
        folder = filedialog.askdirectory()
        if folder:
            self.folder1_entry.delete(0, tk.END)
            self.folder1_entry.insert(0, folder)

    def select_folder2(self):
        folder = filedialog.askdirectory()
        if folder:
            self.folder2_entry.delete(0, tk.END)
            self.folder2_entry.insert(0, folder)

    def run_comparison(self):
        f1 = self.folder1_entry.get()
        f2 = self.folder2_entry.get()

        if not os.path.isdir(f1) or not os.path.isdir(f2):
            messagebox.showerror("Error", "Please select valid directories.")
            return

        try:
            results = folder_diff.compare_folders(f1, f2)
            self.comparison_data = results
            self.update_results(results)
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {e}")

    def update_results(self, results):
        self.list_left.delete("1.0", tk.END)
        self.list_right.delete("1.0", tk.END)
        
        # Clear texts and minimap
        self.unified_diff_text.delete("1.0", tk.END)
        self.left_file_text.delete("1.0", tk.END)
        self.right_file_text.delete("1.0", tk.END)
        self.left_linenos.configure(state="normal")
        self.right_linenos.configure(state="normal")
        self.left_linenos.delete("1.0", tk.END)
        self.right_linenos.delete("1.0", tk.END)
        self.left_linenos.configure(state="disabled")
        self.right_linenos.configure(state="disabled")
        
        self.minimap.delete("all")
        
        self.flattened_results = self.flatten_results(results)
        
        # Populate Left/Right lists
        self.list_left.insert("1.0", "\n".join(self.flattened_results['left_only']))
        self.list_right.insert("1.0", "\n".join(self.flattened_results['right_only']))
        
        # Populate Tree
        self.tree.delete(*self.tree.get_children())
        self.populate_tree(results)

    def populate_tree(self, results, parent=""):
        self._populate_tree_recursive(results, "", "")

    def _populate_tree_recursive(self, results, parent_node, current_path_prefix):
        # 1. Add Subdirectories
        # We want to show subdirectories if they contain changes (modified, added, deleted files inside)
        # For simplicity, we recursively add all.
        for sub_name, sub_res in results['subdirs'].items():
            new_prefix = os.path.join(current_path_prefix, sub_name) if current_path_prefix else sub_name
            node_id = self.tree.insert(parent_node, "end", text=sub_name, open=True, values=("dir",), tags=('dir',))
            self._populate_tree_recursive(sub_res, node_id, new_prefix)
            
        # 2. Add Diff Files (Modified)
        for f in results['diff_files']:
            rel_path = os.path.join(current_path_prefix, f) if current_path_prefix else f
            self.tree.insert(parent_node, "end", text=f, values=("file", rel_path), tags=('modified',))
            
        # 3. Add Left Only (Deleted)
        for f in results['left_only']:
             rel_path = os.path.join(current_path_prefix, f) if current_path_prefix else f
             self.tree.insert(parent_node, "end", text=f, values=("file_del", rel_path), tags=('deleted',))

        # 4. Add Right Only (Added)
        for f in results['right_only']:
             rel_path = os.path.join(current_path_prefix, f) if current_path_prefix else f
             self.tree.insert(parent_node, "end", text=f, values=("file_add", rel_path), tags=('added',))

    def on_tree_select(self, event):
        selected_items = self.tree.selection()
        if not selected_items:
            return
            
        item_id = selected_items[0]
        item_values = self.tree.item(item_id, "values")
        
        if not item_values or not item_values[0].startswith("file"):
             return # It's a directory or invalid
             
        # "file" = modified, "file_del", "file_add"
        # Only modified files have diffs to show in side-by-side (2 files).
        # Added/Deleted only exist in one place. We can still show content if added/deleted.
        
        rel_path = item_values[1]
        self.select_file(rel_path, type=item_values[0])

    def select_file(self, filename, type="file"):
        self.current_selected_file = filename
        self.current_selected_type = type
        self.refresh_diff_view()
        
    def draw_minimap(self, opcodes, total_lines):
        self.minimap.delete("all")
        if total_lines == 0:
            return
            
        canvas_height = self.minimap.winfo_height()
        if canvas_height <= 1:
            canvas_height = 600 
            
        y_ratio = canvas_height / total_lines
        
        for tag, i1, i2, j1, j2 in opcodes:
            if tag == 'equal':
                continue
                
            color = ""
            if tag == 'replace': color = "yellow"
            elif tag == 'delete': color = "red"
            elif tag == 'insert': color = "green"
            
            # Always draw, including deletes (as thin lines)
            y1 = j1 * y_ratio
            y2 = max(j2 * y_ratio, y1 + 2)
            self.minimap.create_rectangle(0, y1, 15, y2, fill=color, outline="")

    def on_minimap_click(self, event):
        h = self.minimap.winfo_height()
        if h <= 0: return
        fraction = event.y / h
        
        # Sync scroll both windows
        self.left_file_text.yview_moveto(fraction)
        self.right_file_text.yview_moveto(fraction)
        
        # Manually trigger yview update for linenos if they desync (the bound scroll command handles normal scrolling, 
        # but yview_moveto might bypass it depending on implementation. 
        # However, since we defined yscrollcommand on the widgets earlier, it should trigger the on_scroll callback 
        # IF the widget moves. But CTkTextbox yview_moveto might not fire the callback associated with scrollbar.
        # Let's explicitly sync everything just in case.)
        self.left_linenos.yview_moveto(fraction)
        self.right_linenos.yview_moveto(fraction)
    
    def update_linenos(self, text_widget, lineno_widget, content):
        lines = content.count('\n') + 1
        lineno_text = "\n".join(str(i) for i in range(1, lines + 1))
        
        lineno_widget.configure(state="normal")
        lineno_widget.delete("1.0", tk.END)
        lineno_widget.insert("1.0", lineno_text)
        lineno_widget.configure(state="disabled")

    def refresh_diff_view(self):
        # Handle Added/Deleted files logic
        if not self.current_selected_file:
            return
            
        # Standard modified file logic
        if self.current_selected_type == "file":
             paths = self.flattened_results['diff_paths'].get(self.current_selected_file)
        elif self.current_selected_type == "file_add":
             # Look up in right only? Flattened doesn't map these well by default.
             # We should probably reconstruct absolute path.
             # self.comparison_data is recursive.
             # For simplicity, assume we can find it or reconstruct.
             # Let's rely on flattened arrays:
             pass 
        
        # NOTE: flattened_results right now only tracks DIFF paths.
        # We need to robustly find the paths.
        # Let's rebuild paths if missing.
        if self.current_selected_type == "file" and self.current_selected_file in self.flattened_results['diff_paths']:
             paths = self.flattened_results['diff_paths'][self.current_selected_file]
             path1 = paths['p1']
             path2 = paths['p2']
        else:
             # Just try to construct based on Folder 1 / Folder 2 and relpath
             # But relpath in tree matches filename key?
             # actually rel_path in tree is full relative path from root.
             # self.current_selected_file IS the relative path.
             
             path1 = os.path.join(self.folder1_entry.get(), self.current_selected_file)
             path2 = os.path.join(self.folder2_entry.get(), self.current_selected_file)
        
        mode = self.view_switcher.get()
        
        if mode == "Unified Diff":
            self.sync_scroll_chk.pack_forget()
            if self.current_selected_type == "file":
                diff_text = folder_diff.get_file_diff(path1, path2)
                self.unified_diff_text.delete("1.0", tk.END)
                if diff_text:
                    self.unified_diff_text.insert("1.0", diff_text)
            else:
                self.unified_diff_text.delete("1.0", tk.END)
                self.unified_diff_text.insert("1.0", f"File is {self.current_selected_type} (no diff)")
        else:
            self.sync_scroll_chk.pack(side="left", padx=10)
            
            # Side by side
            self.left_file_text.delete("1.0", tk.END)
            self.right_file_text.delete("1.0", tk.END)
            self.minimap.delete("all")
            
            left_content = ""
            right_content = ""
            
            if self.current_selected_type in ("file", "file_del") and os.path.exists(path1):
                try:
                    with open(path1, "r", encoding="utf-8") as f:
                        left_content = f.read()
                        self.left_file_text.insert("1.0", left_content)
                except Exception:
                    self.left_file_text.insert("1.0", "(Error reading)")
            
            if self.current_selected_type in ("file", "file_add") and os.path.exists(path2):
                try:
                    with open(path2, "r", encoding="utf-8") as f:
                        right_content = f.read()
                        self.right_file_text.insert("1.0", right_content)
                except Exception:
                    self.right_file_text.insert("1.0", "(Error reading)")
            
            self.update_linenos(self.left_file_text, self.left_linenos, left_content)
            self.update_linenos(self.right_file_text, self.right_linenos, right_content)

            # Highlight only if modified
            if self.current_selected_type == "file":
                matcher = difflib.SequenceMatcher(None, left_content.splitlines(keepends=True), right_content.splitlines(keepends=True))
                opcodes = matcher.get_opcodes()
                
                for tag, i1, i2, j1, j2 in opcodes:
                    if tag == 'equal': continue
                    if tag == 'replace':
                        self.left_file_text._textbox.tag_add("diff_change", f"{i1+1}.0", f"{i2+1}.0")
                        self.right_file_text._textbox.tag_add("diff_change", f"{j1+1}.0", f"{j2+1}.0")
                    elif tag == 'delete':
                        self.left_file_text._textbox.tag_add("diff_delete", f"{i1+1}.0", f"{i2+1}.0")
                    elif tag == 'insert':
                        self.right_file_text._textbox.tag_add("diff_insert", f"{j1+1}.0", f"{j2+1}.0")

                self.draw_minimap(opcodes, max(len(right_content.splitlines()), 1))
            else:
                 self.minimap.delete("all")

    def switch_view_mode(self, value):
        if value == "Unified Diff":
            self.side_by_side_container.grid_forget()
            self.unified_diff_text.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)
            self.sync_scroll_chk.pack_forget()
        else:
            self.unified_diff_text.grid_forget()
            self.side_by_side_container.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)
            self.side_by_side_container.update_idletasks() # Ensure geometry for minimap
            self.sync_scroll_chk.pack(side="left", padx=10)
            
        self.refresh_diff_view()
    def flatten_results(self, results, prefix=""):
        flat = {
            'left_only': [],
            'right_only': [],
            'diff_files': [],
            'diff_paths': {} # map filename -> {p1, p2}
        }
        
        p = prefix + "/" if prefix else ""
        
        for f in results['left_only']:
            flat['left_only'].append(p + f)
            
        for f in results['right_only']:
            flat['right_only'].append(p + f)
            
        for f in results['diff_files']:
            name = p + f
            flat['diff_files'].append(name)
            flat['diff_paths'][name] = {
                'p1': os.path.join(results['left'], f),
                'p2': os.path.join(results['right'], f)
            }
            
        for sub_name, sub_res in results['subdirs'].items():
            sub_flat = self.flatten_results(sub_res, prefix=p + sub_name)
            flat['left_only'].extend(sub_flat['left_only'])
            flat['right_only'].extend(sub_flat['right_only'])
            flat['diff_files'].extend(sub_flat['diff_files'])
            flat['diff_paths'].update(sub_flat['diff_paths'])
            
        return flat

    def change_font_size(self, delta):
        new_size = self.current_font_size + delta
        if new_size < 6 or new_size > 30:
            return
            
        self.current_font_size = new_size
        self.lbl_font_size.configure(text=str(new_size))
        
        new_font = ("Courier", new_size)
        
        # Update all text widgets
        self.unified_diff_text.configure(font=new_font)
        self.left_file_text.configure(font=new_font)
        self.right_file_text.configure(font=new_font)
        
        # Update line numbers
        self.left_linenos.configure(font=new_font)
        self.right_linenos.configure(font=new_font)

    def show_diff(self, filename):
        pass

if __name__ == "__main__":
    app = DiffApp()
    app.mainloop()
