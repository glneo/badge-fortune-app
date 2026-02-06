"""Get a fortune, but without the cookie :(

Fetch and display a fortune
"""

import lvgl as lv
import sys
import os
import json
if "core" not in sys.path: sys.path.append("core")
from core import app

class AboutApp(app.App):
    def __init__(self):
        super().__init__("Fortune Cookie")
        self.screen = None
        
    def run_command(self, cmd):
        """Execute shell command and return output."""
        try:
            tmp_file = "/tmp/appstore_cmd.out"
            result = os.system(f"{cmd} > {tmp_file} 2>&1")
            output = ""
            try:
                with open(tmp_file, 'r') as f:
                    output = f.read()
            except:
                pass
            return (result == 0, output)
        except Exception as e:
            print(f"Command error: {e}")
            return (False, str(e))
        
    def wrap_text_by_width(self, text, width):
        """Wraps text with newlines at a given width, breaking on words."""
        lines = []
        current_line = ""
        
        for word in text.split():
            # Check if adding the next word exceeds the width
            if len(current_line) + len(word) + 1 > width and current_line:
                lines.append(current_line)
                current_line = word
            else:
                if not current_line:
                    current_line = word
                else:
                    current_line += " " + word
        lines.append(current_line) # Add the last line
        return "\n".join(lines)
        
    def enter(self, on_exit=None):
        self.on_exit_cb = on_exit
        self.screen = lv.obj()
        self.screen.set_style_bg_color(lv.color_white(), 0)
        self.screen.set_style_bg_opa(lv.OPA.COVER, 0)
        lv.screen_load(self.screen)
        
        import input
        if input.driver and input.driver.group:
            input.driver.group.remove_all_objs()
            input.driver.group.add_obj(self.screen)
            lv.group_focus_obj(self.screen)
        self.screen.add_event_cb(self.on_key, lv.EVENT.KEY, None)
        
        # Fetch a fortune
        url = 'https://aphorismcookie.herokuapp.com'
        success, response = self.run_command(f"curl -s --request GET --url {url}")

        if success:
            data = json.loads(response)
            message = data['data']['message']
        else:
            message = "No cookie nor fortune for you"

        # Line wrapping
        fortune = self.wrap_text_by_width(message, 28)
        
        lbl = lv.label(self.screen)
        lbl.set_text(fortune)
        lbl.set_style_text_font(lv.font_montserrat_24, 0)
        lbl.set_style_text_color(lv.color_black(), 0)
        lbl.set_style_text_align(lv.TEXT_ALIGN.CENTER, 0)
        lbl.center()
        
    def on_key(self, e):
        key = e.get_key()
        if key == lv.KEY.ESC or key == lv.KEY.BACKSPACE or key == 14 or key == lv.KEY.LEFT:
            self.exit()
            if self.on_exit_cb: self.on_exit_cb()
            
    def exit(self):
        if self.screen:
            self.screen.delete()
            self.screen = None