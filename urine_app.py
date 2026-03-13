from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.image import Image
from kivy.uix.label import Label
from kivy.uix.filechooser import FileChooserIconView
from kivy.uix.popup import Popup
from kivy.uix.textinput import TextInput
from kivy.graphics.texture import Texture
import cv2
import numpy as np
import json
import os
from datetime import datetime, timedelta

RECORD_FILE = "urine_records.json"

class UrineAnalyzer(BoxLayout):
    def __init__(self, **kwargs):
        super(UrineAnalyzer, self).__init__(orientation='vertical', **kwargs)

        self.image_widget = Image(size_hint=(1, 0.6))
        self.result_label = Label(text='Please select an image.', size_hint=(1, 0.1))

        self.memo_input = TextInput(hint_text='Enter memo...', size_hint=(1, 0.1))

        self.choose_btn = Button(text='Select Image', size_hint=(1, 0.1))
        self.choose_btn.bind(on_press=self.open_file_chooser)

        self.view_btn = Button(text='View Records', size_hint=(1, 0.1))
        self.view_btn.bind(on_press=self.view_records)

        self.week_btn = Button(text='Last 7 Days Summary', size_hint=(1, 0.1))
        self.week_btn.bind(on_press=self.view_last_week_summary)

        self.delete_btn = Button(text='Delete Records', size_hint=(1, 0.1))
        self.delete_btn.bind(on_press=self.delete_records)

        self.delete_specific_btn = Button(text='Delete Specific Record', size_hint=(1, 0.1))
        self.delete_specific_btn.bind(on_press=self.delete_specific_record)

        self.add_widget(self.image_widget)
        self.add_widget(self.result_label)
        self.add_widget(self.memo_input)
        self.add_widget(self.choose_btn)
        self.add_widget(self.view_btn)
        self.add_widget(self.week_btn)
        self.add_widget(self.delete_btn)
        self.add_widget(self.delete_specific_btn)

    def open_file_chooser(self, instance):
        chooser = FileChooserIconView()
        popup = Popup(title="Select an Image", content=chooser, size_hint=(0.9, 0.9))
        chooser.bind(on_submit=lambda chooser, selection, touch: self.load_image(selection, popup))
        popup.open()

    def load_image(self, selection, popup):
        print("[*] load_image called")

        if selection:
            popup.dismiss()
            img_path = selection[0]
            self.display_selected_image(img_path)
            result, hsv_info = self.analyze_image(img_path)
            self.result_label.text = f"Result: {result}"

            print("[*] About to save result...")
            memo = self.memo_input.text.strip()
            self.save_result(img_path, result, hsv_info, memo)
            self.memo_input.text = ""  # Clear memo after saving

    def display_selected_image(self, img_path):
        img = cv2.imread(img_path)
        if img is None:
            self.result_label.text = "Error: Unable to load image."
            return

        img = cv2.resize(img, (300, 300))
        buf = cv2.flip(img, 0).tobytes()
        texture = Texture.create(size=(img.shape[1], img.shape[0]), colorfmt='bgr')
        texture.blit_buffer(buf, colorfmt='bgr', bufferfmt='ubyte')
        self.image_widget.texture = texture

    def analyze_image(self, img_path):
        image = cv2.imread(img_path)
        if image is None:
            return "Error: Cannot load image.", (0, 0, 0)

        try:
            hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
            h, w, _ = hsv.shape
            y1, y2 = max(0, h//2 - 50), min(h, h//2 + 50)
            x1, x2 = max(0, w//2 - 50), min(w, w//2 + 50)
            center = hsv[y1:y2, x1:x2]

            avg_h = np.mean(center[:, :, 0])
            avg_s = np.mean(center[:, :, 1])
            avg_v = np.mean(center[:, :, 2])

            color_ranges = [
                {"name": "Colorless", "h": None, "s": (0, 30), "v": (230, 255), "comment": "Excess hydration, possible diabetes"},
                {"name": "Light Yellow", "h": (20, 30), "s": (30, 100), "v": (200, 255), "comment": "Normal (Healthy hydration)"},
                {"name": "Dark Yellow", "h": (25, 35), "s": (80, 200), "v": (100, 200), "comment": "Dehydration, concentrated"},
                {"name": "Amber", "h": (25, 35), "s": (150, 255), "v": (80, 160), "comment": "Moderate dehydration"},
                {"name": "Brown", "h": (10, 25), "s": (150, 255), "v": (50, 120), "comment": "Liver issues, muscle breakdown"},
                {"name": "Orange", "h": (10, 20), "s": (150, 255), "v": (80, 200), "comment": "Liver problem or medication"},
                {"name": "Red", "h": (0, 10), "s": (100, 255), "v": (100, 200), "comment": "Hematuria, infection, stones"},
                {"name": "Pink", "h": (160, 179), "s": (50, 150), "v": (100, 200), "comment": "Light blood, menstruation"},
                {"name": "Green", "h": (75, 95), "s": (150, 255), "v": (100, 255), "comment": "Infection (Pseudomonas), drugs"},
                {"name": "Purple", "h": (125, 160), "s": (150, 255), "v": (100, 200), "comment": "PUBS (Purple Urine Bag Syndrome)"}
            ]

            for color in color_ranges:
                h_range = color["h"]
                s_range = color["s"]
                v_range = color["v"]

                h_match = True if h_range is None else h_range[0] <= avg_h <= h_range[1]
                s_match = s_range[0] <= avg_s <= s_range[1]
                v_match = v_range[0] <= avg_v <= v_range[1]

                if h_match and s_match and v_match:
                    return f"{color['name']} - {color['comment']}", (avg_h, avg_s, avg_v)

            return "Unable to analyze - try another image.", (avg_h, avg_s, avg_v)

        except Exception as e:
            return f"Error analyzing image: {e}", (0, 0, 0)

    def save_result(self, filename, result, hsv_info, memo):
        date = datetime.now().strftime("%Y-%m-%d")
        record = {
            "filename": os.path.basename(filename),
            "color": result,
            "h": round(hsv_info[0], 1),
            "s": round(hsv_info[1], 1),
            "v": round(hsv_info[2], 1),
            "memo": memo
        }

        data = {}

        if os.path.exists(RECORD_FILE):
            try:
                with open(RECORD_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
            except Exception as e:
                print(f"[!] JSON read error: {e}")
                data = {}

        if date not in data:
            data[date] = []

        data[date].append(record)

        try:
            with open(RECORD_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            print(f"[+] Successfully wrote to {RECORD_FILE}")
        except Exception as e:
            print(f"[!] JSON write error: {e}")

    def view_records(self, instance):
        self.show_popup("Enter date (YYYY-MM-DD):", self.show_records_for_date)

    def show_records_for_date(self, date):
        if os.path.exists(RECORD_FILE):
            with open(RECORD_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)

            if date in data:
                records = "\n".join([f"[{i+1}] {r['filename']}: {r['color']} ({r.get('memo', '')})" for i, r in enumerate(data[date])])
                self.show_message(f"Records for {date}:\n{records}")
            else:
                self.show_message(f"No records found for {date}.")
        else:
            self.show_message("No record file found.")

    def delete_records(self, instance):
        self.show_popup("Enter date to delete (YYYY-MM-DD):", self.delete_records_for_date)

    def delete_records_for_date(self, date):
        if os.path.exists(RECORD_FILE):
            with open(RECORD_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)

            if date in data:
                del data[date]
                with open(RECORD_FILE, "w", encoding="utf-8") as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)
                self.show_message(f"Records for {date} deleted.")
            else:
                self.show_message(f"No records to delete for {date}.")
        else:
            self.show_message("No record file found.")

    def delete_specific_record(self, instance):
        self.show_popup("Enter date (YYYY-MM-DD):", self.choose_record_to_delete)

    def choose_record_to_delete(self, date):
        if not os.path.exists(RECORD_FILE):
            self.show_message("No record file found.")
            return

        with open(RECORD_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)

        if date not in data or not data[date]:
            self.show_message(f"No records to delete for {date}.")
            return

        records = data[date]
        record_list = [f"[{i+1}] {r['filename']}: {r['color']} ({r.get('memo', '')})" for i, r in enumerate(records)]

        box = BoxLayout(orientation='vertical')
        input_field = TextInput(hint_text='Enter number to delete', multiline=False)
        confirm_btn = Button(text='Delete', size_hint=(1, 0.3))
        box.add_widget(Label(text=f"Records for {date}:\n" + "\n".join(record_list)))
        box.add_widget(input_field)
        box.add_widget(confirm_btn)

        popup = Popup(title="Delete Specific Record", content=box, size_hint=(0.9, 0.9))

        def on_confirm(instance):
            try:
                idx = int(input_field.text.strip()) - 1
                if 0 <= idx < len(records):
                    del records[idx]
                    if records:
                        data[date] = records
                    else:
                        del data[date]
                    with open(RECORD_FILE, "w", encoding="utf-8") as f:
                        json.dump(data, f, ensure_ascii=False, indent=2)
                    self.show_message(f"Deleted record #{idx+1} for {date}.")
                else:
                    self.show_message("Invalid index.")
            except Exception as e:
                self.show_message(f"Error: {e}")
            popup.dismiss()

        confirm_btn.bind(on_press=on_confirm)
        popup.open()

    def view_last_week_summary(self, instance):
        today = datetime.now()
        week_ago = today - timedelta(days=7)
        summary = []

        if os.path.exists(RECORD_FILE):
            with open(RECORD_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)

            for date_str in sorted(data.keys(), reverse=True):
                date_obj = datetime.strptime(date_str, "%Y-%m-%d")
                if week_ago <= date_obj <= today:
                    for r in data[date_str]:
                        memo = r.get("memo", "")
                        summary.append(f"{date_str} - {r['filename']}: {r['color']} ({memo})")

        if summary:
            self.show_message("\n".join(summary))
        else:
            self.show_message("No records in the last 7 days.")

    def show_popup(self, message, callback):
        box = BoxLayout(orientation='vertical')
        input_field = TextInput(hint_text='YYYY-MM-DD', multiline=False)
        confirm_btn = Button(text='OK', size_hint=(1, 0.3))
        box.add_widget(Label(text=message))
        box.add_widget(input_field)
        box.add_widget(confirm_btn)

        popup = Popup(title="Input", content=box, size_hint=(0.8, 0.4))

        def on_confirm(instance):
            date = input_field.text.strip()
            popup.dismiss()
            callback(date)

        confirm_btn.bind(on_press=on_confirm)
        popup.open()

    def show_message(self, message):
        popup = Popup(title="Message", content=Label(text=message), size_hint=(0.8, 0.4))
        popup.open()

class UrineApp(App):
    def build(self):
        return UrineAnalyzer()

if __name__ == '__main__':
    UrineApp().run()
