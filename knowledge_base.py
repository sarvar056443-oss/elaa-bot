"""
ELAA Knowledge Base - Dynamic learning system
Supports: Logistics, Geopolitics, Aviation, Mathematics
"""

import os
import json
import fitz  # PyMuPDF
import pdfplumber
from typing import Dict, List, Optional
from pathlib import Path

# Knowledge storage directory
KNOWLEDGE_DIR = Path("knowledge_data")
KNOWLEDGE_DIR.mkdir(exist_ok=True)

class KnowledgeBase:
    """Dynamic knowledge base that expands with uploaded PDFs"""
    
    def __init__(self):
        self.categories = {
            "logistics": {
                "name": "🌍 Global Logistika",
                "name_uz": "Global Logistika va Supply Chain",
                "topics": []
            },
            "geopolitics": {
                "name": "♟️ Geopolitika",
                "name_uz": "Jahon Siyosati va Strategiya",
                "topics": []
            },
            "aviation": {
                "name": "✈️ Aviatsiya & Fizika",
                "name_uz": "Aviatsiya va Aniq Fanlar",
                "topics": []
            },
            "mathematics": {
                "name": "⚛️ Oliy Matematika",
                "name_uz": "Matematika va Mantiqiy Fikrlash",
                "topics": []
            }
        }
        self.documents: Dict[str, dict] = {}
        self.load_base_knowledge()
        self.load_saved_documents()
    
    def load_base_knowledge(self):
        """Load built-in foundational knowledge"""
        
        # LOGISTICS - Supply Chain Fundamentals
        self.categories["logistics"]["topics"] = [
            {
                "id": "scm_intro",
                "title": "Supply Chain Management Introduction",
                "content": """
Supply Chain Management (SCM) - bu xom ashyodan tayyor mahsulotgacha bo'lgan barcha jarayonlarni boshqarish san'ati.

ASOSIY TUSHUNCHALAR:
1. SUPPLY CHAIN - ta'minot zanjiri: Yetkazib beruvchilardan to mijozlargacha bo'lgan barcha aloqalar
2. LOGISTICS - logistika: Mahsulotlarni jismoniy harakatlantirish
3. PROCUREMENT - xarid qilish: Xom ashyolarni sotib olish jarayoni
4. INVENTORY MANAGEMENT - zaxiralarni boshqarish
5. DEMAND FORECASTING - talab prognozi
6. WAREHOUSE MANAGEMENT - ombor boshqaruvi

INCOTERMS 2020:
- EXW (Ex Works) - zavod narxi, barcha xarajatlar xaridorda
- FOB (Free On Board) - kemaga yuklagungacha sotuvchi javobgar
- CIF (Cost, Insurance, Freight) - sug'urta va fracht sotuvchida
- DDP (Delivered Duty Paid) - to'liq yetkazib berish, hamma narsa sotuvchida

BULLWHIP EFFECT: Talab ma'lumotlari zanjir bo'ylab o'tganda kuchayib borishi
""",
                "keywords": ["supply chain", "logistics", "incoterms", "inventory"]
            },
            {
                "id": "transportation",
                "title": "Transportation & Freight Management",
                "content": """
TRANSPORT TURLARI va TANLOV:

1. INTERMODAL TRANSPORT - bir necha transport turlarini birlashtirish
2. MULTIMODAL TRANSPORT - bir shartnoma ostida bir necha transport
3. CONTAINERIZATION - konteynerlashtirish

FREIGHT RATES HISOBLASH:
- TEU (Twenty-foot Equivalent Unit) - standart konteyner o'lchovi
- CBM (Cubic Meter) - hajm bo'yicha narx
- Chargeable Weight = max(Actual Weight, Volumetric Weight)
- Volumetric Weight = (L × W × H) / 5000 (for air freight)

LEAD TIME COMPONENTS:
- Order Processing Time
- Manufacturing Time  
- Transportation Time
- Customs Clearance
- Last Mile Delivery

TOTAL COST OF OWNERSHIP (TCO):
TCO = Purchase Price + Freight + Insurance + Customs Duties + Storage + Handling
""",
                "keywords": ["freight", "transportation", "shipping", "container"]
            }
        ]
        
        # GEOPOLITICS
        self.categories["geopolitics"]["topics"] = [
            {
                "id": "grand_strategy",
                "title": "Grand Strategy & Geopolitical Theory",
                "content": """
GEOPOLITIKANING ASOSLARI (Brzezinski kontseptsiyasi):

1. HEARTLAND THEORY (Mackinder):
   "Kim Sharqiy Yevropa ustidan hukmron bo'lsa, Heartland ustidan hukmron.
   Kim Heartland ustidan hukmron bo'lsa, Dunyo oroli ustidan hukmron.
   Kim Dunyo oroli ustidan hukmron bo'lsa, Dunyo ustidan hukmron."

2. RIMLAND THEORY (Spykman):
   Qirg'oq zonalari - strategik muhimlik

3. CHOKE POINTS - strategik bo'g'izlar:
   - Suez Canal - Osiyoni Yevropaga ulaydi
   - Strait of Hormuz - dunyo neftining 20%
   - Strait of Malacca - Xitoy savdosining 80%
   - Panama Canal - Atlantika-Tinch okeani

SUPPLY CHAIN GEOPOLITIKASI:
- Sanksiyalar ta'siri
- Trade Wars effekti
- Regional conflicts va logistics
- Energy security va transport

BRZEZINSKI'S GRAND CHESSBOARD:
Yevroosiyo - asosiy "shaxmat taxtasi"
Key players: AQSH, Rossiya, Xitoy, Germaniya, Fransiya
Pivots: Ukraina, Ozarbayjon, Turkiya, Eron
""",
                "keywords": ["geopolitics", "strategy", "choke points", "sanctions"]
            }
        ]
        
        # AVIATION & PHYSICS
        self.categories["aviation"]["topics"] = [
            {
                "id": "aerodynamics_basics",
                "title": "Principles of Aerodynamics",
                "content": """
UCHISH FIZIKASI (FAA Handbook asosida):

4 ASOSIY KUCH:
1. LIFT (ko'taruvchi kuch) - qanotning yuqoriga kuchi
2. WEIGHT (og'irlik) - gravitatsiya kuchi pastga
3. THRUST (itarish kuchi) - dvigatel oldinga itaradi
4. DRAG (qarshilik) - havoning qarshiligi

LIFT FORMULASI:
L = ½ × ρ × V² × S × Cₗ

Qayerda:
- ρ (rho) = havo zichligi (kg/m³)
- V = tezlik (m/s)
- S = qanot maydoni (m²)
- Cₗ = lift coefficient

BERNOULLI PRINSIPI:
Tezroq oqayotgan havo - kamroq bosim
Qanot ustida - tez oqim, past bosim
Qanot ostida - sekin oqim, yuqori bosim
Natija: LIFT

AIRFOIL ANATOMY:
- Leading Edge - oldingi qirra
- Trailing Edge - orqa qirra
- Chord Line - xorda chizig'i
- Camber - egrilik
- Angle of Attack (AoA) - hujum burchagi

STALL:
AoA > Critical Angle = Lift yo'qoladi = STALL
Odatda 15-20° da sodir bo'ladi
""",
                "keywords": ["aerodynamics", "lift", "drag", "bernoulli", "airfoil"]
            },
            {
                "id": "flight_instruments",
                "title": "Flight Instruments & Navigation",
                "content": """
PARVOZ ASBOBLARI:

PITOT-STATIC SYSTEM:
1. Airspeed Indicator (ASI) - tezlik ko'rsatkichi
2. Altimeter - balandlik o'lchagich
3. Vertical Speed Indicator (VSI) - vertikal tezlik

GYROSCOPIC INSTRUMENTS:
1. Attitude Indicator (AI) - samolyot holati
2. Heading Indicator (HI) - yo'nalish
3. Turn Coordinator - burilish koordinatori

MAGNETIC COMPASS:
- Variation - magnetic va haqiqiy shimol farqi
- Deviation - samolyot metalidan xatolik

NAVIGATION FORMULASI:
True Heading = Magnetic Heading + Variation
Ground Speed = True Airspeed ± Wind Component

FLIGHT PLANNING:
- Cross-country flight planning
- Weight & Balance calculations
- Fuel calculations: Fuel = (Distance/Ground Speed) × Fuel Flow + Reserve
""",
                "keywords": ["instruments", "navigation", "pitot", "gyroscope"]
            }
        ]
        
        # MATHEMATICS
        self.categories["mathematics"]["topics"] = [
            {
                "id": "optimization",
                "title": "Optimization & Operations Research",
                "content": """
OPTIMALLASHTIRISH MATEMATIKASI:

LINEAR PROGRAMMING:
Maximize: Z = c₁x₁ + c₂x₂ + ... + cₙxₙ
Subject to: 
  a₁₁x₁ + a₁₂x₂ ≤ b₁
  a₂₁x₁ + a₂₂x₂ ≤ b₂
  x₁, x₂ ≥ 0

SIMPLEX METHOD - chiziqli dasturlashni yechish

TRANSPORTATION PROBLEM:
Maqsad: Transport xarajatlarini minimallashtirish
Min: Σᵢ Σⱼ cᵢⱼ × xᵢⱼ

INVENTORY MODELS:

EOQ (Economic Order Quantity):
EOQ = √(2DS/H)
- D = yillik talab
- S = buyurtma narxi
- H = saqlash narxi

REORDER POINT:
ROP = (Daily Demand × Lead Time) + Safety Stock

QUEUING THEORY (Navbat nazariyasi):
λ = arrival rate (kelish tezligi)
μ = service rate (xizmat tezligi)
ρ = λ/μ (system utilization)

Average Wait Time = λ / (μ × (μ - λ))
""",
                "keywords": ["optimization", "linear programming", "eoq", "inventory"]
            },
            {
                "id": "statistics",
                "title": "Statistics for Decision Making",
                "content": """
STATISTIKA - QAROR QABUL QILISH UCHUN:

DESCRIPTIVE STATISTICS:
- Mean (o'rtacha): x̄ = Σxᵢ/n
- Median (mediana) - o'rtadagi qiymat
- Mode (moda) - eng ko'p takrorlanadigan
- Standard Deviation: σ = √(Σ(xᵢ-x̄)²/n)

DEMAND FORECASTING:

Simple Moving Average:
Ft = (At-1 + At-2 + ... + At-n) / n

Exponential Smoothing:
Ft = α × At-1 + (1-α) × Ft-1
α = smoothing constant (0 < α < 1)

REGRESSION ANALYSIS:
y = a + bx
b = Σ(x-x̄)(y-ȳ) / Σ(x-x̄)²
a = ȳ - bx̄

PROBABILITY:
P(A and B) = P(A) × P(B|A)
P(A or B) = P(A) + P(B) - P(A and B)

NORMAL DISTRIBUTION:
68% data within 1σ
95% data within 2σ
99.7% data within 3σ
""",
                "keywords": ["statistics", "forecasting", "regression", "probability"]
            }
        ]
    
    def extract_text_from_pdf(self, pdf_path: str) -> str:
        """Extract text from PDF using multiple methods for best results"""
        text_parts = []
        
        try:
            # Method 1: PyMuPDF (fitz) - faster and handles most PDFs well
            doc = fitz.open(pdf_path)
            for page_num in range(len(doc)):
                page = doc[page_num]
                text = page.get_text()
                if text.strip():
                    text_parts.append(f"--- Sahifa {page_num + 1} ---\n{text}")
            doc.close()
        except Exception as e:
            print(f"PyMuPDF error: {e}")
            
            try:
                # Method 2: pdfplumber - better for tables and complex layouts
                with pdfplumber.open(pdf_path) as pdf:
                    for i, page in enumerate(pdf.pages):
                        text = page.extract_text()
                        if text:
                            text_parts.append(f"--- Sahifa {i + 1} ---\n{text}")
            except Exception as e2:
                print(f"pdfplumber error: {e2}")
                return ""
        
        return "\n\n".join(text_parts)
    
    def categorize_content(self, text: str) -> str:
        """Determine category based on content keywords"""
        text_lower = text.lower()
        
        scores = {
            "logistics": 0,
            "geopolitics": 0, 
            "aviation": 0,
            "mathematics": 0
        }
        
        # Logistics keywords
        logistics_kw = ["supply chain", "logistics", "inventory", "warehouse", "freight", 
                       "shipping", "procurement", "incoterms", "container", "transport",
                       "distribution", "vendor", "supplier", "demand", "delivery"]
        
        # Geopolitics keywords
        geo_kw = ["geopolitics", "strategy", "sanctions", "diplomacy", "international",
                 "power", "hegemony", "alliance", "conflict", "politics", "nation",
                 "brzezinski", "heartland", "eurasia", "chessboard"]
        
        # Aviation keywords
        aviation_kw = ["aviation", "aircraft", "flight", "pilot", "aerodynamics",
                      "airfoil", "lift", "drag", "thrust", "altitude", "navigation",
                      "faa", "airplane", "runway", "cockpit", "wing"]
        
        # Mathematics keywords
        math_kw = ["mathematics", "equation", "formula", "calculus", "algebra",
                  "optimization", "statistics", "probability", "integral", "derivative",
                  "matrix", "linear", "function", "theorem"]
        
        for kw in logistics_kw:
            if kw in text_lower:
                scores["logistics"] += 1
        for kw in geo_kw:
            if kw in text_lower:
                scores["geopolitics"] += 1
        for kw in aviation_kw:
            if kw in text_lower:
                scores["aviation"] += 1
        for kw in math_kw:
            if kw in text_lower:
                scores["mathematics"] += 1
        
        # Return category with highest score
        max_category = max(scores, key=scores.get)
        return max_category if scores[max_category] > 0 else "logistics"
    
    def add_document(self, file_path: str, filename: str, category: Optional[str] = None) -> dict:
        """Add a new PDF document to the knowledge base"""
        
        # Extract text
        text = self.extract_text_from_pdf(file_path)
        if not text:
            return {"success": False, "error": "PDF dan matn ajratib ololmadi"}
        
        # Auto-categorize if not specified
        if not category:
            category = self.categorize_content(text)
        
        # Create document entry
        doc_id = f"doc_{len(self.documents) + 1}"
        doc_entry = {
            "id": doc_id,
            "filename": filename,
            "category": category,
            "content": text,
            "word_count": len(text.split()),
            "page_count": text.count("--- Sahifa")
        }
        
        # Save to documents
        self.documents[doc_id] = doc_entry
        
        # Add to category topics
        topic_entry = {
            "id": doc_id,
            "title": filename.replace(".pdf", "").replace("_", " ").title(),
            "content": text[:10000],  # First 10000 chars for quick access
            "keywords": self._extract_keywords(text),
            "full_content_id": doc_id
        }
        self.categories[category]["topics"].append(topic_entry)
        
        # Save to disk
        self._save_document(doc_entry)
        
        return {
            "success": True,
            "doc_id": doc_id,
            "category": category,
            "category_name": self.categories[category]["name"],
            "word_count": doc_entry["word_count"],
            "page_count": doc_entry["page_count"]
        }
    
    def _extract_keywords(self, text: str, max_keywords: int = 10) -> List[str]:
        """Extract important keywords from text"""
        # Simple keyword extraction based on capitalized terms and frequency
        words = text.split()
        word_freq = {}
        
        for word in words:
            clean_word = word.strip(".,!?()[]{}\"'").lower()
            if len(clean_word) > 4 and clean_word.isalpha():
                word_freq[clean_word] = word_freq.get(clean_word, 0) + 1
        
        # Sort by frequency and return top keywords
        sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
        return [word for word, freq in sorted_words[:max_keywords]]
    
    def _save_document(self, doc_entry: dict):
        """Save document to disk for persistence"""
        doc_file = KNOWLEDGE_DIR / f"{doc_entry['id']}.json"
        with open(doc_file, 'w', encoding='utf-8') as f:
            json.dump(doc_entry, f, ensure_ascii=False, indent=2)
    
    def load_saved_documents(self):
        """Load previously saved documents from disk"""
        for doc_file in KNOWLEDGE_DIR.glob("*.json"):
            try:
                with open(doc_file, 'r', encoding='utf-8') as f:
                    doc_entry = json.load(f)
                    self.documents[doc_entry["id"]] = doc_entry
                    
                    # Add to category
                    category = doc_entry.get("category", "logistics")
                    topic_entry = {
                        "id": doc_entry["id"],
                        "title": doc_entry["filename"].replace(".pdf", "").replace("_", " ").title(),
                        "content": doc_entry["content"][:10000],
                        "keywords": self._extract_keywords(doc_entry["content"]),
                        "full_content_id": doc_entry["id"]
                    }
                    
                    # Check if topic already exists
                    existing_ids = [t["id"] for t in self.categories[category]["topics"]]
                    if doc_entry["id"] not in existing_ids:
                        self.categories[category]["topics"].append(topic_entry)
                        
            except Exception as e:
                print(f"Error loading {doc_file}: {e}")
    
    def search(self, query: str, category: Optional[str] = None) -> List[dict]:
        """Search knowledge base for relevant content"""
        results = []
        query_lower = query.lower()
        
        categories_to_search = [category] if category else list(self.categories.keys())
        
        for cat in categories_to_search:
            for topic in self.categories[cat]["topics"]:
                score = 0
                
                # Check title
                if query_lower in topic["title"].lower():
                    score += 10
                
                # Check keywords
                for kw in topic.get("keywords", []):
                    if query_lower in kw or kw in query_lower:
                        score += 5
                
                # Check content
                if query_lower in topic["content"].lower():
                    score += 3
                
                if score > 0:
                    results.append({
                        "category": cat,
                        "category_name": self.categories[cat]["name"],
                        "topic": topic,
                        "score": score
                    })
        
        # Sort by score
        results.sort(key=lambda x: x["score"], reverse=True)
        return results[:5]  # Return top 5 results
    
    def get_lesson_content(self, category: str, topic_index: int = 0) -> Optional[dict]:
        """Get content for a specific lesson"""
        if category not in self.categories:
            return None
        
        topics = self.categories[category]["topics"]
        if not topics or topic_index >= len(topics):
            return None
        
        return {
            "category": category,
            "category_name": self.categories[category]["name"],
            "topic": topics[topic_index],
            "total_topics": len(topics),
            "current_index": topic_index
        }
    
    def get_full_document(self, doc_id: str) -> Optional[str]:
        """Get full content of a document"""
        if doc_id in self.documents:
            return self.documents[doc_id].get("content", "")
        return None
    
    def get_statistics(self) -> dict:
        """Get knowledge base statistics"""
        stats = {
            "total_documents": len(self.documents),
            "categories": {}
        }
        
        for cat, data in self.categories.items():
            stats["categories"][cat] = {
                "name": data["name"],
                "topic_count": len(data["topics"])
            }
        
        return stats


# Global instance
knowledge_base = KnowledgeBase()
