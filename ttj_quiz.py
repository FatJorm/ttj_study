"""Offline TTJ self-test GUI for all study modules."""

from __future__ import annotations

import json
import os
import re
import sys
import tkinter as tk
from dataclasses import dataclass
from pathlib import Path
from tkinter import messagebox, ttk


RESOURCE_DIR = Path(
    getattr(sys, "_MEIPASS", Path(__file__).parent / "ttj_study-pwa")
)
CATALOG_FILE = RESOURCE_DIR / "modules.json"
MODULES_DIR = RESOURCE_DIR / "modules"
PROGRESS_FILE = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "TTJStudy" / "progress.json"
MARKED_FILE = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "TTJStudy" / "marked.json"


@dataclass(frozen=True)
class TTJModule:
    id: str
    code: str
    title: str
    subtitle: str
    file: str
    question_count: int


@dataclass(frozen=True)
class QuizQuestion:
    number: int
    prompt: str
    answer: str
    image: str | None = None


def load_catalog() -> list[TTJModule]:
    try:
        catalog = json.loads(CATALOG_FILE.read_text(encoding="utf-8-sig"))
        modules = [
            TTJModule(
                id=item["id"],
                code=item["code"],
                title=item["title"],
                subtitle=item["subtitle"],
                file=item["file"],
                question_count=int(item["questionCount"]),
            )
            for item in catalog["modules"]
        ]
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise ValueError(f"Kunde inte läsa modullistan {CATALOG_FILE.name}: {error}") from error
    if not modules:
        raise ValueError("Modullistan innehåller inga moduler.")
    return modules


def _indent_width(value: str) -> int:
    return len(value.expandtabs(4))


def load_questions(module: TTJModule) -> list[QuizQuestion]:
    module_path = MODULES_DIR / f"{module.id}.txt"
    if not re.fullmatch(r"[a-z0-9-]+", module.id):
        raise ValueError(f"Ogiltigt modul-ID: {module.id}")
    try:
        lines = module_path.read_text(encoding="utf-8-sig").splitlines()
    except OSError as error:
        raise OSError(f"Kunde inte läsa frågefilen {module_path.name}: {error}") from error

    answer_pattern = re.compile(r"^([a-z])\.\s+(.+?)\s*$", re.IGNORECASE)
    image_pattern = re.compile(r"^\[image:\s*([a-z0-9_.-]+)\|([^]]+)\]\s*$", re.IGNORECASE)
    records: list[QuizQuestion] = []
    current: dict[str, object] | None = None

    def save_current() -> None:
        if current is None:
            return
        parts = current["answers"]
        if not parts:
            raise ValueError(f"Fråga {current['number']} saknar svar i {module_path.name}.")
        rendered = [
            f"{answer} ({'; '.join(details)})" if details else answer
            for answer, details in parts
        ]
        records.append(
            QuizQuestion(
                number=int(current["number"]),
                prompt=str(current["prompt"]),
                answer=" • ".join(rendered),
                image=current.get("image"),
            )
        )

    for raw_line in lines:
        indent = raw_line[: len(raw_line) - len(raw_line.lstrip(" \t"))]
        indent_width = _indent_width(indent)
        content = raw_line[len(indent) :]
        question_match = re.match(r"^(\d+)\.\s+(.+?)\s*$", content)

        if question_match and indent_width <= 4:
            save_current()
            current = {
                "number": int(question_match.group(1)),
                "prompt": question_match.group(2).strip(),
                "indent_width": indent_width,
                "answers": [],
                "current_answer": None,
                "image": None,
            }
            continue
        if current is None or not content:
            continue

        image_match = image_pattern.match(content)
        if image_match and indent_width > int(current["indent_width"]):
            current["image"] = image_match.group(1)
            continue

        answer_match = answer_pattern.match(content)
        answer_indent = int(current["indent_width"]) + 4
        if answer_match and indent_width == answer_indent:
            item: list[object] = [answer_match.group(2).strip(), []]
            current["answers"].append(item)
            current["current_answer"] = item
        elif indent_width > answer_indent and current["current_answer"] is not None:
            nested_match = re.match(r"^(?:[a-z]+|\d+)\.\s+(.+?)\s*$", content, re.IGNORECASE)
            detail = nested_match.group(1) if nested_match else content
            current["current_answer"][1].append(detail.strip())

    save_current()
    if len(records) != module.question_count:
        raise ValueError(
            f"{module.title}: väntade {module.question_count} frågor, hittade {len(records)}."
        )
    return records


class QuizApp:
    COLORS = {
        "background": "#F3F6FA",
        "navy": "#17324F",
        "blue": "#2864D7",
        "blue_dark": "#1F50B0",
        "text": "#1C2B3A",
        "muted": "#65778B",
        "border": "#DCE4ED",
        "white": "#FFFFFF",
        "answer_bg": "#EFF7F2",
        "green": "#26724C",
    }

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("TTJ – självtest")
        self.root.geometry("1040x760")
        self.root.minsize(760, 600)
        self.root.configure(bg=self.COLORS["background"])
        self.modules = load_catalog()
        self.progress = self._load_progress()
        self.marked_questions = self._load_marked_questions()
        self.questions: list[QuizQuestion] = []
        self.active_module: TTJModule | None = None
        self.position = 0
        self.answer_visible = False
        self.marked_question_sources: dict[int, str] = {}

        self._configure_style()
        self._build()
        self._show_module_picker()
        self.root.bind("<Configure>", self._resize_text)
        self.root.bind("<Escape>", self._escape_to_picker)

    def _load_progress(self) -> dict[str, int]:
        if not PROGRESS_FILE.exists():
            return {}
        try:
            saved = json.loads(PROGRESS_FILE.read_text(encoding="utf-8"))
            if not isinstance(saved, dict):
                raise ValueError("Framstegsfilerna har ett ogiltigt format.")
            return {
                str(module_id): int(position)
                for module_id, position in saved.items()
                if isinstance(position, int) and not isinstance(position, bool) and position >= 0
            }
        except (OSError, ValueError, json.JSONDecodeError) as error:
            messagebox.showwarning(
                "Framsteg kunde inte läsas",
                f"De sparade positionerna kunde inte läsas:\n{error}\n\n"
                "Appen startar utan tidigare sparat framsteg.",
                parent=self.root,
            )
            return {}

    def _load_marked_questions(self) -> set[str]:
        if not MARKED_FILE.exists():
            return set()
        try:
            saved = json.loads(MARKED_FILE.read_text(encoding="utf-8"))
            if not isinstance(saved, list):
                raise ValueError("Markeringsfilen har ett ogiltigt format.")
            return {item for item in saved if isinstance(item, str)}
        except (OSError, ValueError, json.JSONDecodeError) as error:
            messagebox.showwarning(
                "Markerade frågor kunde inte läsas",
                f"De sparade markeringsinställningarna kunde inte läsas:\n{error}",
                parent=self.root,
            )
            return set()

    def _save_marked_questions(self) -> None:
        try:
            MARKED_FILE.parent.mkdir(parents=True, exist_ok=True)
            MARKED_FILE.write_text(
                json.dumps(sorted(self.marked_questions), ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
        except OSError as error:
            messagebox.showerror(
                "Kunde inte spara markeringar",
                f"Markerade frågor kunde inte sparas:\n{error}",
                parent=self.root,
            )

    @staticmethod
    def _question_key(module_id: str, question_number: int) -> str:
        return f"{module_id}:{question_number}"

    def _save_progress(self) -> None:
        if self.active_module is None:
            return
        self.progress[self.active_module.id] = self.position
        try:
            PROGRESS_FILE.parent.mkdir(parents=True, exist_ok=True)
            PROGRESS_FILE.write_text(
                json.dumps(self.progress, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
        except OSError as error:
            messagebox.showerror(
                "Kunde inte spara framsteg",
                f"Positionen i modulen kunde inte sparas:\n{error}",
                parent=self.root,
            )

    def _configure_style(self) -> None:
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure("App.TFrame", background=self.COLORS["background"])
        style.configure("Card.TFrame", background=self.COLORS["white"])
        style.configure(
            "Title.TLabel", background=self.COLORS["navy"],
            foreground=self.COLORS["white"], font=("Segoe UI", 22, "bold"),
        )
        style.configure(
            "Subtitle.TLabel", background=self.COLORS["navy"],
            foreground="#D7E2EE", font=("Segoe UI", 10),
        )
        style.configure(
            "Eyebrow.TLabel", background=self.COLORS["white"],
            foreground=self.COLORS["blue"], font=("Segoe UI", 9, "bold"),
        )
        style.configure(
            "QuestionTag.TLabel", background=self.COLORS["white"],
            foreground=self.COLORS["blue"], font=("Segoe UI", 9, "bold"),
        )
        style.configure(
            "QuestionNumber.TLabel", background=self.COLORS["white"],
            foreground="#8291A2", font=("Segoe UI", 9),
        )
        style.configure(
            "Question.TLabel", background=self.COLORS["white"],
            foreground=self.COLORS["text"], font=("Segoe UI", 22, "bold"),
        )
        style.map(
            "Star.TButton",
            background=[("active", "#FFF8DF")],
            foreground=[("active", "#806000")],
        )
        style.configure(
            "AnswerTitle.TLabel", background=self.COLORS["answer_bg"],
            foreground=self.COLORS["green"], font=("Segoe UI", 10, "bold"),
        )
        style.configure(
            "Answer.TLabel", background=self.COLORS["answer_bg"],
            foreground=self.COLORS["text"], font=("Segoe UI", 11),
        )
        style.configure(
            "Meta.TLabel", background=self.COLORS["background"],
            foreground=self.COLORS["muted"], font=("Segoe UI", 10),
        )
        style.configure(
            "Footer.TLabel", background=self.COLORS["background"],
            foreground=self.COLORS["muted"], font=("Segoe UI", 9),
        )
        style.configure(
            "Primary.TButton", font=("Segoe UI", 10, "bold"),
            padding=(18, 11), background=self.COLORS["blue"],
            foreground=self.COLORS["white"], borderwidth=0,
        )
        style.map(
            "Primary.TButton",
            background=[("active", self.COLORS["blue_dark"]), ("disabled", "#A9B8CB")],
            foreground=[("disabled", "#F5F7FA")],
        )
        style.configure(
            "Secondary.TButton", font=("Segoe UI", 10),
            padding=(14, 10), background=self.COLORS["white"],
            foreground=self.COLORS["text"], borderwidth=1,
        )
        style.map(
            "Secondary.TButton",
            background=[("active", "#EAF0F7"), ("disabled", self.COLORS["background"])],
            foreground=[("disabled", "#A0ACB9")],
        )
        style.configure(
            "Quiz.Horizontal.TProgressbar", troughcolor="#DDE6F0",
            background=self.COLORS["blue"], borderwidth=0, thickness=6,
        )

    def _build(self) -> None:
        self.outer = ttk.Frame(self.root, style="App.TFrame", padding=(32, 28))
        self.outer.pack(fill="both", expand=True)

        header = tk.Frame(self.outer, bg=self.COLORS["navy"], padx=28, pady=20)
        header.pack(fill="x")
        header_content = tk.Frame(header, bg=self.COLORS["navy"])
        header_content.pack(fill="x")
        brand = tk.Frame(header_content, bg="#294766", width=56, height=56)
        brand.pack(side="left", padx=(0, 18))
        brand.pack_propagate(False)
        tk.Label(
            brand, text="TTJ", bg="#294766", fg=self.COLORS["white"],
            font=("Segoe UI", 13, "bold"),
        ).place(relx=0.5, rely=0.5, anchor="center")
        title_block = tk.Frame(header_content, bg=self.COLORS["navy"])
        title_block.pack(side="left", fill="x", expand=True)
        self.header_title = ttk.Label(title_block, text="TTJ", style="Title.TLabel")
        self.header_title.pack(anchor="w")
        self.header_subtitle = ttk.Label(
            title_block, text="Välj modul att studera", style="Subtitle.TLabel",
        )
        self.header_subtitle.pack(anchor="w", pady=(3, 0))
        self.back_button = ttk.Button(
            header_content, text="←  Moduler", style="Secondary.TButton",
            command=self._show_module_picker,
        )

        self.picker_frame = ttk.Frame(self.outer, style="App.TFrame")
        self._build_picker()
        self.study_frame = ttk.Frame(self.outer, style="App.TFrame")
        self._build_study()

    def _build_picker(self) -> None:
        intro = ttk.Frame(self.picker_frame, style="App.TFrame")
        intro.pack(fill="x", pady=(24, 14))
        ttk.Label(intro, text="STUDIEBIBLIOTEK", style="Meta.TLabel").pack(anchor="w")
        self.picker_title = ttk.Label(
            intro, text="Välj en modul", foreground=self.COLORS["text"],
            background=self.COLORS["background"], font=("Segoe UI", 20, "bold"),
        )
        self.picker_title.pack(anchor="w", pady=(7, 0))
        self.picker_subtitle = ttk.Label(
            intro, text="Välj ett ämne för att börja eller fortsätta där du slutade.",
            style="Meta.TLabel",
        )
        self.picker_subtitle.pack(anchor="w", pady=(5, 0))

        search_row = tk.Frame(
            self.picker_frame, bg=self.COLORS["white"], highlightthickness=1,
            highlightbackground=self.COLORS["border"],
        )
        search_row.pack(fill="x", pady=(0, 12))
        tk.Label(
            search_row, text="⌕", bg=self.COLORS["white"], fg=self.COLORS["muted"],
            font=("Segoe UI", 18),
        ).pack(side="left", padx=(12, 4))
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", self._filter_modules)
        self.search_entry = tk.Entry(
            search_row, textvariable=self.search_var, relief="flat",
            bg=self.COLORS["white"], fg=self.COLORS["text"],
            insertbackground=self.COLORS["text"], font=("Segoe UI", 11),
        )
        self.search_entry.pack(side="left", fill="x", expand=True, ipady=12, padx=(2, 12))
        self.search_placeholder = "Sök modul eller ämne"
        self.search_var.set(self.search_placeholder)
        self.search_entry.configure(fg="#94A1AF")
        self.search_entry.bind("<FocusIn>", self._clear_search_placeholder)
        self.search_entry.bind("<FocusOut>", self._restore_search_placeholder)

        total_questions = sum(module.question_count for module in self.modules)
        self.module_count_label = ttk.Label(
            self.picker_frame,
            text=f"{len(self.modules)} MODULER · {total_questions} FRÅGOR",
            style="Meta.TLabel",
        )
        self.module_count_label.pack(anchor="w", pady=(3, 7))

        self.marked_module_row = tk.Frame(
            self.picker_frame, bg=self.COLORS["white"], padx=14, pady=12,
            highlightthickness=1, highlightbackground="#E4B84A", cursor="hand2",
        )
        self.marked_module_row.pack(fill="x", pady=(0, 9), padx=(0, 2))
        marked_code = tk.Label(
            self.marked_module_row, text="★", width=7, height=2, bg="#FFF8DF",
            fg="#806000", font=("Segoe UI", 10, "bold"),
        )
        marked_code.pack(side="left", padx=(0, 13))
        marked_copy = tk.Frame(self.marked_module_row, bg=self.COLORS["white"])
        marked_copy.pack(side="left", fill="x", expand=True)
        tk.Label(
            marked_copy, text="Markerade", anchor="w", bg=self.COLORS["white"],
            fg=self.COLORS["text"], font=("Segoe UI", 11, "bold"),
        ).pack(fill="x")
        self.marked_module_status = tk.Label(
            marked_copy, text="", anchor="w", bg=self.COLORS["white"],
            fg=self.COLORS["muted"], font=("Segoe UI", 9),
        )
        self.marked_module_status.pack(fill="x", pady=(3, 0))
        marked_chevron = tk.Label(
            self.marked_module_row, text="›", bg=self.COLORS["white"],
            fg="#8A9AAB", font=("Segoe UI", 18),
        )
        marked_chevron.pack(side="right", padx=(8, 0))
        for widget in (
            self.marked_module_row, marked_code, marked_copy, marked_chevron,
            *marked_copy.winfo_children(),
        ):
            widget.bind("<Button-1>", self._open_marked_module)

        list_border = tk.Frame(self.picker_frame, bg=self.COLORS["border"], padx=1, pady=1)
        list_border.pack(fill="both", expand=True)
        self.module_list_border = list_border
        self.module_canvas = tk.Canvas(
            list_border, bg=self.COLORS["background"], highlightthickness=0,
        )
        scrollbar = ttk.Scrollbar(list_border, orient="vertical", command=self.module_canvas.yview)
        self.module_canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.module_canvas.pack(side="left", fill="both", expand=True)
        self.module_list = tk.Frame(self.module_canvas, bg=self.COLORS["background"])
        self.module_list_window = self.module_canvas.create_window(
            (0, 0), window=self.module_list, anchor="nw",
        )
        self.module_list.bind(
            "<Configure>",
            lambda _event: self.module_canvas.configure(
                scrollregion=self.module_canvas.bbox("all")
            ),
        )
        self.module_canvas.bind(
            "<Configure>",
            lambda event: self.module_canvas.itemconfigure(
                self.module_list_window, width=event.width
            ),
        )
        self.module_canvas.bind_all(
            "<MouseWheel>",
            lambda event: self.module_canvas.yview_scroll(int(-event.delta / 120), "units")
            if self.picker_frame.winfo_ismapped() else None,
        )

    def _build_study(self) -> None:
        self.meta_row = ttk.Frame(self.study_frame, style="App.TFrame")
        self.meta_row.pack(fill="x", pady=(26, 10))
        self.progress_label = ttk.Label(self.meta_row, text="", style="Meta.TLabel")
        self.progress_label.pack(side="left")
        self.source_label = ttk.Label(self.meta_row, text="", style="Meta.TLabel")
        self.source_label.pack(side="right")
        self.progress_bar = ttk.Progressbar(
            self.study_frame, style="Quiz.Horizontal.TProgressbar",
            mode="determinate",
        )
        self.progress_bar.pack(fill="x", pady=(0, 18))

        card_border = tk.Frame(self.study_frame, bg=self.COLORS["border"], padx=1, pady=1)
        card_border.pack(fill="both", expand=True)
        self.card = tk.Frame(card_border, bg=self.COLORS["white"], padx=28, pady=26)
        self.card.pack(fill="both", expand=True)
        card_topline = ttk.Frame(self.card, style="Card.TFrame")
        card_topline.pack(fill="x", pady=(0, 17))
        self.question_kicker = ttk.Label(
            card_topline, text="SJÄLVTEST", style="QuestionTag.TLabel",
        )
        self.question_kicker.pack(side="left")
        self.question_number_label = ttk.Label(
            card_topline, text="", style="QuestionNumber.TLabel",
        )
        self.question_number_label.pack(side="right")
        question_row = ttk.Frame(self.card, style="Card.TFrame")
        question_row.pack(fill="x")
        self.mark_button = tk.Button(
            question_row, text="★", font=("Segoe UI", 24, "bold"),
            width=2, height=1, relief="flat", borderwidth=0,
            bg=self.COLORS["white"], fg=self.COLORS["muted"],
            activebackground=self.COLORS["white"], activeforeground="#806000",
            cursor="hand2", takefocus=True,
            command=self._toggle_marked,
        )
        self.mark_button.pack(side="right", padx=(6, 0), anchor="n")
        self.question_label = ttk.Label(
            question_row, text="", wraplength=820, justify="left", style="Question.TLabel",
        )
        self.question_label.pack(side="left", anchor="w", fill="x", expand=True)
        self.question_image_label = tk.Label(
            self.card, bg=self.COLORS["white"], bd=0,
        )
        self.question_image_label.pack_forget()
        self.question_image: tk.PhotoImage | None = None
        self.answer_hint = ttk.Label(
            self.card, text="Ta en stund och formulera ditt svar innan du visar facit.",
            wraplength=880, justify="left", style="Meta.TLabel",
        )
        self.answer_hint.pack(anchor="w", fill="x", pady=(18, 0))

        self.answer_frame = tk.Frame(
            self.card, bg=self.COLORS["answer_bg"], padx=18, pady=16,
        )
        ttk.Label(
            self.answer_frame, text="FACIT", style="AnswerTitle.TLabel",
        ).pack(anchor="w", pady=(0, 8))
        self.answer_label = ttk.Label(
            self.answer_frame, text="", wraplength=840, justify="left",
            style="Answer.TLabel",
        )
        self.answer_label.pack(anchor="w", fill="x")

        self.show_answer_button = ttk.Button(
            self.card, text="＋  Visa svar", style="Secondary.TButton",
            command=self._toggle_answer,
        )
        self.show_answer_button.pack(anchor="w", pady=(12, 0))

        controls = ttk.Frame(self.study_frame, style="App.TFrame")
        controls.pack(fill="x", pady=(18, 0))
        self.previous_button = ttk.Button(
            controls, text="←  Föregående", style="Secondary.TButton",
            command=self._previous,
        )
        self.previous_button.pack(side="left")
        self.next_button = ttk.Button(
            controls, text="Nästa fråga  →", style="Primary.TButton",
            command=self._next,
        )
        self.next_button.pack(side="right")
        ttk.Label(
            self.study_frame,
            text="Studiehjälp · Följ alltid aktuell TTJ och järnvägsföretagets säkerhetsbestämmelser.",
            style="Footer.TLabel",
        ).pack(anchor="w", pady=(16, 0))

    def _filter_modules(self, *_args: object) -> None:
        if not hasattr(self, "module_list"):
            return
        search_text = self.search_var.get().strip()
        query = "" if search_text == self.search_placeholder else search_text.casefold()
        for child in self.module_list.winfo_children():
            child.destroy()

        self.marked_module_status.config(
            text=f"{len(self.marked_questions)} markerade frågor"
        )
        marked_matches = not query or query in "marked markerade viktiga frågor".casefold()
        if marked_matches:
            self.marked_module_row.pack(
                fill="x", pady=(0, 9), padx=(0, 2), before=self.module_list_border
            )
        else:
            self.marked_module_row.pack_forget()
        visible = [
            item for item in self.modules
            if not query or query in f"{item.code} {item.title} {item.subtitle}".casefold()
        ]
        visible_count = len(visible) + int(marked_matches)
        self.module_count_label.config(
            text=f"{visible_count} AV {len(self.modules) + 1} MODULER"
            if query else (
                f"{len(self.modules) + 1} MODULER · "
                f"{sum(module.question_count for module in self.modules)} FRÅGOR"
            )
        )
        if not visible and not marked_matches:
            self._show_empty_modules()
            return

        for module in visible:
            self._render_module_row(module)

    def _open_marked_module(self, _event: tk.Event) -> None:
        module = TTJModule(
            id="__marked__",
            code="★",
            title="Markerade",
            subtitle="Dina extra viktiga frågor",
            file="",
            question_count=len(self.marked_questions),
        )
        self._select_module(module)

    def _show_empty_modules(self) -> None:
        ttk.Label(
            self.module_list, text="Inga moduler matchar sökningen.",
            foreground=self.COLORS["muted"], background=self.COLORS["background"],
            font=("Segoe UI", 11), padding=20,
        ).pack(fill="x")

    def _render_module_row(self, module: TTJModule) -> None:
        row = tk.Frame(
            self.module_list, bg=self.COLORS["white"], padx=14, pady=12,
            highlightthickness=1, highlightbackground=self.COLORS["border"],
            cursor="hand2",
        )
        row.pack(fill="x", pady=(0, 9), padx=(0, 2))
        code_label = tk.Label(
            row, text=module.code, width=7, height=2, bg="#EDF3FC",
            fg=self.COLORS["blue"], font=("Segoe UI", 10, "bold"),
        )
        code_label.pack(side="left", padx=(0, 13))
        copy = tk.Frame(row, bg=self.COLORS["white"])
        copy.pack(side="left", fill="x", expand=True)
        title_label = tk.Label(
            copy, text=module.title, anchor="w", bg=self.COLORS["white"],
            fg=self.COLORS["text"], font=("Segoe UI", 11, "bold"),
        )
        title_label.pack(fill="x")
        saved_position = self.progress.get(module.id)
        if saved_position is not None and saved_position < module.question_count - 1:
            status = (
                f"{module.subtitle} · fortsätt vid fråga "
                f"{saved_position + 1} av {module.question_count}"
            )
        else:
            status = f"{module.subtitle} · {module.question_count} frågor"
        subtitle_label = tk.Label(
            copy, text=status, anchor="w", bg=self.COLORS["white"],
            fg=self.COLORS["muted"], font=("Segoe UI", 9),
        )
        subtitle_label.pack(fill="x", pady=(3, 0))
        chevron = tk.Label(
            row, text="›", bg=self.COLORS["white"], fg="#8A9AAB",
            font=("Segoe UI", 18),
        )
        chevron.pack(side="right", padx=(8, 0))
        for widget in (row, code_label, copy, title_label, subtitle_label, chevron):
            widget.bind("<Button-1>", lambda _event, item=module: self._select_module(item))
            widget.bind(
                "<Enter>",
                lambda _event, item=row: item.configure(highlightbackground="#9AB5E8"),
            )
            widget.bind(
                "<Leave>",
                lambda _event, item=row: item.configure(
                    highlightbackground=self.COLORS["border"]
                ),
            )

    def _select_module(self, module: TTJModule) -> None:
        if module.id == "__marked__":
            if not self.marked_questions:
                messagebox.showinfo(
                    "Inga markerade frågor",
                    "Markera frågor i studieläget för att samla dem här.",
                    parent=self.root,
                )
                return
            marked_questions: list[QuizQuestion] = []
            self.marked_question_sources = {}
            for catalog_module in self.modules:
                try:
                    questions = load_questions(catalog_module)
                except (OSError, ValueError) as error:
                    messagebox.showerror(
                        "Kunde inte öppna modulen",
                        str(error),
                        parent=self.root,
                    )
                    return
                for question in questions:
                    if self._question_key(catalog_module.id, question.number) in self.marked_questions:
                        marked_questions.append(question)
                        self.marked_question_sources[len(marked_questions) - 1] = catalog_module.id
            if not marked_questions:
                messagebox.showinfo(
                    "Inga markerade frågor",
                    "De tidigare markerade frågorna hittades inte längre.",
                    parent=self.root,
                )
                return
            module = TTJModule(
                id="__marked__",
                code="★",
                title="Markerade",
                subtitle="Dina extra viktiga frågor",
                file="",
                question_count=len(marked_questions),
            )
            self.active_module = module
            self.questions = marked_questions
            self.position = 0
            self.header_title.config(text="TTJ")
            self.header_subtitle.config(text="Markerade frågor")
            self.back_button.pack(side="right", padx=(12, 0))
            self.picker_frame.pack_forget()
            self.study_frame.pack(fill="both", expand=True)
            self._show_question()
            return

        try:
            questions = load_questions(module)
        except (OSError, ValueError) as error:
            messagebox.showerror("Kunde inte öppna modulen", str(error), parent=self.root)
            return
        self.active_module = module
        self.questions = questions
        saved_position = self.progress.get(module.id, 0)
        self.position = min(saved_position, len(questions) - 1)
        self.header_title.config(text=f"TTJ {module.code}")
        self.header_subtitle.config(text=module.title)
        self.back_button.pack(side="right", padx=(12, 0))
        self.picker_frame.pack_forget()
        self.study_frame.pack(fill="both", expand=True)
        self._show_question()

    def _show_module_picker(self) -> None:
        self._save_progress()
        self.active_module = None
        self.study_frame.pack_forget()
        self.back_button.pack_forget()
        self.header_title.config(text="TTJ")
        self.header_subtitle.config(text="Välj modul att studera")
        self.picker_title.config(text="Välj en modul")
        self.picker_subtitle.config(
            text="Välj ett ämne för att börja eller fortsätta där du slutade."
        )
        self.picker_frame.pack(fill="both", expand=True)
        self._filter_modules()

    def _clear_search_placeholder(self, _event: tk.Event) -> None:
        if self.search_var.get() == self.search_placeholder:
            self.search_var.set("")
            self.search_entry.configure(fg=self.COLORS["text"])

    def _restore_search_placeholder(self, _event: tk.Event) -> None:
        if not self.search_var.get().strip():
            self.search_var.set(self.search_placeholder)
            self.search_entry.configure(fg="#94A1AF")

    def _show_question(self) -> None:
        if self.active_module is None or not self.questions:
            return
        question = self.questions[self.position]
        self.progress_label.config(
            text=f"Fråga {self.position + 1} av {len(self.questions)}"
        )
        if self.active_module.id == "__marked__":
            source_module_id = self.marked_question_sources.get(self.position)
            source_module = next(
                (item for item in self.modules if item.id == source_module_id),
                None,
            )
            source_code = source_module.code if source_module else "★"
        else:
            source_code = self.active_module.code
        self.source_label.config(
            text=f"MODUL {source_code} · FRÅGA {question.number}"
        )
        self.question_kicker.config(
            text="SJÄLVTEST"
        )
        self.question_number_label.config(text=f"FRÅGA {question.number:03d}")
        self.progress_bar.configure(maximum=len(self.questions), value=self.position + 1)
        self.question_label.config(text=question.prompt)
        self.answer_label.config(text=question.answer)
        self.question_image_label.pack_forget()
        self.question_image = None
        if question.image:
            image_path = RESOURCE_DIR / "images" / question.image
            try:
                if not re.fullmatch(r"[a-z0-9_.-]+", question.image):
                    raise OSError("Ogiltigt bildnamn")
                source_image = tk.PhotoImage(file=str(image_path))
                self.question_image = source_image.subsample(2, 2)
                self.question_image_label.configure(image=self.question_image)
                self.question_image_label.pack(
                    fill="x", pady=(18, 0), before=self.answer_hint,
                )
            except (OSError, tk.TclError):
                self.question_image_label.configure(image="", text=f"Bild kunde inte läsas: {question.image}")
                self.question_image_label.pack(
                    fill="x", pady=(18, 0), before=self.answer_hint,
                )
        self.answer_frame.pack_forget()
        self.answer_visible = False
        self.show_answer_button.config(text="Visa svar")
        self.previous_button.config(state="normal" if self.position > 0 else "disabled")
        self.next_button.config(
            text="Avsluta  →" if self.position == len(self.questions) - 1
            else "Nästa fråga  →"
        )
        if self.active_module.id == "__marked__":
            source_module_id = self.marked_question_sources.get(self.position)
        else:
            source_module_id = self.active_module.id
        key = self._question_key(source_module_id, question.number) if source_module_id else ""
        is_marked = key in self.marked_questions
        self.mark_button.config(fg="#D29A00" if is_marked else self.COLORS["muted"])
        self._save_progress()
        self.root.after_idle(self._resize_text)

    def _toggle_answer(self) -> None:
        if self.answer_visible:
            self.answer_frame.pack_forget()
            self.show_answer_button.config(text="＋  Visa svar")
        else:
            self.answer_frame.pack(fill="x", pady=(21, 0), before=self.show_answer_button)
            self.show_answer_button.config(text="−  Dölj svar")
        self.answer_visible = not self.answer_visible

    def _toggle_marked(self) -> None:
        if self.active_module is None or not self.questions:
            return
        question = self.questions[self.position]
        if self.active_module.id == "__marked__":
            source_module_id = self.marked_question_sources.get(self.position)
        else:
            source_module_id = self.active_module.id
        if not source_module_id:
            return
        key = self._question_key(source_module_id, question.number)
        if key in self.marked_questions:
            self.marked_questions.remove(key)
            if self.active_module.id == "__marked__":
                del self.questions[self.position]
                del self.marked_question_sources[self.position]
                remapped = {
                    index - (1 if index > self.position else 0): module_id
                    for index, module_id in self.marked_question_sources.items()
                }
                self.marked_question_sources = remapped
                if not self.questions:
                    self._save_marked_questions()
                    self._show_module_picker()
                    messagebox.showinfo(
                        "Markerade frågor",
                        "Det finns inga markerade frågor kvar.",
                        parent=self.root,
                    )
                    return
                self.position = min(self.position, len(self.questions) - 1)
        else:
            self.marked_questions.add(key)
        self._save_marked_questions()
        self._show_question()
        self._filter_modules()

    def _resize_text(self, _event: tk.Event | None = None) -> None:
        question_width = self.question_label.master.winfo_width()
        available = max(300, (question_width - 44) if question_width > 1 else self.root.winfo_width() - 190)
        card_width = self.card.winfo_width()
        text_width = max(320, card_width - 60) if card_width > 1 else available
        self.question_label.configure(wraplength=available)
        self.answer_label.configure(wraplength=max(280, text_width - 36))
        self.answer_hint.configure(wraplength=text_width)

    def _previous(self) -> None:
        if self.position > 0:
            self.position -= 1
            self._show_question()

    def _next(self) -> None:
        if self.active_module is None:
            return
        if self.position >= len(self.questions) - 1:
            completed_title = self.active_module.title
            self.position = 0
            self._show_module_picker()
            messagebox.showinfo(
                "Självtest klart",
                f"Du har gått igenom alla frågor i {completed_title}.",
                parent=self.root,
            )
            return
        self.position += 1
        self._show_question()

    def _escape_to_picker(self, _event: tk.Event) -> None:
        if self.active_module is not None:
            self._show_module_picker()


def main() -> None:
    root = tk.Tk()
    try:
        QuizApp(root)
    except (OSError, ValueError) as error:
        messagebox.showerror("Kunde inte starta självtestet", str(error), parent=root)
        root.destroy()
        raise
    root.mainloop()


if __name__ == "__main__":
    main()
