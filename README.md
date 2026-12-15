# EcoNotify

Uzbekistondagi bitta chiqindi yig'ish tashkiloti uchun SMS bildirishnomalarini boshqarish tizimi.

## Ishga tushirish

Backend:

```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Frontend:

```powershell
cd frontend
npm install
npm run dev
```

API holatini `http://localhost:8000/api/v1/health` manzilida tekshirish mumkin.

## Ma'lumotlar bazasi migratsiyalari

`backend/.env` faylini `.env.example` asosida yarating, so'ng:

```powershell
cd backend
alembic upgrade head
```

Ilova ishga tushganda PostgreSQL bilan ulanib tekshirmaydi. Ulanish va sxema yaratish faqat migratsiya buyrug'i bajarilganda amalga oshadi.

## Autentifikatsiya

`.env` faylida `JWT_SECRET_KEY` qiymatini kamida 32 belgili, noyob maxfiy kalit bilan belgilang. `JWT_ACCESS_TOKEN_EXPIRE_MINUTES` access-token amal qilish muddatini minutlarda boshqaradi (standart: 30).

Migratsiyalardan keyin dastlabki administratorni interaktiv tarzda yarating:

```powershell
cd backend
python -m app.cli.create_initial_admin
```

Skript parolni ekranga chiqarmaydi va tizimda administrator mavjud bo'lsa yangisini yaratmaydi.

Mavjud endpointlar:

- `POST /api/v1/auth/login` — username va parol bilan access token olish.
- `POST /api/v1/auth/logout` — joriy JWT `jti` qiymatini bazadagi bloklash ro'yxatiga qo'shish.
- `GET /api/v1/auth/me` — joriy foydalanuvchi ma'lumotlari.
- `/api/v1/users` — faqat administratorlar uchun xodimlarni boshqarish.

Autentifikatsiya testlarini ishga tushirish:

```powershell
cd backend
pytest tests -q
```
