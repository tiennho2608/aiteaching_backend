"""
Chạy từ thư mục grade1-backend:
    python add_week1_lessons.py
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from extensions import db
from models.models import Subject, Lesson, QuizQuestion

app = create_app()

with app.app_context():

    math = Subject.query.filter_by(name='Toán').first()
    if not math:
        print("❌ Không tìm thấy môn Toán!")
        sys.exit(1)

    # Xóa progress, câu hỏi, lesson cũ Tuần 1 (đúng thứ tự để tránh NULL constraint)
    from models.models import LessonProgress
    old = Lesson.query.filter_by(subject_id=math.id, week_number=1).all()
    for l in old:
        LessonProgress.query.filter_by(lesson_id=l.id).delete()
        QuizQuestion.query.filter_by(lesson_id=l.id).delete()
        db.session.delete(l)
    db.session.flush()

    # Shift order các tuần 2-35 lên +4 để nhường chỗ cho 5 bài mới
    later = Lesson.query.filter(
        Lesson.subject_id == math.id,
        Lesson.week_number >= 2
    ).all()
    for l in later:
        l.order = l.order + 4
    db.session.flush()

    # ── Bài 1: Quiz nhận biết số 1-5 ──
    b1 = Lesson(subject_id=math.id, title="Tuần 1 - Bài 1: Nhận biết số 1-5 🔢",
                content="Hãy nhìn các ngón tay! ✋ Một bàn tay có 5 ngón. "
                        "1️⃣=MỘT, 2️⃣=HAI, 3️⃣=BA, 4️⃣=BỐN, 5️⃣=NĂM. Đếm cùng cô nhé!",
                order=1, week_number=1, lesson_type="quiz", difficulty=1, xp_reward=10)
    db.session.add(b1)
    db.session.flush()
    for q, opts, ans, expl in [
        ("🖐️ Một bàn tay có mấy ngón?",       ["3","4","5","6"], 2, "Một bàn tay có đúng 5 ngón tay!"),
        ("Số nào đến sau số 2?",                ["1","2","3","4"], 2, "1→2→3. Số 3 đến sau số 2!"),
        ("🍎🍎🍎 Có mấy quả táo?",             ["1","2","3","4"], 2, "Đếm: 1,2,3. Có 3 quả táo!"),
        ("Số liền trước số 5 là số mấy?",       ["3","4","5","6"], 1, "4 đứng ngay trước 5!"),
        ("🌟🌟 Có mấy ngôi sao?",               ["1","2","3","4"], 1, "Đếm: 1,2. Có 2 ngôi sao!"),
    ]:
        db.session.add(QuizQuestion(lesson_id=b1.id, question=q,
            options=json.dumps(opts, ensure_ascii=False), correct_answer=ans, explanation=expl))

    # ── Bài 2: Điền số vào chỗ trống ──
    b2 = Lesson(subject_id=math.id, title="Tuần 1 - Bài 2: Điền số còn thiếu ✏️",
                content="Nhìn dãy số và điền số còn thiếu vào chỗ trống! "
                        "Ví dụ: 1, 2, ___, 4 → điền 3. Đọc to khi điền nhé! 🗣️",
                order=2, week_number=1, lesson_type="fill_blank", difficulty=1, xp_reward=10)
    db.session.add(b2)
    db.session.flush()
    for q, opts, expl in [
        ("1, 2, ___, 4, 5",   ["3"],    "Dãy tăng dần: 1→2→3→4→5"),
        ("___, 2, 3, 4, 5",   ["1"],    "Số bắt đầu dãy 1-5 là số 1!"),
        ("1, 2, 3, ___, 5",   ["4"],    "1→2→3→4→5. Số thứ tư là 4!"),
        ("2, ___, 4",         ["3"],    "Số nằm giữa 2 và 4 là số 3!"),
        ("___, 3, ___, 5",    ["2","4"],"2→3→4→5. Điền 2 và 4!"),
    ]:
        db.session.add(QuizQuestion(lesson_id=b2.id, question=q,
            options=json.dumps(opts, ensure_ascii=False), correct_answer=0, explanation=expl))

    # ── Bài 3: Kéo thả ghép đôi ──
    b3 = Lesson(subject_id=math.id, title="Tuần 1 - Bài 3: Ghép số với đồ vật 🎯",
                content="Ghép mỗi số với nhóm đồ vật có số lượng tương ứng! "
                        "Kéo nhóm đồ vật thả vào đúng số nhé! 🖱️",
                order=3, week_number=1, lesson_type="drag_drop", difficulty=1, xp_reward=15)
    db.session.add(b3)
    db.session.flush()
    for q, pairs in [
        ("Ghép số với nhóm đồ vật!", [
            {"left":"1","right":"🍎"},
            {"left":"2","right":"🍎🍎"},
            {"left":"3","right":"⭐⭐⭐"},
            {"left":"4","right":"🌸🌸🌸🌸"},
            {"left":"5","right":"🎈🎈🎈🎈🎈"},
        ]),
        ("Ghép số với nhóm con vật!", [
            {"left":"1","right":"🦊"},
            {"left":"2","right":"🐸🐸"},
            {"left":"3","right":"🐱🐱🐱"},
            {"left":"4","right":"🐰🐰🐰🐰"},
            {"left":"5","right":"🐶🐶🐶🐶🐶"},
        ]),
    ]:
        db.session.add(QuizQuestion(lesson_id=b3.id, question=q,
            options=json.dumps(pairs, ensure_ascii=False), correct_answer=0,
            explanation="Đếm số đồ vật rồi ghép với số tương ứng!"))

    # ── Bài 4: Mini game đếm nhanh ──
    b4 = Lesson(subject_id=math.id, title="Tuần 1 - Bài 4: Trò chơi đếm nhanh 🎮",
                content="Đếm nhanh các đồ vật xuất hiện! Em có 5 giây để chọn đáp án. ⏱️",
                order=4, week_number=1, lesson_type="counting_game", difficulty=1, xp_reward=15)
    db.session.add(b4)
    db.session.flush()
    for q, opts, ans, expl in [
        ("🍎🍎🍎🍎",       ["2","3","4","5"], 2, "Đếm: 1,2,3,4. Có 4 quả táo!"),
        ("⭐⭐⭐",          ["1","2","3","4"], 2, "Đếm: 1,2,3. Có 3 ngôi sao!"),
        ("🐱🐱🐱🐱🐱",    ["3","4","5","6"], 2, "Đếm: 1,2,3,4,5. Có 5 con mèo!"),
        ("🎈🎈",           ["1","2","3","4"], 1, "Đếm: 1,2. Có 2 quả bóng!"),
        ("🌸🌸🌸🌸",      ["2","3","4","5"], 2, "Đếm: 1,2,3,4. Có 4 bông hoa!"),
    ]:
        db.session.add(QuizQuestion(lesson_id=b4.id, question=q,
            options=json.dumps(opts, ensure_ascii=False), correct_answer=ans, explanation=expl))

    # ── Bài 5: Quiz tổng kết ──
    b5 = Lesson(subject_id=math.id, title="Tuần 1 - Bài 5: Ôn tập tổng kết 🏆",
                content="Em đã học xong Tuần 1! Kiểm tra lại kiến thức nào. Cố đạt 100% nhé! 🌟",
                order=5, week_number=1, lesson_type="quiz", difficulty=1, xp_reward=20)
    db.session.add(b5)
    db.session.flush()
    for q, opts, ans, expl in [
        ("Số nào lớn nhất trong: 1, 3, 5, 2?",        ["1","3","2","5"],              3, "5 là số lớn nhất trong dãy 1-5!"),
        ("🍌🍌🍌🍌🍌 Có mấy quả chuối?",             ["3","4","5","6"],              2, "Đếm: 1,2,3,4,5. Có 5 quả!"),
        ("Số nào nhỏ nhất trong: 4, 2, 5, 1?",        ["4","2","1","5"],              2, "1 là số nhỏ nhất!"),
        ("Điền số tiếp theo: 3, 4, ___",               ["3","4","5","6"],              2, "3→4→5!"),
        ("🐶🐶 và 🐱🐱🐱 — Nhóm nào nhiều hơn?",     ["Chó","Mèo","Bằng nhau","?"], 1, "2<3 nên mèo nhiều hơn!"),
    ]:
        db.session.add(QuizQuestion(lesson_id=b5.id, question=q,
            options=json.dumps(opts, ensure_ascii=False), correct_answer=ans, explanation=expl))

    db.session.commit()
    print("✅ Đã thêm 5 bài cho Tuần 1!")
    print(f"   Bài 1 (id={b1.id}): Quiz nhận biết số 1-5")
    print(f"   Bài 2 (id={b2.id}): Điền số vào chỗ trống")
    print(f"   Bài 3 (id={b3.id}): Kéo thả ghép đôi")
    print(f"   Bài 4 (id={b4.id}): Đếm nhanh")
    print(f"   Bài 5 (id={b5.id}): Quiz tổng kết")
