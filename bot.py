import io
import os
import logging
import json
import time
from PIL import Image
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
from google import genai
from google.genai.errors import APIError

# تنظیمات لاگینگ
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

# کلید تلگرام
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN", "8762904165:AAHvjS1Enm-nVy9td25EBvnq8lnIoE4r7lw")

# لیست توکن‌های Gemini (هر تعداد که بخواهید می‌توانید اضافه کنید)
GEMINI_API_KEYS = [
    os.getenv("GEMINI_API_KEY_1", ""),
    os.getenv("GEMINI_API_KEY_2", ""),
    os.getenv("GEMINI_API_KEY_3", ""),
]

# مدت زمان قفل شدن توکن در صورت برخورد به محدودیت (به ثانیه - مثلاً ۶۰ ثانیه برای Rate Limit)
COOLDOWN_PERIOD = 60

class TokenManager:
    def __init__(self, api_keys):
        self.api_keys = api_keys
        self.current_index = 0
        # ذخیره زمان آزاد شدن هر توکن (index -> timestamp)
        self.cooldowns = {i: 0 for i in range(len(api_keys))}

    def get_client(self):
        """دریافت کلاینت با اولین توکن فعال و بدون محدودیت"""
        now = time.time()
        start_index = self.current_index

        for _ in range(len(self.api_keys)):
            idx = self.current_index
            if self.cooldowns[idx] <= now:
                # این توکن آماده استفاده است
                return genai.Client(api_key=self.api_keys[idx]), idx
            # رفتن به توکن بعدی
            self.current_index = (self.current_index + 1) % len(self.api_keys)

        # اگر همه توکن‌ها محدود شده باشند
        return None, None

    def mark_exhausted(self, index):
        """علامت‌گذاری یک توکن به عنوان محدودشده"""
        self.cooldowns[index] = time.time() + COOLDOWN_PERIOD
        # رفتن به توکن بعدی برای درخواست بعدی
        self.current_index = (index + 1) % len(self.api_keys)

    def get_min_wait_time(self):
        """محاسبه حداقل زمان انتظار بر حسب ثانیه تا آزاد شدن اولین توکن"""
        now = time.time()
        wait_times = [max(0, int(self.cooldowns[i] - now)) for i in range(len(self.api_keys))]
        return min(wait_times) if wait_times else COOLDOWN_PERIOD

token_manager = TokenManager(GEMINI_API_KEYS)

async def generate_with_failover(contents, model="gemini-3.5-flash", status_msg=None):
    """اجرای درخواست به Gemini همراه با سوئیچ خودکار توکن‌ها و اطلاع‌رسانی"""
    while True:
        client, key_index = token_manager.get_client()

        # اگر همه توکن‌ها محدود شده باشند
        if client is None:
            wait_seconds = token_manager.get_min_wait_time()
            minutes = wait_seconds // 60
            seconds = wait_seconds % 60
            
            time_str = ""
            if minutes > 0:
                time_str += f"{minutes} دقیقه "
            if seconds > 0 or minutes == 0:
                time_str += f"{seconds} ثانیه"

            raise Exception(f"LIMIT_REACHED:{time_str.strip()}")

        try:
            response = client.models.generate_content(
                model=model,
                contents=contents
            )
            return response
        except APIError as e:
            # بررسی برخورد با خطای محدودیت (429 یا Quota Exceeded)
            if e.code == 429 or "RESOURCE_EXHAUSTED" in str(e) or "quota" in str(e).lower():
                logging.warning(f"توکن شماره {key_index + 1} به محدودیت خورد. سوئیچ به توکن بعدی...")
                token_manager.mark_exhausted(key_index)

                if status_msg:
                    next_index = (key_index + 1) % len(GEMINI_API_KEYS)
                    await status_msg.edit_text(
                        f"⚠️ توکن شماره {key_index + 1} به محدودیت رسید.\n"
                        f"🔄 در حال سوئیچ روی توکن شماره {next_index + 1}..."
                    )
                    time.sleep(1) # وقفه کوتاه جهت هماهنگی API تلگرام
            else:
                raise e
        except Exception as e:
            if "429" in str(e) or "quota" in str(e).lower():
                logging.warning(f"توکن شماره {key_index + 1} به محدودیت خورد. سوئیچ به توکن بعدی...")
                token_manager.mark_exhausted(key_index)
                if status_msg:
                    next_index = (key_index + 1) % len(GEMINI_API_KEYS)
                    await status_msg.edit_text(
                        f"⚠️ توکن شماره {key_index + 1} به محدودیت رسید.\n"
                        f"🔄 در حال سوئیچ روی توکن شماره {next_index + 1}..."
                    )
                    time.sleep(1)
            else:
                raise e

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "سلام! 🌸\n"
        "اسکرین‌شات پیج اینستاگرام آنلاین‌شاپ موردنظرت رو بفرست تا متن پیشنهادی و پرامپت حرفه‌ای ساخت تصویر رو برات بسازم."
    )

async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    status_msg = await update.message.reply_text("🔍 در حال تحلیل اسکرین‌شات و نگارش متن دایرکت...")

    try:
        # ۱. دریافت و دانلود تصویر اسکرین‌شات
        photo_file = await update.message.photo[-1].get_file()
        photo_bytes = await photo_file.download_as_bytearray()
        image = Image.open(io.BytesIO(photo_bytes))

        # ۲. تولید متن پیشنهادی دایرکت با Gemini
        text_prompt = """
        تو یک برنامه‌نویس وب پایتون/جنگو هستی. این تصویر، اسکرین‌شات یک آنلاین‌شاپ اینستاگرامی است.
        با بررسی اطلاعات داخل تصویر (نام پیج، حوزه کاری، فالوورها، ویو ویدیوها یا نوع محصولات):
        یک متن دایرکت کوتاه، صمیمی، بسیار وسوسه‌انگیز و بدون فرمت‌بندی پیچیده بنویس.
        
        موارد الزام‌آور متن:
        - اشاره به ظرفیت بالای فروش پیج و ریزش مشتری در دایرکت.
        - تأکید بر افزایش اعتبار برند و فروش ۲۴ ساعته اتوماتیک با داشتن سایت.
        - ذکر اینکه طرح اولیه زدی و طراحی سایت کاملاً رایگانه و فقط هزینه زیرساخت (دامنه ۱۰۰ هزار تومانی .ir و هاست/سرور) با خودشونه.
        - متن کاملاً آماده ارسال در دایرکت باشد.
        """

        logging.info("در حال ارسال درخواست تولید متن به مدل gemini-3.5-flash...")
        text_response = await generate_with_failover(
            contents=[image, text_prompt],
            model="gemini-3.5-flash",
            status_msg=status_msg
        )
        proposal_text = text_response.text

        await status_msg.edit_text("✅ متن آماده شد.\n🎨 در حال استخراج جزئیات برند برای پرامپت...")

        # ۳. استخراج اطلاعات کلیدی پیج به صورت JSON جهت تزریق در تمپلیت ثابت
        info_extractor_prompt = """
        Analyze this Instagram screenshot and extract the following details in JSON format:
        {
          "brand_name_fa": "اسم پیج به فارسی",
          "brand_name_en": "Brand Name in English",
          "niche": "حوزه کاری (مثلا: زیورآلات، پوشاک زنانه، لوازم آرایشی)",
          "main_products_fa": "۳ یا ۴ محصول اصلی به فارسی (مثلا: گردنبند، گوشواره، انگشتر، دستبند)",
          "hero_headline_fa": "یک تیتر جذاب و کوتاه به فارسی برای بنر اصلی",
          "color_palette_en": "Color palette description in English matching the brand (e.g. warm cream, gold accents, dark charcoal)"
        }
        Return ONLY valid JSON. No markdown backticks, no explanations.
        """

        json_resp = await generate_with_failover(
            contents=[image, info_extractor_prompt],
            model="gemini-3.5-flash",
            status_msg=status_msg
        )
        
        # پاکسازی خروجی JSON
        raw_json = json_resp.text.strip().replace("```json", "").replace("```", "").strip()
        brand_data = json.loads(raw_json)

        # ۴. تزریق داده‌ها در تمپلیت ساختاری کاملاً قفل‌شده و ثابت
        full_image_prompt = f"""An ultra-detailed 8k photorealistic full-page UI/UX website mockup displayed on an elegant tablet/iPad screen placed on a luxury tabletop background. Modern 2026 e-commerce interface designed specifically for Persian Right-to-Left (RTL) layout. Features clean Persian typography, detailed top navigation menu bar, large hero banner with compelling Persian headline and 'Buy Now' button. Includes horizontal category cards with line icons, a multi-row product grid with high-resolution items, star ratings, price tags in Iranian Toman ('تومان'), and functional 'View Details & Buy' buttons. Section for customer testimonials with profile avatars, shopping guide, and a full dark/contrast footer containing social media icons, WhatsApp contact info, and copyright note. Brand context: A premium, ultra-modern 2026 e-commerce UI design for "{brand_data.get('brand_name_en')}" ({brand_data.get('brand_name_fa')}), specialized in {brand_data.get('niche')} products such as {brand_data.get('main_products_fa')}.

The visual theme is {brand_data.get('color_palette_en')}.

The layout is fully optimized for Persian/RTL (Right-to-Left) languages, featuring:
1. **Top Navigation Bar (RTL):** Right-aligned menu items matching the products. The brand logo "{brand_data.get('brand_name_en')}" is styled in an elegant typeface on the far right, with a minimalist search bar and a cart icon on the left.
2. **Hero Banner:** A widescreen high-fashion editorial banner displaying top products. It features bold Persian typography reading "{brand_data.get('hero_headline_fa')}" accompanied by an elegant Call-to-Action button reading "مشاهده کالکشن جدید".
3. **Circular Category Icons:** A horizontal row of sleek, gold-bordered circular icons with minimalist line drawings and Persian labels based on {brand_data.get('main_products_fa')}.
4. **Product Grid:** A premium responsive grid showcasing luxury products. Each card features clean product photography, star ratings, interactive size guides, and clear pricing formatted in Toman (e.g., '۳۸۰,۰۰۰ تومان').
5. **Social & Trust Footer:** A modern footer containing customer testimonial cards, trust certificates, and a direct WhatsApp quick-order CTA button styled in deep green reading "ثبت سفارش سریع در واتساپ". Professional Dribbble showcase style, soft studio lighting, ultra-crisp UI layout."""

        # ۵. ارسال خروجی نهایی
        final_message = (
            f"📩 **متن پیشنهادی دایرکت:**\n\n"
            f"{proposal_text}\n\n"
            f"───────────────────\n"
            f"🎨 **پرامپت انگلیسی ساخت تصویر دمو:**\n"
            f"*(کافیه روی کادر زیر بزنی تا کپی بشه)*\n\n"
            f"`{full_image_prompt.strip()}`"
        )

        await update.message.reply_text(final_message, parse_mode="Markdown")
        await status_msg.delete()

    except Exception as e:
        error_str = str(e)
        if error_str.startswith("LIMIT_REACHED:"):
            time_left = error_str.split("LIMIT_REACHED:")[1]
            await status_msg.edit_text(
                f"⏳ **محدودیت درخواست:**\n\n"
                f"تمام توکن‌های فعال به سقف محدودیت رسیده‌اند.\n"
                f"لطفاً **{time_left}** صبر کنید و سپس دوباره تلاش کنید."
            )
        else:
            logging.error(f"خطای کلی در تابع handle_photo: {e}", exc_info=True)
            await status_msg.edit_text(f"❌ خطایی در پردازش اسکرین‌شات رخ داد: {str(e)}")

def main():
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.PHOTO, handle_photo))
    
    print("ربات فعال شد...")
    app.run_polling()

if __name__ == "__main__":
    main()