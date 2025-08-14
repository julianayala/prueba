import tkinter as tk
from tkinter import ttk, simpledialog, messagebox
import network_scanner
import json
import os

class NetworkScannerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Network Scanner")
        self.root.geometry("700x500")

        self.known_devices_file = "known_devices.json"
        self.known_devices = self.load_known_devices()

        # --- Frames ---
        top_frame = tk.Frame(self.root, pady=10)
        top_frame.pack(fill=tk.X)

        middle_frame = tk.Frame(self.root)
        middle_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        bottom_frame = tk.Frame(self.root, pady=5)
        bottom_frame.pack(fill=tk.X)

        # --- Top Frame Widgets ---
        self.scan_button = tk.Button(top_frame, text="Scan Network", command=self.scan_network)
        self.scan_button.pack()

        # --- Middle Frame Widgets (The results table) ---
        self.tree = ttk.Treeview(middle_frame, columns=("ip", "mac", "status", "label"), show="headings")
        self.tree.heading("ip", text="IP Address")
        self.tree.heading("mac", text="MAC Address")
        self.tree.heading("status", text="Status")
        self.tree.heading("label", text="Label")

        self.tree.column("ip", width=150, anchor=tk.CENTER)
        self.tree.column("mac", width=150, anchor=tk.CENTER)
        self.tree.column("status", width=100, anchor=tk.CENTER)
        self.tree.column("label", width=150, anchor=tk.W)

        self.tree.pack(fill=tk.BOTH, expand=True)
        self.tree.bind("<Button-3>", self.show_context_menu) # Right-click event

        # --- Bottom Frame Widgets ---
        self.status_label = tk.Label(self.root, text="Ready to scan.", bd=1, relief=tk.SUNKEN, anchor=tk.W)
        self.status_label.pack(side=tk.BOTTOM, fill=tk.X, padx=10, ipady=2)

        # --- Context Menu ---
        self.context_menu = tk.Menu(self.root, tearoff=0)
        self.context_menu.add_command(label="Approve Device", command=self.approve_device)
        self.context_menu.add_command(label="Mark as Intruder", command=self.mark_as_intruder)
        self.context_menu.add_command(label="Forget Device", command=self.forget_device)

    def load_known_devices(self):
        if not os.path.exists(self.known_devices_file):
            return {}
        try:
            with open(self.known_devices_file, 'r') as f:
                # { "mac_address": {"label": "x", "status": "y"}, ... }
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return {}

    def save_known_devices(self):
        try:
            with open(self.known_devices_file, 'w') as f:
                json.dump(self.known_devices, f, indent=4)
        except IOError as e:
            messagebox.showerror("Save Error", f"Failed to save known devices: {e}")

    def get_status(self, mac):
        device_info = self.known_devices.get(mac)
        if not device_info:
            return "Unknown", ""
        return device_info.get("status", "Unknown"), device_info.get("label", "")

    def scan_network(self):
        for i in self.tree.get_children():
            self.tree.delete(i)

        self.status_label.config(text="Scanning... Please wait.")
        self.root.update_idletasks()

        try:
            scan_results = network_scanner.scan()
            if not scan_results:
                self.status_label.config(text="Scan complete. No devices found.")
                return

            for client in scan_results:
                status, label = self.get_status(client["mac"])
                self.tree.insert("", tk.END, values=(client["ip"], client["mac"], status, label), tags=(status,))

            self.tree.tag_configure("Known", background="lightgreen")
            self.tree.tag_configure("Intruder", background="lightcoral")

            self.status_label.config(text=f"Scan complete. Found {len(scan_results)} device(s).")

        except Exception as e:
            self.status_label.config(text=f"An error occurred: {e}")

    def show_context_menu(self, event):
        selection = self.tree.identify_row(event.y)
        if selection:
            self.tree.selection_set(selection)
            self.context_menu.post(event.x_root, event.y_root)

    def get_selected_mac(self):
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showinfo("Information", "Please select a device from the list first.")
            return None, None

        item = self.tree.item(selected_item)
        return item['values'][1], selected_item[0] # mac, item_id

    def update_device_status(self, mac, status, label):
        self.known_devices[mac] = {"status": status, "label": label}
        self.save_known_devices()
        self.refresh_treeview()

    def approve_device(self):
        mac, item_id = self.get_selected_mac()
        if not mac:
            return

        current_label = self.known_devices.get(mac, {}).get("label", "My Device")
        label = simpledialog.askstring("Approve Device", "Enter a label for this device:", initialvalue=current_label)
        if label:
            self.update_device_status(mac, "Known", label)

    def mark_as_intruder(self):
        mac, item_id = self.get_selected_mac()
        if not mac:
            return

        if messagebox.askyesno("Mark as Intruder", f"Are you sure you want to mark {mac} as an intruder?"):
            self.update_device_status(mac, "Intruder", "Intruder")

    def forget_device(self):
        mac, item_id = self.get_selected_mac()
        if not mac:
            return

        if mac in self.known_devices:
            if messagebox.askyesno("Forget Device", f"Are you sure you want to forget {mac}?"):
                del self.known_devices[mac]
                self.save_known_devices()
                self.refresh_treeview()

    def refresh_treeview(self):
        # A simple way to refresh is to re-scan
        self.scan_network()

if __name__ == "__main__":
    root = tk.Tk()
    app = NetworkScannerApp(root)
    root.mainloop()
