import os
import subprocess
import shutil
import time
from extra_setup import systemd_files, zsh_setup

home_dir = os.path.expanduser("~") # to make it easy for myself
config_dir = os.path.join(home_dir, ".config") # the destination of config files
setup_dir = os.path.join(home_dir, "answer") # cloned directory
directories = ["waybar", "mako", "kitty", "fastfetch", "nwg-look", "hypr", "wofi", "images", "ansscripts"]
systemd_services_files = os.listdir(os.path.join(setup_dir, "systemd"))

# packages to add using pacman
packages = ["mesa", "lib32-mesa", "vulkan-icd-loader", "lib32-vulkan-icd-loader", "linux-headers", "hyprland", "wayland", "tk", "kate", "imagemagick", "base-devel", "yt-dlp", "wl-clip-persist", "zip", "unzip", "polkit", "tar", "xdg-user-dirs", "xdg-user-dirs-gtk", "fzf", "tmux", "upower", "htop", "btop", "seahorse", "audacious", "cava", "xdg-desktop-portal", "zed", "xdg-desktop-portal-hyprland", "xdg-desktop-portal-gtk", "gvfs", "wl-clipboard", "cliphist", "kitty", "wofi", "waybar", "thunar", "awww", "nwg-look", "power-profiles-daemon", "mako", "network-manager-applet", "mpv", "feh", "code", "pipewire", "pipewire-pulse", "pipewire-alsa", "alsa-utils", "wireplumber", "pavucontrol", "brightnessctl", "ufw", "bluez", "bluez-utils", "blueman", "hyprlock", "hyprshot", "noto-fonts", "noto-fonts-cjk", "noto-fonts-emoji", "ttf-liberation", "ttf-dejavu", "python-sympy", "swayosd", "ly", "libmtp", "gvfs-mtp", "android-udev", "ttf-jetbrains-mono-nerd"]

# packages to add using yay
yay_packs = ["bibata-cursor-theme-bin", "librewolf-bin"]

# scripts that require chmod
need_mod = ["nepali_date.py", "waykill.sh"]

def install_package(packages: list):
    for package in packages:
        check = subprocess.run(["pacman", "-Q", package], capture_output=True, text=True)
        if check.returncode != 0:
            print(f"Installing --> {package}...")
            install = subprocess.run(["sudo","pacman", "-S", "--noconfirm", package], capture_output=True, text=True)
            if install.returncode == 0:
                print(f"Installed --> {package}!")
            else:
                print(install.stderr)
        else:
            print(f"{package.upper()} is already installed.")

def from_yay(yay_packs):
        for yp in yay_packs:
            install = subprocess.run(["yay", "-S", "--noconfirm", yp], capture_output=True, text=True)
            if install.returncode == 0:
                print(f"Installed --> {yp}.")
            else:
                print(f"ERROR: While installing -{yp}-,this happened:\n{install.stderr}")

def copy(dir):
    for d in dir:
        os.system(f"cp -r {os.path.join(setup_dir, d)} {config_dir}")

def backup(dir):
    os.makedirs(os.path.join(config_dir, "backup-configs"), exist_ok=True)
    for d in dir:
        if os.path.exists(os.path.join(config_dir, d)):
            shutil.move(os.path.join(config_dir, d), os.path.join(config_dir, "backup-configs"))
        else:
            print(f"{d} not found. Skipping...")

def yay():
    add_yay = input("Do you want to add yay(including librewolf and a mouse cursor theme!)(y/n)\n> ").lower()
    if add_yay in ["yes", "y"]:
        if shutil.which("yay"):
            print("Yay is already added or there is a conflicting command using yay.")
            from_yay(yay_packs)
        else:
            #os.system(f"cd {home_dir} && mkdir -p yay_home && cd yay_home && git clone https://aur.archlinux.org/yay.git && cd yay && makepkg -si")
            subprocess.run(["git", "clone", "https://aur.archlinux.org/yay.git"], cwd=home_dir)
            subprocess.run(["makepkg", "-si"], cwd=os.path.join(home_dir, "yay"))
            from_yay(yay_packs)
    elif add_yay in ["no", "n"]:
        print("Skipping yay. A lot of packages wont be added.")
    else:
        print("Not a valid answer. Please try again.")
        yay()

def add_ly():
    is_ly = input("Would you like to add ly as your display manager?(y/n)\n> ").lower()
    if is_ly == "y":
        subprocess.run(["sudo", "mv", "/etc/ly/config.ini", "/etc/ly/config_backup"])
        subprocess.run(["sudo", "systemctl", "enable", "ly@tty2.service"])
        subprocess.run(["sudo", "cp", os.path.join(setup_dir, "ly", "config.ini"), "/etc/ly/config.ini"])
    elif is_ly == "n":
        print("Skipping ly...")
    else:
        print("Not a valid answer.")
        add_ly()

# this function just make files executable
def mod(name, dir, category):
    subprocess.run(["chmod", "+x", name], cwd=os.path.join(dir, category))

functions = [(install_package, (packages,)), (backup, (directories,)), (copy, (directories,)), (yay, ())]

def main():
    subprocess.run(["sudo", "pacman", "-Syy"])

    # perform all downloads and moves the required configs to .config
    for function, args in functions:
        function(*args)
    print("CONFIGS ADDED")

    # starts awww daemon so that wallpaper can be changed later
    subprocess.Popen(["awww-daemon"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL, start_new_session=True)

    # sets up sway-osd (responsible for changing volumes and brightness) and changes wallpaper
    subprocess.run(["sudo", "systemctl", "enable", "swayosd-libinput-backend.service"])
    subprocess.run(["sudo", "systemctl", "start", "swayosd-libinput-backend.service"])
    subprocess.Popen(["swayosd-server"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL, start_new_session=True)
    time.sleep(1)

    # adds ly if True
    add_ly()

    # making sure the script can run
    for script in need_mod:
        mod(script, config_dir, "ansscripts")

    # adds the systemd files at .config/systemd/user/ and enables them to run at the start
    for file in systemd_services_files:
        systemd_files(file)

    # this is a theme for mainly dark mode for gtk apps
    subprocess.run(["git", "clone", "https://github.com/vinceliuice/Graphite-gtk-theme.git"], cwd=home_dir)
    mod("install.sh", home_dir, "Graphite-gtk-theme")
    subprocess.run(["./install.sh", "-c", "dark", "-s", "standard", "-s", "compact", "-l", "--tweaks", "black", "rimless"], cwd=os.path.join(home_dir, "Graphite-gtk-theme"))

    #icons missing (may or may not add them later)
    subprocess.run(["awww", "img", os.path.join(config_dir, "images", "wallpapers", "evening_sky.png"), "--transition-type=center"])

    # adds zsh and oh my zsh to change the theme of kitty
    zsh_setup()

if __name__ == "__main__":
    main()
