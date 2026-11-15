# -*- coding: utf-8 -*-
"""Use Case CINEWAVE – bus doc theo tac nhan, khong cat cheo oval."""

from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, Rectangle

OUT = Path(__file__).resolve().parent / "bao_cao_assets" / "diagrams"


def L(ax, x1, y1, x2, y2, *, c="#111827", lw=1.25, ls="-"):
    ax.plot([x1, x2], [y1, y2], color=c, lw=lw, ls=ls, zorder=40, solid_capstyle="butt", clip_on=False)
    # cham noi de thay ro diem giao
    ax.plot([x2], [y2], "o", color=c, ms=2.8, zorder=41, clip_on=False)


def actor(ax, x, y, name):
    ax.add_patch(Circle((x, y + 0.55), 0.17, fill=False, ec="#111827", lw=1.6, zorder=50))
    ax.plot([x, x], [y + 0.38, y + 0.05], color="#111827", lw=1.6, zorder=50)
    ax.plot([x - 0.28, x + 0.28], [y + 0.28, y + 0.28], color="#111827", lw=1.6, zorder=50)
    ax.plot([x, x - 0.22], [y + 0.05, y - 0.35], color="#111827", lw=1.6, zorder=50)
    ax.plot([x, x + 0.22], [y + 0.05, y - 0.35], color="#111827", lw=1.6, zorder=50)
    ax.text(x, y - 0.58, name, ha="center", va="top", fontsize=9, fontweight="bold", zorder=50)
    return x, y + 0.22


def sysbox(ax, x, y, w, h, title, sub):
    ax.add_patch(Rectangle((x, y), w, h, fc="#F3E8FF", ec="#6B21A8", lw=1.5, zorder=50))
    ax.text(x + w / 2, y + h - 0.2, "«hệ thống ngoài»", ha="center", fontsize=6.5, color="#6B21A8", zorder=51)
    ax.text(x + w / 2, y + h / 2 - 0.02, title, ha="center", va="center", fontsize=8, fontweight="bold", zorder=51)
    ax.text(x + w / 2, y + 0.16, sub, ha="center", fontsize=6.2, color="#4B5563", zorder=51)
    return x + w / 2, y + h


def uc(ax, x, y, text, w=2.7, h=0.66):
    ax.add_patch(Ellipse((x, y), w, h, fc="#EEF2FF", ec="#312E81", lw=1.35, zorder=30))
    ax.text(x, y, text, ha="center", va="center", fontsize=6.5, zorder=31)
    return {"cx": x, "cy": y, "L": x - w / 2, "R": x + w / 2, "B": y - h / 2, "T": y + h / 2}


def main():
    fig, ax = plt.subplots(figsize=(18.5, 13.5))
    ax.set_xlim(-0.2, 18.6)
    ax.set_ylim(-1.0, 12.8)
    ax.set_aspect("equal")
    ax.axis("off")

    ax.add_patch(Rectangle((3.85, 1.45), 10.1, 10.35, fill=False, ec="#111827", lw=2.2, zorder=10))
    ax.text(8.9, 11.6, "Hệ thống CINEWAVE", ha="center", fontsize=13, fontweight="bold", zorder=60)

    cus = actor(ax, 1.2, 8.3, "Customer")
    staff = actor(ax, 1.2, 2.5, "Staff")
    admin = actor(ax, 16.75, 7.6, "Admin")
    ai_cx, ai_top = sysbox(ax, 7.5, -0.25, 3.15, 1.0, "AI Server (YOLO/OCR/QR)", "server-YOLO-CINEWAVE")
    sp_cx, sp_top = sysbox(ax, 11.2, -0.25, 3.05, 1.0, "SePay", "Cổng thanh toán VietQR")

    # Customer UCs – cot trai
    left = [
        (5.35, 10.75, "UC01 Đăng ký tài khoản"),
        (5.35, 9.95, "UC02 Đăng nhập (Email/Google)"),
        (5.35, 9.15, "UC03 Xác minh email"),
        (5.35, 8.35, "UC04 Duyệt / tìm phim"),
        (5.35, 7.55, "UC05 Xem chi tiết & trailer"),
        (5.35, 6.75, "UC06 Chọn suất & giữ ghế"),
        (5.35, 5.95, "UC07 Xác minh tuổi CCCD"),
        (5.35, 5.15, "UC08 Thanh toán VietQR"),
        (5.35, 4.35, "UC09 Nhận / quản lý vé QR"),
        (5.35, 3.55, "UC10 Hủy / đổi suất"),
        (5.35, 2.75, "UC11 Nhận thông báo"),
        (5.35, 1.95, "UC12 Mua kèm concessions"),
    ]
    # Staff UCs – cot giua (khong nam sau lung cot Customer)
    mid = [
        (8.95, 3.55, "UC13 Soát vé / Check-in"),
        (8.95, 2.55, "UC14 Tra cứu vé (inspect)"),
    ]
    right = [
        (12.45, 10.75, "UC15 QL Phim"),
        (12.45, 9.95, "UC16 QL Suất chiếu"),
        (12.45, 9.15, "UC17 QL Phòng / layout"),
        (12.45, 8.35, "UC18 QL Người dùng & role"),
        (12.45, 7.55, "UC19 QL Concessions"),
        (12.45, 6.75, "UC20 Báo cáo doanh thu"),
        (12.45, 5.95, "UC21 Xem audit age-gate"),
        (12.45, 5.15, "UC22 Gửi thông báo HT"),
        (12.45, 4.35, "UC23 Cấu hình hệ thống"),
        (12.45, 3.35, "UC24 Import phim TMDB"),
    ]

    P = {t: uc(ax, x, y, t) for x, y, t in left + mid + right}

    # ----- Customer bus (ngoai bien) -----
    BUS_C = 3.25
    ys = [P[t]["cy"] for *_, t in left]
    L(ax, cus[0] + 0.36, cus[1], BUS_C, cus[1], lw=1.5)          # actor -> bus
    L(ax, BUS_C, min(ys), BUS_C, max(ys), lw=1.5)                 # bus doc
    for *_, t in left:
        ov = P[t]
        L(ax, BUS_C, ov["cy"], ov["L"] + 0.02, ov["cy"], lw=1.2)  # bus -> oval
    ax.text(BUS_C, 11.2, "← Customer", ha="center", fontsize=7.5, color="#1D4ED8", fontweight="bold", zorder=60)

    # ----- Staff bus (ngoai bien, thap) – chi UC13/14, di vao khe giua 2 cot -----
    BUS_S = 2.55
    s13, s14 = P["UC13 Soát vé / Check-in"], P["UC14 Tra cứu vé (inspect)"]
    L(ax, staff[0] + 0.36, staff[1], BUS_S, staff[1], lw=1.5)
    L(ax, BUS_S, s14["cy"], BUS_S, s13["cy"], lw=1.5)
    # di duoi cot trai roi len vao UC13/14 (khong xuyen oval Customer)
    y_under = 1.55
    L(ax, BUS_S, s14["cy"], BUS_S, y_under, lw=1.35)
    L(ax, BUS_S, y_under, s14["cx"], y_under, lw=1.35)
    L(ax, s14["cx"], y_under, s14["cx"], s14["B"] + 0.02, lw=1.35)
    L(ax, s14["cx"], y_under, s13["cx"], y_under, lw=1.2)  # same cx
    L(ax, s13["cx"], y_under, s13["cx"], s13["B"] + 0.02, lw=1.35)
    ax.text(BUS_S, 3.95, "← Staff", ha="center", fontsize=7.5, color="#B45309", fontweight="bold", zorder=60)

    # ----- Admin bus -----
    BUS_A = 14.95
    yrs = [P[t]["cy"] for *_, t in right]
    L(ax, BUS_A, admin[1], admin[0] - 0.36, admin[1], lw=1.5)
    L(ax, BUS_A, min(yrs), BUS_A, max(yrs), lw=1.5)
    for *_, t in right:
        ov = P[t]
        L(ax, ov["R"] - 0.02, ov["cy"], BUS_A, ov["cy"], lw=1.2)
    ax.text(BUS_A, 11.2, "Admin →", ha="center", fontsize=7.5, color="#047857", fontweight="bold", zorder=60)

    ax.text(8.9, 1.62, "Ghi chú: Admin cũng thực hiện UC13 (Soát vé / Check-in).", ha="center", fontsize=7.5,
            color="#374151", bbox=dict(boxstyle="round,pad=0.25", fc="#FFFBEB", ec="#D1D5DB"), zorder=60)

    # extend UC07 -> UC06
    ax.annotate(
        "",
        xy=(P["UC06 Chọn suất & giữ ghế"]["cx"] + 0.45, P["UC06 Chọn suất & giữ ghế"]["B"] + 0.02),
        xytext=(P["UC07 Xác minh tuổi CCCD"]["cx"] + 0.45, P["UC07 Xác minh tuổi CCCD"]["T"] - 0.02),
        arrowprops=dict(arrowstyle="->", color="#B45309", lw=1.4, ls="--"), zorder=45,
    )
    ax.text(7.15, 6.35, "«extend»\n(nếu T13/T16/T18)", fontsize=6.5, color="#B45309", ha="center", zorder=60)

    # extend UC12 -> UC06 (ben phai cot trai)
    xex = 6.85
    L(ax, P["UC12 Mua kèm concessions"]["R"], P["UC12 Mua kèm concessions"]["cy"], xex, P["UC12 Mua kèm concessions"]["cy"], c="#0369A1", lw=1.15, ls="--")
    L(ax, xex, P["UC12 Mua kèm concessions"]["cy"], xex, P["UC06 Chọn suất & giữ ghế"]["cy"], c="#0369A1", lw=1.15, ls="--")
    ax.annotate(
        "",
        xy=(P["UC06 Chọn suất & giữ ghế"]["R"] - 0.02, P["UC06 Chọn suất & giữ ghế"]["cy"]),
        xytext=(xex, P["UC06 Chọn suất & giữ ghế"]["cy"]),
        arrowprops=dict(arrowstyle="->", color="#0369A1", lw=1.25, ls="--"), zorder=45,
    )
    ax.text(7.25, 3.9, "«extend» (tuỳ chọn)", fontsize=6.3, color="#0369A1", ha="center", zorder=60)

    # UC07 -> AI
    u7 = P["UC07 Xác minh tuổi CCCD"]
    L(ax, u7["cx"], u7["B"], u7["cx"], 1.15, c="#7C3AED", lw=1.6)
    L(ax, u7["cx"], 1.15, ai_cx, 1.15, c="#7C3AED", lw=1.6)
    L(ax, ai_cx, 1.15, ai_cx, ai_top, c="#7C3AED", lw=1.6)
    ax.text(6.15, 1.3, "UC07 → /analyze", fontsize=7, color="#7C3AED", fontweight="bold", zorder=60)

    # UC08 -> SePay (y thap hon, khong trung)
    u8 = P["UC08 Thanh toán VietQR"]
    L(ax, u8["cx"], u8["B"], u8["cx"], 0.95, c="#059669", lw=1.6)
    L(ax, u8["cx"], 0.95, sp_cx, 0.95, c="#059669", lw=1.6)
    L(ax, sp_cx, 0.95, sp_cx, sp_top, c="#059669", lw=1.6)
    ax.text(9.55, 0.78, "UC08 → VietQR/webhook", fontsize=7, color="#059669", fontweight="bold", zorder=60)

    ax.add_patch(Rectangle((0.25, -0.85), 18.1, 0.5, fc="#F9FAFB", ec="#D1D5DB", lw=0.8, zorder=5))
    ax.text(
        9.3, -0.6,
        "Mỗi tác nhân có trục dọc riêng rồi nối ngang sát vào oval. Ô tím = hệ thống ngoài. "
        "Nét đứt = «extend» giữa 2 use case (không dùng «include» tới hệ thống ngoài).",
        ha="center", va="center", fontsize=7.2, zorder=60,
    )

    out = OUT / "usecase.png"
    fig.savefig(out, dpi=230, bbox_inches="tight", facecolor="white", pad_inches=0.28)
    plt.close(fig)
    print("saved", out)


if __name__ == "__main__":
    main()
