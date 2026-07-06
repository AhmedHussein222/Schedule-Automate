# scheduler/form_handler.py

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException
from core.waits import get_wait
from scheduler.grid_engine import generate_checkbox_ids
from scheduler.grid_handler import select_lecture_time
from selenium.webdriver.common import by



def submit_lecture(driver):
    wait = get_wait(driver)

    save_btn = wait.until(
        EC.element_to_be_clickable(
            (By.ID, "ctl00_cntphmaster_btnSave")  # ✏️ عدّل ID لو مختلف
        )
    )

    driver.execute_script("arguments[0].click();", save_btn)

    # انتظر انتهاء UpdatePanel بعد الحفظ
    wait.until(
        lambda d: d.execute_script(
            "return !Sys.WebForms.PageRequestManager.getInstance().get_isInAsyncPostBack();"
        )
    )
# =========================
# Utils

def wait_for_updatepanel(driver, timeout=10):
    """
    Wait until ASP.NET UpdatePanel async postback finishes
    """
    WebDriverWait(driver, timeout).until(
        lambda d: d.execute_script(
            "return !Sys.WebForms.PageRequestManager.getInstance().get_isInAsyncPostBack();"
        )
    )

# =========================


# =========================
# Main Form Handler
def select_with_wait(driver, select_id, text, startswith_only=False):

    wait = get_wait(driver)

    # ✅ انتظر انتهاء أي PostBack سابق
    try:
        wait_for_updatepanel(driver)
    except Exception:
        pass

    # ✅ presence فقط (وليس clickable)
    dropdown = wait.until(
        EC.presence_of_element_located((By.ID, select_id))
    )

    sel = Select(dropdown)
    target = str(text).strip()

    # 1️⃣ Exact match
    try:
        sel.select_by_visible_text(target)
        wait_for_updatepanel(driver)
        return
    except NoSuchElementException:
        pass

    # 2️⃣ Partial / startswith
    for opt in sel.options:
        opt_text = opt.text.strip()

        if startswith_only:
            if opt_text.startswith(target):
                sel.select_by_value(opt.get_attribute("value"))
                wait_for_updatepanel(driver)
                return
        else:
            if (
                opt_text == target
                or opt_text.startswith(target)
                or target in opt_text
            ):
                sel.select_by_value(opt.get_attribute("value"))
                wait_for_updatepanel(driver)
                return

    raise Exception(f"❌ '{text}' not found in select '{select_id}'")

def fill_course(driver, lecture):


    wait = get_wait(driver)

    # 1️⃣ Course
    select_with_wait(
        driver,
        "ctl00_cntphmaster_drpEdCourseSlot",
        lecture.course
    )

    # 2️⃣ Faculty
    if getattr(lecture, "faculty", None):
        try:
            select_with_wait(
                driver,
                "ctl00_cntphmaster_drpFacSlot",
                lecture.faculty
            )
        except Exception:
            pass
    # 3️⃣ Faculty Building
    if getattr(lecture, "faculty_building", None):
        try:
            select_with_wait(
                driver,
                "ctl00_cntphmaster_drpFacultyForBulding",
                lecture.faculty_building
            )
        except Exception:
            pass
    # 3️⃣ Teaching Method (startswith ONLY)
   # 3) اختر طريقة التدريس إن توفرت
    if getattr(lecture, "teaching_method", None):
        try:
            select_with_wait(
                driver,
                "ctl00_cntphmaster_drpCourse_Topic_TchngMethodSlot",
                lecture.teaching_method,
                startswith_only=True  # ⭐ مهم جدًا
            )
        except Exception as e:
            print("❌ Teaching method failed:", e)

    # 4️⃣ Instructor (search + checkbox)
    instructor = getattr(lecture, "instructor", None)
    if instructor:
        try:
            search = wait.until(
                EC.presence_of_element_located(
                    (By.ID, "ctl00_cntphmaster_txtSearchMember")
                )
            )
            search.clear()
            search.send_keys(instructor)

            # trigger async postback
            driver.execute_script(
                "arguments[0].dispatchEvent(new Event('change'))",
                search
            )

            wait_for_updatepanel(driver)

            label = wait.until(
                EC.element_to_be_clickable((
                    By.XPATH,
                    f"//label[contains(normalize-space(.), '{instructor}')]"
                ))
            )

            checkbox = label.find_element(
                By.XPATH,
                "./preceding-sibling::input[1]"
            )

            driver.execute_script("""
                arguments[0].scrollIntoView({block: 'center'});
                arguments[0].checked = true;
                arguments[0].dispatchEvent(new Event('change'));
                arguments[0].dispatchEvent(new Event('click'));
            """, checkbox)

            wait_for_updatepanel(driver)

        except Exception as e:
            print("❌ Instructor selection failed:", e)

    # 5️⃣ Hall Type
    if getattr(lecture, "hall_type", None):
        try:
            select_with_wait(
                driver,
                "ctl00_cntphmaster_drpScTypeHalls",
                lecture.hall_type
            )
        except Exception:
            pass

    # 6️⃣ Hall (search + radio)
    if getattr(lecture, "hall", None):
        try:
            hall_search = wait.until(
                EC.presence_of_element_located(
                    (By.ID, "ctl00_cntphmaster_txtHallSearch")
                )
            )
            hall_search.clear()
            hall_search.send_keys(lecture.hall)

            driver.execute_script(
                "arguments[0].dispatchEvent(new Event('change'))",
                hall_search
            )

            wait_for_updatepanel(driver)

            radio = wait.until(
                EC.element_to_be_clickable((
                    By.XPATH,
                    f"//tr[.//span[starts-with(normalize-space(.), '{lecture.hall}')]]"
                    "//input[contains(@id,'rb_Select')]"
                ))
            )

            driver.execute_script("""
                arguments[0].scrollIntoView({block: 'center'});
                arguments[0].checked = true;
                arguments[0].dispatchEvent(new Event('change'));
                arguments[0].dispatchEvent(new Event('click'));
            """, radio)

            wait_for_updatepanel(driver)

        except Exception as e:
            print("❌ Hall selection failed:", e)
# =========================

def register(driver, lecture, progress_callback=None, approval_callback=None):
    select_lecture_time(driver, lecture)
    driver.find_element(by.By.ID, "ctl00_cntphmaster_btnRefresh").click()
    fill_course(driver, lecture)
    if approval_callback:
        approval_callback(lecture)
    driver.find_element(by.By.ID, "ctl00_cntphmaster_SubmitSchedule").click()
    if progress_callback:
        progress_callback(f"تم حفظ المحاضرة: {getattr(lecture, 'course', lecture)}", needs_approval=False)
    get_wait(driver).until(
        lambda d: d.execute_script(
            "return !Sys.WebForms.PageRequestManager.getInstance().get_isInAsyncPostBack();"
        )
    )
    
def delete_lecture(driver, lecture):
    wait = get_wait(driver)

    ids = generate_checkbox_ids(
        lecture.day,
        lecture.start,
        lecture.end,
    )

    if not ids:
        raise Exception("لا توجد خانات لحذفها: اليوم أو الوقت غير صحيح")

    for checkbox_id in ids:
        wait_for_updatepanel(driver)

        id_parts = checkbox_id.split("_") 
    
        # ctl00_cntphmaster_grdScheduleCourses_ctl09_Wedensday
        # ctl00_cntphmaster_grdScheduleCourses_ctl09_delete_Wednesday
        if id_parts[-1] == "Wedensday":
            delete_id = "_".join(id_parts[:-1] + [f"delete_Wednesday"])
        else:
            delete_id = "_".join(id_parts[:-1] + [f"delete_{id_parts[-1]}"])

        try:
            delete_buttons = driver.find_elements(By.ID, delete_id)
            if not delete_buttons:
                continue
            driver.execute_script("arguments[0].click();", delete_buttons[0])
        except Exception:
            continue

        try:
            alert = wait.until(EC.alert_is_present())
            alert.accept()
            wait_for_updatepanel(driver)
        except Exception:
            continue

def update_lecture(driver, lecture, progress_callback=None, approval_callback=None):
    # 1️⃣ Delete the existing lecture
    delete_lecture(driver, lecture)

    # 2️⃣ Fill the form with new details
    register(driver, lecture, progress_callback, approval_callback)

  