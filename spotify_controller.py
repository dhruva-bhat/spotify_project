import os

def skip_song():
    os.system("osascript -e 'tell application \"Spotify\" to next track'")

def play_pause():
    os.system("osascript -e 'tell application \"Spotify\" to playpause'")

def previous_song():
    os.system("osascript -e 'tell application \"Spotify\" to previous track'")

def toggle_repeat():
    script = """
    tell application "Spotify"
        set repeating to repeating
        set repeating to not repeating
    end tell
    """
    os.system(f"osascript -e '{script}'")
