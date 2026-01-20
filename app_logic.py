import os
import json
import re
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER

# ============== CLASS UNTUK KALKULASI ==============
class HealthCalculator:
    def __init__(self):
        self.bmi_categories = {
            'Kurus': (0, 18.5),
            'Normal': (18.5, 24.9),
            'Gemuk': (25, 29.9),
            'Obesitas': (30, 100)
        }
    
    def hitung_bmi(self, berat, tinggi):
        tinggi_meter = tinggi / 100
        bmi = berat / (tinggi_meter ** 2)
        return round(bmi, 2)
    
    def kategori_bmi(self, bmi):
        for kategori, (batas_bawah, batas_atas) in self.bmi_categories.items():
            if batas_bawah <= bmi < batas_atas:
                return kategori
        return 'Tidak Diketahui'
    
    def hitung_bmr(self, berat, tinggi, umur, jenis_kelamin):
        if jenis_kelamin == 'Pria':
            bmr = 88.362 + (13.397 * berat) + (4.799 * tinggi) - (5.677 * umur)
        else:
            bmr = 447.593 + (9.247 * berat) + (3.098 * tinggi) - (4.330 * umur)
        return round(bmr, 2)
    
    def hitung_tdee(self, bmr, aktivitas):
        aktivitas_multiplier = {
            'Sangat Jarang (Tidak Olahraga)': 1.2,
            'Jarang (1-3x/minggu)': 1.375,
            'Sedang (3-5x/minggu)': 1.55,
            'Aktif (6-7x/minggu)': 1.725,
            'Sangat Aktif (Atlet)': 1.9
        }
        multiplier = aktivitas_multiplier.get(aktivitas, 1.2)
        tdee = bmr * multiplier
        return round(tdee, 2)
    
    def hitung_defisit_kalori(self, tdee, target):
        target_kalori = {
            'Turun Berat Badan': tdee - 500,
            'Maintenance': tdee,
            'Naik Berat Badan': tdee + 500
        }
        return round(target_kalori.get(target, tdee), 2)

# ============== CLASS REKOMENDASI ==============
class RecommendationEngine:
    def __init__(self):
        self.rekomendasi_makanan = {
            'Kurus': {
                'makanan': [
                    'Ayam/Daging: Protein tinggi untuk massa otot',
                    'Kacang-kacangan: Kalori tinggi & lemak sehat',
                    'Nasi/Pasta: Karbohidrat kompleks',
                    'Alpukat: Lemak sehat & kalori tinggi',
                    'Susu Full Cream: Protein & kalori',
                    'Pisang & Kurma: Kalori & energi'
                ],
                'tips': 'Makan 5-6 kali sehari dengan porsi lebih besar'
            },
            'Normal': {
                'makanan': [
                    'Sayuran hijau: Brokoli, bayam, kangkung',
                    'Ikan: Salmon, tuna, makarel',
                    'Nasi merah/Oatmeal: Karbohidrat kompleks',
                    'Buah-buahan: Apel, jeruk, berry',
                    'Telur: Protein berkualitas tinggi',
                    'Kacang almond: Snack sehat'
                ],
                'tips': 'Pertahankan pola makan seimbang 3x sehari'
            },
            'Gemuk': {
                'makanan': [
                    'Salad sayuran: Rendah kalori, tinggi serat',
                    'Dada ayam tanpa kulit: Protein rendah lemak',
                    'Ubi jalar: Karbohidrat kompleks',
                    'Brokoli & sayuran hijau: Vitamin & mineral',
                    'Berry: Antioksidan tinggi',
                    'Putih telur: Protein murni'
                ],
                'tips': 'Kurangi porsi makan, hindari gorengan & gula'
            },
            'Obesitas': {
                'makanan': [
                    'Sayuran kukus: Kalori sangat rendah',
                    'Ikan panggang: Protein tanpa lemak berlebih',
                    'Apel & Pir: Serat tinggi, gula alami',
                    'Kacang hijau: Protein nabati',
                    'Air putih 8-10 gelas/hari',
                    'Mentimun & Tomat: Hidrasi & rendah kalori'
                ],
                'tips': 'PENTING: Konsultasi dokter/ahli gizi, defisit kalori bertahap'
            }
        }
        
        self.rekomendasi_olahraga = {
            'Kurus': [
                'Angkat Beban: 3-4x/minggu, fokus massa otot',
                'Cardio Ringan: 2x/minggu, 20-30 menit',
                'Push-up & Pull-up: Latihan bodyweight',
                'Yoga: Fleksibilitas dan recovery'
            ],
            'Normal': [
                'Jogging: 3-4x/minggu, 30-45 menit',
                'Renang: 2x/minggu, full body workout',
                'Bersepeda: 2-3x/minggu',
                'Latihan Kekuatan: 2x/minggu'
            ],
            'Gemuk': [
                'Jalan Cepat: Setiap hari, 45-60 menit',
                'Jogging Ringan: 3-4x/minggu',
                'Renang: Minim impact, 3x/minggu',
                'Sepeda Statis: 4-5x/minggu',
                'Hindari olahraga high-impact'
            ],
            'Obesitas': [
                'Jalan Santai: Mulai 15-20 menit, tingkatkan bertahap',
                'Renang: Paling aman untuk sendi',
                'Yoga Pemula: Fleksibilitas ringan',
                'Olahraga Duduk: Chair exercises',
                'KONSULTASI DOKTER sebelum olahraga berat'
            ]
        }
    
    def get_rekomendasi(self, kategori):
        makanan = self.rekomendasi_makanan.get(kategori, {})
        olahraga = self.rekomendasi_olahraga.get(kategori, [])
        return makanan, olahraga

# ============== CLASS DATA STORAGE ==============
class DataStorage:
    def __init__(self, filename='health_data.txt', schedule_file='schedule_data.json'):
        # Fix: Use absolute paths relative to this file's directory
        base_dir = os.path.dirname(os.path.abspath(__file__))
        self.filename = os.path.join(base_dir, filename)
        self.filename = os.path.join(base_dir, filename)
    
    def simpan_data(self, data):
        try:
            with open(self.filename, 'a', encoding='utf-8') as f:
                f.write(f"\n{'='*60}\n")
                f.write(f"Tanggal: {data['tanggal']}\n")
                f.write(f"Nama: {data['nama']}\n")
                f.write(f"Umur: {data['umur']} tahun\n")
                f.write(f"Jenis Kelamin: {data['jenis_kelamin']}\n")
                f.write(f"Tinggi: {data['tinggi']} cm\n")
                f.write(f"Berat: {data['berat']} kg\n")
                f.write(f"BMI: {data['bmi']}\n")
                f.write(f"Kategori: {data['kategori']}\n")
                f.write(f"Aktivitas: {data['aktivitas']}\n")
                f.write(f"Target: {data['target']}\n")
                f.write(f"BMR: {data['bmr']} kalori/hari\n")
                f.write(f"TDEE: {data['tdee']} kalori/hari\n")
                f.write(f"Kalori Rekomendasi: {data['kalori_rekomendasi']} kalori/hari\n")
            return True
        except Exception as e:
            print(f"Error: {e}")
            return False
    
    def baca_riwayat(self):
        if not os.path.exists(self.filename):
            return "Belum ada riwayat tersimpan."
        try:
            with open(self.filename, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            return f"Error: {e}"

    def get_structured_data(self):
        data_list = []
        if not os.path.exists(self.filename): return data_list
        
        try:
            with open(self.filename, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Split by separator
            entries = content.split('='*60)
            for entry in entries:
                if not entry.strip(): continue
                
                # Parse using regex
                tanggal = re.search(r"Tanggal: ([\d-]+)", entry)
                berat = re.search(r"Berat: ([\d.]+) kg", entry)
                bmi = re.search(r"BMI: ([\d.]+)", entry)
                kategori = re.search(r"Kategori: (\w+)", entry)
                
                if tanggal and berat and bmi:
                    data_list.append({
                        'tanggal': tanggal.group(1),
                        'berat': float(berat.group(1)),
                        'bmi': float(bmi.group(1)),
                        'kategori': kategori.group(1) if kategori else "Normal"
                    })
            return data_list
        except Exception as e:
            print(f"Parsing error: {e}")
            return []
    


# ============== PDF GENERATOR ==============
class PDFGenerator:
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self.styles.add(ParagraphStyle(
            name='CustomTitle', fontSize=18, textColor=colors.HexColor('#4CAF50'),
            spaceAfter=20, alignment=TA_CENTER, fontName='Helvetica-Bold'
        ))
        self.styles.add(ParagraphStyle(
            name='CustomHeading', fontSize=12, textColor=colors.HexColor('#2196F3'),
            spaceAfter=10, fontName='Helvetica-Bold'
        ))
        self.styles.add(ParagraphStyle(
            name='CustomBody', fontSize=10, spaceAfter=6
        ))
    
    def generate_report(self, data, makanan, olahraga, filename='health_report.pdf'):
        try:
            doc = SimpleDocTemplate(filename, pagesize=A4)
            story = []
            
            # Title
            story.append(Paragraph("HEALTH & NUTRITION TRACKER REPORT", self.styles['CustomTitle']))
            story.append(Spacer(1, 0.3*inch))
            
            # Tanggal
            story.append(Paragraph(f"<b>Tanggal:</b> {data['tanggal']}", self.styles['CustomBody']))
            story.append(Spacer(1, 0.2*inch))
            
            # Profil
            story.append(Paragraph("PROFIL ANDA", self.styles['CustomHeading']))
            profil = [
                ['Nama', data['nama']],
                ['Umur', f"{data['umur']} tahun"],
                ['Jenis Kelamin', data['jenis_kelamin']],
                ['Tinggi', f"{data['tinggi']} cm"],
                ['Berat', f"{data['berat']} kg"],
            ]
            t = Table(profil, colWidths=[2*inch, 4*inch])
            t.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (0,-1), colors.lightblue),
                ('FONTNAME', (0,0), (0,-1), 'Helvetica-Bold'),
                ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
                ('PADDING', (0,0), (-1,-1), 8)
            ]))
            story.append(t)
            story.append(Spacer(1, 0.2*inch))
            
            # BMI
            story.append(Paragraph("ANALISIS BMI", self.styles['CustomHeading']))
            bmi_data = [
                ['BMI', str(data['bmi'])],
                ['Kategori', data['kategori']]
            ]
            t2 = Table(bmi_data, colWidths=[2*inch, 4*inch])
            t2.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (0,-1), colors.lightgreen),
                ('FONTNAME', (0,0), (0,-1), 'Helvetica-Bold'),
                ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
                ('PADDING', (0,0), (-1,-1), 8)
            ]))
            story.append(t2)
            story.append(Spacer(1, 0.2*inch))
            
            # Kalori
            story.append(Paragraph("KEBUTUHAN KALORI", self.styles['CustomHeading']))
            kalori_data = [
                ['BMR', f"{data['bmr']} kal/hari"],
                ['TDEE', f"{data['tdee']} kal/hari"],
                ['Aktivitas', data['aktivitas']],
                ['Target', data['target']],
                ['Rekomendasi', f"{data['kalori_rekomendasi']} kal/hari"]
            ]
            t3 = Table(kalori_data, colWidths=[2*inch, 4*inch])
            t3.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (0,-1), colors.lightyellow),
                ('FONTNAME', (0,0), (0,-1), 'Helvetica-Bold'),
                ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
                ('PADDING', (0,0), (-1,-1), 8)
            ]))
            story.append(t3)
            story.append(Spacer(1, 0.2*inch))
            
            # Makanan
            story.append(Paragraph("REKOMENDASI MAKANAN", self.styles['CustomHeading']))
            for item in makanan.get('makanan', []):
                story.append(Paragraph(f"• {item}", self.styles['CustomBody']))
            story.append(Paragraph(f"<b>Tips:</b> {makanan.get('tips', '')}", self.styles['CustomBody']))
            story.append(Spacer(1, 0.2*inch))
            
            # Olahraga
            story.append(Paragraph("REKOMENDASI OLAHRAGA", self.styles['CustomHeading']))
            for item in olahraga:
                story.append(Paragraph(f"• {item}", self.styles['CustomBody']))
            
            doc.build(story)
            return True
        except Exception as e:
            print(f"Error PDF: {e}")
            return False
