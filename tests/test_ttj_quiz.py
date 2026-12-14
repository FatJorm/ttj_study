import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import ttj_quiz


PROJECT_ROOT = Path(ttj_quiz.__file__).resolve().parent


def make_module(module_id="test-module", question_count=1):
    return ttj_quiz.TTJModule(
        id=module_id,
        code="T",
        title="Test module",
        subtitle="Test subtitle",
        file=f"./modules/{module_id}.txt",
        question_count=question_count,
    )


class CatalogTests(unittest.TestCase):
    def test_project_catalog_has_all_expected_modules(self):
        modules = ttj_quiz.load_catalog()

        self.assertEqual(len(modules), 35)
        self.assertEqual(sum(module.question_count for module in modules), 1142)
        self.assertEqual(next(m.question_count for m in modules if m.id == "01-termer"), 69)
        self.assertEqual(next(m.question_count for m in modules if m.id == "03-signaler-gemensamma-regler"), 17)
        self.assertEqual(next(m.question_count for m in modules if m.id == "08hm-tagfard-system-h-m"), 223)
        self.assertEqual(next(m.question_count for m in modules if m.id == "situationer"), 81)
        self.assertEqual(next(m.question_count for m in modules if m.id == "atc"), 49)
        self.assertEqual(modules[-1].id, "situationer")
        self.assertEqual(len({module.id for module in modules}), len(modules))
        for module in modules:
            with self.subTest(module=module.id):
                self.assertRegex(module.id, r"^[a-z0-9-]+$")
                self.assertTrue((ttj_quiz.MODULES_DIR / f"{module.id}.txt").is_file())

    def test_project_question_banks_all_match_catalog_counts(self):
        for module in ttj_quiz.load_catalog():
            with self.subTest(module=module.id):
                questions = ttj_quiz.load_questions(module)
                self.assertEqual(len(questions), module.question_count)
                self.assertTrue(all(question.prompt for question in questions))
                self.assertTrue(all(question.answer for question in questions))

    def test_atc_question_images_exist_in_gui_resource_directory(self):
        module = next(item for item in ttj_quiz.load_catalog() if item.id == "atc")
        questions = ttj_quiz.load_questions(module)

        image_names = [question.image for question in questions if question.image]

        self.assertEqual(len(image_names), 6)
        for image_name in image_names:
            with self.subTest(image=image_name):
                self.assertTrue((ttj_quiz.RESOURCE_DIR / "images" / image_name).is_file())

    def test_signal_question_images_exist_in_gui_resource_directory(self):
        module = next(
            item
            for item in ttj_quiz.load_catalog()
            if item.id == "03-signaler-gemensamma-regler"
        )
        questions = ttj_quiz.load_questions(module)

        image_names = [question.image for question in questions if question.image]

        self.assertEqual(len(image_names), 2)
        for image_name in image_names:
            with self.subTest(image=image_name):
                self.assertTrue((ttj_quiz.RESOURCE_DIR / "images" / image_name).is_file())

    def test_question_banks_match_all_app_copies(self):
        for module_id in (
            "01-termer",
            "03-signaler-gemensamma-regler",
            "08hm-tagfard-system-h-m",
            "atc",
            "situationer",
        ):
            source = ttj_quiz.MODULES_DIR / f"{module_id}.txt"
            app_copies = (
                *((PROJECT_ROOT / "TTJ" / "Situationer" / "fragor-svar.txt",)
                  if module_id == "situationer" else ()),
                PROJECT_ROOT / "ttj-android-app" / "modules" / f"{module_id}.txt",
                PROJECT_ROOT / "ttj-android-app-native" / "app" / "src" / "main" / "assets"
                / "modules" / f"{module_id}.txt",
                PROJECT_ROOT / "TTJ" / "_gemensamt" / "android-pwa-kallkod" / "modules"
                / f"{module_id}.txt",
            )
            for app_copy in app_copies:
                with self.subTest(module=module_id, path=app_copy):
                    self.assertEqual(app_copy.read_bytes(), source.read_bytes())

    def test_situationer_is_last_in_every_app_catalog(self):
        catalogs = (
            PROJECT_ROOT / "ttj_study-pwa" / "modules.json",
            PROJECT_ROOT / "ttj-android-app" / "modules.json",
            PROJECT_ROOT / "ttj-android-app-native" / "app" / "src" / "main"
            / "assets" / "modules.json",
            PROJECT_ROOT / "TTJ" / "_gemensamt" / "android-pwa-kallkod"
            / "modules.json",
        )
        for catalog_path in catalogs:
            with self.subTest(path=catalog_path):
                catalog = json.loads(catalog_path.read_text(encoding="utf-8-sig"))
                self.assertEqual(catalog["modules"][-1]["id"], "situationer")
                self.assertEqual(catalog["modules"][-1]["questionCount"], 81)

    def test_situationer_signal_scenarios_cover_orders_and_stop_permission(self):
        module = next(item for item in ttj_quiz.load_catalog() if item.id == "situationer")
        questions = {question.number: question for question in ttj_quiz.load_questions(module)}
        self.assertEqual(list(questions), list(range(1, 82)))
        for number, signal in {
            21: "infartssignal", 23: "mellansignal", 25: "utfartsblocksignal",
            27: "mellanblocksignal", 30: "växlingsdvärgsignal",
            32: "skyddsstopplykta", 34: "slutpunktsstopplykta",
            36: "brosignal", 38: "skredvarningsstopplykta",
            40: "huvudljussignal", 41: "försignal", 43: "riktningssignal",
            45: "riktningsförsignal", 47: "V-försignal", 49: "V-signal",
            58: "huvuddvärgsignal", 59: "medgivandedvärgsignal",
        }.items():
            with self.subTest(number=number):
                self.assertIn(signal, questions[number].prompt)
        self.assertIn("inte i sig ett stoppassagemedgivande", questions[40].answer)
        self.assertIn("inte detta medgivande", questions[57].answer)

    def test_situationer_covers_10hms_shunting_special_cases(self):
        module = next(item for item in ttj_quiz.load_catalog() if item.id == "situationer")
        questions = {q.number: q for q in ttj_quiz.load_questions(module)}
        expected_topics = {
            62: "sidospår",
            64: "huvudsignal",
            67: "dvärgsignal",
            68: "obehörigt",
            69: "växlingsområdet",
            71: "växlingsgränsen",
            74: "uppsikt",
            75: "växlingsvall",
            76: "redskap",
            77: "D-skydd",
            79: "system M",
            80: "system M",
            81: "system S",
        }
        for number, topic in expected_topics.items():
            with self.subTest(question=number):
                self.assertIn(topic, questions[number].prompt)

    def test_situation_signal_images_are_available_in_all_apps(self):
        module = next(item for item in ttj_quiz.load_catalog() if item.id == "situationer")
        questions = {q.number: q for q in ttj_quiz.load_questions(module)}
        expected = {
            "huvudsignal-stopp.png": (2, 3, 21, 22, 23, 24, 25, 26, 27, 56),
            "huvudsignal-kor.png": (28, 40),
            "dvargsignal-stopp.png": (30, 31),
            "skyddsstopplykta.png": (32, 33),
            "slutpunktsstopplykta.png": (34, 35),
            "brosignal-stopp.png": (36, 37),
            "brosignal-passera.png": (29,),
            "skredvarningsstopplykta.png": (38, 39),
            "forsignal-vanta-kor.png": (42,),
            "riktningssignal.png": (44,),
            "vsignal-stopp.png": (7, 52),
            "vforsignal-passera.png": (49,),
            "huvuddvargsignal-felaktig.png": (57, 61),
        }
        for image, numbers in expected.items():
            for number in numbers:
                with self.subTest(question=number):
                    self.assertEqual(questions[number].image, image)
        self.assertEqual(
            {q.image for q in questions.values() if q.image}, set(expected)
        )
        image_paths = (
            PROJECT_ROOT / "ttj_study-pwa" / "images",
            PROJECT_ROOT / "ttj-android-app" / "images",
            PROJECT_ROOT / "ttj-android-app-native" / "app" / "src" / "main" / "assets" / "images",
            PROJECT_ROOT / "TTJ" / "_gemensamt" / "android-pwa-kallkod" / "images",
        )
        for image in expected:
            reference = (image_paths[0] / image).read_bytes()
            self.assertTrue(reference.startswith(b"\x89PNG\r\n\x1a\n"))
            for directory in image_paths:
                with self.subTest(image=image, path=directory):
                    self.assertEqual((directory / image).read_bytes(), reference)
                    self.assertIn(image, (directory.parent / "sw.js").read_text(encoding="utf-8"))

    def test_catalog_rejects_empty_module_list(self):
        with tempfile.TemporaryDirectory() as directory:
            catalog_file = Path(directory) / "modules.json"
            catalog_file.write_text('{"modules": []}', encoding="utf-8")
            with patch.object(ttj_quiz, "CATALOG_FILE", catalog_file):
                with self.assertRaisesRegex(ValueError, "inga moduler"):
                    ttj_quiz.load_catalog()

    def test_catalog_reports_invalid_json(self):
        with tempfile.TemporaryDirectory() as directory:
            catalog_file = Path(directory) / "modules.json"
            catalog_file.write_text("{", encoding="utf-8")
            with patch.object(ttj_quiz, "CATALOG_FILE", catalog_file):
                with self.assertRaisesRegex(ValueError, "modullistan"):
                    ttj_quiz.load_catalog()

    def test_catalog_reports_missing_fields(self):
        with tempfile.TemporaryDirectory() as directory:
            catalog_file = Path(directory) / "modules.json"
            catalog_file.write_text(
                json.dumps({"modules": [{"id": "incomplete"}]}),
                encoding="utf-8",
            )
            with patch.object(ttj_quiz, "CATALOG_FILE", catalog_file):
                with self.assertRaisesRegex(ValueError, "modullistan"):
                    ttj_quiz.load_catalog()


class QuestionParserTests(unittest.TestCase):
    def write_questions(self, directory, module, text):
        modules_dir = Path(directory) / "modules"
        modules_dir.mkdir(exist_ok=True)
        (modules_dir / f"{module.id}.txt").write_text(text, encoding="utf-8")
        return patch.object(ttj_quiz, "MODULES_DIR", modules_dir)

    def test_parses_answers_and_nested_details(self):
        module = make_module(question_count=2)
        text = (
            "1. First question?\n"
            "    a. First answer\n"
            "        1. First detail\n"
            "        More detail\n"
            "    b. Second answer\n"
            "2. Second question?\n"
            "    a. Final answer\n"
        )
        with tempfile.TemporaryDirectory() as directory:
            patch_modules = self.write_questions(directory, module, text)
            with patch_modules:
                questions = ttj_quiz.load_questions(module)

        self.assertEqual(
            questions,
            [
                ttj_quiz.QuizQuestion(
                    1,
                    "First question?",
                    "First answer (First detail; More detail) • Second answer",
                ),
                ttj_quiz.QuizQuestion(2, "Second question?", "Final answer"),
            ],
        )

    def test_parses_tabs_as_four_space_indentation(self):
        module = make_module()
        text = "1. Question?\n\ta. Answer\n"
        with tempfile.TemporaryDirectory() as directory:
            patch_modules = self.write_questions(directory, module, text)
            with patch_modules:
                questions = ttj_quiz.load_questions(module)

        self.assertEqual(questions[0].answer, "Answer")

    def test_parses_optional_question_image(self):
        module = make_module()
        text = "1. Which panel is shown?\n    [image: atc-panel.png|ATC panel]\n    a. The test panel\n"
        with tempfile.TemporaryDirectory() as directory:
            modules_dir = Path(directory) / "modules"
            modules_dir.mkdir()
            (modules_dir / "images").mkdir()
            patch_modules = self.write_questions(directory, module, text)
            with patch_modules:
                questions = ttj_quiz.load_questions(module)
        self.assertEqual(questions[0].image, "atc-panel.png")

    def test_rejects_question_without_answer(self):
        module = make_module()
        with tempfile.TemporaryDirectory() as directory:
            patch_modules = self.write_questions(directory, module, "1. No answer?\n")
            with patch_modules:
                with self.assertRaisesRegex(ValueError, "saknar svar"):
                    ttj_quiz.load_questions(module)

    def test_rejects_question_count_mismatch(self):
        module = make_module(question_count=2)
        with tempfile.TemporaryDirectory() as directory:
            patch_modules = self.write_questions(
                directory, module, "1. Question?\n    a. Answer\n"
            )
            with patch_modules:
                with self.assertRaisesRegex(ValueError, "väntade 2 frågor"):
                    ttj_quiz.load_questions(module)

    def test_rejects_invalid_module_id(self):
        module = make_module(module_id="../outside")
        with self.assertRaisesRegex(ValueError, "Ogiltigt modul-ID"):
            ttj_quiz.load_questions(module)

    def test_reports_missing_question_file(self):
        module = make_module()
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(ttj_quiz, "MODULES_DIR", Path(directory)):
                with self.assertRaisesRegex(OSError, "Kunde inte läsa frågefilen"):
                    ttj_quiz.load_questions(module)


class ProgressTests(unittest.TestCase):
    def test_missing_progress_starts_empty(self):
        app = object.__new__(ttj_quiz.QuizApp)
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(ttj_quiz, "PROGRESS_FILE", Path(directory) / "missing.json"):
                self.assertEqual(app._load_progress(), {})

    def test_loads_valid_progress_and_ignores_invalid_entries(self):
        app = object.__new__(ttj_quiz.QuizApp)
        with tempfile.TemporaryDirectory() as directory:
            progress_file = Path(directory) / "progress.json"
            progress_file.write_text(
                json.dumps({"01-termer": 4, "bad": -1, "bool": True}),
                encoding="utf-8",
            )
            with patch.object(ttj_quiz, "PROGRESS_FILE", progress_file):
                self.assertEqual(app._load_progress(), {"01-termer": 4})

    def test_invalid_progress_warns_and_starts_empty(self):
        app = object.__new__(ttj_quiz.QuizApp)
        app.root = object()
        with tempfile.TemporaryDirectory() as directory:
            progress_file = Path(directory) / "progress.json"
            progress_file.write_text("not json", encoding="utf-8")
            with (
                patch.object(ttj_quiz, "PROGRESS_FILE", progress_file),
                patch.object(ttj_quiz.messagebox, "showwarning") as showwarning,
            ):
                self.assertEqual(app._load_progress(), {})
        showwarning.assert_called_once()

    def test_saves_current_module_position(self):
        app = object.__new__(ttj_quiz.QuizApp)
        app.active_module = make_module()
        app.progress = {}
        app.position = 3
        app.root = object()
        with tempfile.TemporaryDirectory() as directory:
            progress_file = Path(directory) / "progress.json"
            with patch.object(ttj_quiz, "PROGRESS_FILE", progress_file):
                app._save_progress()
            self.assertEqual(
                json.loads(progress_file.read_text(encoding="utf-8")),
                {"test-module": 3},
            )


class NavigationTests(unittest.TestCase):
    def make_app(self, position=0, question_count=2):
        app = object.__new__(ttj_quiz.QuizApp)
        app.active_module = make_module(question_count=question_count)
        app.questions = [
            ttj_quiz.QuizQuestion(index + 1, f"Question {index + 1}", "Answer")
            for index in range(question_count)
        ]
        app.position = position
        app.root = object()
        app.rendered = 0
        app.picker_shown = False
        app._show_question = lambda: setattr(app, "rendered", app.rendered + 1)
        app._show_module_picker = lambda: setattr(app, "picker_shown", True)
        return app

    def test_next_advances_and_renders_question(self):
        app = self.make_app()

        app._next()

        self.assertEqual(app.position, 1)
        self.assertEqual(app.rendered, 1)

    def test_previous_moves_back_but_not_before_first_question(self):
        app = self.make_app(position=1)

        app._previous()
        app._previous()

        self.assertEqual(app.position, 0)
        self.assertEqual(app.rendered, 1)

    def test_next_finishes_module_on_last_question(self):
        app = self.make_app(position=1)
        with patch.object(ttj_quiz.messagebox, "showinfo") as showinfo:
            app._next()

        self.assertTrue(app.picker_shown)
        self.assertEqual(app.position, 0)
        showinfo.assert_called_once()

    def test_next_does_nothing_without_active_module(self):
        app = self.make_app()
        app.active_module = None

        app._next()

        self.assertEqual(app.position, 0)
        self.assertEqual(app.rendered, 0)


if __name__ == "__main__":
    unittest.main()
