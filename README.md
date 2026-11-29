# landing-tayakorn-pm

หน้า landing สำหรับสมัครงานตำแหน่ง Project Manager ของ Tayakorn Srisoem (ทยากร ศรีเสริม) รูปแบบเว็บ HTML ไฟล์เดียว

Single-file HTML landing page for a Project Manager application by Tayakorn Srisoem, published on GitHub Pages.

- เว็บจริง: https://loxman.github.io/landing-tayakorn-pm/
- หน้า Presentation: https://loxman.github.io/presentation-tayakorn-pm/

branch `main` ถูกป้องกัน รับการแก้ไขผ่าน pull request จาก `develop` เท่านั้น (ขั้นตอนอยู่ใน `AGENTS.md` หัวข้อ 6)

## โครงสร้างไฟล์

| พาธ | หน้าที่ |
| --- | --- |
| `index.html` | หน้า landing หลัก (CSS และ JS อยู่ในไฟล์เดียว) |
| `assets/` | ภาพประกอบ 9 ไฟล์ (PNG 6, JPEG 3) และไฟล์ resume ฉบับ PDF |
| `assets/fonts/` | ฟอนต์ Google Sans, IBM Plex Sans Thai และไฟล์ `OFL-*.txt` |
| `scripts/check_site.py` | สคริปต์ตรวจสอบโครงสร้างไฟล์ ลิงก์ และ metadata ของภาพ |
| `.nojekyll` | ปิดการ build ด้วย Jekyll บน GitHub Pages |
| `LICENSE` | สัญญาอนุญาตเนื้อหา CC BY-NC 4.0 |
| `README.md` | เอกสารแนะนำโครงการ |
| `AGENTS.md`, `CLAUDE.md`, `GEMINI.md` | กติกาและคู่มือสำหรับ AI agent |
| `.gitignore` | รายการไฟล์ที่ละเว้นจากการติดตามใน git |

## วิธีเปิดดูในเครื่อง

รันเซิร์ฟเวอร์จำลองที่รากของ repo แล้วเปิดเบราว์เซอร์ไปที่ `http://127.0.0.1:8000/`:

```bash
python3 -m http.server 8000 --bind 127.0.0.1
```

## สัญญาอนุญาต (License)

สัญญาอนุญาตของ repo นี้แบ่งเป็น 3 ส่วน:

1. เนื้อหาและหน้าเว็บ: เผยแพร่ภายใต้สัญญาอนุญาต [Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0)](https://creativecommons.org/licenses/by-nc/4.0/) อ่านข้อความฉบับเต็มได้ที่ไฟล์ `LICENSE`
2. ฟอนต์ใน `assets/fonts/`: ใช้และแจกจ่ายภายใต้สัญญาอนุญาต SIL Open Font License 1.1 ตามไฟล์ `assets/fonts/OFL-GoogleSans.txt` และ `assets/fonts/OFL-IBMPlexSansThai.txt`
3. icon SVG ที่ฝังใน `index.html`: มาจาก Bootstrap Icons ใช้สัญญาอนุญาต MIT License อ่านข้อความฉบับเต็มได้ที่ท้ายไฟล์ `LICENSE`
