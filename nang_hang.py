"""Danh sách chờ nâng hạng ghế của Vietnam Airlines."""
import re


TIERS = ("Bạch kim", "Vàng", "Titan", "Bạc", "Thường")
TIER_RANK = {name: k for k, name in enumerate(TIERS)}


def make_waitlist():
    """Có sẵn. Dữ liệu mẫu theo thứ tự đăng ký chờ."""
    return [("VN1001", "An", "Bạc", 52000, "06:40"), ("VN1002", "Bình", "Vàng", 88000, "06:55"),
            ("VN1003", "Chi", "Bạch kim", 150000, "07:20"), ("VN1004", "Dũng", "Vàng", 88000, "06:30"),
            ("VN1005", "Giang", "Titan", 61000, "06:10"), ("VN1006", "Hà", "Thường", 0, "06:05"),
            ("VN1007", "Khánh", "Vàng", 120000, "07:05")]


def check_tier(text):
    """Chuẩn hóa hạng thẻ, không phân biệt hoa thường; trả tên đúng trong TIERS."""
    normalized = " ".join(str(text).strip().split()).casefold()
    for tier in TIERS:
        if normalized == tier.casefold():
            return tier
    raise ValueError("Hạng thẻ phải là một trong: Bạch kim, Vàng, Titan, Bạc, Thường")


def add_passenger(waitlist, code, name, tier_text, points_text, time_text):
    """Thêm hành khách vào cuối danh sách chờ; kiểm tra lỗi theo thứ tự quy định."""
    passenger_code = str(code).strip().upper()
    if re.fullmatch(r"VN[0-9]{4}", passenger_code) is None:
        raise ValueError("Mã hành khách phải có dạng VN và 4 chữ số")
    if any(passenger[0] == passenger_code for passenger in waitlist):
        raise ValueError("Hành khách đã trong danh sách chờ: " + passenger_code)
    passenger_name = str(name).strip()
    if not passenger_name:
        raise ValueError("Tên hành khách không được để trống")
    tier = check_tier(tier_text)
    points_normalized = str(points_text).strip()
    if re.fullmatch(r"[0-9]+", points_normalized) is None:
        raise ValueError("Điểm tích lũy phải là số nguyên từ 0 đến 10000000")
    points = int(points_normalized)
    if points > 10000000:
        raise ValueError("Điểm tích lũy phải là số nguyên từ 0 đến 10000000")
    check_time = str(time_text).strip()
    if re.fullmatch(r"[0-9]{2}:[0-9]{2}", check_time) is None:
        raise ValueError("Giờ check-in phải có dạng HH:MM")
    hour, minute = (int(part) for part in check_time.split(":"))
    if hour > 23 or minute > 59:
        raise ValueError("Giờ check-in phải có dạng HH:MM")
    waitlist.append((passenger_code, passenger_name, tier, points, check_time))
    return passenger_code


def priority_list(waitlist):
    """Trả list MỚI theo thứ tự ưu tiên, không sửa waitlist."""
    return sorted(waitlist, key=lambda passenger:
                  (TIER_RANK[passenger[2]], -passenger[3], passenger[4], passenger[0]))


def upgrade(waitlist, seats_text):
    """Cấp ghế cho k người đầu danh sách ưu tiên và xóa họ khỏi waitlist."""
    if not waitlist:
        raise ValueError("Danh sách chờ đang trống")
    normalized_seats = str(seats_text).strip()
    if not normalized_seats.isdigit():
        raise ValueError("Số ghế phải từ 1 đến " + str(len(waitlist)))
    seat_count = int(normalized_seats)
    if seat_count < 1 or seat_count > len(waitlist):
        raise ValueError("Số ghế phải từ 1 đến " + str(len(waitlist)))
    ordered = priority_list(waitlist)
    upgraded = ordered[:seat_count]
    upgraded_codes = {passenger[0] for passenger in upgraded}
    waitlist[:] = [passenger for passenger in waitlist if passenger[0] not in upgraded_codes]
    return upgraded
