# -*- coding: utf-8 -*-
"""
So do UML CINEWAVE – chuan hoa:
- Chi Customer/Staff/Admin = tac nhan nguoi (stick figure)
- AI Server, SePay = he thong ngoai (hinh chu nhat <<he thong ngoai>>)
- Association noi dung; extend/include chi giua use case
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle, Ellipse, Rectangle, Polygon, FancyArrowPatch
from matplotlib.patches import ConnectionPatch

OUT = Path(__file__).resolve().parent / "bao_cao_assets" / "diagrams"
OUT.mkdir(parents=True, exist_ok=True)


def _setup(ax, w, h):
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_facecolor("white")


def _rbox(ax, x, y, w, h, text, *, fc="#F5F7FA", ec="#1F2937", fs=8, bold=False, tc="#111827"):
    ax.add_patch(
        FancyBboxPatch(
            (x, y), w, h,
            boxstyle="round,pad=0.02,rounding_size=0.12",
            linewidth=1.2, edgecolor=ec, facecolor=fc, zorder=2,
        )
    )
    ax.text(
        x + w / 2, y + h / 2, text, ha="center", va="center",
        fontsize=fs, fontweight="bold" if bold else "normal",
        color=tc, zorder=3, family="DejaVu Sans",
    )
    return dict(cx=x + w / 2, cy=y + h / 2, x=x, y=y, w=w, h=h, L=x, R=x + w, B=y, T=y + h)


def _save(fig, name):
    path = OUT / name
    fig.savefig(path, dpi=220, bbox_inches="tight", facecolor="white", pad_inches=0.25)
    plt.close(fig)
    print("saved", path.name)
    return path


def _actor_human(ax, x, y, label):
    ax.add_patch(Circle((x, y + 0.55), 0.16, fill=False, ec="#111827", lw=1.35, zorder=2))
    ax.plot([x, x], [y + 0.39, y + 0.08], color="#111827", lw=1.35, zorder=2)
    ax.plot([x - 0.25, x + 0.25], [y + 0.28, y + 0.28], color="#111827", lw=1.35, zorder=2)
    ax.plot([x, x - 0.2], [y + 0.08, y - 0.3], color="#111827", lw=1.35, zorder=2)
    ax.plot([x, x + 0.2], [y + 0.08, y - 0.3], color="#111827", lw=1.35, zorder=2)
    ax.text(x, y - 0.52, label, ha="center", va="top", fontsize=8.5, fontweight="bold", family="DejaVu Sans")
    return dict(cx=x, cy=y + 0.2, x=x)


def _actor_system(ax, x, y, w, h, title, subtitle=""):
    """He thong ngoai: hinh chu nhat, khong ve stick figure."""
    ax.add_patch(Rectangle((x, y), w, h, facecolor="#F3E8FF", edgecolor="#6B21A8", lw=1.4, zorder=2))
    ax.text(x + w / 2, y + h - 0.28, "«hệ thống ngoài»", ha="center", va="center", fontsize=6.5, color="#6B21A8", family="DejaVu Sans", zorder=3)
    ax.text(x + w / 2, y + h / 2 - 0.05, title, ha="center", va="center", fontsize=8, fontweight="bold", family="DejaVu Sans", zorder=3)
    if subtitle:
        ax.text(x + w / 2, y + 0.22, subtitle, ha="center", va="center", fontsize=6.5, color="#4B5563", family="DejaVu Sans", zorder=3)
    return dict(cx=x + w / 2, cy=y + h / 2, L=x, R=x + w, B=y, T=y + h)


def _uc(ax, x, y, text, w=2.65, h=0.72):
    ax.add_patch(Ellipse((x, y), w, h, facecolor="#EEF2FF", edgecolor="#312E81", lw=1.15, zorder=2))
    ax.text(x, y, text, ha="center", va="center", fontsize=6.8, family="DejaVu Sans", zorder=3)
    return dict(cx=x, cy=y, L=x - w / 2, R=x + w / 2, B=y - h / 2, T=y + h / 2)


def _assoc(ax, x1, y1, x2, y2, *, color="#374151", lw=0.95):
    """Duong thang ngang/doc don gian, khong cheo neu cung hang."""
    ax.plot([x1, x2], [y1, y2], color=color, lw=lw, zorder=1, solid_capstyle="round")


def _dashed_arrow(ax, x1, y1, x2, y2, *, color="#B45309", label=None, label_xy=None):
    ax.annotate(
        "",
        xy=(x2, y2),
        xytext=(x1, y1),
        arrowprops=dict(arrowstyle="->", color=color, lw=1.05, linestyle="--"),
        zorder=1,
    )
    if label:
        lx, ly = label_xy or ((x1 + x2) / 2, (y1 + y2) / 2 + 0.18)
        ax.text(lx, ly, label, fontsize=6.2, color=color, ha="center", family="DejaVu Sans",
                bbox=dict(fc="white", ec="none", pad=0.12), zorder=4)


# ---------------------------------------------------------------------------
# USE CASE – dung chuan
# ---------------------------------------------------------------------------

def draw_usecase():
    """
    Tac nhan nguoi: Customer, Staff, Admin.
    He thong ngoai: AI Server, SePay (hinh chu nhat).
    Quan he:
      - association actor <-> UC
      - UC07 <<extend>> UC06 (neu T13/T16/T18)  [extend: dieu kien]
      - UC12 <<extend>> UC06 (tuy chon mua kem)   [extend optional]
      - UC07 --association--> AI Server
      - UC08 --association--> SePay
    """
    fig, ax = plt.subplots(figsize=(18, 13.2))
    _setup(ax, 18, 13.0)

    # System boundary (chừa đáy cho hệ thống ngoài)
    ax.add_patch(
        FancyBboxPatch(
            (3.5, 1.35), 10.6, 10.5,
            boxstyle="round,pad=0.02,rounding_size=0.12",
            lw=1.7, ec="#111827", fc="#FAFAFA", zorder=0,
        )
    )
    ax.text(8.8, 11.55, "Hệ thống CINEWAVE", ha="center", fontsize=13, fontweight="bold", family="DejaVu Sans")

    # Human actors
    cus = _actor_human(ax, 1.35, 8.8, "Customer")
    staff = _actor_human(ax, 1.35, 2.8, "Staff")
    admin = _actor_human(ax, 16.55, 8.2, "Admin")

    # External systems BELOW boundary (tránh cắt cột Admin)
    ai = _actor_system(ax, 8.5, 0.15, 2.9, 0.95, "AI Server (YOLO/OCR/QR)", "server-YOLO-CINEWAVE")
    sepay = _actor_system(ax, 12.0, 0.15, 2.7, 0.95, "SePay", "Cổng thanh toán VietQR")

    # --- Use cases layout (3 columns) – toàn bộ nằm trong boundary y>=1.35 ---
    left_specs = [
        (5.15, 10.7, "UC01 Đăng ký tài khoản"),
        (5.15, 9.9, "UC02 Đăng nhập\n(Email / Google)"),
        (5.15, 9.1, "UC03 Xác minh email"),
        (5.15, 8.3, "UC04 Duyệt / tìm phim"),
        (5.15, 7.5, "UC05 Xem chi tiết & trailer"),
        (5.15, 6.7, "UC06 Chọn suất & giữ ghế"),
        (5.15, 5.9, "UC07 Xác minh tuổi CCCD"),
        (5.15, 5.1, "UC08 Thanh toán VietQR"),
        (5.15, 4.3, "UC09 Nhận / quản lý vé QR"),
        (5.15, 3.5, "UC10 Hủy / đổi suất"),
        (5.15, 2.7, "UC11 Nhận thông báo"),
        (5.15, 1.9, "UC12 Mua kèm concessions"),
    ]
    mid_specs = [
        (8.8, 4.3, "UC13 Soát vé / Check-in"),
        (8.8, 3.2, "UC14 Tra cứu vé (inspect)"),
    ]
    right_specs = [
        (12.2, 10.7, "UC15 QL Phim"),
        (12.2, 9.9, "UC16 QL Suất chiếu"),
        (12.2, 9.1, "UC17 QL Phòng / layout"),
        (12.2, 8.3, "UC18 QL Người dùng & role"),
        (12.2, 7.5, "UC19 QL Concessions"),
        (12.2, 6.7, "UC20 Báo cáo doanh thu"),
        (12.2, 5.9, "UC21 Xem audit age-gate"),
        (12.2, 5.1, "UC22 Gửi thông báo HT"),
        (12.2, 4.3, "UC23 Cấu hình hệ thống"),
        (12.2, 3.2, "UC24 Import phim TMDB"),
    ]

    pts = {}
    for x, y, t in left_specs + mid_specs + right_specs:
        pts[t] = _uc(ax, x, y, t)

    # Customer associations – straight horizontal to left edge of each UC
    for x, y, t in left_specs:
        _assoc(ax, cus["cx"] + 0.45, y, pts[t]["L"], y)

    # Staff – only UC13, UC14 (horizontal from left)
    for t in ["UC13 Soát vé / Check-in", "UC14 Tra cứu vé (inspect)"]:
        uy = pts[t]["cy"]
        _assoc(ax, staff["cx"] + 0.45, uy, pts[t]["L"], uy)

    # Admin – horizontal to right column only
    for x, y, t in right_specs:
        _assoc(ax, pts[t]["R"], y, admin["cx"] - 0.45, y)

    # Ghi chú Admin cũng soát vé (tránh vẽ thêm đường cắt sơ đồ)
    ax.text(8.8, 1.55, "Ghi chú: Admin cũng thực hiện UC13 (Soát vé / Check-in).", fontsize=7, color="#4B5563", ha="center", family="DejaVu Sans",
            bbox=dict(fc="#F9FAFB", ec="#D1D5DB", pad=0.2), zorder=4)

    # <<extend>> UC07 extends UC06 (conditional age gate)
    _dashed_arrow(
        ax,
        pts["UC07 Xác minh tuổi CCCD"]["cx"] + 0.25,
        pts["UC07 Xác minh tuổi CCCD"]["T"],
        pts["UC06 Chọn suất & giữ ghế"]["cx"] + 0.25,
        pts["UC06 Chọn suất & giữ ghế"]["B"],
        color="#B45309",
        label="«extend»\n(nếu T13/T16/T18)",
        label_xy=(6.9, 5.9),
    )

    # <<extend>> UC12 extends UC06 (optional concessions) – đường bên trái oval, không cắt Staff
    u12 = pts["UC12 Mua kèm concessions"]
    u06 = pts["UC06 Chọn suất & giữ ghế"]
    _assoc(ax, u12["L"] - 0.25, u12["cy"], u12["L"] - 0.25, u06["cy"], color="#0369A1", lw=1.0)
    _dashed_arrow(
        ax,
        u12["L"] - 0.25,
        u06["cy"],
        u06["L"],
        u06["cy"],
        color="#0369A1",
        label="«extend» (tuỳ chọn)",
        label_xy=(3.85, 6.55),
    )

    # Nối hệ thống ngoài: xuống đáy khung rồi ra ngoài (không xuyên cột Admin)
    u7 = pts["UC07 Xác minh tuổi CCCD"]
    u8 = pts["UC08 Thanh toán VietQR"]
    _assoc(ax, u7["cx"], u7["B"], u7["cx"], 1.45, color="#7C3AED", lw=1.2)
    _assoc(ax, u7["cx"], 1.45, ai["cx"], 1.45, color="#7C3AED", lw=1.2)
    _assoc(ax, ai["cx"], 1.45, ai["cx"], ai["T"], color="#7C3AED", lw=1.2)
    ax.text(6.6, 1.6, "gọi /analyze", fontsize=6.5, color="#7C3AED", family="DejaVu Sans")

    _assoc(ax, u8["cx"], u8["B"], u8["cx"], 1.45, color="#059669", lw=1.2)
    _assoc(ax, u8["cx"], 1.45, sepay["cx"], 1.45, color="#059669", lw=1.2)
    _assoc(ax, sepay["cx"], 1.45, sepay["cx"], sepay["T"], color="#059669", lw=1.2)
    ax.text(10.55, 1.6, "VietQR/webhook", fontsize=6.5, color="#059669", family="DejaVu Sans")

    # Legend dưới cùng
    ax.add_patch(Rectangle((0.4, -0.55), 17.2, 0.5, facecolor="#F9FAFB", edgecolor="#D1D5DB", lw=0.8))
    ax.text(
        9.0, -0.3,
        "Chú thích: hình người = tác nhân người dùng; hình chữ nhật tím = hệ thống ngoài (supporting actor). "
        "Nét liền = association; nét đứt mũi tên = «extend» giữa 2 use case (không dùng «include» tới hệ thống ngoài).",
        ha="center", va="center", fontsize=7, family="DejaVu Sans",
    )
    ax.set_ylim(-0.7, 12.5)
    return _save(fig, "usecase.png")


# ---------------------------------------------------------------------------
# CLASS
# ---------------------------------------------------------------------------

def draw_class():
    fig, ax = plt.subplots(figsize=(15.5, 10.8))
    _setup(ax, 15.5, 10.8)

    def clazz(x, y, w, h, title, body, fc="#FFFBEB"):
        ax.add_patch(Rectangle((x, y), w, h, facecolor=fc, edgecolor="#111827", lw=1.15, zorder=2))
        ax.plot([x, x + w], [y + h - 0.42, y + h - 0.42], color="#111827", lw=1.0, zorder=3)
        ax.text(x + w / 2, y + h - 0.21, title, ha="center", va="center", fontsize=8.5, fontweight="bold", family="DejaVu Sans", zorder=3)
        ax.text(x + 0.1, y + h - 0.55, body, ha="left", va="top", fontsize=6.5, family="DejaVu Sans", zorder=3, linespacing=1.28)
        return dict(x=x, y=y, w=w, h=h, cx=x + w / 2, cy=y + h / 2, T=y + h, B=y, L=x, R=x + w)

    u = clazz(0.35, 7.35, 3.15, 2.75, "User",
              "+ id: string\n+ email: string\n+ password?: string\n+ fullName?: string\n+ role: CUSTOMER|STAFF|ADMIN\n+ googleId?: string\n+ refreshTokenHash?\n+ emailVerifiedAt?\n—\n+ login()\n+ verifyEmail()")
    m = clazz(4.05, 7.55, 3.15, 2.55, "Movie",
              "+ id, slug, title\n+ rating: P|K|T13|T16|T18\n+ durationMin\n+ posterUrl, backdropUrl\n+ genres[]\n+ tmdbId?, imdbId?\n—\n+ list() / getBySlug()")
    s = clazz(7.75, 7.55, 3.15, 2.55, "Showtime",
              "+ id\n+ movieSlug\n+ cinema, room\n+ startsAt\n+ priceBase\n+ closed, blockedSeats[]\n—\n+ getAvailableSeats()")
    r = clazz(11.5, 7.7, 3.5, 2.35, "RoomLayout",
              "+ id\n+ cinema, room\n+ seats[{label,row,number,\n   type, partner?}]\n—\n+ upsertLayout()")

    b = clazz(4.0, 3.55, 3.55, 3.15, "Booking",
              "+ id, code\n+ showtimeId, movieSlug\n+ userEmail?\n+ seats[]\n+ status: HELD|PENDING_PAYMENT|\n   PAID|USED|CANCELLED|…\n+ seatTotal, concessionTotal\n+ concessions[]\n+ payment*, holdExpiresAt\n—\n+ hold() / pay() / checkIn()")
    n = clazz(0.35, 3.85, 3.15, 2.55, "Notification",
              "+ id, userId, userEmail\n+ type, title, body\n+ href?, bookingId?\n+ readAt?, emailSentAt?\n—\n+ markRead()\n+ broadcast()")
    a = clazz(8.25, 3.85, 3.35, 2.75, "AgeVerification",
              "+ id, userEmail\n+ rating, requiredAge\n+ ageComputed?\n+ result: PASS|FAIL\n+ idMasked?, idHash?\n+ confidence?, reasons[]\n—\n+ verify(file)")
    ai = clazz(12.15, 4.15, 2.95, 2.25, "<<external>>\nAIService",
               "+ POST /detect\n+ POST /analyze\n—\n+ analyzeImage()", fc="#EDE9FE")
    p = clazz(8.25, 0.55, 3.35, 2.25, "PaymentIntent",
              "+ provider: SePay|MOCK\n+ paymentCode\n+ qrPayload\n+ expiresAt\n—\n+ createIntent()\n+ confirm()/webhook()", fc="#ECFDF5")
    t = clazz(4.0, 0.55, 3.55, 2.25, "<<derived>>\nTicketView",
              "+ code / QR\n+ status\n—\n+ inspect()\n+ checkIn()", fc="#ECFDF5")

    def link(x1, y1, x2, y2, label=None, *, color="#111827", ls="-"):
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle="-|>", color=color, lw=1.05, linestyle=ls), zorder=1)
        if label:
            ax.text((x1 + x2) / 2, (y1 + y2) / 2 + 0.16, label, fontsize=6.5, ha="center",
                    family="DejaVu Sans", bbox=dict(fc="white", ec="none", pad=0.12), zorder=4)

    # Avoid crossing: User->Notification vertical; User->Booking goes right then down
    link(u["cx"] - 0.7, u["B"], n["cx"] - 0.7, n["T"], "1  *")
    link(u["R"], u["B"] + 0.3, b["L"], b["T"] - 0.2, "1  *")
    link(s["cx"], s["B"], b["cx"] + 0.6, b["T"], "1  *")
    link(m["R"], m["cy"], s["L"], s["cy"], "1  *")
    link(s["R"], s["cy"] - 0.35, r["L"], r["cy"] - 0.35, "dùng")
    link(b["R"], b["cy"] + 0.2, a["L"], a["cy"] + 0.2, "0..1")
    link(a["R"], a["cy"], ai["L"], ai["cy"], "HTTP", color="#7C3AED", ls="--")
    link(b["cx"] + 1.0, b["B"], p["cx"], p["T"], "1  0..1")
    link(b["cx"] - 0.7, b["B"], t["cx"], t["T"], "derive", color="#059669", ls="--")

    ax.set_title("Class Diagram logic hệ thống CINEWAVE", fontsize=12, fontweight="bold", family="DejaVu Sans")
    return _save(fig, "class.png")


# ---------------------------------------------------------------------------
# SEQUENCES
# ---------------------------------------------------------------------------

def draw_sequence_age():
    fig, ax = plt.subplots(figsize=(14.5, 9.2))
    _setup(ax, 14.5, 9.2)
    lifelines = [(1.4, "Customer"), (4.0, "Web/Mobile"), (6.8, "Backend API"), (9.7, "YOLO Server"), (12.4, "MongoDB")]
    for x, name in lifelines:
        ax.add_patch(FancyBboxPatch((x - 0.9, 8.45), 1.8, 0.55, boxstyle="round,pad=0.02,rounding_size=0.08", fc="#DBEAFE", ec="#1E3A8A", lw=1.15, zorder=2))
        ax.text(x, 8.72, name, ha="center", va="center", fontsize=8, fontweight="bold", family="DejaVu Sans")
        ax.plot([x, x], [8.45, 0.7], ls="--", color="#9CA3AF", lw=1.0)
    msgs = [
        (1.4, 4.0, 7.9, "1. Bắt đầu checkout (ghế đã chọn)"),
        (4.0, 6.8, 7.3, "2. POST /bookings (hold)"),
        (6.8, 12.4, 6.75, "3. Lưu Booking HELD + TTL"),
        (12.4, 6.8, 6.3, "4. OK"),
        (6.8, 4.0, 5.85, "5. Yêu cầu age-gate nếu T13/T16/T18"),
        (1.4, 4.0, 5.35, "6. Upload ảnh mặt trước CCCD"),
        (4.0, 6.8, 4.85, "7. POST /age-verification (multipart)"),
        (6.8, 9.7, 4.35, "8. POST /analyze"),
        (9.7, 6.8, 3.85, "9. dob, id, name, qr, confidence"),
        (6.8, 6.8, 3.4, "10. Tính tuổi theo ngày suất & rating"),
        (6.8, 12.4, 2.95, "11. Lưu audit metadata (không lưu ảnh lâu)"),
        (6.8, 4.0, 2.4, "12. PASS/FAIL + idMasked"),
        (4.0, 1.4, 1.85, "13. Cho phép / chặn bước thanh toán"),
    ]
    for x1, x2, y, label in msgs:
        ax.annotate("", xy=(x2, y), xytext=(x1, y), arrowprops=dict(arrowstyle="->", color="#111827", lw=1.05), zorder=2)
        ax.text((x1 + x2) / 2, y + 0.16, label, ha="center", fontsize=7, family="DejaVu Sans",
                bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="#E5E7EB"), zorder=3)
    ax.set_title("Sequence Diagram – Xác minh tuổi CCCD", fontsize=12, fontweight="bold", family="DejaVu Sans")
    return _save(fig, "sequence_age.png")


def draw_sequence_pay():
    fig, ax = plt.subplots(figsize=(14.5, 8.6))
    _setup(ax, 14.5, 8.6)
    lifelines = [(1.4, "Customer"), (4.0, "Web/Mobile"), (6.8, "Backend"), (9.6, "SePay"), (12.3, "MongoDB")]
    for x, name in lifelines:
        ax.add_patch(FancyBboxPatch((x - 0.9, 7.9), 1.8, 0.5, boxstyle="round,pad=0.02,rounding_size=0.08", fc="#D1FAE5", ec="#065F46", lw=1.15, zorder=2))
        ax.text(x, 8.15, name, ha="center", va="center", fontsize=8, fontweight="bold", family="DejaVu Sans")
        ax.plot([x, x], [7.9, 0.65], ls="--", color="#9CA3AF", lw=1.0)
    msgs = [
        (1.4, 4.0, 7.35, "1. Xác nhận thanh toán"),
        (4.0, 6.8, 6.8, "2. POST /payments/intent"),
        (6.8, 12.3, 6.3, "3. PENDING_PAYMENT"),
        (6.8, 9.6, 5.8, "4. Tạo VietQR qua SePay"),
        (9.6, 6.8, 5.3, "5. QR + expiresAt"),
        (6.8, 4.0, 4.8, "6. Hiển thị QR"),
        (1.4, 9.6, 4.25, "7. Chuyển khoản (ngoài hệ thống)"),
        (9.6, 6.8, 3.7, "8. Webhook / confirm"),
        (6.8, 12.3, 3.15, "9. Cập nhật PAID + mã vé"),
        (6.8, 4.0, 2.55, "10. Trả vé QR"),
        (4.0, 1.4, 1.95, "11. Hiển thị vé điện tử"),
        (6.8, 4.0, 1.35, "12. Gửi thông báo / email (nếu bật)"),
    ]
    for x1, x2, y, label in msgs:
        ax.annotate("", xy=(x2, y), xytext=(x1, y), arrowprops=dict(arrowstyle="->", color="#111827", lw=1.05), zorder=2)
        ax.text((x1 + x2) / 2, y + 0.14, label, ha="center", fontsize=7, family="DejaVu Sans",
                bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="#E5E7EB"), zorder=3)
    ax.set_title("Sequence Diagram – Thanh toán VietQR & nhận vé", fontsize=12, fontweight="bold", family="DejaVu Sans")
    return _save(fig, "sequence_pay.png")


def draw_sequence_checkin():
    fig, ax = plt.subplots(figsize=(12, 7))
    _setup(ax, 12, 7)
    lifelines = [(1.5, "Staff"), (4.5, "Mobile/Web"), (7.5, "Backend"), (10.2, "MongoDB")]
    for x, name in lifelines:
        ax.add_patch(FancyBboxPatch((x - 0.9, 6.3), 1.8, 0.5, boxstyle="round,pad=0.02,rounding_size=0.08", fc="#FFEDD5", ec="#9A3412", lw=1.15, zorder=2))
        ax.text(x, 6.55, name, ha="center", va="center", fontsize=8, fontweight="bold", family="DejaVu Sans")
        ax.plot([x, x], [6.3, 0.6], ls="--", color="#9CA3AF", lw=1.0)
    msgs = [
        (1.5, 4.5, 5.7, "1. Quét QR / nhập mã vé"),
        (4.5, 7.5, 5.15, "2. POST /tickets/:code/check-in"),
        (7.5, 10.2, 4.6, "3. Tìm Booking PAID"),
        (10.2, 7.5, 4.1, "4. Dữ liệu vé"),
        (7.5, 7.5, 3.55, "5. Kiểm tra hợp lệ / chưa USED"),
        (7.5, 10.2, 3.0, "6. Cập nhật USED + checkedInAt"),
        (7.5, 4.5, 2.4, "7. Kết quả check-in"),
        (4.5, 1.5, 1.8, "8. Hiển thị thành công / lỗi"),
    ]
    for x1, x2, y, label in msgs:
        ax.annotate("", xy=(x2, y), xytext=(x1, y), arrowprops=dict(arrowstyle="->", color="#111827", lw=1.05), zorder=2)
        ax.text((x1 + x2) / 2, y + 0.14, label, ha="center", fontsize=7, family="DejaVu Sans",
                bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="#E5E7EB"), zorder=3)
    ax.set_title("Sequence Diagram – Soát vé (Check-in)", fontsize=12, fontweight="bold", family="DejaVu Sans")
    return _save(fig, "sequence_checkin.png")


# ---------------------------------------------------------------------------
# ACTIVITY with swimlanes (Customer | Hệ thống | AI | SePay)
# ---------------------------------------------------------------------------

def draw_activity():
    fig, ax = plt.subplots(figsize=(14, 11))
    _setup(ax, 14, 11)

    # swimlanes
    lanes = [
        (0.4, "Customer", "#EFF6FF"),
        (3.7, "Hệ thống\n(Web/API)", "#FEF9C3"),
        (7.0, "AI Server", "#F3E8FF"),
        (10.3, "SePay", "#D1FAE5"),
    ]
    for x, title, fc in lanes:
        ax.add_patch(Rectangle((x, 0.5), 3.1, 9.7, facecolor=fc, edgecolor="#9CA3AF", lw=1.0, alpha=0.35, zorder=0))
        ax.add_patch(Rectangle((x, 10.2), 3.1, 0.55, facecolor=fc, edgecolor="#6B7280", lw=1.1, zorder=1))
        ax.text(x + 1.55, 10.45, title, ha="center", va="center", fontsize=8, fontweight="bold", family="DejaVu Sans")

    def act(x, y, w, h, text, fc="#FFFFFF"):
        return _rbox(ax, x, y, w, h, text, fc=fc, fs=7.2)

    def diam(cx, cy, text):
        s, t = 0.85, 0.55
        ax.add_patch(Polygon([[cx, cy + t], [cx + s, cy], [cx, cy - t], [cx - s, cy]], closed=True, fc="#FEF3C7", ec="#92400E", lw=1.1, zorder=2))
        ax.text(cx, cy, text, ha="center", va="center", fontsize=6.5, family="DejaVu Sans", zorder=3)
        return cx, cy

    def arr(x1, y1, x2, y2, text=None):
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="->", color="#111827", lw=1.05), zorder=2)
        if text:
            ax.text((x1 + x2) / 2 + 0.1, (y1 + y2) / 2 + 0.12, text, fontsize=6.5, color="#B45309", family="DejaVu Sans")

    ax.add_patch(Circle((1.95, 9.85), 0.14, fc="#111827", zorder=2))
    arr(1.95, 9.7, 1.95, 9.35)
    act(0.7, 8.7, 2.5, 0.55, "Đăng nhập / chọn phim")
    arr(1.95, 8.7, 1.95, 8.35)
    act(0.7, 7.7, 2.5, 0.55, "Chọn suất & ghế")
    arr(1.95, 7.7, 5.25, 7.4)
    act(4.0, 7.0, 2.5, 0.55, "Hold ghế (TTL)")
    arr(5.25, 7.0, 5.25, 6.55)
    d1 = diam(5.25, 6.15, "Hạn chế\ntuổi?")

    # Yes -> customer upload -> AI
    arr(4.4, 6.15, 1.95, 6.15, "Có")
    arr(1.95, 6.15, 1.95, 5.7)
    act(0.7, 5.1, 2.5, 0.55, "Upload ảnh CCCD")
    arr(1.95, 5.1, 8.55, 5.1)
    act(7.3, 4.8, 2.5, 0.55, "POST /analyze\nYOLO+OCR+QR", fc="#EDE9FE")
    arr(8.55, 4.8, 8.55, 4.35)
    arr(8.55, 4.2, 5.25, 4.2)
    d2 = diam(5.25, 4.2, "Đủ tuổi?")
    arr(5.25, 3.65, 5.25, 3.35, "Có")
    # No age
    arr(6.1, 6.15, 5.25, 6.15)  # noop
    arr(6.1, 6.15, 5.25, 3.9)
    ax.annotate("", xy=(5.25, 3.55), xytext=(6.9, 6.15), arrowprops=dict(arrowstyle="->", color="#111827", lw=1.0), zorder=2)
    ax.text(6.5, 5.3, "Không", fontsize=6.5, color="#B45309", family="DejaVu Sans")

    # fail age
    arr(4.4, 4.2, 1.95, 4.2, "Không")
    act(0.7, 3.5, 2.5, 0.5, "Từ chối đặt vé", fc="#FEE2E2")

    act(4.0, 2.7, 2.5, 0.55, "Tạo payment intent")
    arr(5.25, 3.35, 5.25, 3.25)
    arr(5.25, 2.7, 11.85, 2.7)
    act(10.55, 2.4, 2.5, 0.55, "Tạo VietQR /\nnhận webhook", fc="#ECFDF5")
    arr(11.85, 2.4, 11.85, 1.85)
    arr(11.85, 1.7, 5.25, 1.7)
    d3 = diam(5.25, 1.7, "TT OK?")
    arr(5.25, 1.15, 5.25, 0.95, "Có")
    act(4.0, 0.55, 2.5, 0.4, "Cấp vé QR (PAID)", fc="#BBF7D0")
    arr(6.1, 1.7, 8.55, 1.7, "Không")
    act(7.3, 1.35, 2.5, 0.4, "Hết hạn / lỗi", fc="#FEE2E2")

    ax.set_title("Activity Diagram – Quy trình đặt vé (có swimlane)", fontsize=12, fontweight="bold", family="DejaVu Sans")
    return _save(fig, "activity.png")


# ---------------------------------------------------------------------------
# ARCHITECTURE / ERD / FUNC
# ---------------------------------------------------------------------------

def draw_architecture():
    fig, ax = plt.subplots(figsize=(13.5, 8.4))
    _setup(ax, 13.5, 8.4)
    _rbox(ax, 0.6, 6.1, 3.4, 1.5, "Next.js Web (Vercel)\nKhách hàng + Admin UI", fc="#DBEAFE", bold=True, fs=9)
    _rbox(ax, 4.8, 6.1, 3.4, 1.5, "Expo Mobile\nCustomer / Staff / Admin", fc="#DBEAFE", bold=True, fs=9)
    _rbox(ax, 2.5, 3.55, 5.8, 1.7, "Backend Express + TypeScript (Render)\nAuth · Booking · Payment · Age-gate · Tickets", fc="#FEF3C7", bold=True, fs=9)
    _rbox(ax, 0.5, 0.7, 3.6, 1.7, "MongoDB Atlas\nUser, Movie, Showtime,\nBooking, Notification…", fc="#D1FAE5", bold=True, fs=8)
    _rbox(ax, 4.7, 0.7, 3.6, 1.7, "SePay · SMTP · TMDB/OMDB\n(Thanh toán · Email · Catalog)\n«hệ thống ngoài»", fc="#D1FAE5", bold=True, fs=8)
    _rbox(ax, 9.2, 2.9, 3.8, 2.6, "server-YOLO-CINEWAVE\n«hệ thống ngoài»\nFastAPI :8000 · YOLO+OCR+QR\n/health /detect /analyze", fc="#EDE9FE", bold=True, fs=9)
    ax.annotate("", xy=(4.2, 5.25), xytext=(2.3, 6.1), arrowprops=dict(arrowstyle="->", color="#111827", lw=1.3))
    ax.annotate("", xy=(5.8, 5.25), xytext=(6.5, 6.1), arrowprops=dict(arrowstyle="->", color="#111827", lw=1.3))
    ax.text(4.5, 5.6, "REST / JWT", fontsize=8, family="DejaVu Sans")
    ax.annotate("", xy=(2.3, 2.4), xytext=(4.2, 3.55), arrowprops=dict(arrowstyle="->", color="#111827", lw=1.3))
    ax.annotate("", xy=(6.5, 2.4), xytext=(5.8, 3.55), arrowprops=dict(arrowstyle="->", color="#111827", lw=1.3))
    ax.annotate("", xy=(9.2, 4.05), xytext=(8.3, 4.25), arrowprops=dict(arrowstyle="->", color="#7C3AED", lw=1.45))
    ax.text(8.35, 4.5, "AI_SERVICE_URL", fontsize=8, color="#7C3AED", family="DejaVu Sans")
    ax.set_title("Kiến trúc tổng thể hệ thống CINEWAVE", fontsize=12, fontweight="bold", family="DejaVu Sans")
    return _save(fig, "architecture.png")


def draw_erd():
    fig, ax = plt.subplots(figsize=(14.5, 9.3))
    _setup(ax, 14.5, 9.3)

    def ent(x, y, w, h, title, fields, fc="#ECFDF5"):
        ax.add_patch(Rectangle((x, y), w, h, fc=fc, ec="#065F46", lw=1.2, zorder=2))
        ax.plot([x, x + w], [y + h - 0.38, y + h - 0.38], color="#065F46", lw=1.0)
        ax.text(x + w / 2, y + h - 0.19, title, ha="center", va="center", fontsize=9, fontweight="bold", family="DejaVu Sans")
        ax.text(x + 0.12, y + h - 0.5, fields, ha="left", va="top", fontsize=7, family="DejaVu Sans", linespacing=1.25)
        return dict(x=x, y=y, w=w, h=h, cx=x + w / 2, cy=y + h / 2, T=y + h, B=y, L=x, R=x + w)

    u = ent(0.4, 6.15, 3.0, 2.55, "USER", "PK id\nemail UK\nrole\ngoogleId?\nemailVerifiedAt?")
    m = ent(4.1, 6.45, 3.0, 2.2, "MOVIE", "PK id\nslug UK\ntitle\nrating\ndurationMin")
    s = ent(7.8, 6.45, 3.0, 2.2, "SHOWTIME", "PK id\nFK movieSlug\ncinema, room\nstartsAt\npriceBase")
    r = ent(11.4, 6.65, 2.7, 1.9, "ROOM_LAYOUT", "PK id\ncinema+room UK\nseats[]")
    b = ent(4.0, 2.55, 3.4, 2.8, "BOOKING", "PK id\ncode UK\nFK showtimeId\nFK userEmail\nseats[], status\npayment*\nconcessions[]")
    n = ent(0.4, 2.75, 3.0, 2.3, "NOTIFICATION", "PK id\nFK userId\ntype, title\nreadAt?")
    a = ent(8.1, 2.85, 3.2, 2.4, "AGE_VERIFY", "PK id\nuserEmail\nrating, result\nidMasked?\nconfidence?")
    c = ent(4.3, 0.35, 2.8, 1.55, "CONCESSION", "id, name\nunitPrice\n(menu JSON)")

    def link(x1, y1, x2, y2, label):
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="->", color="#111827", lw=1.05), zorder=1)
        ax.text((x1 + x2) / 2, (y1 + y2) / 2 + 0.18, label, fontsize=7, ha="center", family="DejaVu Sans",
                bbox=dict(fc="white", ec="none", pad=0.12), zorder=3)

    link(u["cx"], u["B"], n["cx"], n["T"], "1 *")
    link(u["R"], u["B"] + 0.2, b["L"], b["T"] - 0.15, "1 *")
    link(m["R"], m["cy"], s["L"], s["cy"], "1 *")
    link(s["R"], s["cy"], r["L"], r["cy"], "dùng")
    link(s["cx"], s["B"], b["cx"] + 0.7, b["T"], "1 *")
    link(b["R"], b["cy"] + 0.25, a["L"], a["cy"] + 0.25, "0..1")
    # Booking -> Concession thẳng xuống (không đi qua AGE_VERIFY)
    link(b["cx"], b["B"], c["cx"], c["T"], "n (menu)")

    ax.set_title("ERD logic (MongoDB) – CINEWAVE", fontsize=12, fontweight="bold", family="DejaVu Sans")
    ax.text(7.2, 0.25, "Ghi chú: AGE_VERIFY lưu metadata age-gate; CONCESSION gắn với BOOKING.concessions[] (không quan hệ AGE→CONCESSION).",
            ha="center", fontsize=7, style="italic", family="DejaVu Sans")
    return _save(fig, "erd.png")


def draw_func_tree():
    fig, ax = plt.subplots(figsize=(14.5, 7.2))
    _setup(ax, 14.5, 7.2)
    root = _rbox(ax, 5.2, 5.9, 4.0, 0.85, "Hệ thống CINEWAVE", fc="#111827", tc="white", bold=True, fs=10)
    groups = [
        (0.25, "Tài khoản"),
        (2.65, "Danh mục"),
        (5.05, "Đặt vé &\nThanh toán"),
        (7.45, "Age-gate\nCCCD"),
        (9.85, "Vé &\nSoát vé"),
        (12.15, "Quản trị &\nBáo cáo"),
    ]
    centers = []
    for x, t in groups:
        c = _rbox(ax, x, 3.9, 2.1, 0.95, t, fc="#DBEAFE", bold=True, fs=8)
        centers.append(c)
        ax.plot([root["cx"], c["cx"]], [5.9, 4.85], color="#6B7280", lw=1.0, zorder=1)
    leaves = [
        ["Đăng ký", "Đăng nhập", "Google OAuth", "Verify email"],
        ["Phim", "Suất chiếu", "Rạp/phòng", "Concessions"],
        ["Hold ghế", "Checkout", "VietQR/SePay", "Hủy/đổi suất"],
        ["Upload CCCD", "Gọi AI /analyze", "Tính tuổi", "Audit log"],
        ["Vé QR", "Check-in", "Inspect", "Hoàn/hủy vé"],
        ["CRUD Admin", "Users/Roles", "Doanh thu", "Cấu hình"],
    ]
    for (x, _), items, parent in zip(groups, leaves, centers):
        for i, it in enumerate(items):
            y = 2.85 - i * 0.55
            c = _rbox(ax, x, y, 2.1, 0.45, it, fc="#F3F4F6", fs=7)
            ax.plot([parent["cx"], c["cx"]], [3.9, y + 0.45], color="#9CA3AF", lw=0.8, zorder=1)
    ax.set_title("Sơ đồ phân rã chức năng", fontsize=12, fontweight="bold", family="DejaVu Sans")
    return _save(fig, "func_tree.png")


def main():
    draw_usecase()
    draw_class()
    draw_sequence_age()
    draw_sequence_pay()
    draw_sequence_checkin()
    draw_activity()
    draw_architecture()
    draw_erd()
    draw_func_tree()
    print("OK", OUT)


if __name__ == "__main__":
    main()
