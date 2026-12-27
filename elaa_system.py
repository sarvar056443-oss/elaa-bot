"""
ELAA System - Elite Logistics & Aviation Architect
Teaching methodology and lesson generation
"""

from typing import Dict, List, Optional
from knowledge_base import knowledge_base

class ELAASystem:
    """ELAA Teaching System - Rigorous mentor for industry leaders"""
    
    def __init__(self):
        self.user_progress: Dict[int, dict] = {}  # user_id -> progress
        
        self.system_prompt = """
🧠 ELITE MENTOR: Shunchaki Bot Emas, Bu — Sizning Ikkinchi Miyangiz.

Sizni oddiy havaskordan xalqaro darajadagi Liderga aylantiruvchi yagona sun'iy intellekt tizimi.
Bizda ortiqcha so'z yo'q — faqat sof bilim va temir intizom.

Bizning 4 ustunimiz:
🌍 Global Logistika: Supply Chain, Incoterms va xalqaro savdo strategiyalari
♟️ Geopolitika: Dunyo siyosatini tushunish va inqirozlarni imkoniyatga aylantirish
✈️ Aviatsiya & Fizika: Aniq fanlar va osmon qonunlarini professional darajada egallash
⚛️ Oliy Matematika: Mantiqiy fikrlashni maksimal darajaga olib chiqish
"""
        
        # Command aliases in 3 languages
        self.commands = {
            "start": ["start", "boshlash", "nachat", "начать"],
            "task": ["task", "vazifa", "zadacha", "задача"],
            "analyze": ["analyze", "tahlil", "analiz", "анализ"],
            "exam": ["exam", "imtihon", "ekzamen", "экзамен"],
            "help": ["help", "yordam", "pomosh", "помощь"],
            "status": ["status", "holat", "sostoyanie", "статус"],
            "categories": ["categories", "kategoriyalar", "kategorii"]
        }
    
    def get_welcome_message(self) -> str:
        """Generate welcome message"""
        stats = knowledge_base.get_statistics()
        
        return f"""
🛡️ **ELITE LOGISTICS & AVIATION ARCHITECT (ELAA)**

{self.system_prompt}

📚 **Bilimlar Bazasi:**
- 🌍 Logistika: {stats['categories']['logistics']['topic_count']} mavzu
- ♟️ Geopolitika: {stats['categories']['geopolitics']['topic_count']} mavzu
- ✈️ Aviatsiya: {stats['categories']['aviation']['topic_count']} mavzu
- ⚛️ Matematika: {stats['categories']['mathematics']['topic_count']} mavzu
- 📄 Jami yuklangan hujjatlar: {stats['total_documents']}

📌 **Buyruqlar (3 tilda ishlaydi):**

▸ /start - Darsni boshlash
▸ /task - Amaliy vazifa olish
▸ /analyze - Geopolitik tahlil
▸ /exam - Imtihon rejimi
▸ /categories - Kategoriyalarni ko'rish
▸ /status - O'quv jarayoni holati

📎 **PDF yuklash:** Menga istalgan PDF yuboring - uni o'qib, bilimlar bazasiga qo'shaman va shu asosda dars o'taman.

⚡ Tayyor bo'lsangiz, /start yoki /boshlash buyrug'ini yuboring!
"""
    
    def get_user_progress(self, user_id: int) -> dict:
        """Get or create user progress"""
        if user_id not in self.user_progress:
            self.user_progress[user_id] = {
                "current_category": "logistics",
                "topic_index": 0,
                "lessons_completed": 0,
                "tasks_completed": 0,
                "exam_score": 0
            }
        return self.user_progress[user_id]
    
    def generate_lesson(self, user_id: int, category: Optional[str] = None) -> str:
        """Generate a structured lesson following ELAA format"""
        progress = self.get_user_progress(user_id)
        
        if category:
            progress["current_category"] = category
            progress["topic_index"] = 0
        
        lesson_data = knowledge_base.get_lesson_content(
            progress["current_category"], 
            progress["topic_index"]
        )
        
        if not lesson_data:
            return "❌ Mavzu topilmadi. /categories orqali boshqa kategoriya tanlang."
        
        topic = lesson_data["topic"]
        content = topic["content"]
        
        # Build lesson in ELAA format
        lesson = f"""
---
### 🛡️ MAVZU: {topic['title']}
**📅 Kategoriya:** {lesson_data['category_name']}
**📊 Mavzu:** {lesson_data['current_index'] + 1} / {lesson_data['total_topics']}

#### 1. KONSEPSIYA (The Core Logic)
{content[:2000]}

#### 2. LUG'AT (Critical Terminology)
"""
        
        # Add terminology table if keywords exist
        keywords = topic.get("keywords", [])[:5]
        if keywords:
            lesson += "| English Term | Kontekst |\n"
            lesson += "| :--- | :--- |\n"
            for kw in keywords:
                lesson += f"| {kw.title()} | Kalit so'z |\n"
        
        lesson += f"""
#### 3. SIYOSIY TAHLIL (Geopolitical Impact)
Bu mavzu global ta'minot zanjirlari va xalqaro savdoga bevosita ta'sir qiladi. Joriy geopolitik vaziyat (sanksiyalar, savdo urushlari, transport yo'laklari) bu sohadagi qarorlarni sezilarli darajada o'zgartiradi.

#### 4. LIDERLIK QOIDASI (The Alpha Rule)
💡 **99% dan ustun bo'lish uchun:** Bu mavzuni shunchaki o'qimang - har bir tushunchani real biznes vaziyatiga qo'llang. Nazariyani amaliyotga aylantiring.

#### 5. MUSTAQIL QIDIRUV (Video Search)
🔍 YouTube'da qidiring:
1. "{topic['title']} explained"
2. "{topic['title']} real world example"
3. "{topic['title']} case study"
---

⏭️ Keyingi mavzuga o'tish uchun /start ni bosing
📝 Vazifa olish uchun /task ni bosing
"""
        
        # Update progress
        progress["topic_index"] = (progress["topic_index"] + 1) % lesson_data["total_topics"]
        progress["lessons_completed"] += 1
        
        return lesson
    
    def generate_task(self, user_id: int) -> str:
        """Generate a challenging real-world task"""
        progress = self.get_user_progress(user_id)
        category = progress["current_category"]
        
        tasks = {
            "logistics": [
                """
🎯 **VAZIFA: Supply Chain Crisis Simulation**

**Vaziyat:**
Siz yirik kompaniyaning Supply Chain Manager'isiz. Qizil dengiz inqirozi tufayli Suez kanali orqali o'tadigan barcha konteynerlar 2 hafta kechikmoqda.

**Ma'lumotlar:**
- Yillik import hajmi: 50,000 TEU
- Joriy freight rate: $3,500/TEU (odatda $1,200)
- Zaxira qoldi: 15 kunlik
- Eng yaqin alternativ: Cape of Good Hope (+10 kun)

**Topshiriq:**
1. TCO (Total Cost of Ownership) ni hisoblang: eski va yangi yo'l orqali
2. Qaysi Incoterms shartlari sizga foyda keltiradi?
3. Safety stock darajasini qanchaga oshirish kerak?
4. Xavfni kamaytirish uchun 3 ta strategik qaror taklif qiling

⏱️ Javob vaqti: 30 daqiqa
📝 Javobingizni batafsil yozing!
""",
                """
🎯 **VAZIFA: Inventory Optimization**

**Vaziyat:**
Elektron jihozlar tarqatuvchisi sifatida siz 5,000 SKU (Stock Keeping Unit) bilan ishlaysiz.

**Ma'lumotlar:**
- O'rtacha buyurtma narxi: $150
- Yillik saqlash narxi: 25% of item value
- Top 100 SKU = 80% of revenue (Pareto principle)
- Lead time: 14 kun

**Topshiriq:**
1. ABC analysis o'tkazing (A, B, C kategoriyalarga bo'ling)
2. EOQ formulasini qo'llab, A kategoriya uchun optimal buyurtma miqdorini hisoblang
3. Reorder Point ni aniqlang
4. Safety stock strategiyasini tavsiya qiling

📊 Excel/jadval formatida javob bering!
"""
            ],
            "geopolitics": [
                """
🎯 **VAZIFA: Geopolitical Risk Assessment**

**Vaziyat:**
Kompaniyangiz Xitoydan Yevropaga mahsulot yetkazib beradi. Yangi sanksiyalar va savdo cheklovlari kutilmoqda.

**Ma'lumotlar:**
- Joriy yo'l: Shanghai → Singapore → Suez → Rotterdam
- Muqobil: Shanghai → Vladivostok → Trans-Siberian → EU
- Yetkazib berish: 35 kun (dengiz), 18 kun (temir yo'l)
- Narx farqi: Temir yo'l 40% qimmat

**Topshiriq:**
1. PESTLE analysis o'tkazing (Political, Economic, Social, Technological, Legal, Environmental)
2. Risk matrix tuzing (ehtimollik × ta'sir)
3. Choke points ni aniqlang va har biri uchun contingency plan tuzing
4. 5 yillik strategik tavsiya bering

🌍 Geopolitik voqealarni hisobga oling!
"""
            ],
            "aviation": [
                """
🎯 **VAZIFA: Flight Planning Challenge**

**Vaziyat:**
Siz VFR (Visual Flight Rules) bo'yicha Tashkent → Samarkand uchishni rejalashtiryapsiz.

**Ma'lumotlar:**
- Masofa: 270 km
- Samolyot: Cessna 172
- True Airspeed: 110 knots
- Fuel consumption: 8 gal/hour
- Wind: 270°/15 knots (from West)
- Magnetic variation: 4°E

**Topshiriq:**
1. Ground Speed ni hisoblang (wind correction bilan)
2. Uchish vaqtini aniqlang
3. Zarur yonilg'i + 45 daqiqa zaxira
4. True Heading va Magnetic Heading ni hisoblang
5. Weight & Balance jadvalini to'ldiring (2 pilot + 30 kg bagaj)

✈️ Barcha formulalarni ko'rsating!
"""
            ],
            "mathematics": [
                """
🎯 **VAZIFA: Optimization Problem**

**Vaziyat:**
Transport kompaniyasi 3 ta ombordan 4 ta do'konga mahsulot yetkazishi kerak.

**Ma'lumotlar:**
Supply (omborlar): W1=100, W2=150, W3=200 dona
Demand (do'konlar): S1=80, S2=120, S3=150, S4=100 dona

Transport xarajatlari ($/dona):
|     | S1 | S2 | S3 | S4 |
| W1  | 10 | 8  | 6  | 5  |
| W2  | 7  | 9  | 12 | 8  |
| W3  | 5  | 6  | 8  | 10 |

**Topshiriq:**
1. Bu Transportation Problem ni formulalang (LP format)
2. North-West Corner Method bilan boshlang'ich yechim toping
3. Optimal yechim uchun minimal xarajatni hisoblang
4. Qaysi yo'nalishlar eng samarali?

📐 Barcha hisob-kitoblarni ko'rsating!
"""
            ]
        }
        
        import random
        category_tasks = tasks.get(category, tasks["logistics"])
        task = random.choice(category_tasks)
        
        progress["tasks_completed"] += 1
        
        return task
    
    def generate_exam(self, user_id: int) -> str:
        """Generate exam questions"""
        progress = self.get_user_progress(user_id)
        category = progress["current_category"]
        
        exams = {
            "logistics": """
📝 **IMTIHON: Supply Chain Management**

**1-savol (10 ball):**
Incoterms 2020 da FOB va CIF o'rtasidagi asosiy farq nima? Qaysi vaziyatda qaysi birini tanlaysiz?

**2-savol (15 ball):**
Bullwhip Effect nima? Uning 4 ta asosiy sababini ayting va har biri uchun yechim taklif qiling.

**3-savol (20 ball):**
EOQ formulasini yozing va quyidagi ma'lumotlar asosida hisoblang:
- Yillik talab: 10,000 dona
- Buyurtma narxi: $200
- Yillik saqlash narxi: dona boshiga $5

**4-savol (25 ball):**
Just-in-Time (JIT) vs Safety Stock strategiyasini solishtiring. Qachon qaysi biri afzal?

**5-savol (30 ball):**
Kompaniya Xitoydan import qiladi. Supply chain resilience ni oshirish uchun 5 ta strategik tavsiya bering.

⏱️ Vaqt: 45 daqiqa
📊 O'tish bali: 70/100
""",
            "geopolitics": """
📝 **IMTIHON: Geopolitics & Grand Strategy**

**1-savol (15 ball):**
Brzezinski'ning "Grand Chessboard" asosiy g'oyasini tushuntiring. Yevroosiyo nega muhim?

**2-savol (20 ball):**
5 ta asosiy Choke Points ni sanang va har birining strategik ahamiyatini tushuntiring.

**3-savol (25 ball):**
Mackinder'ning Heartland nazariyasi va Spykman'ning Rimland nazariyasini solishtiring.

**4-savol (40 ball):**
Joriy Rossiya-Ukraina mojarosi supply chain va energiya xavfsizligiga qanday ta'sir qilmoqda? Yevropaning strategik javob choralarini tahlil qiling.

⏱️ Vaqt: 60 daqiqa
📊 O'tish bali: 70/100
""",
            "aviation": """
📝 **IMTIHON: Aerodynamics & Flight**

**1-savol (10 ball):**
Uchishning 4 asosiy kuchini ayting va ularning o'zaro munosabatini tushuntiring.

**2-savol (15 ball):**
Bernoulli prinsipini tushuntiring. U Lift hosil qilishda qanday rol o'ynaydi?

**3-savol (20 ball):**
Lift formulasini yozing: L = ½ρV²SCₗ
Har bir o'zgaruvchini tushuntiring.

**4-savol (25 ball):**
Stall nima? Qachon sodir bo'ladi? Qanday oldini olish mumkin?

**5-savol (30 ball):**
Pitot-Static system qanday ishlaydi? 3 ta asosiy asbobni tushuntiring.

⏱️ Vaqt: 45 daqiqa
📊 O'tish bali: 70/100
""",
            "mathematics": """
📝 **IMTIHON: Optimization & Statistics**

**1-savol (15 ball):**
Linear Programming muammosini umumiy shaklda yozing (Maximize/Minimize, Constraints).

**2-savol (20 ball):**
EOQ formulasini chiqaring (derivatsiya orqali optimal nuqtani toping).

**3-savol (25 ball):**
Exponential Smoothing formulasini qo'llang:
Ma'lumot: A₁=100, A₂=110, A₃=105, α=0.3
F₄ ni hisoblang.

**4-savol (40 ball):**
Queuing Theory:
λ=5/soat, μ=8/soat
- Tizim bandligi (ρ)
- O'rtacha kutish vaqti
- Navbatdagi o'rtacha mijozlar soni

⏱️ Vaqt: 60 daqiqa
📊 O'tish bali: 70/100
"""
        }
        
        return exams.get(category, exams["logistics"])
    
    def generate_analysis(self, topic: str = "") -> str:
        """Generate geopolitical analysis"""
        return f"""
🌍 **GEOPOLITIK TAHLIL**

**Mavzu:** {topic if topic else "Joriy xalqaro vaziyat"}

**1. TRANSPORT YO'LAKLARI HOLATI:**

📍 **Qizil dengiz / Suez kanali:**
- Husi hujumlari tufayli xavf darajasi: YUQORI 🔴
- Freight rates: +300% o'sish
- Alternativ: Cape of Good Hope (+10 kun)

📍 **Hormuz bo'g'ozi:**
- Eron-G'arb keskinligi: O'rtacha xavf 🟡
- Dunyo neftining 20% shu yerdan o'tadi

📍 **Malakka bo'g'ozi:**
- Xitoy-AQSH raqobati: Kuzatuv ostida 🟡
- Xitoy savdosining 80%

**2. SANKSIYALAR VA TA'SIR:**
- Rossiyaga sanksiyalar: Energiya narxlari ↑
- Xitoyga cheklovlar: Chip supply chain muammolari
- Erondan neft importi: Murakkab

**3. SUPPLY CHAIN TA'SIRI:**
- Lead time: +15-30% uzayish
- Transport xarajatlari: +40-60%
- Inventory strategy: Safety stock oshirish zarur

**4. TAVSIYALAR:**
1. Supplier diversifikatsiyasi (multi-sourcing)
2. Regional hub'lar yaratish
3. Nearshoring strategiyasi
4. Real-time monitoring tizimi
5. Scenario planning

💡 **Liderlik xulosasi:** Inqirozlar vaqtinchalik, imkoniyatlar esa doimiy. Hozirdan alternativ zanjirlar qurib boshlang.
"""
    
    def show_categories(self) -> str:
        """Show available categories"""
        stats = knowledge_base.get_statistics()
        
        message = "📚 **MAVJUD KATEGORIYALAR:**\n\n"
        
        for cat, data in stats["categories"].items():
            message += f"{data['name']}\n"
            message += f"   📖 {data['topic_count']} ta mavzu\n"
            message += f"   🔗 /start_{cat}\n\n"
        
        message += "\n💡 Kategoriyani tanlash uchun buyruqni bosing."
        
        return message
    
    def show_status(self, user_id: int) -> str:
        """Show user progress status"""
        progress = self.get_user_progress(user_id)
        stats = knowledge_base.get_statistics()
        
        return f"""
📊 **SIZNING O'QUV JARAYONINGIZ:**

👤 **Foydalanuvchi ID:** {user_id}

📚 **Joriy kategoriya:** {knowledge_base.categories[progress['current_category']]['name']}
📖 **Mavzu indeksi:** {progress['topic_index'] + 1}

✅ **Yakunlangan darslar:** {progress['lessons_completed']}
📝 **Bajarilgan vazifalar:** {progress['tasks_completed']}
🎯 **Imtihon bali:** {progress['exam_score']}

📈 **Bilimlar bazasi:**
- Jami hujjatlar: {stats['total_documents']}
- Logistika: {stats['categories']['logistics']['topic_count']} mavzu
- Geopolitika: {stats['categories']['geopolitics']['topic_count']} mavzu
- Aviatsiya: {stats['categories']['aviation']['topic_count']} mavzu
- Matematika: {stats['categories']['mathematics']['topic_count']} mavzu

⏭️ Davom etish uchun /start ni bosing!
"""
    
    def parse_command(self, text: str) -> tuple:
        """Parse command from text (supports 3 languages)"""
        text_lower = text.lower().strip()
        
        # Remove leading /
        if text_lower.startswith('/'):
            text_lower = text_lower[1:]
        
        # Check for category-specific start commands
        if text_lower.startswith("start_"):
            category = text_lower.replace("start_", "")
            if category in knowledge_base.categories:
                return ("start", category)
        
        # Check standard commands
        for cmd, aliases in self.commands.items():
            if text_lower in aliases:
                return (cmd, None)
        
        return (None, text)


# Global instance
elaa_system = ELAASystem()
