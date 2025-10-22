import json
import os
import sys
import requests
import time
import subprocess
import platform
import pystray
import threading
import tkinter as tk
from tkinter import Text, Scrollbar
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

# Program Information
program_name = "HotspotAutoLogin"
version = "v1.83"
github_link = "https://github.com/denizsafak/HotspotAutoLogin"

ICON_PATH = os.path.expanduser("/home/rl/.github/HotspotAutoLogin/main/icon.png")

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
        # Insert profile details with all variables except "name"
        profile_details.tag_configure("bold", font=("Courier New", 10, "bold"), foreground="#08872a")
        for key, value in selected_profile.items():
            if key != 'name':  # Skip displaying the "name" variable
                profile_details.insert(tk.END, f"{key}: ", "bold")
                profile_details.insert(tk.END, f"{value}\n")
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
    with open("config.json", "r") as f:
        config = json.load(f)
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

# Load configuration from file
with open("config.json", "r") as f:
    config = json.load(f)

# Get the list of profiles
profiles = config.get("profiles", [])
# Create the main window
root = tk.Tk()
root.title(f"Profile Selection - {program_name} {version}")

# Set a maximum size for the window
width = 850
height = 300
root.minsize(width, height)  # Adjust the values as needed
center_window(root, width, height)
# Create a frame for listing profiles
profiles_frame = tk.Frame(root)
profiles_frame.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)
# Create a listbox to display available profiles
listbox = tk.Listbox(profiles_frame, selectmode=tk.SINGLE)
listbox.pack(side=tk.LEFT, fill=tk.Y)

for profile in profiles:
    listbox.insert(tk.END, profile['name'])

# Create a vertical scrollbar for the listbox
scrollbar = tk.Scrollbar(profiles_frame, orient=tk.VERTICAL)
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

# Function to exit the application
def on_closing():
    root.destroy()
    sys.exit(0)  # Use sys.exit for better cross-platform compatibility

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

# Select the first profile by default
if profiles:
    selected_profile = profiles[0]
    listbox.select_set(0)  # Highlight the first item in the list
    update_profile_details(None)  # Update the profile details

root.mainloop()

# Access the selected profile's data after the window closes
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
        expected_ssid_lower = expected_ssid.lower()

## Function to send the request
# def send_request():
#     subprocess.run(['python3', 'login.py'], check=True)

#     session = requests.Session()
#     requests.packages.urllib3.util.ssl_.DEFAULT_CIPHERS += 'HIGH:!DH:!aNULL'
#     response = session.post(url, json.dumps(payload), headers=headers, allow_redirects=True, verify=False, timeout=10)
#     response.raise_for_status()
#     return response

# Function to send the request
def send_request():
    try:
        subprocess.run(['python3', 'login.py'], check=True)
    except subprocess.CalledProcessError as e:
        print(f"login.py failed with exit code {e.returncode}. Continuing execution...")
    except FileNotFoundError as e:
        print(f"login.py could not be found or executed: {e}. Continuing execution...")

    session = requests.Session()
    requests.packages.urllib3.util.ssl_.DEFAULT_CIPHERS += 'HIGH:!DH:!aNULL'
    try:
        response = session.post(url, json.dumps(payload), headers=headers, allow_redirects=True, verify=False, timeout=10)
        response.raise_for_status()
        print("Response received successfully:", response.json())
        return response
    except requests.exceptions.RequestException as e:
        print(f"Request failed: {e}")
        return None

# Function to check if internet is available
def is_internet_available(internet_check_url="10.122.16.1"):
    try:
        if platform.system() == "Windows":
            # Windows-specific ping command
            subprocess.run(
                ['ping', internet_check_url, '-n', '3', '-l', '32', '-w', '20'],  # -w is in milliseconds on Windows
                check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, creationflags=subprocess.CREATE_NO_WINDOW
            )
        else:
            # Linux-specific ping command
            subprocess.run(
                ['ping', '-c', '3', '-W', '2', internet_check_url],  # -c and -W for count and timeout (in seconds)
                check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE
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
    icon.stop()
    os._exit(0)

# Queue to store log messages
log_messages = deque(maxlen=15)
log_dialog = None
log_text = None
log_dialog_open = False
successful_logins_count = 0
successful_logins_label = None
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
        log_dialog.minsize(200, 120)

        log_dialog.update_idletasks()  # ⚠️ Needed for centering
        center_window(log_dialog, 600, 300)

        # Frame to contain text widget
        log_frame = tk.Frame(log_dialog)
        log_frame.pack(fill=tk.BOTH, expand=True)

        # Text widget for logs
        log_text = tk.Text(log_frame, wrap=tk.WORD)
        log_text.pack(fill=tk.BOTH, expand=True)

        # Label for successful logins
        successful_logins_label = tk.Label(
            log_dialog,
            text=f"Successful Logins: {successful_logins_count}",
            anchor="w",
            padx=5
        )
        successful_logins_label.place(x=0, rely=1.0, anchor=tk.SW, bordermode=tk.OUTSIDE)

        log_dialog.protocol("WM_DELETE_WINDOW", hide_log_dialog)
        log_dialog.bind("<Configure>", update_window_geometry)

        center_window(log_dialog, width, height)

    else:
        log_dialog.title(f"Log Messages ({selected_profile['name']})")
        log_dialog.deiconify()

    update_log()
    log_dialog.lift()
    log_dialog.focus_force()


# Function to hide the log dialog
def hide_log_dialog():
    global log_dialog, log_text, log_dialog_open
    log_dialog_open = False
    if log_dialog:
        log_dialog.withdraw()
        log_dialog = None
        log_text = None

# Function to get the last log messages
def get_last_log_messages():
    global log_messages
    return list(log_messages)

# Function to add a message to the log
def add_to_log(message):
    global log_messages, successful_logins_count
    now = datetime.now()
    timestamp = now.strftime("%Y-%m-%d %H:%M:%S")
    log_messages.append(f"({timestamp}) {message}")

    # Safe GUI update from background threads
    if log_dialog and log_dialog.winfo_exists():
        log_dialog.after(0, update_log)


# Function to update the log
def update_log():
    if log_text:
        log_text.delete(1.0, tk.END)
        for message in get_last_log_messages():
            log_text.insert(tk.END, message + "\n")
        update_successful_logins_count()  # Update the successful logins count

# Function to update the successful logins count label
def update_successful_logins_count():
    if log_dialog:
        if successful_logins_label:
            successful_logins_label.config(text=f"Successful Logins: {successful_logins_count}")

# Function to add a message to the log file (txt)
def save_to_file(message):
    # Get the current date and time
    now = datetime.now()
    timestamp = now.strftime("%Y-%m-%d %H:%M:%S")
    # Format the message with the timestamp
    formatted_message = f"({timestamp}) {message}\n"
    # Open the file in append mode and write the formatted message
    with open("log.txt", "a") as f:
        f.write(formatted_message)

# Create the system tray icon
def create_system_tray_icon():
    image = Image.open(ICON_PATH)
    menu = pystray.Menu(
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
    global running, errorcount, sleepcount, connected_ssid_lower, ssid, response, request_success, request_errorcount, successful_logins_count
    # while running and errorcount < 10:
    errorcount = 0  # Use for tracking errors, but no upper limit
    while running:
        connected_ssid = get_connected_network()
        if connected_ssid:
            connected_ssid_lower = connected_ssid.lower()
        
        if connected_ssid and (connected_ssid_lower == expected_ssid_lower):
            if is_connected_to_wifi() and connected_ssid == "Ethernet" and expected_ssid == "Ethernet":
                message = "Connected to both Wi-Fi and Ethernet. Disconnecting from Wi-Fi and continuing with Ethernet..."
                add_to_log(message)
                subprocess.run(['nmcli', 'radio', 'wifi', 'off'], capture_output=True)
                time.sleep(5)

            if is_internet_available():
                sleepcount = check_every_second
                request_success = False
                request_errorcount = 0
                message = f"Connected to {connected_ssid} and internet connection is available. Checking again in {sleepcount} seconds..."
                errorcount = 0
                add_to_log(message)
            elif request_success and request_errorcount < 3:
                sleepcount = 60
                request_errorcount += 1
                message = f"Request was successful, but still no internet connection. Checking VPN and retrying in {sleepcount} seconds... (Attempt {request_errorcount}/3)"
                add_to_log(message)
                save_to_file(message)
            else:
                sleepcount = 5
                message = f"Connected to {connected_ssid} but internet is down. Retrying in {sleepcount} seconds..."
                add_to_log(message)
                save_to_file(message)
                time.sleep(sleepcount)

                # try:
                #     response = send_request()
                #     if response.ok:
                #         errorcount = 0
                #         sleepcount = 15
                #         request_success = True
                #         request_errorcount = 0
                #         successful_logins_count += 1
                #         message = f"Request successful. Rechecking internet connection in {sleepcount} seconds..."
                #         add_to_log(message)
                #         save_to_file(message)
                # except requests.exceptions.RequestException as e:
                #     errorcount += 1
                #     sleepcount = 3
                #     request_success = False
                #     message = f"Request failed: {e}. Reconnecting to the network... (Errors: {errorcount}/10)"
                #     add_to_log(message)
                #     save_to_file(message)
                #     time.sleep(sleepcount)

                try:
                    response = send_request()
                    if response is not None and response.ok:  # Check if response is not None
                        errorcount = 0
                        sleepcount = 15
                        request_success = True
                        request_errorcount = 0
                        successful_logins_count += 1
                        message = f"Request successful. Rechecking internet connection in {sleepcount} seconds..."
                        add_to_log(message)
                        save_to_file(message)
                    else:
                        # Handle case when response is None or response.ok is False
                        errorcount += 1
                        sleepcount = 3
                        request_success = False
                        message = f"Request failed or no response. Reconnecting to the network... (Errors: {errorcount}/10)"
                        add_to_log(message)
                        save_to_file(message)
                        time.sleep(sleepcount)
                except Exception as e:  # Catch other unexpected exceptions
                    errorcount += 1
                    message = f"An unexpected error occurred: {e}. Retrying... (Errors: {errorcount}/10)"
                    add_to_log(message)
                    save_to_file(message)
                    time.sleep(3)

                    if connected_ssid == "Ethernet":
                        try:
                            add_to_log("Releasing and renewing Ethernet connection...")
                            subprocess.run(['nmcli', 'device', 'disconnect', 'ethernet'], capture_output=True)
                            time.sleep(5)
                            subprocess.run(['nmcli', 'device', 'connect', 'ethernet'], capture_output=True)
                            add_to_log("Reconnected to Ethernet. Retrying...")
                            time.sleep(5)
                        except Exception as e:
                            errorcount += 1
                            message = f"Failed to reconnect to Ethernet: {e} (Errors: {errorcount}/10)"
                            add_to_log(message)
                            save_to_file(message)
                    else:
                        try:
                            add_to_log(f"Reconnecting to {ssid} Wi-Fi network...")
                            subprocess.run(['nmcli', 'radio', 'wifi', 'off'], capture_output=True)
                            time.sleep(5)
                            subprocess.run(['nmcli', 'radio', 'wifi', 'on'], capture_output=True)
                            subprocess.run(['nmcli', 'device', 'wifi', 'connect', ssid], capture_output=True)
                            message = f"Connected to {ssid}. Retrying..."
                            add_to_log(message)
                            time.sleep(8)
                        except Exception as e:
                            errorcount += 1
                            message = f"Failed to reconnect to {ssid}: {e} (Errors: {errorcount}/10)"
                            add_to_log(message)
                            save_to_file(message)
                    continue
        else:
            wifi_output = subprocess.run(["nmcli", "radio", "wifi"], capture_output=True, text=True).stdout.strip()
            wifi_enabled = wifi_output.lower() == "enabled"
            
            if connected_ssid == "Ethernet":
                sleepcount = 30
                message = f"If you want to connect to {expected_ssid}, please unplug Ethernet. Checking again in {sleepcount} seconds..."
                add_to_log(message)
                errorcount = 0
            elif expected_ssid == "Ethernet":
                sleepcount = 30
                message = f"Ethernet cable not plugged in. Please connect it. Checking again in {sleepcount} seconds..."
                add_to_log(message)
                errorcount = 0
            elif wifi_enabled:
                sleepcount = 10
                message = f"Attempting to connect to {expected_ssid}..."
                add_to_log(message)
                
                try:
                    result = subprocess.run(['nmcli', 'device', 'wifi', 'connect', expected_ssid], capture_output=True, text=True)
                    if result.returncode != 0:
                        sleepcount = 20
                        message = f"Failed to find Wi-Fi network {expected_ssid}. Checking Wi-Fi settings in {sleepcount} seconds..."
                        add_to_log(message)
                    else:
                        message = f"Connected to {expected_ssid}. Retrying in {sleepcount} seconds..."
                        add_to_log(message)
                except (subprocess.CalledProcessError, ValueError) as e:
                    errorcount += 1
                    sleepcount = 15
                    message = f"Failed to connect to {expected_ssid}: {e}. Retrying in {sleepcount} seconds... (Errors:{errorcount}/10)"
                    add_to_log(message)
                    save_to_file(message)
            else:
                sleepcount = 30
                errorcount += 1
                message = f"Wi-Fi disabled and Ethernet not connected. Please enable Wi-Fi or connect Ethernet. Retrying in {sleepcount} seconds... (Errors: {errorcount}/10)"
                add_to_log(message)
                save_to_file(message)
            
        time.sleep(sleepcount)

    add_to_log("Maximum error count reached. Exiting in 5 seconds...")
    save_to_file("Maximum error count reached. Exiting in 5 seconds...")
    time.sleep(5)
    running = False
    os._exit(0)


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
    # Start tray icon in a background thread
    tray_thread = threading.Thread(target=create_system_tray_icon, daemon=True)
    tray_thread.start()

    # Start the GUI and wait until user selects a profile and exits
    root.mainloop()

    # After user exits the GUI
    if selected_profile:
        # Reinitialize Tkinter root for Toplevel windows
        root = tk.Tk()
        root.withdraw()

        # Show log dialog safely via mainloop
        root.after(0, show_log_dialog)

        # Start network check thread
        network_thread = threading.Thread(target=check_network_status, daemon=True)
        network_thread.start()

        # Start the new event loop for log window
        root.mainloop()


