# 🌟 LearnWorld Backend — Flask REST API

## Cấu trúc

```
grade1-backend/
├── app.py              # App factory
├── extensions.py       # db, bcrypt, jwt (tránh circular import)
├── requirements.txt
├── .env.example
├── models/
│   └── models.py       # 10 database models
├── routes/
│   ├── auth.py         # POST /api/auth/register, /login | GET /api/auth/me
│   ├── lessons.py      # GET /api/lessons/subjects, /<id>, submit-quiz, explain, hint
│   ├── exercises.py    # GET /api/exercises/ | POST /api/exercises/<id>/submit
│   ├── games.py        # GET /api/games/ | POST /api/games/<id>/save-score
│   ├── progress.py     # GET /api/progress/ | /api/progress/ai-analysis
│   └── ai.py           # POST /api/ai/chat | GET /api/ai/history | DELETE /api/ai/clear
└── utils/
    ├── ai_service.py   # Tất cả Anthropic Claude API calls
    └── seed.py         # Auto-seed dữ liệu ban đầu
```

## Setup

```bash
cd grade1-backend
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Mac/Linux

pip install -r requirements.txt

cp .env.example .env
# Điền ANTHROPIC_API_KEY vào .env

python app.py
# → chạy tại http://localhost:5000
```

## API Endpoints

### Auth
| Method | URL | Mô tả |
|--------|-----|--------|
| POST | `/api/auth/register` | Đăng ký |
| POST | `/api/auth/login` | Đăng nhập → trả về JWT token |
| GET  | `/api/auth/me` | Thông tin user hiện tại |
| GET  | `/api/auth/leaderboard` | Top 20 users |

### Lessons
| Method | URL | Mô tả |
|--------|-----|--------|
| GET  | `/api/lessons/subjects` | Danh sách môn học |
| GET  | `/api/lessons/subjects/<id>` | Chi tiết môn + bài học |
| GET  | `/api/lessons/<id>` | Chi tiết bài học + câu hỏi |
| GET  | `/api/lessons/<id>/explain` | AI giải thích bài học |
| POST | `/api/lessons/<id>/generate-quiz` | AI tạo thêm câu hỏi |
| POST | `/api/lessons/<id>/hint` | AI gợi ý câu trả lời |
| POST | `/api/lessons/<id>/submit-quiz` | Nộp bài quiz |

### Exercises
| Method | URL | Mô tả |
|--------|-----|--------|
| GET  | `/api/exercises/` | Danh sách bài tập |
| GET  | `/api/exercises/<id>` | Chi tiết bài tập |
| POST | `/api/exercises/<id>/submit` | Nộp bài tập |

### Games
| Method | URL | Mô tả |
|--------|-----|--------|
| GET  | `/api/games/` | Danh sách game |
| GET  | `/api/games/<id>` | Chi tiết game + leaderboard |
| POST | `/api/games/<id>/save-score` | Lưu điểm |
| GET  | `/api/games/leaderboard` | Bảng xếp hạng toàn cầu |

### Progress
| Method | URL | Mô tả |
|--------|-----|--------|
| GET | `/api/progress/` | Tổng quan tiến độ học |
| GET | `/api/progress/ai-analysis` | AI phân tích & đề xuất |

### AI Tutor
| Method | URL | Mô tả |
|--------|-----|--------|
| POST   | `/api/ai/chat` | Gửi tin nhắn cho Sunny |
| GET    | `/api/ai/history` | Lịch sử chat |
| DELETE | `/api/ai/clear` | Xóa lịch sử chat |

## Authentication
Tất cả API (trừ register/login) cần header:
```
Authorization: Bearer <jwt_token>
```
