# -*- coding: utf-8 -*-
"""Cập nhật BaoCao_DoAn_CINEWAVE.docx với tính năng chatbot / CineWave Agent."""

from __future__ import annotations

import copy
import shutil
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.text.paragraph import Paragraph
from docx.table import Table

DOC_PATH = Path(r"D:\LuanVan\BaoCao_DoAn_CINEWAVE.docx")


def set_para_text(paragraph, text: str) -> None:
    """Replace paragraph text, keep first run formatting if present."""
    if paragraph.runs:
        paragraph.runs[0].text = text
        for run in paragraph.runs[1:]:
            run.text = ""
    else:
        paragraph.add_run(text)


def insert_paragraph_after(paragraph, text: str = "", style: str | None = None) -> Paragraph:
    new_p = OxmlElement("w:p")
    paragraph._p.addnext(new_p)
    new_para = Paragraph(new_p, paragraph._parent)
    if style:
        new_para.style = style
    if text:
        new_para.add_run(text)
    return new_para


def insert_table_after(paragraph, rows: int, cols: int, template: Table | None = None) -> Table:
    """Insert a new table XML right after the given paragraph."""
    if template is not None:
        tbl = copy.deepcopy(template._tbl)
        # Clear extra rows beyond header if needed; rebuild simply below
        paragraph._p.addnext(tbl)
        # Remove all rows then rebuild — easier: create fresh table via body and move
        # Actually deepcopy then rewrite cells is fine if row count matches.
        new_table = Table(tbl, paragraph._parent)
        # Ensure row count
        while len(new_table.rows) > rows:
            tr = new_table.rows[-1]._tr
            tr.getparent().remove(tr)
        while len(new_table.rows) < rows:
            new_table.add_row()
        # Ensure col count roughly by not changing grid
        return new_table

    # Fallback: create minimal table
    tbl = OxmlElement("w:tbl")
    tblPr = OxmlElement("w:tblPr")
    tbl.append(tblPr)
    tblGrid = OxmlElement("w:tblGrid")
    for _ in range(cols):
        gridCol = OxmlElement("w:gridCol")
        tblGrid.append(gridCol)
    tbl.append(tblGrid)
    for _ in range(rows):
        tr = OxmlElement("w:tr")
        for _c in range(cols):
            tc = OxmlElement("w:tc")
            tcPr = OxmlElement("w:tcPr")
            tc.append(tcPr)
            p = OxmlElement("w:p")
            tc.append(p)
            tr.append(tc)
        tbl.append(tr)
    paragraph._p.addnext(tbl)
    return Table(tbl, paragraph._parent)


def fill_2col_table(table: Table, data: list[tuple[str, str]]) -> None:
    for i, (a, b) in enumerate(data):
        row = table.rows[i]
        row.cells[0].text = a
        row.cells[1].text = b


def add_row(table: Table, values: list[str]) -> None:
    row = table.add_row()
    for i, v in enumerate(values):
        if i < len(row.cells):
            row.cells[i].text = v


def find_para(doc: Document, exact: str) -> Paragraph | None:
    for p in doc.paragraphs:
        if p.text.strip() == exact:
            return p
    return None


def find_para_startswith(doc: Document, prefix: str) -> Paragraph | None:
    for p in doc.paragraphs:
        if p.text.strip().startswith(prefix):
            return p
    return None


def replace_exact(doc: Document, old: str, new: str) -> int:
    n = 0
    for p in doc.paragraphs:
        if p.text.strip() == old:
            set_para_text(p, new)
            n += 1
    return n


def replace_contains(doc: Document, old_sub: str, new_text: str) -> int:
    """Replace full paragraph text when it contains old_sub (exact full replace by new_text)."""
    n = 0
    for p in doc.paragraphs:
        if old_sub in p.text:
            set_para_text(p, new_text)
            n += 1
    return n


def main() -> None:
    doc = Document(str(DOC_PATH))

    # ---------- Tóm tắt / Abstract / Keywords ----------
    replace_exact(
        doc,
        "Đề tài xây dựng hệ thống đặt vé xem phim CINEWAVE (web, mobile, admin/soát vé) tích hợp xác minh độ tuổi theo phân loại phim bằng ảnh CCCD. Dịch vụ AI độc lập server-YOLO-CINEWAVE dùng YOLO phát hiện trường thông tin, kết hợp OCR và giải mã QR. Dataset Roboflow (1.687 ảnh; augmentation 3× → 4.315; resize 640×640); mô hình YOLO12n train-4 đạt Precision ≈ 0,993; Recall ≈ 0,998; mAP50 ≈ 0,992. Triển khai thử: Vercel + Render + YOLO server.",
        "Đề tài xây dựng hệ thống đặt vé xem phim CINEWAVE (web, mobile, admin/soát vé) tích hợp xác minh độ tuổi theo phân loại phim bằng ảnh CCCD, đồng thời bổ sung chatbot CineWave Agent hỗ trợ tư vấn phim/suất và dẫn khách đặt vé. Dịch vụ AI độc lập server-YOLO-CINEWAVE dùng YOLO phát hiện trường thông tin, kết hợp OCR và giải mã QR; chatbot dùng Google Gemini (function calling) truy vấn catalog thật qua backend. Dataset Roboflow (1.687 ảnh; augmentation 3× → 4.315; resize 640×640); mô hình YOLO12n train-4 đạt Precision ≈ 0,993; Recall ≈ 0,998; mAP50 ≈ 0,992. Triển khai thử: Vercel + Render + YOLO server.",
    )
    replace_exact(
        doc,
        "Từ khóa: đặt vé xem phim, CCCD, YOLO, OCR, age-gate, Next.js, Express, Expo, FastAPI.",
        "Từ khóa: đặt vé xem phim, CCCD, YOLO, OCR, age-gate, chatbot, Gemini, function calling, Next.js, Express, Expo, FastAPI.",
    )
    replace_exact(
        doc,
        "CINEWAVE is an online cinema booking platform with web/mobile clients and admin/check-in modules, featuring CCCD-based age verification via a dedicated YOLO+OCR+QR service (server-YOLO-CINEWAVE).",
        "CINEWAVE is an online cinema booking platform with web/mobile clients and admin/check-in modules, featuring CCCD-based age verification via a dedicated YOLO+OCR+QR service (server-YOLO-CINEWAVE), plus a Gemini-powered CineWave Agent chatbot that searches live movie/showtime catalogs and guides users to booking.",
    )

    # ---------- Chương 1 ----------
    replace_exact(
        doc,
        "Việc đặt vé trực tuyến ngày càng phổ biến, nhưng kiểm soát độ tuổi với suất T13/T16/T18 trên kênh số còn hạn chế. CCCD gắn QR tạo điều kiện dùng thị giác máy tính để hỗ trợ age-gate. Nhóm chọn CINEWAVE để vừa hoàn thiện nghiệp vụ phần mềm đặt vé/soát vé/quản trị, vừa tích hợp AI có số liệu huấn luyện và service độc lập.",
        "Việc đặt vé trực tuyến ngày càng phổ biến, nhưng kiểm soát độ tuổi với suất T13/T16/T18 trên kênh số còn hạn chế; đồng thời khách hàng thường mất thời gian lọc phim/suất phù hợp. CCCD gắn QR tạo điều kiện dùng thị giác máy tính để hỗ trợ age-gate, trong khi LLM (Gemini) kết hợp tool/function calling giúp chatbot tư vấn catalog thật và dẫn tới đặt vé. Nhóm chọn CINEWAVE để vừa hoàn thiện nghiệp vụ đặt vé/soát vé/quản trị, vừa tích hợp AI (YOLO age-gate + chatbot agent) có số liệu và kiến trúc tách service rõ ràng.",
    )
    replace_exact(
        doc,
        "Xây dựng và triển khai hệ thống đặt vé CINEWAVE có xác minh độ tuổi bằng CCCD (YOLO + OCR + QR).",
        "Xây dựng và triển khai hệ thống đặt vé CINEWAVE có xác minh độ tuổi bằng CCCD (YOLO + OCR + QR) và chatbot tư vấn phim/suất (Gemini Agent).",
    )

    # Mục tiêu cụ thể: thêm bullet chatbot sau mobile
    p_mobile = find_para(
        doc,
        "– Phát triển mobile Expo hỗ trợ đặt vé và xác minh CCCD.",
    )
    if p_mobile and not any("chatbot" in p.text.lower() or "CineWave Agent" in p.text for p in doc.paragraphs):
        insert_paragraph_after(
            p_mobile,
            "– Xây dựng chatbot CineWave Agent (web/mobile) dùng Gemini function calling để tìm phim/suất và dẫn đặt vé.",
            style="Normal",
        )

    replace_exact(
        doc,
        "Quy trình đặt vé điện ảnh số; phân loại độ tuổi phim; YOLO/OCR/QR; kiến trúc tách AI service; UX web/mobile.",
        "Quy trình đặt vé điện ảnh số; phân loại độ tuổi phim; YOLO/OCR/QR; chatbot agent (LLM + tool calling); kiến trúc tách AI service; UX web/mobile.",
    )
    replace_exact(
        doc,
        "Phạm vi gồm khách đặt vé, admin quản trị, staff soát vé, age-gate mặt trước CCCD. Không thay thế kiểm tra pháp lý tại rạp khi cần; chưa làm anti-spoof chuyên sâu; thanh toán tập trung VietQR/SePay.",
        "Phạm vi gồm khách đặt vé, admin quản trị, staff soát vé, age-gate mặt trước CCCD, chatbot tư vấn catalog/đặt vé trên web và mobile. Không thay thế kiểm tra pháp lý tại rạp khi cần; chưa làm anti-spoof chuyên sâu; chatbot không xử lý dữ liệu cá nhân/booking của người khác; thanh toán tập trung VietQR/SePay.",
    )
    replace_exact(
        doc,
        "Sản phẩm chạy được (CINEWAVE + server YOLO), báo cáo đầy đủ, số liệu train-4 và bộ test case nghiệp vụ.",
        "Sản phẩm chạy được (CINEWAVE + server YOLO + chatbot Gemini), báo cáo đầy đủ, số liệu train-4 và bộ test case nghiệp vụ.",
    )

    # ---------- Chương 2 ----------
    p_od = find_para(doc, "2.1.2. Object detection, OCR và QR")
    if p_od:
        # After the body para of 2.1.2, insert 2.1.3
        # Find next normal after heading
        body_od = None
        found = False
        for p in doc.paragraphs:
            if p.text.strip() == "2.1.2. Object detection, OCR và QR":
                found = True
                continue
            if found and p.text.strip():
                body_od = p
                break
        if body_od and not find_para(doc, "2.1.3. Chatbot agent và function calling"):
            h = insert_paragraph_after(
                body_od,
                "2.1.3. Chatbot agent và function calling",
                style="Heading 3",
            )
            insert_paragraph_after(
                h,
                "Chatbot CineWave Agent dùng LLM (Google Gemini) kết hợp function calling: mô hình được khai báo các tool search_movies, search_showtimes, get_movie_details; backend thực thi tool trên catalog MongoDB thật rồi trả kết quả cho model để sinh câu trả lời tiếng Việt, kèm thẻ phim/suất và liên kết đặt vé. Cơ chế này tránh bịa suất chiếu và giữ phạm vi chỉ hỗ trợ nghiệp vụ rạp.",
                style="Normal",
            )

    replace_exact(
        doc,
        "Đề tài dùng YOLO12n (Ultralytics), imgsz 640, đánh giá Precision/Recall/mAP50/mAP50-95; pipeline /analyze kết hợp OCR+QR.",
        "Đề tài dùng YOLO12n (Ultralytics), imgsz 640, đánh giá Precision/Recall/mAP50/mAP50-95; pipeline /analyze kết hợp OCR+QR. Chatbot dùng Gemini (generateContent + function calling), agent loop tối đa 5 bước, hydrate phản hồi thành cards/links/quick replies.",
    )
    replace_exact(
        doc,
        "TypeScript cho web/backend/mobile; Python cho AI service.",
        "TypeScript cho web/backend/mobile; Python cho AI service YOLO; gọi Gemini API (REST) từ backend Node.",
    )
    replace_exact(
        doc,
        "Khác biệt của đề tài là tích hợp age-gate AI end-to-end vào đặt vé và tách AI thành service riêng có API rõ ràng.",
        "Khác biệt của đề tài là tích hợp age-gate AI end-to-end vào đặt vé, tách AI detection thành service riêng có API rõ ràng, đồng thời bổ sung chatbot agent truy vấn catalog thật (không hallucinate suất) và dẫn khách sang luồng đặt vé.",
    )

    # ---------- Chương 3 narrative ----------
    replace_exact(
        doc,
        "– Cần đặt vé hoàn chỉnh: hold ghế, thanh toán, vé QR, hủy/đổi.",
        "– Cần đặt vé hoàn chỉnh: hold ghế, thanh toán, vé QR, hủy/đổi; hỗ trợ chatbot tư vấn phim/suất.",
    )
    replace_contains(
        doc,
        "Sơ đồ Use Case mô tả 24 chức năng chính của CINEWAVE",
        "Sơ đồ Use Case mô tả 25 chức năng chính của CINEWAVE (24 nghiệp vụ cốt lõi + UC25 chatbot). Tác nhân người dùng gồm Customer, Staff và Admin (vẽ hình người). AI Server (YOLO/OCR/QR), Gemini API và SePay là hệ thống ngoài – supporting actor – được vẽ bằng hình chữ nhật có stereotype «hệ thống ngoài», không vẽ như người dùng. Quan hệ nét liền là association; quan hệ «extend» chỉ xuất hiện giữa các use case (ví dụ UC07 mở rộng UC06 khi phim T13/T16/T18). Hệ thống ngoài được liên kết bằng association tới UC08 (gọi /analyze), UC10 (VietQR/webhook) và UC25 (Gemini + catalog tools), không dùng «include» từ hệ thống ngoài vào use case quản trị.",
    )
    replace_exact(
        doc,
        "Quy trình cốt lõi: chọn phim/suất/ghế → hold → (age-gate nếu cần) → thanh toán VietQR → nhận vé QR → staff check-in tại rạp. Các nhánh phụ: hủy/đổi suất, mua concessions, nhận thông báo, quản trị danh mục.",
        "Quy trình cốt lõi: (tuỳ chọn hỏi chatbot → gợi ý phim/suất) → chọn phim/suất/ghế → hold → (age-gate nếu cần) → thanh toán VietQR → nhận vé QR → staff check-in tại rạp. Các nhánh phụ: hủy/đổi suất, mua concessions, nhận thông báo, quản trị danh mục.",
    )

    # ---------- Insert UC25 heading + table before 3.8 ----------
    p_38 = find_para(doc, "3.8. Quy trình nghiệp vụ")
    if p_38 and not find_para_startswith(doc, "3.7.25. UC25"):
        # Insert BEFORE 3.8: heading, caption, empty, table
        # insert_paragraph_after adds AFTER, so insert relative to UC24 empty para
        p_uc24_cap = find_para(doc, "Bảng 3.28. Đặc tả UC24")
        anchor = p_uc24_cap
        # skip empty after caption if any
        if anchor is not None:
            # Find next sibling empty then insert after the table that follows — simpler: insert before 3.8
            # Create nodes just before 3.8 by inserting after previous empty para of UC24
            prev = None
            for p in doc.paragraphs:
                if p._p is p_38._p:
                    break
                prev = p
            if prev is None:
                prev = p_uc24_cap
            h = insert_paragraph_after(
                prev,
                "3.7.25. UC25 – Chatbot tư vấn phim & suất chiếu",
                style="Heading 3",
            )
            cap = insert_paragraph_after(h, "Bảng 3.29. Đặc tả UC25", style="Normal")
            spacer = insert_paragraph_after(cap, "", style="Normal")
            # Clone UC24 table (tables[30]) as template
            uc_template = doc.tables[30]
            tbl = insert_table_after(spacer, rows=6, cols=2, template=uc_template)
            fill_2col_table(
                tbl,
                [
                    ("Trường", "Nội dung"),
                    ("Mã UC", "UC25"),
                    ("Tên", "Chatbot tư vấn phim & suất chiếu (CineWave Agent)"),
                    ("Tác nhân", "Customer; hệ thống ngoài Gemini API"),
                    (
                        "Luồng chính",
                        "Mở widget chat (web/mobile) → nhập câu hỏi → Backend POST /chat → Gemini function calling (search_movies / search_showtimes / get_movie_details trên catalog) → trả lời + cards phim/suất + quick replies + link đặt vé",
                    ),
                    ("Yêu cầu liên quan", "FR27"),
                ],
            )

    # ---------- Chương 4 ----------
    replace_exact(
        doc,
        "Kiến trúc tách client (Next.js, Expo), Backend Express, MongoDB/SePay/SMTP và AI server độc lập https://github.com/tranhaithien04/server-YOLO-CINEWAVE.",
        "Kiến trúc tách client (Next.js, Expo), Backend Express (gồm module chat/Gemini), MongoDB/SePay/SMTP, AI server YOLO độc lập https://github.com/tranhaithien04/server-YOLO-CINEWAVE và Gemini API (cloud) cho chatbot agent.",
    )
    replace_exact(
        doc,
        "routes → services → models/db; age-verification.service gọi AI_SERVICE_URL.",
        "routes → services → models/db; age-verification.service gọi AI_SERVICE_URL; chat.service gọi Gemini (GEMINI_API_KEY) với tools catalog.",
    )
    replace_exact(
        doc,
        "Next.js App Router + views/api; Expo screens + api/client; AgeGateDialog/Modal.",
        "Next.js App Router + views/api; Expo screens + api/client; AgeGateDialog/Modal; ChatbotWidget (web/mobile) gọi POST /chat.",
    )
    replace_exact(
        doc,
        "Class diagram logic mô tả User, Movie, Showtime, RoomLayout, Booking, Notification, AgeVerification, PaymentIntent, TicketView và AIService.",
        "Class diagram logic mô tả User, Movie, Showtime, RoomLayout, Booking, Notification, AgeVerification, PaymentIntent, TicketView, ChatAgent/ChatReply và AIService.",
    )
    replace_exact(
        doc,
        "Trang chủ, danh sách/chi tiết phim, sơ đồ ghế, checkout nhiều bước, cổng admin.",
        "Trang chủ, danh sách/chi tiết phim, sơ đồ ghế, checkout nhiều bước, widget chatbot góc màn hình (ẩn trên /admin, /staff, /gate), cổng admin.",
    )
    replace_exact(
        doc,
        "Đặt vé, AgeGate camera/gallery, vé của tôi, StaffScan, Admin suite.",
        "Đặt vé, AgeGate camera/gallery, vé của tôi, ChatbotWidget nổi, StaffScan, Admin suite.",
    )

    # Sequence 4.5.4 after 4.5.3
    p_seq_checkin = find_para(doc, "4.5.3. Soát vé check-in")
    if p_seq_checkin and not find_para(doc, "4.5.4. Chatbot CineWave Agent"):
        # find caption hình 4.6
        cap46 = find_para(doc, "Hình 4.6. Sequence Diagram soát vé check-in")
        anchor = cap46 or p_seq_checkin
        h = insert_paragraph_after(anchor, "4.5.4. Chatbot CineWave Agent", style="Heading 3")
        b1 = insert_paragraph_after(
            h,
            "Client (ChatbotWidget) gửi message + context/history → Backend chat.controller → chat.service vòng lặp agent (tối đa 5 bước) gọi Gemini generateContent kèm tools → thực thi search_movies / search_showtimes / get_movie_details trên catalog → model trả JSON intent → hydrate thành reply, movie/showtime cards, links đặt vé, quickReplies.",
            style="Normal",
        )
        insert_paragraph_after(b1, "Hình 4.8. Sequence Diagram chatbot CineWave Agent", style="Normal")

    # ---------- Chương 5 ----------
    replace_exact(
        doc,
        "Monorepo CINEWAVE: backend/, frontend/, mobile/, deploy/. AI: repository server-YOLO-CINEWAVE.",
        "Monorepo CINEWAVE: backend/ (gồm chat.service, gemini.service, routes /chat), frontend/ (chatbot-widget), mobile/ (ChatbotWidget), deploy/. AI detection: repository server-YOLO-CINEWAVE; LLM: Google Gemini API.",
    )
    replace_exact(
        doc,
        "Express REST, JWT, SePay, SMTP, age-verification forward tới AI.",
        "Express REST, JWT, SePay, SMTP, age-verification forward tới AI; module chatbot POST /chat (Gemini function calling + catalog tools).",
    )
    replace_exact(
        doc,
        "Next.js khách hàng + admin; AgeGateDialog; trang báo cáo/audit.",
        "Next.js khách hàng + admin; AgeGateDialog; ChatbotWidget; trang báo cáo/audit.",
    )
    replace_exact(
        doc,
        "Đặt vé, age-gate, thanh toán, vé QR, hủy/đổi, thông báo, admin CRUD, staff check-in (web/mobile).",
        "Đặt vé, age-gate, thanh toán, vé QR, hủy/đổi, thông báo, chatbot tư vấn phim/suất, admin CRUD, staff check-in (web/mobile).",
    )
    replace_exact(
        doc,
        "Nhóm bổ sung screenshot UI web/mobile/admin/staff trước khi in đóng quyển. Các hình AI/Roboflow đã chèn tại 5.7.",
        "Nhóm bổ sung screenshot UI web/mobile/admin/staff và widget chatbot trước khi in đóng quyển. Các hình AI/Roboflow đã chèn tại 5.7.",
    )

    # Insert 5.7.7 after 5.7.6 body
    p_576 = find_para(doc, "5.7.6. Server YOLO (server-YOLO-CINEWAVE)")
    if p_576 and not find_para(doc, "5.7.7. Chatbot Gemini (CineWave Agent)"):
        # find last content before 5.8
        p_58 = find_para(doc, "5.8. Triển khai hệ thống")
        prev = None
        for p in doc.paragraphs:
            if p_58 is not None and p._p is p_58._p:
                break
            prev = p
        anchor = prev or p_576
        h = insert_paragraph_after(anchor, "5.7.7. Chatbot Gemini (CineWave Agent)", style="Heading 3")
        t1 = insert_paragraph_after(
            h,
            "Backend cấu hình GEMINI_API_KEY / GEMINI_MODEL (mặc định gemini-3.5-flash-lite, có fallback lite khi quá tải). chat.service khai báo 3 tool: search_movies (tên/thể loại/diễn viên/đạo diễn/chủ đề/status), search_showtimes (giờ linh hoạt/cố định, ngày, rạp, phương án thay thế), get_movie_details. Agent chỉ trả lời phạm vi phim ảnh, không spoil sâu, không lộ dữ liệu cá nhân; UI web/mobile hiển thị cards và deep-link /showtimes/{id}/seats.",
            style="Normal",
        )
        insert_paragraph_after(t1, "Hình 5.10. Minh họa giao diện chatbot CineWave Agent", style="Normal")

    # ---------- Chương 6–7 ----------
    replace_exact(
        doc,
        "Xác nhận chức năng nghiệp vụ, tích hợp AI/thanh toán, và chất lượng detection phục vụ age-gate.",
        "Xác nhận chức năng nghiệp vụ, tích hợp AI detection/thanh toán/chatbot Gemini, và chất lượng detection phục vụ age-gate.",
    )
    replace_exact(
        doc,
        "Các TC cốt lõi đạt trong demo; train-4 đạt P≈0,993; R≈0,998; mAP50≈0,992.",
        "Các TC cốt lõi đạt trong demo (gồm chatbot hỏi suất/phim và nhận link đặt vé); train-4 đạt P≈0,993; R≈0,998; mAP50≈0,992.",
    )
    replace_exact(
        doc,
        "Đạt mục tiêu đồ án: sản phẩm chạy, AI có số liệu, tách service rõ. Cần thêm test tự động và anti-spoof.",
        "Đạt mục tiêu đồ án: sản phẩm chạy, AI detection có số liệu, chatbot agent tích hợp catalog, tách service rõ. Cần thêm test tự động, anti-spoof và giám sát hạn mức Gemini.",
    )
    # Add limitation about Gemini if not present
    p_lim = find_para(doc, "– Chưa anti-spoof chuyên sâu")
    if p_lim and not any("Gemini" in p.text and "hạn mức" in p.text for p in doc.paragraphs):
        insert_paragraph_after(
            p_lim,
            "– Chatbot phụ thuộc Gemini API (quota/độ trễ free tier; cần GEMINI_API_KEY)",
            style="Normal",
        )

    replace_exact(
        doc,
        "Hoàn thành CINEWAVE + server-YOLO-CINEWAVE, age-gate CCCD, triển khai thử và báo cáo đầy đủ.",
        "Hoàn thành CINEWAVE + server-YOLO-CINEWAVE, age-gate CCCD, chatbot CineWave Agent (Gemini), triển khai thử và báo cáo đầy đủ.",
    )
    p_eval = find_para(doc, "– Đánh giá train-4")
    if p_eval and not any("CineWave Agent" in p.text or "chatbot Gemini" in p.text for p in doc.paragraphs if p.style and p.style.name == "Normal"):
        # check specifically for completed features list
        pass
    if p_eval and not any(p.text.strip().startswith("– Chatbot") for p in doc.paragraphs):
        insert_paragraph_after(p_eval, "– Chatbot CineWave Agent (web/mobile, Gemini tools)", style="Normal")

    replace_exact(
        doc,
        "Kiểm thử tự động, chi phí/tài nguyên AI, chống giả mạo ảnh còn hạn chế.",
        "Kiểm thử tự động, chi phí/tài nguyên AI (YOLO server + hạn mức Gemini), chống giả mạo ảnh còn hạn chế.",
    )
    p_future = find_para(doc, "– Đa rạp/đa cổng thanh toán")
    if p_future and not any("đa phiên chat" in p.text.lower() or "RAG" in p.text for p in doc.paragraphs):
        insert_paragraph_after(
            p_future,
            "– Mở rộng chatbot: lịch sử dài hạn, cá nhân hóa gợi ý, đa ngôn ngữ, giám sát chi phí token",
            style="Normal",
        )

    # ---------- Tài liệu tham khảo ----------
    p_ref10 = find_para(doc, "[10] https://github.com/tranhaithien04/server-YOLO-CINEWAVE")
    if p_ref10 and not any("Gemini API" in p.text for p in doc.paragraphs):
        insert_paragraph_after(
            p_ref10,
            "[11] Google Gemini API – https://ai.google.dev/gemini-api/docs",
            style="Normal",
        )

    # ---------- Phụ lục ----------
    replace_exact(
        doc,
        "Đăng ký/đăng nhập → chọn phim/suất/ghế → (CCCD nếu cần) → thanh toán → nhận vé QR.",
        "Đăng ký/đăng nhập → (tuỳ chọn mở chatbot hỏi phim/suất) → chọn phim/suất/ghế → (CCCD nếu cần) → thanh toán → nhận vé QR.",
    )
    replace_exact(
        doc,
        "Clone CINEWAVE; cấu hình .env (MONGODB_URI, JWT, AI_SERVICE_URL=http://localhost:8000); npm ci && npm run dev tương ứng từng app. Xem DEPLOY.md.",
        "Clone CINEWAVE; cấu hình .env (MONGODB_URI, JWT, AI_SERVICE_URL=http://localhost:8000, GEMINI_API_KEY, tuỳ chọn GEMINI_MODEL); npm ci && npm run dev tương ứng từng app. Xem DEPLOY.md.",
    )
    p_c2 = find_para(doc, "C.2. Age-verification")
    if p_c2 and not find_para(doc, "C.3. Chatbot / Gemini agent"):
        # after C.2 body
        body = None
        found = False
        for p in doc.paragraphs:
            if p.text.strip() == "C.2. Age-verification":
                found = True
                continue
            if found and p.text.strip():
                body = p
                break
        anchor = body or p_c2
        h = insert_paragraph_after(anchor, "C.3. Chatbot / Gemini agent", style="Heading 2")
        insert_paragraph_after(
            h,
            "POST /chat nhận { message, context, history }. chat.service gọi Gemini với tools search_movies, search_showtimes, get_movie_details; thực thi tool trên listMovies/listShowtimes; parse JSON agent → hydrate ChatReply (reply, movies, showtimes, links, quickReplies). Widget frontend/mobile gọi askChatbot và hiển thị cards/deep-link đặt vé.",
            style="Normal",
        )

    # ---------- Tables updates ----------
    # Abbreviations table 1
    abbr = doc.tables[1]
    existing_abbr = {r.cells[0].text.strip() for r in abbr.rows}
    for code, meaning in [
        ("LLM", "Large Language Model"),
        ("Gemini", "Google Gemini (API mô hình ngôn ngữ)"),
    ]:
        if code not in existing_abbr:
            add_row(abbr, [code, meaning])

    # Tech table 2
    tech = doc.tables[2]
    tech_names = {r.cells[0].text.strip() for r in tech.rows}
    if "Chatbot" not in tech_names:
        add_row(tech, ["Chatbot", "Gemini API, function calling", "Tư vấn phim/suất, dẫn đặt vé"])

    # Roles table 3
    roles = doc.tables[3]
    role_names = {r.cells[0].text.strip() for r in roles.rows}
    if "CUSTOMER" in role_names:
        for r in roles.rows:
            if r.cells[0].text.strip() == "CUSTOMER":
                r.cells[1].text = "Đặt vé, thanh toán, xem vé, xác minh tuổi, chat tư vấn phim/suất"
    if "Gemini API" not in role_names:
        add_row(roles, ["Gemini API", "Hệ thống ngoài: LLM chatbot agent"])

    # FR table 4
    fr = doc.tables[4]
    fr_codes = {r.cells[0].text.strip() for r in fr.rows}
    if "FR27" not in fr_codes:
        add_row(fr, ["FR27", "Chatbot", "Chatbot tư vấn phim/suất (Gemini) + dẫn đặt vé"])

    # NFR table 5 - optional chatbot NFR
    nfr = doc.tables[5]
    nfr_codes = {r.cells[0].text.strip() for r in nfr.rows}
    if "NFR07" not in nfr_codes:
        add_row(nfr, ["NFR07", "Chatbot", "Không bịa suất; chỉ dùng catalog; giới hạn độ dài câu hỏi/history"])

    # Actors table 6
    actors = doc.tables[6]
    actor_names = {r.cells[0].text.strip() for r in actors.rows}
    for r in actors.rows:
        if r.cells[0].text.strip() == "Customer":
            r.cells[2].text = "Đặt vé, thanh toán, xác minh tuổi, quản lý vé, chat tư vấn"
    if "Gemini API" not in actor_names:
        add_row(actors, ["Gemini API", "Hệ thống ngoài (supporting)", "LLM + function calling cho chatbot"])

    # API table 32
    api = doc.tables[32]
    api_groups = {r.cells[0].text.strip() for r in api.rows}
    if "Chatbot" not in api_groups:
        add_row(api, ["Chatbot", "POST /chat", "CineWave Agent (Gemini + catalog tools)"])

    # Test cases table 38
    tc = doc.tables[38]
    tc_ids = {r.cells[0].text.strip() for r in tc.rows}
    if "TC11" not in tc_ids:
        add_row(tc, ["TC11", "Chatbot hỏi suất/phim", "Trả lời + cards/link đặt vé, không bịa suất", "Đạt"])
    if "TC12" not in tc_ids:
        add_row(tc, ["TC12", "Chatbot ngoài phạm vi / thiếu key", "Từ chối lịch sự hoặc báo cấu hình GEMINI", "Đạt"])

    # Integration table 39
    integ = doc.tables[39]
    integ_flows = {r.cells[0].text.strip() for r in integ.rows}
    if "Chatbot" not in integ_flows:
        add_row(integ, ["Chatbot", "Client→API→Gemini→catalog", "Reply + cards đúng dữ liệu"])

    # ---------- Danh mục bảng / hình (static lists) ----------
    # Insert Bảng 3.29 after Bảng 3.28 line
    p_b328 = find_para_startswith(doc, "Bảng 3.28. Đặc tả UC24")
    if p_b328 and not any(p.text.strip().startswith("Bảng 3.29") for p in doc.paragraphs):
        # Only the danh muc entry (has tab + page), not the caption in chapter
        if "\t" in p_b328.text:
            insert_paragraph_after(p_b328, "Bảng 3.29. Đặc tả UC25\t16", style="Normal")

    p_h46 = find_para_startswith(doc, "Hình 4.6. Sequence Diagram soát vé check-in")
    if p_h46 and "\t" in p_h46.text and not any("Hình 4.8" in p.text for p in doc.paragraphs if "\t" in p.text):
        # After 4.7 ERD in list? Insert after 4.6 line then user will refresh; also add 4.8
        p_h47 = find_para_startswith(doc, "Hình 4.7. ERD logic MongoDB CINEWAVE")
        anchor = p_h47 if p_h47 and "\t" in (p_h47.text or "") else p_h46
        insert_paragraph_after(anchor, "Hình 4.8. Sequence Diagram chatbot CineWave Agent\t21", style="Normal")

    p_h59 = find_para_startswith(doc, "Hình 5.9. Minh họa dự đoán validation")
    if p_h59 and "\t" in p_h59.text and not any("Hình 5.10" in p.text for p in doc.paragraphs if "\t" in p.text):
        insert_paragraph_after(p_h59, "Hình 5.10. Minh họa giao diện chatbot CineWave Agent\t30", style="Normal")

    # ---------- TOC static entries: insert new headings near related entries ----------
    def insert_toc_after_prefix(prefix: str, toc_text: str, style: str) -> None:
        for p in doc.paragraphs:
            if p.style and p.style.name.startswith("toc") and p.text.strip().startswith(prefix):
                insert_paragraph_after(p, toc_text, style=style)
                return

    if not any(
        p.style and p.style.name.startswith("toc") and "UC25" in p.text for p in doc.paragraphs
    ):
        insert_toc_after_prefix(
            "3.7.24. UC24",
            "3.7.25. UC25 – Chatbot tư vấn phim & suất chiếu\t16",
            "toc 3",
        )
    if not any(
        p.style and p.style.name.startswith("toc") and "4.5.4" in p.text for p in doc.paragraphs
    ):
        insert_toc_after_prefix(
            "4.5.3. Soát vé check-in",
            "4.5.4. Chatbot CineWave Agent\t21",
            "toc 3",
        )
    if not any(
        p.style and p.style.name.startswith("toc") and "5.7.7" in p.text for p in doc.paragraphs
    ):
        insert_toc_after_prefix(
            "5.7.6. Server YOLO",
            "5.7.7. Chatbot Gemini (CineWave Agent)\t30",
            "toc 3",
        )
    if not any(
        p.style and p.style.name.startswith("toc") and "2.1.3" in p.text for p in doc.paragraphs
    ):
        insert_toc_after_prefix(
            "2.1.2. Object detection",
            "2.1.3. Chatbot agent và function calling\t3",
            "toc 3",
        )
    if not any(
        p.style and p.style.name.startswith("toc") and "C.3" in p.text for p in doc.paragraphs
    ):
        insert_toc_after_prefix(
            "C.2. Age-verification",
            "C.3. Chatbot / Gemini agent\t37",
            "toc 2",
        )

    doc.save(str(DOC_PATH))
    print("Saved content updates:", DOC_PATH)


if __name__ == "__main__":
    main()
