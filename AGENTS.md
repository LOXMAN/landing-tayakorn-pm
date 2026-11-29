# กติกาการทำงานใน repo `landing-tayakorn-pm`

คู่มือสำหรับ AI agent ทุกตัวที่เข้ามาทำงานใน repo สาธารณะนี้ (บัญชี GitHub `LOXMAN`)

## 1. ภาพรวมและโครงสร้างไฟล์

repo นี้เก็บหน้า landing HTML ไฟล์เดียว (`index.html` ที่มี CSS และ JS อยู่ในไฟล์) สำหรับสมัครงานตำแหน่ง Project Manager ของ Tayakorn Srisoem (ทยากร ศรีเสริม) เผยแพร่บน GitHub Pages (`https://loxman.github.io/landing-tayakorn-pm/`) จาก branch `main` ราก `/` ปุ่ม "เปิด Presentation" ในหน้าเว็บชี้ไปยัง repo อีกตัวที่ `https://loxman.github.io/presentation-tayakorn-pm/`

| พาธ | หน้าที่ |
| --- | --- |
| `index.html` | หน้า landing หลัก (CSS, JS และ favicon แบบ data URI อยู่ในไฟล์) |
| `assets/*.png`, `assets/*.jpg` | ภาพประกอบแบบแบน 9 ไฟล์ (PNG 6, JPEG 3) |
| `assets/tayakorn-srisoem-pm-khaojai-it-resume.pdf` | ไฟล์ resume ฉบับ PDF สำหรับดาวน์โหลด |
| `assets/fonts/` | ฟอนต์ Google Sans, IBM Plex Sans Thai และใบอนุญาต `OFL-*.txt` |
| `scripts/check_site.py` | ตัวตรวจโครงสร้างไฟล์ ลิงก์ และ metadata ของภาพ |
| `.nojekyll` | สั่ง GitHub Pages ข้าม Jekyll เพื่อเสิร์ฟ static HTML ตรง ๆ |
| `LICENSE`, `README.md` | สัญญาอนุญาต CC BY-NC 4.0 และเอกสารแนะนำโครงการ |
| `AGENTS.md`, `CLAUDE.md`, `GEMINI.md` | กติกาการทำงานของ AI agent (อ้างอิงร่วมกัน) |
| `.gitignore` | กันไฟล์ระบบ macOS, cache และไฟล์ร่าง |

## 2. ข้อเท็จจริง เนื้อหา และลิงก์สำคัญ

- ห้ามแก้ไขข้อเท็จจริง ประวัติการทำงาน ตัวเลข ข้อมูลติดต่อ หรือไฟล์ resume เองโดยไม่ได้รับคำสั่งจากเจ้าของ repo
- ลิงก์ข้าม repo ไปยัง Presentation ต้องใช้ URL เต็ม `https://loxman.github.io/presentation-tayakorn-pm/`
- ลิงก์ภายนอก (เว็บบริษัทในประวัติงาน 4 แห่ง) และลิงก์ติดต่อ (`mailto:`, `tel:`) ต้องอยู่ในรายการ `ALLOWED_EXTERNAL` และ `ALLOWED_CONTACT` ของ `scripts/check_site.py` หากเพิ่มลิงก์ใหม่ต้องเพิ่มในรายการดังกล่าวด้วย

## 3. กติกาเทคนิคของเว็บ

- อ้างไฟล์ภายในหน้าเว็บด้วย relative path (`assets/...`) เท่านั้น และห้ามอ้างพาธขึ้นระดับบน (`../`)
- คง `<meta name="robots" content="noindex">` ไว้ใน `index.html` จนกว่าเจ้าของ repo จะสั่งเอาออก และห้ามสร้าง `robots.txt`
- favicon ฝังเป็น inline SVG data URI ใน `<head>` ของ `index.html` ไม่ต้องสร้างไฟล์แยก
- ห้ามลบ `.nojekyll` หรือไฟล์ `assets/fonts/OFL-*.txt`
- หากเพิ่มหรือเปลี่ยนไฟล์ใน repo ต้องปรับรายการ `ALLOWED` ใน `scripts/check_site.py` ให้ตรงกัน

## 4. ความปลอดภัยของ repo สาธารณะและการล้าง metadata ภาพ

ประวัติ git ของ repo สาธารณะเปิดให้ทุกคนเห็นและลบย้อนหลังได้ยาก แม้ลบไฟล์ใน commit ถัดไปข้อมูลก็ยังค้างอยู่ใน history ดังนั้นห้ามนำไฟล์ต่อไปนี้เข้า repo:

- ไฟล์ร่าง บันทึกการทำงาน และไฟล์ชั่วคราว
- ภาพหน้าจอที่ยังไม่ปิดชื่อลูกค้าหรือข้อมูลงานของบริษัท
- ข้อมูลส่วนตัวอื่นนอกเหนือจากที่อยู่ในหน้า landing และ resume
- secret, token, API key, รหัสผ่าน, ไฟล์ `.env` หรือข้อความที่ระบุพาธเครื่อง
- ภาพใหม่หรือภาพที่แก้ไขซึ่งยังไม่ได้ล้าง metadata

### การเพิ่มหรือเปลี่ยนภาพ

1. วางไฟล์ภาพใน `assets/` แบบแบน
2. ล้าง metadata ทีละไฟล์ก่อน stage โดยตัด chunk หรือ segment ที่ไม่ต้องการออกและไม่ encode ใหม่ (ห้ามใช้คำสั่งที่ลบ ICC profile):
   - PNG เหลือเฉพาะ chunk `IHDR`, `PLTE`, `tRNS`, `IDAT`, `IEND` (ตัด `caBX`, `eXIf` และ metadata อื่น)
   - JPEG ก่อน `SOS` เหลือเฉพาะ `APP0`, `APP2` (`ICC_PROFILE`), `DQT`, `SOF*`, `DHT`, `DRI` (ตัด `APP1`, `APP11`, `APP13`)
3. เพิ่มพาธไฟล์ใหม่ใน `ALLOWED` ของ `scripts/check_site.py` และอ้างอิงใน `index.html`
4. stage ไฟล์ใหม่และไฟล์ที่แก้ทุกไฟล์ (เช่น ภาพใหม่, `index.html`, `scripts/check_site.py`) ด้วย `git add <ไฟล์>` ทีละไฟล์ (ตัวตรวจอ่านรายชื่อและเนื้อหาไฟล์จาก git index และจะล้มหากมีไฟล์ untracked หรือไฟล์ที่แก้หลัง stage แล้วยังไม่ `git add` ซ้ำ)
5. รัน `python3 scripts/check_site.py` ให้ผ่าน หากแก้หรือล้างภาพหลัง stage ต้อง `git add <ไฟล์>` ซ้ำก่อนรันตัวตรวจ (สคริปต์ตรวจไฟล์ภาพทุกไฟล์ใน index ทุกชั้นโดยไม่สนตัวพิมพ์ของนามสกุล รวมถึงตรวจจาก magic bytes และจะล้มทันทีหากพบ metadata ที่ไม่อนุญาต ข้อมูลต่อท้ายหลัง EOI/IEND หรือไฟล์ภาพชนิดอื่นที่ตรวจไม่ได้)

## 5. คำสั่งตรวจสอบก่อน commit

stage ไฟล์ที่เพิ่มหรือแก้ด้วย `git add <ไฟล์>` ก่อน แล้วรันคำสั่งตรวจทุกครั้งเพื่อเช็ก allowlist, ไฟล์ untracked, การแก้ที่ยังไม่ stage, ลิงก์, metadata ภาพ และพาธเครื่อง (ตัวตรวจอ่านเนื้อหาจาก git index หากมีไฟล์ untracked ที่ไม่ถูก ignore หรือแก้ไฟล์หลัง stage โดยไม่ `git add` ซ้ำจะทำให้ล้ม):

```bash
python3 scripts/check_site.py
```

## 6. กติกา Git และ Branch

ใช้ Git Flow โดยตั้ง `main` เป็น branch สำหรับขึ้นเว็บ:

1. แตก branch `feature/<เรื่อง>` จาก `develop` (เช่น แก้ข้อความประวัติงานให้แตกเป็น `feature/edit-experience`)
2. แก้ไขไฟล์ที่เกี่ยวข้อง (เช่น `index.html`) แล้ว stage ด้วย `git add <ไฟล์>` ทีละไฟล์เสมอ ห้ามใช้ `git add .`
3. รัน `python3 scripts/check_site.py` ให้ผ่าน (หากแก้ไฟล์หลัง stage ให้ `git add <ไฟล์>` ซ้ำแล้วรันตรวจใหม่)
4. commit บน branch `feature/<เรื่อง>` ด้วย `git commit -m "<ข้อความ>"` หลังตัวตรวจผ่าน
5. merge `feature/<เรื่อง>` เข้า `develop` แล้ว push `develop`
6. เปิด pull request จาก `develop` เข้า `main` เท่านั้น ห้ามเปิดจาก branch อื่น
7. merge pull request เข้า `main` เมื่อเจ้าของ repo สั่งเท่านั้น เว็บจริงจะอัปเดตทันทีที่ `main` เปลี่ยน

branch `main` ถูกป้องกันบน GitHub: push ตรงเข้า `main` จะถูกปฏิเสธ ต้องเข้าผ่าน pull request เท่านั้น ห้าม force push ห้ามลบ branch `main` และห้ามพยายามปิดหรือแก้ค่าการป้องกัน (GitHub บังคับไม่ได้ว่า pull request ต้องมาจาก `develop` ข้อ 6 จึงเป็นกติกาที่ agent ต้องทำเอง)
