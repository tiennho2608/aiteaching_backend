import json


def seed_data():
    from extensions import db
    from models.models import Subject, Lesson, QuizQuestion, Exercise, Badge, Game

    if Subject.query.count() > 0:
        return

    math    = Subject(name="Toán",                  icon="🔢", color="#FF6B6B", description="Đếm số, cộng trừ, hình học cơ bản")
    viet    = Subject(name="Tiếng Việt",             icon="📖", color="#4ECDC4", description="Đọc, viết, ngữ pháp cơ bản")
    science = Subject(name="Tự nhiên & Xã hội",     icon="🔬", color="#45B7D1", description="Thiên nhiên, con người, xã hội")
    music   = Subject(name="Âm nhạc & Mỹ thuật",    icon="🎨", color="#96CEB4", description="Âm nhạc, vẽ tranh, sáng tạo")
    ethics  = Subject(name="Đạo đức",               icon="🌟", color="#FFD93D", description="Giá trị sống, kỹ năng xã hội")
    activity= Subject(name="Hoạt động trải nghiệm", icon="🌈", color="#FF8C42", description="Hoạt động thực tế, kỹ năng sống")

    for s in [math, viet, science, music, ethics, activity]:
        db.session.add(s)
    db.session.flush()

    math_lessons = [
        (1,  "Tuần 1: Đếm từ 1 đến 5 🖐️",                "quiz",   "Cùng đếm các ngón tay! 1️⃣ một, 2️⃣ hai, 3️⃣ ba, 4️⃣ bốn, 5️⃣ năm. Dùng ngón tay, que tính, hoặc đồ vật quanh em để đếm nhé!", 1, 10),
        (2,  "Tuần 2: Đếm từ 6 đến 10 🌟",                "quiz",   "Tiếp tục đếm nào! 6️⃣ sáu, 7️⃣ bảy, 8️⃣ tám, 9️⃣ chín, 🔟 mười. Đếm các ngôi sao trên bầu trời!", 1, 10),
        (3,  "Tuần 3: Đọc và viết số 1-10 ✏️",             "puzzle", "Học nhận diện và viết các chữ số! Số 1 trông như cái que thẳng, số 2 như con thiên nga, số 3 như con sâu...", 1, 10),
        (4,  "Tuần 4: Ôn tập đếm 1-10 🎮",                 "game",   "Ôn lại tất cả các số từ 1 đến 10! Xếp các số theo thứ tự, đếm đồ vật, nhận diện số nhanh.", 1, 15),
        (5,  "Tuần 5: Nhiều hơn, ít hơn 📊",               "quiz",   "Học so sánh hai nhóm đồ vật! 🍎🍎🍎 nhiều hơn 🍌🍌. Dấu > nghĩa là nhiều hơn, dấu < nghĩa là ít hơn.", 1, 10),
        (6,  "Tuần 6: Bằng nhau ⚖️",                       "puzzle", "Khi hai nhóm có số lượng giống nhau, ta dùng dấu =. 🌟🌟🌟 = ⭐⭐⭐ vì cùng có 3 cái!", 1, 10),
        (7,  "Tuần 7: So sánh các số 1-10 🏆",              "quiz",   "So sánh trực tiếp hai số! 7 > 3 (bảy lớn hơn ba), 2 < 8 (hai nhỏ hơn tám). Số nào đứng sau thì lớn hơn!", 1, 10),
        (8,  "Tuần 8: Xếp thứ tự các số 📝",               "puzzle", "Sắp xếp các số từ bé đến lớn hoặc từ lớn đến bé. Ví dụ: 2, 5, 1, 8 → xếp lại: 1, 2, 5, 8", 1, 15),
        (9,  "Tuần 9: Phép cộng trong 5 ➕",               "quiz",   "Cộng là gộp lại với nhau! 2 + 1 = 3 (hai táo thêm một táo là ba táo). Dùng ngón tay để đếm!", 1, 15),
        (10, "Tuần 10: Phép cộng với số 0 🥚",              "quiz",   "Cộng với 0 thì bằng chính nó! 5 + 0 = 5, 0 + 3 = 3. Vì cộng thêm 'không có gì' thì không thay đổi!", 1, 10),
        (11, "Tuần 11: Phép cộng trong 10 ➕",              "puzzle", "Cộng hai số có kết quả đến 10. Ví dụ: 4 + 3 = 7, 5 + 5 = 10. Dùng bảng số hoặc ngón tay đếm tiếp!", 1, 15),
        (12, "Tuần 12: Bảng cộng 1, 2, 3 🎯",              "game",   "Học thuộc bảng cộng với 1, 2 và 3! 1+1=2, 1+2=3... 2+1=3, 2+2=4... Luyện tập thật nhanh!", 2, 15),
        (13, "Tuần 13: Bảng cộng 4, 5 ⚡",                 "game",   "Học thuộc bảng cộng với 4 và 5! 4+1=5, 4+2=6, 4+3=7... Thách thức: trả lời trong 3 giây!", 2, 15),
        (14, "Tuần 14: Ôn tập phép cộng 🌈",               "quiz",   "Ôn tất cả phép cộng đã học! Giải các bài toán có lời như: 'Có 3 bạn, thêm 2 bạn nữa, tất cả là mấy bạn?'", 1, 20),
        (15, "Tuần 15: Phép trừ trong 5 ➖",               "quiz",   "Trừ là lấy đi bớt! 4 - 1 = 3 (có 4 táo, ăn mất 1, còn 3 táo). Đếm ngược!", 1, 15),
        (16, "Tuần 16: Trừ cho 0 và tự trừ 🔄",            "quiz",   "Trừ cho 0 thì không đổi: 5 - 0 = 5. Tự trừ thì bằng 0: 4 - 4 = 0!", 1, 10),
        (17, "Tuần 17: Phép trừ trong 10 ➖",               "puzzle", "Trừ hai số trong phạm vi 10. Ví dụ: 8 - 3 = 5, 10 - 4 = 6. Đếm lùi từ số lớn hơn!", 1, 15),
        (18, "Tuần 18: Bảng trừ liên quan cộng 🔗",         "puzzle", "Cộng và trừ là anh em! Nếu 3 + 2 = 5, thì 5 - 2 = 3 và 5 - 3 = 2. Học 1 biết 3!", 2, 15),
        (19, "Tuần 19: Bảng trừ trong 10 ⚡",              "game",   "Luyện trừ nhanh! 10-1, 10-2... 9-1, 9-2... Ai trả lời nhanh nhất?", 2, 15),
        (20, "Tuần 20: Cộng trừ hỗn hợp 🎲",               "game",   "Kết hợp cả cộng và trừ! Giải các bài tập vui như: 5 + 3 - 2 = ?, 10 - 4 + 1 = ?", 2, 20),
        (21, "Tuần 21: Hình tròn ⭕",                       "quiz",   "Hình tròn không có góc, đường viền cong đều. Đồng xu, bánh xe, mặt trời đều là hình tròn! Tìm các hình tròn xung quanh em.", 1, 10),
        (22, "Tuần 22: Hình vuông ⬛",                      "quiz",   "Hình vuông có 4 cạnh bằng nhau và 4 góc vuông. Viên gạch, khăn tay, tờ giấy gấp đôi...", 1, 10),
        (23, "Tuần 23: Hình tam giác 🔺",                   "quiz",   "Hình tam giác có 3 cạnh và 3 góc. Nóc nhà, miếng pizza, mũi tên... đều có hình tam giác!", 1, 10),
        (24, "Tuần 24: Hình chữ nhật 📱",                   "quiz",   "Hình chữ nhật có 4 góc vuông nhưng hai cặp cạnh khác nhau. Màn hình điện thoại, quyển sách, cửa sổ...", 1, 10),
        (25, "Tuần 25: Nhận biết và vẽ hình 🖊️",            "puzzle", "Phân biệt 4 loại hình: tròn, vuông, tam giác, chữ nhật. Vẽ và tô màu từng loại hình.", 1, 15),
        (26, "Tuần 26: Số từ 11 đến 15 🔢",                 "quiz",   "Sau 10 là 11, 12, 13, 14, 15! Đây là các số 'mười một, mười hai...' Đếm bằng que tính!", 1, 10),
        (27, "Tuần 27: Số từ 16 đến 20 🌟",                 "quiz",   "Tiếp tục: 16, 17, 18, 19, 20! Đếm đồ vật đến 20!", 1, 10),
        (28, "Tuần 28: Cộng trừ trong 20 💪",               "puzzle", "Áp dụng cộng trừ với các số từ 11-20. Ví dụ: 12 + 3 = 15, 18 - 5 = 13.", 2, 15),
        (29, "Tuần 29: Bài toán có lời văn ➕ 📖",           "quiz",   "Đọc và giải bài toán! 'Lan có 4 cái kẹo, mẹ cho thêm 3 cái. Lan có tất cả bao nhiêu cái kẹo?' → 4 + 3 = 7", 2, 20),
        (30, "Tuần 30: Bài toán có lời văn ➖ 📖",           "quiz",   "Giải bài toán trừ! 'Có 8 con chim trên cây, bay đi 3 con. Còn lại bao nhiêu con?' → 8 - 3 = 5", 2, 20),
        (31, "Tuần 31: Bài toán tổng hợp 🧩",               "puzzle", "Kết hợp đọc hiểu và tính toán! Phân biệt bài toán cộng hay trừ qua các từ: 'thêm, cho' → cộng; 'bớt, lấy đi' → trừ", 2, 20),
        (32, "Tuần 32: Dài hơn, ngắn hơn 📏",               "quiz",   "So sánh độ dài! Cây bút nào dài hơn? Con đường nào ngắn hơn? Dùng que tính để đo và so sánh!", 1, 10),
        (33, "Tuần 33: Nặng hơn, nhẹ hơn ⚖️",               "quiz",   "So sánh trọng lượng! Con voi nặng hơn con mèo. Quả dưa hấu nặng hơn quả nho.", 1, 10),
        (34, "Tuần 34: Ôn tập - Số và phép tính 🎯",        "game",   "Ôn lại toàn bộ: đếm, so sánh, cộng, trừ trong phạm vi 20. Giải nhanh 20 bài tập hỗn hợp!", 2, 25),
        (35, "Tuần 35: Ôn tập - Hình học & Đo 🏅",          "game",   "Ôn lại hình học và đo lường. Tổng kết năm học!", 2, 25),
    ]

    math_lesson_objs = []
    for order, title, ltype, content, diff, xp in math_lessons:
        l = Lesson(subject_id=math.id, title=title, content=content,
                   difficulty=diff, xp_reward=xp, order=order,
                   lesson_type=ltype, week_number=order)
        db.session.add(l)
        math_lesson_objs.append(l)
    db.session.flush()

    # Placeholder lessons for other subjects
    placeholders = [
        (viet,    "Tiếng Việt", ["Cách cầm bút và tư thế ngồi đúng","Các nét cơ bản trong viết chữ","Bảng chữ cái A, B, C, D","Bảng chữ cái E, G, H, I","Tập đọc từ đơn"]),
        (science, "Tự nhiên & Xã hội", ["Cơ thể người","Gia đình em","Trường học của em"]),
        (music,   "Âm nhạc & Mỹ thuật", ["Bài hát: Bầu trời xanh","Vẽ hình tròn và hình vuông","Tô màu tranh thiên nhiên"]),
        (ethics,  "Đạo đức", ["Em yêu gia đình","Kính trọng thầy cô","Yêu quý bạn bè"]),
        (activity,"Hoạt động trải nghiệm", ["Tự chăm sóc bản thân","Giúp đỡ gia đình","Hoạt động ngoài trời"]),
    ]
    for subj, name, titles in placeholders:
        for i, title in enumerate(titles):
            db.session.add(Lesson(
                subject_id=subj.id,
                title=f"[Sắp ra mắt] {title}",
                content=f"Nội dung môn {name} sẽ được cập nhật sớm! 🚧 Hãy học Toán trước nhé!",
                difficulty=1, xp_reward=10, order=i+1, lesson_type="quiz", week_number=i+1
            ))
    db.session.flush()

    # Quiz questions for Math
    quiz_data = [
        (math_lesson_objs[0].id, [
            ("Có mấy ngón tay trên 1 bàn tay? 🖐️", ["3","4","5","6"], 2, "Một bàn tay có 5 ngón tay!"),
            ("Số nào đến sau số 3?", ["2","4","5","1"], 1, "1, 2, 3, rồi đến 4!"),
            ("Đếm 🍎🍎🍎 có mấy quả táo?", ["1","2","3","4"], 2, "Đếm từng quả: 1, 2, 3!"),
        ]),
        (math_lesson_objs[1].id, [
            ("Số nào đến sau số 7?", ["6","8","9","10"], 1, "7 rồi đến 8!"),
            ("🌟🌟🌟🌟🌟🌟 có mấy ngôi sao?", ["4","5","6","7"], 2, "Đếm: 1,2,3,4,5,6 ngôi sao!"),
            ("Số lớn nhất trong các số 1-10 là?", ["8","9","10","7"], 2, "10 là số lớn nhất!"),
        ]),
        (math_lesson_objs[4].id, [
            ("3 🍎 và 5 🍌, cái nào nhiều hơn?", ["Táo nhiều hơn","Chuối nhiều hơn","Bằng nhau","Không biết"], 1, "5 > 3 nên chuối nhiều hơn!"),
            ("Điền dấu: 4 __ 7", [">","<","=","?"], 1, "4 nhỏ hơn 7, nên điền dấu <"),
            ("Điền dấu: 9 __ 6", [">","<","=","?"], 0, "9 lớn hơn 6, nên điền dấu >"),
        ]),
        (math_lesson_objs[8].id, [
            ("2 + 3 = ?", ["4","5","6","7"], 1, "2 + 3 = 5!"),
            ("1 + 4 = ?", ["3","4","5","6"], 2, "1 + 4 = 5!"),
            ("3 + 2 = ?", ["4","5","6","7"], 1, "3 + 2 = 5!"),
        ]),
        (math_lesson_objs[10].id, [
            ("4 + 3 = ?", ["5","6","7","8"], 2, "4 + 3 = 7!"),
            ("6 + 2 = ?", ["6","7","8","9"], 2, "6 + 2 = 8!"),
            ("5 + 5 = ?", ["8","9","10","11"], 2, "5 + 5 = 10!"),
        ]),
        (math_lesson_objs[14].id, [
            ("5 - 2 = ?", ["1","2","3","4"], 2, "5 - 2 = 3!"),
            ("4 - 1 = ?", ["2","3","4","5"], 1, "4 - 1 = 3!"),
            ("3 - 3 = ?", ["0","1","2","3"], 0, "Trừ hết thì còn 0!"),
        ]),
        (math_lesson_objs[16].id, [
            ("8 - 3 = ?", ["3","4","5","6"], 2, "8 - 3 = 5!"),
            ("10 - 4 = ?", ["4","5","6","7"], 2, "10 - 4 = 6!"),
            ("9 - 5 = ?", ["3","4","5","6"], 1, "9 - 5 = 4!"),
        ]),
        (math_lesson_objs[20].id, [
            ("Vật nào có hình tròn?", ["Quyển sách","Đồng xu","Cái thước","Cái hộp"], 1, "Đồng xu có hình tròn!"),
            ("Hình tròn có mấy góc?", ["0","1","2","3"], 0, "Hình tròn không có góc!"),
        ]),
        (math_lesson_objs[21].id, [
            ("Hình vuông có mấy cạnh?", ["2","3","4","5"], 2, "Hình vuông có 4 cạnh!"),
            ("Hình vuông các cạnh như thế nào?", ["Không bằng nhau","Bằng nhau","Chỉ 2 cạnh bằng","Cong"], 1, "Hình vuông có 4 cạnh bằng nhau!"),
        ]),
        (math_lesson_objs[28].id, [
            ("Lan có 3 cái kẹo, mẹ cho thêm 4 cái. Lan có tất cả bao nhiêu cái kẹo?", ["5","6","7","8"], 2, "3 + 4 = 7 cái kẹo!"),
            ("Có 5 con chim, bay đến thêm 2 con. Có tất cả bao nhiêu con?", ["6","7","8","9"], 1, "5 + 2 = 7 con chim!"),
        ]),
        (math_lesson_objs[29].id, [
            ("Có 8 con cá, bắt đi 3 con. Còn lại bao nhiêu con?", ["3","4","5","6"], 2, "8 - 3 = 5 con cá!"),
            ("Có 10 quả bóng, vỡ 4 quả. Còn bao nhiêu quả?", ["4","5","6","7"], 2, "10 - 4 = 6 quả bóng!"),
        ]),
    ]

    for lesson_id, questions in quiz_data:
        for q_text, opts, correct, expl in questions:
            db.session.add(QuizQuestion(
                lesson_id=lesson_id,
                question=q_text,
                options=json.dumps(opts, ensure_ascii=False),
                correct_answer=correct,
                explanation=expl,
            ))

    math_ex = json.dumps([
        {"question": "3 + 4 = ?",  "options": ["5","6","7","8"],   "correct": 2},
        {"question": "8 - 3 = ?",  "options": ["3","4","5","6"],   "correct": 2},
        {"question": "6 + 2 = ?",  "options": ["6","7","8","9"],   "correct": 2},
        {"question": "9 - 4 = ?",  "options": ["3","4","5","6"],   "correct": 2},
        {"question": "5 + 5 = ?",  "options": ["8","9","10","11"], "correct": 2},
    ], ensure_ascii=False)

    viet_ex = json.dumps([
        {"question": "Chữ nào đứng sau chữ B?",      "options": ["A","C","D","E"],                   "correct": 1},
        {"question": "Từ nào chỉ con vật?",           "options": ["Bàn","Mèo","Sách","Đèn"],          "correct": 1},
        {"question": "Câu nào đúng chính tả?",        "options": ["Con meo","Con mèo","Con méo","Con meò"], "correct": 1},
        {"question": "Từ nào chỉ màu sắc?",           "options": ["Chạy","Đỏ","Ăn","To"],             "correct": 1},
    ], ensure_ascii=False)

    db.session.add(Exercise(subject_id=math.id, title="Luyện tập Toán: Cộng và Trừ", type="multiple_choice", questions=math_ex, xp_reward=25))
    db.session.add(Exercise(subject_id=viet.id, title="Luyện tập Tiếng Việt",        type="multiple_choice", questions=viet_ex, xp_reward=25))

    for name, desc, icon, ctype, cval in [
        ("Ngôi sao đầu tiên! ⭐", "Hoàn thành bài học đầu tiên",    "⭐", "lessons",    1),
        ("Toán thủ! 🔢",          "Hoàn thành 5 bài Toán",           "🔢", "lessons",    5),
        ("Nhà vô địch! 🏆",       "Đạt 100% trong một bài kiểm tra", "🏆", "quiz_score", 100),
        ("Chăm chỉ! 💪",          "Làm 5 bài luyện tập",             "💪", "exercises",  5),
        ("Thu thập điểm! 🎯",     "Tích lũy 100 điểm",               "🎯", "points",     100),
        ("Siêu học sinh! 🚀",     "Hoàn thành 10 bài học",           "🚀", "lessons",    10),
    ]:
        db.session.add(Badge(name=name, description=desc, icon=icon, condition_type=ctype, condition_value=cval))

    for name, desc, icon, gtype in [
        ("Math Blaster 🔢", "Giải toán thật nhanh!",       "🔢", "math_blaster"),
        ("Word Match 🔤",   "Ghép từ với hình ảnh!",       "🔤", "word_match"),
        ("Memory Cards 🃏", "Tìm các cặp thẻ giống nhau!", "🃏", "memory"),
    ]:
        db.session.add(Game(name=name, description=desc, icon=icon, type=gtype))

    db.session.commit()
    print("✅ Database seeded! 35 tuần Toán + placeholder các môn khác")