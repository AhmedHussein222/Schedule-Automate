import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from main_controller import run_scheduler, should_continue
from scheduler.form_handler import delete_lecture


class ShouldContinueTests(unittest.TestCase):
    def test_yes_answers_continue(self):
        for answer in ["y", "Y", "yes", "YES", "نعم", "ن"]:
            with self.subTest(answer=answer):
                self.assertTrue(should_continue(answer))

    def test_no_answers_stop(self):
        for answer in ["n", "no", "لا", "0", ""]:
            with self.subTest(answer=answer):
                self.assertFalse(should_continue(answer))


class RunSchedulerTests(unittest.TestCase):
    @patch("main_controller.submit_lecture")
    @patch("main_controller.fill_course")
    @patch("main_controller.load_excel")
    @patch("main_controller.open_schedule_page")
    @patch("main_controller.login")
    @patch("main_controller.create_driver")
    def test_run_scheduler_reports_progress(self, create_driver, login, open_schedule_page, load_excel, fill_course, submit_lecture):
        driver = MagicMock()
        create_driver.return_value = driver
        load_excel.return_value = [SimpleNamespace(course="CS101")]

        messages = []
        run_scheduler("schedule.xlsx", "register", progress_callback=messages.append)

        self.assertTrue(any("جاري معالجة" in message for message in messages))


class DeleteLectureTests(unittest.TestCase):
    @patch("scheduler.form_handler.wait_for_updatepanel")
    @patch("scheduler.form_handler.get_wait")
    def test_delete_lecture_clicks_delete_button_and_accepts_alert(self, get_wait, wait_for_updatepanel):
        driver = MagicMock()
        wait = MagicMock()
        get_wait.return_value = wait

        checkbox = MagicMock()
        delete_button = MagicMock()
        alert = MagicMock()
        wait.until.side_effect = [checkbox, delete_button, alert]

        lecture = SimpleNamespace(day="الاحد", start="08:00", end="09:00")

        delete_lecture(driver, lecture)

        driver.execute_script.assert_any_call("arguments[0].click();", delete_button)
        alert.accept.assert_called_once()
        wait_for_updatepanel.assert_called_once_with(driver)


if __name__ == "__main__":
    unittest.main()
