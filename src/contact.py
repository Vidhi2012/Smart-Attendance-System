import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
if __name__ == "__main__":      # run this file directly -> start the single-window app here
    import shell as _shell
    _shell.run("contact")
    raise SystemExit
import shell
import customtkinter as ctk
from theme import *  # noqa: F401,F403
from tkinter import messagebox
import re


# =========================================================
# SMART ATTENDANCE - CONTACT PAGE
# =========================================================



# =========================================================
# COLORS
# =========================================================







# =========================================================
# CONTACT APPLICATION
# =========================================================

class SmartAttendanceContact(shell.Page):

    def __init__(self):

        super().__init__()

        self.title(
            "Smart Attendance - Contact Us"
        )

        self.geometry(
            "950x650"
        )

        self.minsize(
            800,
            550
        )

        self.configure(
            fg_color=BACKGROUND
        )

        self.create_page()
        add_floating_toggle(self)
        ctk.CTkButton(
            self,
            text="\u2190  Home",
            width=96,
            height=34,
            corner_radius=17,
            fg_color=("#EEF2FF", "#1E293B"),
            hover_color=("#DCE6FF", "#2B3A55"),
            text_color=("#1E3A8A", "#F1F5F9"),
            font=(FONT_BODY, 12, "bold"),
            command=lambda: shell.go("home")
        ).place(x=35, y=14)


    # =====================================================
    # MAIN PAGE
    # =====================================================

    def create_page(self):

        # Main white container

        self.container = ctk.CTkFrame(
            self,
            fg_color=WHITE,
            corner_radius=22
        )

        self.container.pack(
            fill="both",
            expand=True,
            padx=35,
            pady=(64, 30)
        )


        self.container.grid_columnconfigure(
            0,
            weight=40
        )

        self.container.grid_columnconfigure(
            1,
            weight=60
        )

        self.container.grid_rowconfigure(
            0,
            weight=1
        )


        # =================================================
        # LEFT SECTION
        # =================================================

        self.create_left_section()


        # =================================================
        # RIGHT SECTION
        # =================================================

        self.create_contact_form()


    # =====================================================
    # LEFT SECTION
    # =====================================================

    def create_left_section(self):

        self.left = ctk.CTkFrame(
            self.container,
            fg_color=HERO_BG,
            corner_radius=0
        )

        self.left.grid(
            row=0,
            column=0,
            sticky="nsew"
        )


        # Logo

        logo = ctk.CTkLabel(
            self.left,
            text="SA",
            width=60,
            height=60,
            corner_radius=15,
            fg_color="#FFFFFF",
            text_color="#2563EB",
            font=ctk.CTkFont(
                family=FONT_HEAD,
                size=22,
                weight="bold"
            )
        )

        logo.pack(
            pady=(55, 25)
        )


        # Heading

        heading = ctk.CTkLabel(
            self.left,
            text="Get in Touch",
            text_color=ON_PRIMARY,
            font=ctk.CTkFont(
                family=FONT_HEAD,
                size=28,
                weight="bold"
            )
        )

        heading.pack(
            pady=(0, 12)
        )


        # Description

        description = ctk.CTkLabel(
            self.left,
            text=(
                "Have a question, suggestion or need help?\n\n"
                "Our Smart Attendance team is here to\n"
                "help you with your attendance system."
            ),
            text_color=HERO_TEXT,
            justify="left",
            font=ctk.CTkFont(
                family=FONT_BODY,
                size=13
            )
        )

        description.pack(
            padx=35
        )


        # =================================================
        # CONTACT INFORMATION
        # =================================================

        info_frame = ctk.CTkFrame(
            self.left,
            fg_color="transparent"
        )

        info_frame.pack(
            fill="x",
            padx=35,
            pady=35
        )


        self.create_info(
            info_frame,
            "✉",
            "Email",
            "support@smartattendance.com"
        )


        self.create_info(
            info_frame,
            "☎",
            "Phone",
            "+91 98765 43210"
        )


        self.create_info(
            info_frame,
            "⌖",
            "Address",
            "Pune, Maharashtra, India"
        )


        # Working hours

        self.create_info(
            info_frame,
            "◷",
            "Working Hours",
            "Mon - Fri | 9:00 AM - 6:00 PM"
        )


    # =====================================================
    # CONTACT INFORMATION ITEM
    # =====================================================

    def create_info(
        self,
        parent,
        icon,
        title,
        value
    ):

        frame = ctk.CTkFrame(
            parent,
            fg_color="transparent"
        )

        frame.pack(
            fill="x",
            pady=9
        )


        icon_label = ctk.CTkLabel(
            frame,
            text=icon,
            width=35,
            text_color=ON_PRIMARY,
            font=ctk.CTkFont(
                family=FONT_HEAD,
                size=20,
                weight="bold"
            )
        )

        icon_label.pack(
            side="left"
        )


        text_frame = ctk.CTkFrame(
            frame,
            fg_color="transparent"
        )

        text_frame.pack(
            side="left",
            padx=10
        )


        title_label = ctk.CTkLabel(
            text_frame,
            text=title,
            text_color=HERO_TEXT,
            anchor="w",
            font=ctk.CTkFont(
                family=FONT_BODY,
                size=10,
                weight="bold"
            )
        )

        title_label.pack(
            anchor="w"
        )


        value_label = ctk.CTkLabel(
            text_frame,
            text=value,
            text_color=ON_PRIMARY,
            anchor="w",
            font=ctk.CTkFont(
                family=FONT_BODY,
                size=11
            )
        )

        value_label.pack(
            anchor="w"
        )


    # =====================================================
    # RIGHT CONTACT FORM
    # =====================================================

    def create_contact_form(self):

        self.right = ctk.CTkFrame(
            self.container,
            fg_color=WHITE,
            corner_radius=0
        )

        self.right.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=35,
            pady=30
        )


        # =================================================
        # TITLE
        # =================================================

        title = ctk.CTkLabel(
            self.right,
            text="Contact Us",
            text_color=TEXT,
            font=ctk.CTkFont(
                family=FONT_HEAD,
                size=25,
                weight="bold"
            )
        )

        title.pack(
            anchor="w",
            pady=(5, 5)
        )


        subtitle = ctk.CTkLabel(
            self.right,
            text="Send us a message and we'll get back to you.",
            text_color=TEXT_LIGHT,
            font=ctk.CTkFont(
                family=FONT_BODY,
                size=12
            )
        )

        subtitle.pack(
            anchor="w",
            pady=(0, 20)
        )


        # =================================================
        # NAME
        # =================================================

        self.name_entry = self.create_entry(
            "Full Name",
            "Enter your full name"
        )


        # =================================================
        # EMAIL
        # =================================================

        self.email_entry = self.create_entry(
            "Email Address",
            "example@gmail.com"
        )


        # =================================================
        # SUBJECT
        # =================================================

        self.subject_entry = self.create_entry(
            "Subject",
            "Enter message subject"
        )


        # =================================================
        # MESSAGE
        # =================================================

        message_label = ctk.CTkLabel(
            self.right,
            text="Message",
            text_color=TEXT,
            font=ctk.CTkFont(
                family=FONT_BODY,
                size=11,
                weight="bold"
            )
        )

        message_label.pack(
            anchor="w",
            pady=(5, 5)
        )


        self.message_box = ctk.CTkTextbox(
            self.right,
            height=120,
            corner_radius=9,
            border_width=1,
            border_color=BORDER,
            fg_color=WHITE,
            text_color=TEXT,
            font=ctk.CTkFont(
                family=FONT_BODY,
                size=12
            )
        )

        self.message_box.pack(
            fill="x",
            pady=(0, 15)
        )


        # =================================================
        # SEND BUTTON
        # =================================================

        send_button = ctk.CTkButton(
            self.right,
            text="Send Message",
            height=45,
            corner_radius=9,
            fg_color=PRIMARY,
            hover_color=PRIMARY_HOVER,
            text_color=ON_PRIMARY,
            font=ctk.CTkFont(
                family=FONT_BODY,
                size=13,
                weight="bold"
            ),
            command=self.send_message
        )

        send_button.pack(
            fill="x"
        )


        # =================================================
        # FOOTER
        # =================================================

        footer = ctk.CTkLabel(
            self.right,
            text="Smart Attendance System • We're happy to help",
            text_color=TEXT_LIGHT,
            font=ctk.CTkFont(
                family=FONT_BODY,
                size=10
            )
        )

        footer.pack(
            pady=18
        )


    # =====================================================
    # ENTRY CREATOR
    # =====================================================

    def create_entry(
        self,
        label_text,
        placeholder
    ):

        label = ctk.CTkLabel(
            self.right,
            text=label_text,
            text_color=TEXT,
            font=ctk.CTkFont(
                family=FONT_BODY,
                size=11,
                weight="bold"
            )
        )

        label.pack(
            anchor="w",
            pady=(5, 5)
        )


        entry = ctk.CTkEntry(
            self.right,
            height=42,
            placeholder_text=placeholder,
            border_color=BORDER,
            fg_color=WHITE,
            text_color=TEXT,
            corner_radius=9,
            font=ctk.CTkFont(
                family=FONT_BODY,
                size=12
            )
        )

        entry.pack(
            fill="x",
            pady=(0, 8)
        )


        return entry


    # =====================================================
    # EMAIL VALIDATION
    # =====================================================

    def valid_email(self, email):

        pattern = (
            r"^[^\s@]+@[^\s@]+\.[^\s@]{2,}$"
        )

        return re.match(
            pattern,
            email
        ) is not None


    # =====================================================
    # SEND MESSAGE
    # =====================================================

    def send_message(self):

        name = (
            self.name_entry
            .get()
            .strip()
        )

        email = (
            self.email_entry
            .get()
            .strip()
        )

        subject = (
            self.subject_entry
            .get()
            .strip()
        )

        message = (
            self.message_box
            .get(
                "1.0",
                "end"
            )
            .strip()
        )


        # =================================================
        # NAME VALIDATION
        # =================================================

        if name == "":

            messagebox.showerror(
                "Validation Error",
                "Full name is required."
            )

            self.name_entry.focus()

            return


        if len(name) < 2:

            messagebox.showerror(
                "Validation Error",
                "Name must contain at least 2 characters."
            )

            self.name_entry.focus()

            return


        # =================================================
        # EMAIL VALIDATION
        # =================================================

        if email == "":

            messagebox.showerror(
                "Validation Error",
                "Email address is required."
            )

            self.email_entry.focus()

            return


        if not self.valid_email(email):

            messagebox.showerror(
                "Validation Error",
                "Please enter a valid email address."
            )

            self.email_entry.focus()

            return


        # =================================================
        # SUBJECT VALIDATION
        # =================================================

        if subject == "":

            messagebox.showerror(
                "Validation Error",
                "Subject is required."
            )

            self.subject_entry.focus()

            return


        if len(subject) < 3:

            messagebox.showerror(
                "Validation Error",
                "Subject must contain at least 3 characters."
            )

            self.subject_entry.focus()

            return


        # =================================================
        # MESSAGE VALIDATION
        # =================================================

        if message == "":

            messagebox.showerror(
                "Validation Error",
                "Please enter your message."
            )

            self.message_box.focus()

            return


        if len(message) < 10:

            messagebox.showerror(
                "Validation Error",
                "Message must contain at least 10 characters."
            )

            self.message_box.focus()

            return


        # =================================================
        # SUCCESS
        # =================================================

        messagebox.showinfo(
            "Message Sent",
            (
                "Thank you for contacting us!\n\n"
                "Your message has been submitted successfully."
            )
        )


        # Clear form

        self.name_entry.delete(
            0,
            "end"
        )

        self.email_entry.delete(
            0,
            "end"
        )

        self.subject_entry.delete(
            0,
            "end"
        )

        self.message_box.delete(
            "1.0",
            "end"
        )


# =========================================================
# START APPLICATION
# =========================================================

app = SmartAttendanceContact()
