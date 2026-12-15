import asyncio
import getpass

from sqlalchemy import select

from app.core.database import AsyncSessionLocal, close_database
from app.models.user import User, UserRole
from app.services.security import hash_password


async def create_initial_admin() -> None:
    full_name = input("To'liq ism: ").strip()
    username = input("Foydalanuvchi nomi: ").strip()
    password = getpass.getpass("Parol: ")
    password_confirmation = getpass.getpass("Parolni takrorlang: ")

    if not full_name or not username or not password.strip():
        print("Ism, foydalanuvchi nomi va parol bo'sh bo'lishi mumkin emas.")
        return
    if password != password_confirmation:
        print("Parollar mos kelmadi.")
        return

    async with AsyncSessionLocal() as session:
        existing_admin = await session.scalar(select(User.id).where(User.role == UserRole.ADMIN).limit(1))
        if existing_admin is not None:
            print("Administrator allaqachon yaratilgan.")
            return
        existing_username = await session.scalar(select(User.id).where(User.username == username))
        if existing_username is not None:
            print("Bu foydalanuvchi nomi band.")
            return

        session.add(
            User(
                full_name=full_name,
                username=username,
                password_hash=hash_password(password),
                role=UserRole.ADMIN,
            )
        )
        await session.commit()
        print("Dastlabki administrator muvaffaqiyatli yaratildi.")


async def main() -> None:
    try:
        await create_initial_admin()
    finally:
        await close_database()


if __name__ == "__main__":
    asyncio.run(main())
