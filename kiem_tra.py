"""Tự kiểm tra bài làm. Chạy trong thư mục của bài: python kiem_tra.py"""
import os as _os
import subprocess as _sp
import sys as _sys
import threading as _threading
import inspect
import random
import nang_hang
from nang_hang import TIERS, make_waitlist, check_tier, add_passenger, priority_list, upgrade


def run_limited(task, seconds, message):
    box, errors = [], []
    def target():
        try:
            box.append(task())
        except BaseException as error:
            errors.append(error)
    worker = _threading.Thread(target=target, daemon=True)
    worker.start()
    worker.join(seconds)
    if errors:
        raise errors[0]
    assert box, message
    return box[0]


def run_cli(seconds=10):
    keys = "\n".join(KEYS) + "\n"
    env = dict(_os.environ, PYTHONIOENCODING="utf-8")
    try:
        r = _sp.run([_sys.executable, "main.py"], input=keys, capture_output=True, text=True,
                    encoding="utf-8", timeout=seconds, env=env)
    except _sp.TimeoutExpired:
        raise AssertionError("main.py không dừng")
    if "NotImplementedError" in r.stderr:
        raise NotImplementedError
    assert "Traceback" not in r.stderr, "main.py dừng vì lỗi: " + r.stderr.strip().split("\n")[-1]
    return r.stdout


def appear_in_order(out, lines):
    pos = 0
    for line in lines:
        k = out.find(line, pos)
        assert k >= 0, 'không thấy "' + line + '"'
        pos = k + len(line)


def raises(kind, message, task):
    try:
        task()
    except kind as error:
        assert str(error) == message, 'báo "' + str(error) + '", cần "' + message + '"'
        return
    raise AssertionError('phải báo ' + kind.__name__ + '("' + message + '")')


def body_of(func):
    return inspect.getsource(func).split('"""', 2)[-1]


def codes(rows):
    return [row[0] for row in rows]


def check_priority():
    waitlist = make_waitlist()
    snapshot = list(waitlist)
    assert codes(priority_list(waitlist)) == ["VN1003", "VN1007", "VN1004", "VN1002", "VN1005", "VN1001", "VN1006"]
    assert waitlist == snapshot
    twins = [("VN0002", "B", "Vàng", 10, "06:00"), ("VN0001", "A", "Vàng", 10, "06:00")]
    assert codes(priority_list(twins)) == ["VN0001", "VN0002"]
    tiers = [("VN%04d" % k, "X", tier, 5, "06:00") for k, tier in enumerate(reversed(TIERS))]
    assert [row[2] for row in priority_list(tiers)] == list(TIERS)
    src = body_of(priority_list)
    assert "sorted(" in src and "key=" in src
    assert "reverse" not in src
    assert ".sort(" not in src


def check_add():
    waitlist = make_waitlist()
    assert check_tier("  BẠCH   kim ") == "Bạch kim"
    raises(ValueError, "Hạng thẻ phải là một trong: Bạch kim, Vàng, Titan, Bạc, Thường",
           lambda: check_tier("Kim cương"))
    assert add_passenger(waitlist, "vn1008", " Long ", "titan", "61000", "06:10") == "VN1008"
    assert codes(priority_list(waitlist))[4:6] == ["VN1005", "VN1008"]
    raises(ValueError, "Mã hành khách phải có dạng VN và 4 chữ số",
           lambda: add_passenger(waitlist, "VJ1009", "", "x", "-1", "x"))
    raises(ValueError, "Hành khách đã trong danh sách chờ: VN1003",
           lambda: add_passenger(waitlist, "VN1003", "", "x", "-1", "x"))
    raises(ValueError, "Tên hành khách không được để trống",
           lambda: add_passenger(waitlist, "VN1009", " ", "x", "-1", "x"))
    raises(ValueError, "Điểm tích lũy phải là số nguyên từ 0 đến 10000000",
           lambda: add_passenger(waitlist, "VN1009", "M", "Bạc", "1.5", "x"))
    raises(ValueError, "Giờ check-in phải có dạng HH:MM",
           lambda: add_passenger(waitlist, "VN1009", "M", "Bạc", "0", "24:00"))
    assert len(waitlist) == 8


def check_upgrade_big():
    waitlist = make_waitlist()
    assert codes(upgrade(waitlist, " 3 ")) == ["VN1003", "VN1007", "VN1004"]
    assert codes(waitlist) == ["VN1001", "VN1002", "VN1005", "VN1006"]
    for bad in ("0", "5", "x", ""):
        raises(ValueError, "Số ghế phải từ 1 đến 4", lambda: upgrade(waitlist, bad))
    upgrade(waitlist, "4")
    raises(ValueError, "Danh sách chờ đang trống", lambda: upgrade(waitlist, "1"))
    rng = random.Random(6)
    big = [("VN%05d" % k, "X", rng.choice(TIERS), rng.randint(0, 50) * 1000,
            "%02d:%02d" % (rng.randint(5, 8), rng.randint(0, 59)))
           for k in range(30000)]
    rank = {tier: k for k, tier in enumerate(TIERS)}
    out = run_limited(lambda: priority_list(big), 2,
                      "30.000 hành khách phải xếp xong trong 2 giây")
    assert codes(out) == codes(sorted(big, key=lambda row:
                                      (rank[row[2]], -row[3], row[4], row[0])))


def check_cli():
    out = run_cli()
    appear_in_order(out, [
        "1. VN1003 Chi | Bạch kim | 150000 điểm | 07:20",
        "3. VN1004 Dũng | Vàng | 88000 điểm | 06:30",
        "Đã thêm VN1008",
        "Lỗi: Hạng thẻ phải là một trong: Bạch kim, Vàng, Titan, Bạc, Thường",
        "Lỗi: Hành khách đã trong danh sách chờ: VN1002",
        "4. VN1008 Long | Vàng | 88000 điểm | 06:30",
        "Lỗi: Số ghế phải từ 1 đến 8",
        "Được nâng hạng:",
        "2. VN1007 Khánh | Vàng | 120000 điểm | 07:05",
        "Còn 6 hành khách chờ",
        "1. VN1004 Dũng | Vàng | 88000 điểm | 06:30",
        "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.",
        "Tạm biệt!",
    ])


CHECKS = [
    ("Thứ tự ưu tiên bằng một khóa tuple, hạng thẻ theo bảng thứ tự", check_priority),
    ("Thêm hành khách: thứ tự kiểm tra lỗi", check_add),
    ("Cấp ghế giữ thứ tự người còn lại; 30.000 hành khách", check_upgrade_big),
    ("Chạy thử main.py theo kịch bản phím", check_cli),
]


KEYS = ["1", "2", "vn1008", "Long", "VÀNG", "88000", "06:30",
        "2", "VN1009", "Mai", "Kim cương", "100", "07:00",
        "2", "VN1002", "Bình", "Vàng", "1", "06:00",
        "1", "3", "9", "3", "2", "1", "x", "4"]


if __name__ == "__main__":
    passed = 0
    for name, check in CHECKS:
        try:
            check()
            print("DAT      | muc", passed + 1)
            passed += 1
        except NotImplementedError:
            print("CHUA LAM | muc", passed + 1)
        except AssertionError as error:
            print("CHUA DAT | muc", passed + 1, "-", str(error).encode("ascii", "replace").decode())
        except Exception as error:
            print("LOI      | muc", passed + 1, "-", type(error).__name__)
    print("Ket qua: " + str(passed) + "/" + str(len(CHECKS)) + " muc dat")
