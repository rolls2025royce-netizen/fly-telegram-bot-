import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiohttp import web

API_TOKEN = "8219637816:AAG5P9sQwQ-omCVtYQ0_mC26AJdxff5SYgU"

bot = Bot(token=API_TOKEN)
dp = Dispatcher()

users = {}

@dp.message(Command("start"))
async def start(message: types.Message):
    await message.answer("به ربات حسابداری روزگار خوش آمدید.\nبرای شروع /signup را بزنید.")

@dp.message(Command("rules"))
async def rules(message: types.Message):
    await message.answer("قوانین ربات:\n1. رعایت ادب\n2. عدم ارسال اسپم\n3. مسئولیت معاملات با کاربر است.")

@dp.message(Command("signup"))
async def signup(message: types.Message):
    users[message.from_user.id] = {"step": "phone"}
    await message.answer("لطفاً شماره تلفن خود را ارسال کنید.")

@dp.message()
async def get_info(message: types.Message):
    user_id = message.from_user.id

    if user_id in users:
        step = users[user_id].get("step")

        if step == "phone":
            users[user_id]["phone"] = message.text
            users[user_id]["step"] = "name"
            await message.answer("شماره ثبت شد.\nحالا نام و نام خانوادگی خود را ارسال کنید.")
            return

        if step == "name":
            users[user_id]["name"] = message.text
            users[user_id]["step"] = "nickname"
            await message.answer("نام ثبت شد.\nحالا نام مستعار خود را ارسال کنید.")
            return

        if step == "nickname":
            users[user_id]["nickname"] = message.text
            users[user_id]["step"] = "done"
            await message.answer("ثبت‌نام شما با موفقیت انجام شد 🎉")
            return

@dp.message(Command("profile"))
async def profile(message: types.Message):
    user_id = message.from_user.id

    if user_id not in users or users[user_id].get("step") != "done":
        await message.answer("شما هنوز ثبت‌نام نکرده‌اید.\nلطفاً /signup را بزنید.")
        return

    data = users[user_id]
    await message.answer(
        f"پروفایل شما:\n"
        f"📞 شماره: {data['phone']}\n"
        f"👤 نام: {data['name']}\n"
        f"🏷 نام مستعار: {data['nickname']}"
    )

@dp.message(Command("balance"))
async def balance(message: types.Message):
    await message.answer("موجودی شما: 0 تومان")

@dp.message(Command("trade"))
async def trade(message: types.Message):
    await message.answer("بخش معاملات به‌زودی فعال می‌شود.")

async def handle(request):
    data = await request.json()
    update = types.Update(**data)
    await dp.feed_update(bot, update)
    return web.Response()

async def main():
    app = web.Application()
    app.router.add_post("/", handle)

    await bot.set_webhook("YOUR_FLY_URL")

    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", 8080)
    await site.start()

    print("Webhook server started...")
    while True:
        await asyncio.sleep(3600)

if __name__ == "__main__":
    asyncio.run(main())
