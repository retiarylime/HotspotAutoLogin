import json
import argparse
import os
import requests
import time
import subprocess
import sys
import re
import json
import socket
import platform
import pystray
import threading
import tkinter as tk
import tkinter.ttk as ttk
import tkinter.messagebox as messagebox
from tkinter import Text, Scrollbar
from urllib.parse import urlparse
from PIL import Image
from collections import deque
from datetime import datetime
import dns.resolver
import webbrowser
dns.resolver.override_system_resolver(dns.resolver.Resolver())
dns.resolver.default_resolver = dns.resolver.Resolver()
from urllib3.exceptions import InsecureRequestWarning
requests.packages.urllib3.disable_warnings(category=InsecureRequestWarning)

################################# REMOVE THIS BEFORE USING PYINSTALLER #################################
# Change the current working directory to the script's directory
script_dir = os.path.dirname(os.path.abspath(__file__))
os.chdir(script_dir)
################################# REMOVE THIS BEFORE USING PYINSTALLER #################################

parser = argparse.ArgumentParser(description="HotspotAutoLogin")
parser.add_argument('--profile', type=str, help='Profile name to use (skip profile selection window)')
args, unknown = parser.parse_known_args()

# Program Information
program_name = "HotspotAutoLogin"
version = "v1.90"
github_link = "https://github.com/denizsafak/HotspotAutoLogin"

# Function to center a window on the screen
def center_window(window, width, height):
    screen_width = window.winfo_screenwidth()
    screen_height = window.winfo_screenheight()
    x = (screen_width - width) // 2
    y = (screen_height - height) // 2
    window.geometry(f"{width}x{height}+{x}+{y}")

def run_profile():
    global selected_profile
    refresh_profile_details()
    selected_index = listbox.curselection()
    if selected_index:
        selected_index = int(selected_index[0])
        selected_profile = profiles[selected_index]
        root.destroy()

# Define a function to update the profile details
def update_profile_details(event):
    global selected_profile
    selected_index = listbox.curselection()
    if selected_index:
        selected_index = int(selected_index[0])
        selected_profile = profiles[selected_index]
        profile_name.config(text=f"Selected Profile: {selected_profile['name']}")
        profile_details.config(state=tk.NORMAL)
        profile_details.delete(1.0, tk.END)
        # Insert profile details as JSON with coloring
        profile_details.tag_configure("bold", font=("Courier New", 10, "bold"), foreground="#08872a")
        profile_details.tag_configure("normal", font=("Courier New", 10), foreground="#000000")
        profile_json = json.dumps({k: v for k, v in selected_profile.items() if k != 'name'}, indent=4)
        for line in profile_json.splitlines():
            if ':' in line:
                key, value = line.split(':', 1)
                profile_details.insert(tk.END, key + ':', "bold")
                profile_details.insert(tk.END, value + "\n", "normal")
            else:
                profile_details.insert(tk.END, line + "\n", "normal")
        profile_details.config(state=tk.DISABLED)
    else:
        profile_name.config(text="Selected Profile: ")
        profile_details.config(state=tk.NORMAL)
        profile_details.delete(1.0, tk.END)
        profile_details.config(state=tk.DISABLED)

# Function to refresh the profile details
def refresh_profile_details():
    global profiles
    # Get the index of the currently selected profile
    selected_index = listbox.curselection()
    selected_index = int(selected_index[0]) if selected_index else None
    # Reload configuration from file
    try:
        with open("config.json", "r") as f:
            config = json.load(f)
    except FileNotFoundError:
        print("Error: config.json not found. Please create a configuration file.")
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"Error: config.json is malformed: {e}")
        sys.exit(1)
    profiles = config.get("profiles", [])
    listbox.delete(0, tk.END)  # Clear the listbox
    for profile in profiles:
        listbox.insert(tk.END, profile['name'])
    # Reselect the previously selected profile if it exists
    if selected_index is not None and selected_index < len(profiles):
        listbox.select_set(selected_index)  
        update_profile_details(None)

# Function to open the config file
def open_config():
    subprocess.Popen(["xdg-open", "config.json"])  # Linux-compatible file opening


# Robust config loading with error handling
try:
    with open("config.json", "r") as f:
        config = json.load(f)
except FileNotFoundError:
    print("Error: config.json not found. Please create a configuration file.")
    sys.exit(1)
except json.JSONDecodeError as e:
    print(f"Error: config.json is malformed: {e}")
    sys.exit(1)

ICON_PATH = config.get('icon_path', 'icon.png')

profiles = config.get("profiles", [])
selected_profile = None

if args.profile:
    # If --profile is provided, skip main window and select profile
    for p in profiles:
        if p['name'] == args.profile:
            selected_profile = p
            break
    if not selected_profile:
        print(f"Profile '{args.profile}' not found in config.json.")
        sys.exit(1)
    # Commented out: main window creation and related code
    # root = tk.Tk()
    # root.title(f"Profile Selection - {program_name} {version}")
    # width = 850
    # height = 300
    # root.minsize(width, height)
    # center_window(root, width, height)
    # profiles_frame = tk.Frame(root)
    # profiles_frame.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)
    # listbox_frame = tk.Frame(profiles_frame)
    # listbox_frame.pack(side=tk.BOTTOM, fill=tk.BOTH, expand=True)
    # listbox = tk.Listbox(listbox_frame, selectmode=tk.SINGLE)
    # listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
else:
    # Only create the main window and widgets if not using --profile
    if not args.profile:
        root = tk.Tk()
        root.title(f"Profile Selection - {program_name} {version}")
        width = 850
        height = 300
        root.minsize(width, height)
        center_window(root, width, height)
        profiles_frame = tk.Frame(root)
        profiles_frame.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)
        listbox_frame = tk.Frame(profiles_frame)
        listbox_frame.pack(side=tk.BOTTOM, fill=tk.BOTH, expand=True)
        listbox = tk.Listbox(listbox_frame, selectmode=tk.SINGLE)
        listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    # Commented out: main window and widget creation
    # root = tk.Tk()
    # root.title(f"Profile Selection - {program_name} {version}")
    # width = 850
    # height = 300
    # root.minsize(width, height)
    # center_window(root, width, height)
    # profiles_frame = tk.Frame(root)
    # profiles_frame.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)
    # listbox_frame = tk.Frame(profiles_frame)
    # listbox_frame.pack(side=tk.BOTTOM, fill=tk.BOTH, expand=True)
    # listbox = tk.Listbox(listbox_frame, selectmode=tk.SINGLE)
    # listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

def scan_wifi_ssids():
    ssids = []
    try:
        result = subprocess.run(
            ["netsh", "wlan", "show", "networks"],
            capture_output=True,
            text=True,
            shell=True,
            creationflags=subprocess.CREATE_NO_WINDOW
        )
        output = result.stdout
        for line in output.splitlines():
            line = line.strip()
            if line.startswith("SSID"):
                parts = line.split(" : ")
                if len(parts) == 2:
                    ssids.append(parts[1])
    except:
        pass
    return ssids

# def add_new_profile():
#     def show_context_menu(event):
#         context_menu = tk.Menu(root, tearoff=0)
#         context_menu.add_command(label="Cut", command=lambda: event.widget.event_generate("<<Cut>>"))
#         context_menu.add_command(label="Copy", command=lambda: event.widget.event_generate("<<Copy>>"))
#         context_menu.add_command(label="Paste", command=lambda: event.widget.event_generate("<<Paste>>"))
#         context_menu.tk_popup(event.x_root, event.y_root)

#     def get_current_connected_ssid():
#         try:
#             startupinfo = subprocess.STARTUPINFO()
#             startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
#             output = subprocess.check_output(["netsh", "wlan", "show", "interfaces"], text=True, startupinfo=startupinfo)
#             match = re.search(r"^\s*SSID\s*:\s*(.+)$", output, re.MULTILINE)
#             if match:
#                 return match.group(1).strip()
#         except subprocess.CalledProcessError:
#             pass
#         return None

#     def toggle_ethernet():
#         if use_ethernet_var.get():
#             ssid_combo.config(state="disabled")
#         else:
#             ssid_combo.config(state="normal")

#     def refresh_wifi_list():
#         ssid_list = scan_wifi_ssids()
#         ssid_combo["values"] = ssid_list
#         if ssid_list and not use_ethernet_var.get():
#             ssid_var.set(ssid_list[0])

#     def error_message(message):
#         if message:
#             error_label.config(text=message, bg="red")
#             if not error_label.winfo_ismapped():
#                 error_label.pack(fill="x", pady=(5, 5))
#                 add_window.update_idletasks()
#                 add_window.geometry(f"{add_window.winfo_width()}x{add_window.winfo_height() + error_label.winfo_reqheight()+10}")
#         else:
#             if error_label.winfo_ismapped():
#                 add_window.geometry(f"{add_window.winfo_width()}x{add_window.winfo_height() - error_label.winfo_reqheight()+10}")
#                 error_label.pack_forget()

#     def save_profile():
#         raw_payload = payload_text.get("1.0", tk.END).rstrip("\n").strip(" ,")
#         raw_headers = headers_text.get("1.0", tk.END).rstrip("\n").strip(" ,")
#         # Validate inputs
#         name = name_var.get().strip()
#         ssid = ssid_var.get().strip()
#         url = url_var.get().strip()
#         internet_check_url = internet_check_url_var.get().strip()
#         check_every_second = check_every_second_var.get().strip()
#         dialog_width = dialog_width_var.get().strip()
#         dialog_height = dialog_height_var.get().strip()

#         if not name:
#             error_message("Name cannot be empty.")
#             return
#         if any(profile['name'].strip().lower() == name.lower() for profile in profiles):
#             error_message("Profile with this name already exists.")
#             return
#         if not ssid:
#             error_message("SSID cannot be empty.")
#             return
#         if not url:
#             error_message("Request URL cannot be empty.")
#             return
#         # Check if URL is valid
#         parsed_url = urlparse(url)
#         if not all([parsed_url.scheme, parsed_url.netloc]):
#             error_message("Invalid URL.")
#             return
#         if not raw_payload.strip():
#             error_message("Payload cannot be empty.")
#             return
#         if not internet_check_url:
#             error_message("internet_check_url_var cannot be empty.")
#             return
#         if not check_every_second:
#             error_message("check_every_second cannot be empty.")
#             return
#         if not dialog_width:
#             error_message("dialog_width cannot be empty.")
#             return
#         if not dialog_height:
#             error_message("dialog_height cannot be empty.")
#             return

#         try:
#             parsed_headers = json.loads(raw_headers)
#         except json.JSONDecodeError:
#             error_message("Headers must be valid JSON.")
#             return

#         if len(raw_payload.splitlines()) == 1:
#             parsed_payload = raw_payload
#         else:
#             try:
#                 parsed_payload = json.loads(raw_payload)
#             except json.JSONDecodeError:
#                 error_message("Payload must be valid JSON.")
#                 return

#         # Hide error message if any
#         error_message("")
#         new_profile = {
#             "name": name,
#             "url": url,
#             "internet_check_url": internet_check_url,
#             "payload": parsed_payload,
#             "headers": parsed_headers,
#             "check_every_second": int(check_every_second),
#             "dialog_geometry": {"width": int(dialog_width), "height": int(dialog_height)}
#         }
#         if not use_ethernet_var.get():
#             new_profile["ssid"] = ssid
#         profiles.append(new_profile)
#         config["profiles"] = profiles
#         try:
#         with open("config.json", "w") as f:
#             json.dump(config, f, indent=2)
#         listbox.insert(tk.END, name)
#         add_window.destroy()

#     def cancel():
#         add_window.destroy()
#     add_window = tk.Toplevel(root)
#     add_window.title("Add New Profile")
#     container = tk.Frame(add_window, padx=10, pady=5)
#     container.pack(fill="both", expand=True)
#     wifi_ssids = scan_wifi_ssids()
#     connected_ssid = get_current_connected_ssid()
#     if not connected_ssid and wifi_ssids:
#         connected_ssid = wifi_ssids[0]
#     if not connected_ssid:
#         connected_ssid = "Enter SSID"

#     def generate_unique_name():
#         base_name = "New profile"
#         existing_names = [profile['name'].strip().lower() for profile in profiles]
#         if base_name.lower() not in existing_names:
#             return base_name
#         i = 2
#         while f"{base_name} {i}".lower() in existing_names:
#             i += 1
#         return f"{base_name} {i}"
    
#     name_var = tk.StringVar(value=generate_unique_name())
#     ssid_var = tk.StringVar(value=connected_ssid)
#     url_var = tk.StringVar()
#     internet_check_url_var = tk.StringVar(value="10.122.16.1")
#     check_every_second_var = tk.StringVar(value="600")
#     dialog_width_var = tk.StringVar(value="1024")
#     dialog_height_var = tk.StringVar(value="500")
#     use_ethernet_var = tk.BooleanVar(value=False)
#     # Name
#     name_frame = tk.Frame(container)
#     name_frame.pack(fill="x", pady=5)
#     tk.Label(name_frame, text="Name:").pack(side="left")
#     name_entry = tk.Entry(name_frame, textvariable=name_var)
#     name_entry.pack(side="left", fill="x", expand=True)
#     name_entry.bind("<Button-3>", show_context_menu)
#     # SSID row
#     ssid_frame = tk.Frame(container)
#     ssid_frame.pack(fill="x", pady=5)
#     tk.Label(ssid_frame, text="SSID:").pack(side="left")
#     ssid_combo = ttk.Combobox(ssid_frame, textvariable=ssid_var, values=wifi_ssids)
#     ssid_combo.pack(side="left", fill="x", expand=True)
#     ssid_combo.bind("<Button-3>", show_context_menu)
#     tk.Button(ssid_frame, text="Refresh", command=refresh_wifi_list).pack(side="left", padx=5)
#     ethernet_chk = tk.Checkbutton(ssid_frame, text="Ethernet", variable=use_ethernet_var, command=toggle_ethernet)
#     ethernet_chk.pack(side="left", padx=5)
#     # URL
#     url_frame = tk.Frame(container)
#     url_frame.pack(fill="x", pady=5)
#     tk.Label(url_frame, text="Request URL:").pack(side="left")
#     url_entry = tk.Entry(url_frame, textvariable=url_var)
#     url_entry.pack(side="left", fill="x", expand=True)
#     url_entry.bind("<Button-3>", show_context_menu)
#     # internet_check_url
#     internet_frame = tk.Frame(container)
#     internet_frame.pack(fill="x", pady=5)
#     tk.Label(internet_frame, text="internet_check_url:").pack(side="left")
#     internet_entry = tk.Entry(internet_frame, textvariable=internet_check_url_var)
#     internet_entry.pack(side="left", fill="x", expand=True)
#     internet_entry.bind("<Button-3>", show_context_menu)
#     # payload
#     tk.Label(container, text="payload:").pack(anchor="w")
#     payload_frame = tk.Frame(container)
#     payload_frame.pack(fill="both", pady=5, expand=True)
#     payload_text = tk.Text(payload_frame, height=8)
#     payload_text.pack(side="left", fill="both", expand=True)
#     payload_text.bind("<Button-3>", show_context_menu)
#     payload_scroll = tk.Scrollbar(payload_frame, command=payload_text.yview)
#     payload_scroll.pack(side="right", fill="y")
#     payload_text.config(yscrollcommand=payload_scroll.set)
#     # headers
#     tk.Label(container, text="headers:").pack(anchor="w")
#     headers_frame = tk.Frame(container)
#     headers_frame.pack(fill="both", pady=5, expand=True)
#     headers_text = tk.Text(headers_frame, height=8)
#     headers_text.pack(side="left", fill="both", expand=True)
#     headers_text.bind("<Button-3>", show_context_menu)
#     headers_scroll = tk.Scrollbar(headers_frame, command=headers_text.yview)
#     headers_scroll.pack(side="right", fill="y")
#     headers_text.config(yscrollcommand=headers_scroll.set)
#     headers_text.insert(tk.END, """{
#     "Content-Type": "application/x-www-form-urlencoded",
#     "Connection": "keep-alive",
#     "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3"
# }""")

def get_current_connected_ssid():
    try:
        # For Linux, we can use `nmcli` to get the current Wi-Fi SSID
        wifi_output = subprocess.check_output(
            ["nmcli", "-t", "-f", "active,ssid", "dev", "wifi"],
            text=True
        ).splitlines()
        
        for line in wifi_output:
            if line.startswith("yes:"):
                return line.split(":")[1]  # SSID of the connected Wi-Fi network
        
        # If no Wi-Fi is connected, return Ethernet as the default
        return "Ethernet"
    
    except subprocess.CalledProcessError:
        # Handle the case where `nmcli` fails
        return None

# Define the add_new_profile function with the adjusted SSID retrieval for Debian
def add_new_profile():
    def show_context_menu(event):
        context_menu = tk.Menu(root, tearoff=0)
        context_menu.add_command(label="Cut", command=lambda: event.widget.event_generate("<<Cut>>"))
        context_menu.add_command(label="Copy", command=lambda: event.widget.event_generate("<<Copy>>"))
        context_menu.add_command(label="Paste", command=lambda: event.widget.event_generate("<<Paste>>"))
        context_menu.tk_popup(event.x_root, event.y_root)

    def toggle_ethernet():
        if use_ethernet_var.get():
            ssid_combo.config(state="disabled")
        else:
            ssid_combo.config(state="normal")

    def refresh_wifi_list():
        ssid_list = scan_wifi_ssids()
        ssid_combo["values"] = ssid_list
        if ssid_list and not use_ethernet_var.get():
            ssid_var.set(ssid_list[0])

    def error_message(message):
        if message:
            error_label.config(text=message, bg="red")
            if not error_label.winfo_ismapped():
                error_label.pack(fill="x", pady=(5, 5))
                add_window.update_idletasks()
                add_window.geometry(f"{add_window.winfo_width()}x{add_window.winfo_height() + error_label.winfo_reqheight()+10}")
        else:
            if error_label.winfo_ismapped():
                add_window.geometry(f"{add_window.winfo_width()}x{add_window.winfo_height() - error_label.winfo_reqheight()+10}")
                error_label.pack_forget()

    def save_profile():
        raw_payload = payload_text.get("1.0", tk.END).rstrip("\n").strip(" ,")
        raw_headers = headers_text.get("1.0", tk.END).rstrip("\n").strip(" ,")
        # Validate inputs
        name = name_var.get().strip()
        ssid = ssid_var.get().strip()
        url = url_var.get().strip()
        internet_check_url = internet_check_url_var.get().strip()
        check_every_second = check_every_second_var.get().strip()
        dialog_width = dialog_width_var.get().strip()
        dialog_height = dialog_height_var.get().strip()

        if not name:
            error_message("Name cannot be empty.")
            return
        if any(profile['name'].strip().lower() == name.lower() for profile in profiles):
            error_message("Profile with this name already exists.")
            return
        if not ssid:
            error_message("SSID cannot be empty.")
            return
        if not url:
            error_message("Request URL cannot be empty.")
            return
        # Check if URL is valid
        parsed_url = urlparse(url)
        if not all([parsed_url.scheme, parsed_url.netloc]):
            error_message("Invalid URL.")
            return
        if not raw_payload.strip():
            error_message("Payload cannot be empty.")
            return
        if not internet_check_url:
            error_message("internet_check_url_var cannot be empty.")
            return
        if not check_every_second:
            error_message("check_every_second cannot be empty.")
            return
        if not dialog_width:
            error_message("dialog_width cannot be empty.")
            return
        if not dialog_height:
            error_message("dialog_height cannot be empty.")
            return

        try:
            parsed_headers = json.loads(raw_headers)
        except json.JSONDecodeError:
            error_message("Headers must be valid JSON.")
            return

        if len(raw_payload.splitlines()) == 1:
            parsed_payload = raw_payload
        else:
            try:
                parsed_payload = json.loads(raw_payload)
            except json.JSONDecodeError:
                error_message("Payload must be valid JSON.")
                return

        # Hide error message if any
        error_message("")
        new_profile = {
            "name": name,
            "url": url,
            "internet_check_url": internet_check_url,
            "payload": parsed_payload,
            "headers": parsed_headers,
            "check_every_second": int(check_every_second),
            "dialog_geometry": {"width": int(dialog_width), "height": int(dialog_height)}
        }
        if not use_ethernet_var.get():
            new_profile["ssid"] = ssid
        profiles.append(new_profile)
        config["profiles"] = profiles
        # try:
        #     with open("config.json", "w") as f:
        #         json.dump(config, f, indent=2)
        #     listbox.insert(tk.END, name)
        #     add_window.destroy()
        # except Exception as e:
        #     error_message(f"Failed to save profile: {e}")

    def cancel():
        add_window.destroy()
    
    add_window = tk.Toplevel(root)
    add_window.title("Add New Profile")
    container = tk.Frame(add_window, padx=10, pady=5)
    container.pack(fill="both", expand=True)
    wifi_ssids = scan_wifi_ssids()
    connected_ssid = get_current_connected_ssid()
    if not connected_ssid and wifi_ssids:
        connected_ssid = wifi_ssids[0]
    if not connected_ssid:
        connected_ssid = "Enter SSID"

    def generate_unique_name():
        base_name = "New profile"
        existing_names = [profile['name'].strip().lower() for profile in profiles]
        if base_name.lower() not in existing_names:
            return base_name
        i = 2
        while f"{base_name} {i}".lower() in existing_names:
            i += 1
        return f"{base_name} {i}"
    
    name_var = tk.StringVar(value=generate_unique_name())
    ssid_var = tk.StringVar(value=connected_ssid)
    url_var = tk.StringVar()
    internet_check_url_var = tk.StringVar(value="8.8.8.8")
    check_every_second_var = tk.StringVar(value="600")
    dialog_width_var = tk.StringVar(value="1024")
    dialog_height_var = tk.StringVar(value="500")
    use_ethernet_var = tk.BooleanVar(value=False)
    # Name
    name_frame = tk.Frame(container)
    name_frame.pack(fill="x", pady=5)
    tk.Label(name_frame, text="Name:").pack(side="left")
    name_entry = tk.Entry(name_frame, textvariable=name_var)
    name_entry.pack(side="left", fill="x", expand=True)
    name_entry.bind("<Button-3>", show_context_menu)
    # SSID row
    ssid_frame = tk.Frame(container)
    ssid_frame.pack(fill="x", pady=5)
    tk.Label(ssid_frame, text="SSID:").pack(side="left")
    ssid_combo = ttk.Combobox(ssid_frame, textvariable=ssid_var, values=wifi_ssids)
    ssid_combo.pack(side="left", fill="x", expand=True)
    ssid_combo.bind("<Button-3>", show_context_menu)
    tk.Button(ssid_frame, text="Refresh", command=refresh_wifi_list).pack(side="left", padx=5)
    ethernet_chk = tk.Checkbutton(ssid_frame, text="Ethernet", variable=use_ethernet_var, command=toggle_ethernet)
    ethernet_chk.pack(side="left", padx=5)
    # URL
    url_frame = tk.Frame(container)
    url_frame.pack(fill="x", pady=5)
    tk.Label(url_frame, text="Request URL:").pack(side="left")
    url_entry = tk.Entry(url_frame, textvariable=url_var)
    url_entry.pack(side="left", fill="x", expand=True)
    url_entry.bind("<Button-3>", show_context_menu)
    # internet_check_url
    internet_frame = tk.Frame(container)
    internet_frame.pack(fill="x", pady=5)
    tk.Label(internet_frame, text="internet_check_url:").pack(side="left")
    internet_entry = tk.Entry(internet_frame, textvariable=internet_check_url_var)
    internet_entry.pack(side="left", fill="x", expand=True)
    internet_entry.bind("<Button-3>", show_context_menu)
    # payload
    tk.Label(container, text="payload:").pack(anchor="w")
    payload_frame = tk.Frame(container)
    payload_frame.pack(fill="both", pady=5, expand=True)
    payload_text = tk.Text(payload_frame, height=8)
    payload_text.pack(side="left", fill="both", expand=True)
    payload_text.bind("<Button-3>", show_context_menu)
    payload_scroll = tk.Scrollbar(payload_frame, command=payload_text.yview)
    payload_scroll.pack(side="right", fill="y")
    payload_text.config(yscrollcommand=payload_scroll.set)
    # headers
    tk.Label(container, text="headers:").pack(anchor="w")
    headers_frame = tk.Frame(container)
    headers_frame.pack(fill="both", pady=5, expand=True)
    headers_text = tk.Text(headers_frame, height=8)
    headers_text.pack(side="left", fill="both", expand=True)
    headers_text.bind("<Button-3>", show_context_menu)
    headers_scroll = tk.Scrollbar(headers_frame, command=headers_text.yview)
    headers_scroll.pack(side="right", fill="y")
    headers_text.config(yscrollcommand=headers_scroll.set)
    headers_text.insert(tk.END, """{
    "Content-Type": "application/x-www-form-urlencoded",
    "Connection": "keep-alive",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3"
}""")

    # check_every_second
    check_frame = tk.Frame(container)
    check_frame.pack(fill="x", pady=5)
    tk.Label(check_frame, text="check_every_second:").pack(side="left")
    check_entry = tk.Entry(check_frame, textvariable=check_every_second_var)
    check_entry.pack(side="left", fill="x", expand=True)
    check_entry.bind("<Button-3>", show_context_menu)
    # dialog_geometry width and height
    dialog_geometry_frame = tk.Frame(container)
    dialog_geometry_frame.pack(fill="x", pady=5)
    tk.Label(dialog_geometry_frame, text="dialog_geometry:").pack(side="left")
    tk.Label(dialog_geometry_frame, text="width:").pack(side="left", padx=(0, 0))
    dialog_width_entry = tk.Entry(dialog_geometry_frame, textvariable=dialog_width_var, width=5)
    dialog_width_entry.pack(side="left")
    dialog_width_entry.bind("<Button-3>", show_context_menu)
    tk.Label(dialog_geometry_frame, text="height:").pack(side="left", padx=(5, 0))
    dialog_height_entry = tk.Entry(dialog_geometry_frame, textvariable=dialog_height_var, width=5)
    dialog_height_entry.pack(side="left")
    dialog_height_entry.bind("<Button-3>", show_context_menu)
    # Buttons
    button_frame = tk.Frame(container)
    button_frame.pack(fill="x", pady=5)
    cancel_button = tk.Button(
        button_frame,
        text="Cancel",
        command=cancel,
        padx=20,
        pady=5,
        fg="white",
        bg="grey",
        activebackground="#606060",
        activeforeground="white",
        relief=tk.RAISED,
        borderwidth=2,
    )
    cancel_button.pack(side=tk.LEFT, fill="x", padx=(0, 2), pady=(10, 0), expand=False)
    save_button = tk.Button(
        button_frame,
        text="Add",
        command=save_profile,
        padx=5,
        pady=5,
        fg="white",
        bg="#08872a",
        activebackground="#076921",
        activeforeground="white",
        relief=tk.RAISED,
        borderwidth=2,
    )
    save_button.pack(side=tk.LEFT, fill="x", padx=(2, 0), pady=(10, 0), expand=True)
    # Error message
    error_label = tk.Label(container, text="", bg="red", fg="white")
    # Make the window resizable
    add_window.columnconfigure(0, weight=1)
    add_window.rowconfigure(0, weight=1)
    container.columnconfigure(0, weight=1)
    container.rowconfigure(0, weight=1)
    # Configure resizing for frames and text widgets
    name_frame.columnconfigure(1, weight=1)
    ssid_frame.columnconfigure(1, weight=1)
    url_frame.columnconfigure(1, weight=1)
    internet_frame.columnconfigure(1, weight=1)
    payload_frame.columnconfigure(0, weight=1)
    headers_frame.columnconfigure(0, weight=1)
    check_frame.columnconfigure(1, weight=1)
    dialog_geometry_frame.columnconfigure(1, weight=1)
    button_frame.columnconfigure(1, weight=1)
    # Calculate and set the minimum height based on the current height of the items
    add_window.update_idletasks()
    min_height = add_window.winfo_height()
    default_width = 400
    add_window.geometry(f"{default_width}x{min_height}")
    add_window.minsize(default_width, min_height)
    # Center the add_window on the root window
    root.update_idletasks()
    x = root.winfo_x() + (root.winfo_width() // 2) - (default_width // 2)
    y = root.winfo_y() + (root.winfo_height() // 2) - (min_height // 2)
    add_window.geometry(f"+{x}+{y}")

def remove_selected_profile():
    selected_index = listbox.curselection()
    if not selected_index:
        return
    selected_index = selected_index[0]
    selected_profile = profiles[selected_index]
    if messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete the profile '{selected_profile['name']}'?"):
        profiles.pop(selected_index)
        config["profiles"] = profiles
        try:
            with open("config.json", "w") as f:
                json.dump(config, f, indent=2)
            listbox.delete(selected_index)
            profile_details.config(state=tk.NORMAL)
            profile_details.delete("1.0", tk.END)
            profile_details.config(state=tk.DISABLED)
            profile_name.config(text="Selected Profile: ")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to remove profile: {e}")


# Add buttons under the listbox and other widgets only if not using --profile
if not args.profile:
    button_frame = tk.Frame(profiles_frame)
    button_frame.pack(side=tk.LEFT, pady=(0,5))

    add_button = tk.Button(
        button_frame,
        text="Add new",
        command=add_new_profile,
        padx=5,
        pady=0,
        fg="white",
        bg="#08872a",
        activebackground="#076921",
        activeforeground="white",
        relief=tk.RAISED,
        borderwidth=2,
    )
    add_button.pack(side=tk.LEFT, padx=(0,5))

    remove_button = tk.Button(
        button_frame,
        text="Remove",
        command=remove_selected_profile,
        padx=5,
        pady=0,
        fg="white",
        bg="grey",
        activebackground="#606060",
        activeforeground="white",
        relief=tk.RAISED,
        borderwidth=2,
    )
    remove_button.pack(side=tk.LEFT, padx=0)

    for profile in profiles:
        listbox.insert(tk.END, profile['name'])

    listbox.bind('<Delete>', lambda event: remove_selected_profile())
    # Create a vertical scrollbar for the listbox
    # scrollbar = tk.Scrollbar(profiles_frame, orient=tk.VERTICAL)
    scrollbar = tk.Scrollbar(listbox_frame, orient=tk.VERTICAL)
    scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    # Link the listbox and scrollbar
    listbox.config(yscrollcommand=scrollbar.set)
    scrollbar.config(command=listbox.yview)
    # Bind the listbox selection event to update and refresh the profile details
    listbox.bind('<<ListboxSelect>>', lambda event: (update_profile_details(event), refresh_profile_details()))
    listbox.bind('<Return>', run_profile)  # Run the selected profile when the Enter key is pressed
    # Create a frame for displaying profile details
    details_frame = tk.Frame(root)
    details_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=10, pady=10)
    # Create a frame for the profile name and the Refresh button
    profile_name_frame = tk.Frame(details_frame)
    profile_name_frame.pack(fill="x", pady=(0, 5))
    # Create the label for the selected profile name
    profile_name = tk.Label(profile_name_frame, text="Selected Profile: ", anchor="w")
    profile_name.pack(side=tk.LEFT)
    # Create a Text widget for displaying profile details with a fixed height and scrollbars
    profile_details = Text(details_frame, wrap=tk.WORD, height=10, state=tk.DISABLED, exportselection=False)
    profile_details.pack(fill="both", expand=True)
    # Create a vertical scrollbar for the profile details Text widget
    profile_scrollbar = Scrollbar(profile_details, command=profile_details.yview)
    profile_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    # Link the profile details Text widget and scrollbar
    profile_details.config(yscrollcommand=profile_scrollbar.set)
    # Commented out: all main window widgets
    # button_frame = tk.Frame(profiles_frame)
    # ...


# Function to exit the application
def on_closing():
    root.destroy()
    sys.exit(0)  # Use sys.exit for better cross-platform compatibility

# Only set protocol and create buttons if not using --profile
if not args.profile:
    root.protocol("WM_DELETE_WINDOW", on_closing)

    # Create the "Refresh" button within the profile name frame
    refresh_button = tk.Button(
        profile_name_frame,
        text="Refresh",
        command=refresh_profile_details,
        padx=5,
        pady=0,
        fg="white",
        bg="grey",
        activebackground="#606060",
        activeforeground="white",
        relief=tk.RAISED,
        borderwidth=2,
    )
    refresh_button.pack(side=tk.RIGHT)

    # Create the "Github" button that redirects to github.com
    github_button = tk.Button(
        profile_name_frame,
        text="Github",
        command=lambda: webbrowser.open(github_link),  # Use webbrowser.open for cross-platform compatibility
        padx=5,
        pady=0,
        fg="white",
        bg="lightskyblue4",
        activebackground="lightsteelblue4",
        activeforeground="white",
        relief=tk.RAISED,
        borderwidth=2,
    )
    github_button.pack(side=tk.RIGHT, padx=(0, 5))

    # Create the "Config" button
    config_button = tk.Button(
        details_frame,
        text="Config",
        command=open_config,
        padx=30,
        pady=10,
        fg="white",
        bg="grey",
        activebackground="#606060",
        activeforeground="white",
        relief=tk.RAISED,
        borderwidth=2,
    )
    config_button.pack(side=tk.LEFT, fill="x", padx=(0, 2), pady=(10, 0), expand=False)

    # Create the "Run" button
    run_button = tk.Button(
        details_frame,
        text="Run",
        command=run_profile,
        padx=10,
        pady=10,
        fg="white",
        bg="#08872a",
        activebackground="#076921",
        activeforeground="white",
        relief=tk.RAISED,
        borderwidth=2,
    )
    run_button.pack(side=tk.LEFT, fill="x", padx=(2, 0), pady=(10, 0), expand=True)
    # Configure weights for horizontal stretching
    details_frame.pack_propagate(False)
    # Start with no profile selected
    selected_profile = None
    # Commented out: root.protocol and button creation
    # root.protocol("WM_DELETE_WINDOW", on_closing)
    # ...


# Select the first profile by default (only if not using --profile)
if not args.profile:
    if profiles:
        selected_profile = profiles[0]
        listbox.select_set(0)  # Highlight the first item in the list
        update_profile_details(None)  # Update the profile details
    root.mainloop()
# else: root.mainloop() is handled in __main__ block


# Access the selected profile's data after the window closes or if --profile is used
if selected_profile:
    payload = selected_profile.get('payload')
    url = selected_profile.get('url', "")
    internet_check_url = selected_profile.get('internet_check_url', "")
    ssid = selected_profile.get('ssid', "")
    check_every_second = selected_profile.get('check_every_second', "")
    dialog_geometry = selected_profile.get('dialog_geometry', "")
    headers = selected_profile.get('headers', "")
    if ssid:
        expected_ssid = ssid
        expected_ssid_lower = expected_ssid.lower()
    else:
        ssid = "Ethernet"
        expected_ssid = ssid
        expected_ssid_lower = ssid.lower()

# # Function to send the request
# def send_request():
#     session = requests.Session()
#     requests.packages.urllib3.util.ssl_.DEFAULT_CIPHERS += 'HIGH:!DH:!aNULL'
#     response = session.post(url, json.dumps(payload), headers=headers, allow_redirects=True, verify=False, timeout=10)
#     response.raise_for_status()
#     return response

# Function to send the request via login.py
def send_request():
    global successful_logins_count, total_login_failures
    
    try:
        # Run login.py and capture output
        result = subprocess.run([sys.executable, "login.py"], capture_output=True, text=True)
        output = result.stdout
        if "Login successful." in output:
            successful_logins_count += 1
            update_successful_logins_count()  # Ensure label is updated immediately
            print(output)
            return output
        elif "Login failed." in output:
            total_login_failures += 1
            add_to_log(f"Request failed: Login failed {total_login_failures}.", "red")
            print(output)
            return None
        # If output is empty or does not contain either string, do nothing (no log, no print)
        return None
    except FileNotFoundError as e:
        add_to_log(f"Request failed: {e}", "red")
        print(f"login.py could not be found or executed: {e}. Continuing execution...")
        sys.exit(1)
    except Exception as e:
        add_to_log(f"Unexpected error in send_request: {e}", "red")
        print(f"Unexpected error in send_request: {e}. Continuing execution...")
        return None

# # Function to check if internet is available
# def is_internet_available(internet_check_url="10.122.16.1"):
#     try:
#         if platform.system() == "Windows":
#             # Windows-specific ping command
#             subprocess.run(
#                 ['ping', internet_check_url, '-n', '3', '-l', '32', '-w', '20'],  # -w is in milliseconds on Windows
#                 check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, creationflags=subprocess.CREATE_NO_WINDOW
#             )
#         else:
#             # Linux-specific ping command
#             subprocess.run(
#                 ['ping', '-c', '3', '-W', '2', internet_check_url],  # -c and -W for count and timeout (in seconds)
#                 check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE
#             )
#         return True
#     except subprocess.CalledProcessError:
#         return False


def is_internet_available(internet_check_url="10.122.16.1"):
    try:
        if platform.system() == "Linux":
            # Debian 12 / Linux compatible ping
            subprocess.run(
                ["ping", "-c", "1", "-W", "2", internet_check_url],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=True
            )
            return True
        else:
            # Optional: fallback for Windows/macOS
            subprocess.run(
                ["ping", internet_check_url, "-n", "1"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=True
            )
            return True
    except subprocess.CalledProcessError:
        return False

# Function to get the currently connected SSID using system commands
def get_connected_network():
    try:
        if platform.system() == "Windows":
            # Windows specific code
            startupinfo = subprocess.STARTUPINFO()
            startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            
            # Check if connected to Ethernet
            ethernet_output = subprocess.check_output(["netsh", "interface", "show", "interface"], startupinfo=startupinfo).decode("utf-8")
            ethernet_lines = ethernet_output.split("\n")
            for line in ethernet_lines:
                if "Connected" in line and "Ethernet" in line:
                    return "Ethernet"
            
            # Check Wi-Fi SSID
            wifi_output = subprocess.check_output(["netsh", "wlan", "show", "interfaces"], startupinfo=startupinfo).decode("utf-8")
            wifi_lines = wifi_output.split("\n")
            wifi_ssid = None
            for line in wifi_lines:
                if "SSID" in line:
                    wifi_ssid = line.strip().split(": ")[1]
                    break
            return wifi_ssid if wifi_ssid else False
        
        elif platform.system() == "Linux":
            # Linux specific code
            wifi_output = subprocess.check_output(["nmcli", "-t", "-f", "active,ssid", "dev", "wifi"]).decode("utf-8").splitlines()
            for line in wifi_output:
                if line.startswith("yes:"):
                    return line.split(":")[1]  # SSID of the connected Wi-Fi network
            return "Ethernet" if subprocess.call(["nmcli", "-t", "-f", "device,state", "dev"]) == 0 else False
    except subprocess.CalledProcessError:
        return False

def is_connected_to_wifi():
    try:
        if platform.system() == "Windows":
            startupinfo = subprocess.STARTUPINFO()
            startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            wifi_output = subprocess.check_output(["netsh", "wlan", "show", "interfaces"], startupinfo=startupinfo).decode("utf-8")
            wifi_lines = wifi_output.split("\n")
            for line in wifi_lines:
                if "SSID" in line:
                    return True
            return False
        elif platform.system() == "Linux":
            wifi_output = subprocess.check_output(["nmcli", "-t", "-f", "active", "dev", "wifi"]).decode("utf-8").splitlines()
            return any(line.startswith("yes") for line in wifi_output)
    except subprocess.CalledProcessError:
        return False
    
# Function to exit the application
def exit_application(icon, item):
    try:
        icon.stop()
    except Exception:
        pass
    try:
        global root
        if root:
            root.quit()
            root.destroy()
    except Exception:
        pass
    sys.exit(0)

# Queue to store log messages

log_messages = deque(maxlen=15)
log_dialog = None
log_text = None
log_dialog_open = False
successful_logins_label = None
# Add a global variable to keep track of successful logins count
successful_logins_count = 0
# Add a global variable to keep track of total login failures
total_login_failures = 0
# Get the dialog geometry from the config file
width = dialog_geometry["width"]
height = dialog_geometry["height"]
x = 0
y = 0

def center_window(window, width, height):
    screen_width = window.winfo_screenwidth()
    screen_height = window.winfo_screenheight()
    x = (screen_width - width) // 2
    y = (screen_height - height) // 2
    window.geometry(f"{width}x{height}+{x}+{y}")

# Function to update the window's position and size variables
def update_window_geometry(event):
    global x, y, width, height
    x, y = event.x, event.y
    width, height = event.width, event.height

# Function to show the log dialog with the currently selected profile name
def show_log_dialog():
    global log_dialog, log_text, log_dialog_open, successful_logins_label

    if log_dialog_open and log_dialog:
        log_dialog.deiconify()
        log_dialog.lift()
        log_dialog.focus_force()
        return

    log_dialog_open = True

    if log_dialog is None:
        # Create Toplevel window (not root)
        log_dialog = tk.Toplevel()
        log_dialog.title(f"Log Messages ({selected_profile['name']})")
        log_dialog.minsize(850, 300)
        log_dialog.protocol("WM_DELETE_WINDOW", hide_log_dialog)
        log_dialog.bind("<Configure>", update_window_geometry)

        # Ensure proper centering
        log_dialog.update_idletasks()
        center_window(log_dialog, 850, 300)

        # Frame and Text widget
        log_frame = tk.Frame(log_dialog)
        log_frame.pack(fill=tk.BOTH, expand=True)

        log_text = tk.Text(log_frame, wrap=tk.WORD)
        log_text.pack(fill=tk.BOTH, expand=True)

        # Define styling tags
        log_text.tag_configure("green", foreground="green")
        log_text.tag_configure("red", foreground="red")
        # log_text.tag_configure("bold_green", foreground="green", font=("Courier New", 10, "bold"))
        # log_text.tag_configure("bold_red", foreground="red", font=("Courier New", 10, "bold"))
        log_text.tag_configure("bold_green", foreground="green")
        log_text.tag_configure("bold_red", foreground="red")

        # Label for login count
        successful_logins_label = tk.Label(
            log_dialog,
            text=f"Successful Logins: {successful_logins_count}",
            anchor="w",
            padx=5
        )
        successful_logins_label.place(x=0, rely=1.0, anchor=tk.SW, bordermode=tk.OUTSIDE)

        center_window(log_dialog, width, height)

    else:
        log_dialog.title(f"Log Messages ({selected_profile['name']})")
        log_dialog.deiconify()

    update_log()
    log_dialog.lift()
    log_dialog.focus_force()


# Function to hide the log dialog
def hide_log_dialog():
    global log_dialog, log_text, log_dialog_open, successful_logins_label
    log_dialog_open = False
    if log_dialog:
        log_dialog.withdraw()
        log_dialog = None
        log_text = None
        successful_logins_label = None

# Function to get the last log messages
def get_last_log_messages():
    global log_messages
    return list(log_messages)


# Function to add a message to the log
def add_to_log(message, style=None):
    global log_messages, successful_logins_count
    now = datetime.now()
    timestamp = now.strftime("%Y-%m-%d %H:%M:%S")
    log_messages.append((f"({timestamp}) {message}", style))
    # Thread-safe GUI update
    if log_dialog and log_dialog.winfo_exists():
        log_dialog.after(0, update_log)

# Function to update the log
def update_log():
    if log_text:
        log_text.delete(1.0, tk.END)
        for message, style in get_last_log_messages():
            if style:
                log_text.insert(tk.END, message + "\n", style)
            else:
                log_text.insert(tk.END, message + "\n")
        update_successful_logins_count()  # Update the successful logins count

# Function to update the successful logins count label
def update_successful_logins_count():
    if log_dialog and log_dialog.winfo_exists():
        if successful_logins_label:
            log_dialog.after(0, lambda: successful_logins_label.config(text=f"Successful Logins: {successful_logins_count}"))


# Function to add a message to the log file (txt)
def save_to_file(message):
    # Get the current date and time
    now = datetime.now()
    timestamp = now.strftime("%Y-%m-%d %H:%M:%S")
    # Format the message with the timestamp
    formatted_message = f"({timestamp}) {message}\n"
    # Open the file in append mode and write the formatted message with utf-8 encoding
    with open("log.txt", "a", encoding="utf-8") as f:
        f.write(formatted_message)

# Handler for tray menu to run login immediately
def tray_run_login(icon, item):
    send_request()

# Create the system tray icon
def create_system_tray_icon():
    image = Image.open(ICON_PATH)
    menu = pystray.Menu(
        pystray.MenuItem('Run Login', tray_run_login),
        pystray.MenuItem('Show Log', show_log_dialog, default=True),
        pystray.MenuItem('Exit', exit_application)
    )
    icon = pystray.Icon("my_icon", image, "HotspotAutoLogin", menu)
    icon.run()

# Function to check network status
running = True
errorcount = 0
request_success = False
request_errorcount = 0
sleepcount = check_every_second
connected_ssid_lower = None
def check_network_status():
    global running, errorcount, sleepcount, connected_ssid_lower, ssid, response
    global request_success, request_errorcount, successful_logins_count
    while running:
        connected_ssid = get_connected_network()

        if not connected_ssid or "error" in connected_ssid.lower():
            sleepcount = 60
            errorcount += 1
            message = f"{connected_ssid}\nFailed to get SSID. Retrying in {sleepcount} seconds... (Total errors: {errorcount})"
            add_to_log(message, "bold_red")
            time.sleep(sleepcount)
            continue

        connected_ssid_lower = connected_ssid.lower()

        if connected_ssid_lower == expected_ssid.lower():
            if is_internet_available():
                sleepcount = check_every_second
                request_success = False
                request_errorcount = 0
                errorcount = 0
                message = f"Connected to {connected_ssid} and internet is available. Checking again in {sleepcount} seconds..."
                add_to_log(message, "bold_green")
            elif request_success and request_errorcount < 3:
                sleepcount = 60
                request_errorcount += 1
                message = f"Request succeeded but no internet. Retrying in {sleepcount} seconds... ({request_errorcount}/3) (Total errors: {errorcount})"
                add_to_log(message, "red")
                save_to_file(message)
            else:
                sleepcount = 5
                message = f"Connected to {connected_ssid}, but no internet. Sending login request in {sleepcount} seconds... (Total errors: {errorcount})"
                add_to_log(message)
                save_to_file(message)
                time.sleep(sleepcount)
                try:
                    response = send_request()
                    # if response and response.ok:
                    if response:
                        sleepcount = 15
                        request_success = True
                        request_errorcount = 0
                        errorcount = 0
                        message = f"Login successful. Checking internet in {sleepcount} seconds..."
                        add_to_log(message, "green")
                        save_to_file(message)
                    else:
                        message = f"Login request returned no response or failed. Retrying soon... (Total errors: {errorcount})"
                        add_to_log(message, "red")
                        save_to_file(message)
                except Exception as e:
                    errorcount += 1
                    sleepcount = 3
                    request_success = False
                    message = f"Request error: {e}. Retrying... (Total errors: {errorcount})"
                    add_to_log(message, "red")
                    save_to_file(message)

                    try:
                        reconnect_to_network_linux(expected_ssid)
                    except Exception as e:
                        errorcount += 1
                        message = f"Failed to reconnect: {e} (Total errors: {errorcount})"
                        add_to_log(message, "red")
                        save_to_file(message)
        else:
            try:
                reconnect_to_network_linux(expected_ssid)
                message = f"Trying to connect to {expected_ssid}..."
                add_to_log(message)
                sleepcount = 10
            except Exception as e:
                errorcount += 1
                sleepcount = 30
                message = f"Connection error: {e}. Retrying in {sleepcount} seconds... (Total errors: {errorcount})"
                add_to_log(message, "red")
                save_to_file(message)

        time.sleep(sleepcount)

    # Removed error count exit logic; loop will continue regardless of error count


def reconnect_to_network_linux(target_ssid):
    add_to_log(f"Attempting to connect to SSID: {target_ssid}", "red")
    try:
        result = subprocess.run(["nmcli", "dev", "wifi", "connect", target_ssid],
                                capture_output=True, text=True)
        if result.returncode != 0:
            raise RuntimeError(result.stderr.strip())
        add_to_log(f"Connected to {target_ssid}", "green")
        time.sleep(5)
    except Exception as e:
        raise RuntimeError(f"nmcli connection failed: {e}")


# if __name__ == '__main__':
#     # Create a thread for the system tray icon
#     tray_thread = threading.Thread(target=create_system_tray_icon)
#     tray_thread.start()
#     # Open Log Messages at startup
#     open_log_messages_startup = threading.Thread(target=show_log_dialog)
#     open_log_messages_startup.start()
#     # Start the network status checking in the main thread
#     check_network_status()
#     # Wait for all threads to finish
#     tray_thread.join()

if __name__ == '__main__':
    tray_thread = threading.Thread(target=create_system_tray_icon, daemon=True)
    tray_thread.start()

    if args.profile:
        # If --profile is given, skip main window and go straight to log window and network thread
        # Commented out: root.mainloop() for profile selection
        # root.mainloop()
        # Reinitialize Tkinter root for Toplevel windows
        root = tk.Tk()
        root.withdraw()
        root.after(0, show_log_dialog)
        network_thread = threading.Thread(target=check_network_status, daemon=True)
        network_thread.start()
        root.mainloop()
    else:
        # Start the GUI and wait until user selects a profile and exits
        root.mainloop()
        # After user exits the GUI
        if selected_profile:
            # Reinitialize Tkinter root for Toplevel windows
            root = tk.Tk()
            root.withdraw()
            root.after(0, show_log_dialog)
            network_thread = threading.Thread(target=check_network_status, daemon=True)
            network_thread.start()
            root.mainloop()


